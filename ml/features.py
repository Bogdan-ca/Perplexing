"""Per-event features from the body signals around each key press / click.

The model may only see what the body did around the event. NOT allowed as features:
the injected flag, timing between keys, the key code, the segment name. Those columns
exist in the table only for labels, filtering and reporting.

Only the channels listed as active (band.ACTIVE by default) give features: piezo*, flex*
and fsr* columns, plus the IMU columns ax_mg.. (accel) and gx_ddps.. (gyro) for "imu".
The pulse channel is `pulse`; when it is not active there is no pulse gate.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, filtfilt, find_peaks, sosfiltfilt

from band import ACTIVE

INPUT_TYPE = {"typing": "keyboard", "mouse_click": "click", "touchpad": "touchpad",  # human segments with presses
              "captcha": "click", "drag": "click"}
LEFT_HAND_KEYS = set("qwertasdfgzxcvb12345`") | {"tab", "caps_lock", "shift", "ctrl_l", "alt_l", "cmd", "esc"}
INDEX_KEYS = {"right": set("yuhjnm67"), "left": set("rtfgvb45")}  # QWERTY
MIN_GAP_NS = 250e6  # a time-shifted negative must stay this far from every real press
IMU_AXES = {"acc": ["ax_mg", "ay_mg", "az_mg"], "gyro": ["gx_ddps", "gy_ddps", "gz_ddps"]}
PULSE_DEFAULTS = {"pulse_window_s": 15, "pulse_min_intervals": 3, "alive_memory_s": 60}
BUFFER_S = 20  # default length of the signal an event's features are computed from (saved in the model)
POST_MS = 160  # an event can be judged once the signal reaches this far after it
# Extra features (P01 test, 2026-12-06: AUC 0.79 -> 0.92; unseen attack takes stopped 50-76 % -> 73-100 %):
# the piezo energy just before, at and after the press, and how active the arm was over the whole buffer.
PIEZO_EXTRA = ["ctx", "pre", "near", "post"]  # ctx = log of the piezo noise level over the buffer (absolute)
PIEZO_WINDOWS = {"pre": (-400, -150), "near": (-150, 0), "post": (0, 150)}  # ms around the press
IMU_EXTRA = ["gyro_ctx", "gyro_pre", "gyro_near", "tremor",  # tremor = 6-14 Hz accel: a worn, living arm shakes a little
             "gyro_stop",                                    # arm still at the press vs moving before it (move, stop, click)
             "cur_path", "cur_r_gyro", "cur_r_piezo"]        # cursor vs arm in the 1.5 s before the press
CURSOR_S, CURSOR_BIN_MS, PIEZO_LEAD_MS = 1.5, 50, 100  # the muscle (piezo) moves ~100 ms before the cursor


def move_steps(events):
    """Cursor moves of a recording as (t_ns, pixels moved), for event_features(moves=...)."""
    mv = events[events["kind"] == "move"]
    xy = mv[["x", "y"]].to_numpy(float)
    return mv["t_ns"].to_numpy(float), np.r_[0.0, np.hypot(*np.diff(xy, axis=0).T)] if len(xy) else np.zeros(0)


def _corr(a, b):
    return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else 0.0
QUIET_MIN_S = 1.5  # the pulse can be measured only after this long without motion (the longest beat interval accepted)


def channel_groups(columns, active=ACTIVE):
    """Active sensor groups present in signals.csv, e.g. {"piezo": ["piezo1", "piezo2"], "fsr": ["fsr"]}."""
    groups = {}
    for name in ("piezo", "flex", "fsr"):
        channels = [c for c in columns if c.startswith(name) and c in active]
        if channels:
            groups[name] = channels
    return groups


def feature_groups(columns, active=ACTIVE):
    """Feature names per sensor group, for the model and the ablation."""
    out = {}
    for group, channels in channel_groups(columns, active).items():
        stats = ["energy", "peak", "peak_ms"] + PIEZO_EXTRA if group == "piezo" else ["vmax", "vmax_ms"]
        out[group] = [f"{c}_{s}" for c in channels for s in stats]
    imu = [f"{name}_energy" for name, cols in IMU_AXES.items() if cols[0] in columns and "imu" in active]
    if imu and IMU_AXES["gyro"][0] in columns:
        imu += IMU_EXTRA
    if imu:
        out["imu"] = imu
    return out


def robust_sd(x, floor):
    return max(1.4826 * np.median(np.abs(x - np.median(x))), floor)


def pulse_checker(t, ppg, busy, pulse_window_s, pulse_min_intervals):
    """Return f(T) -> (valid, bpm): a regular pulse in the window before time T (seconds)?

    Only beat-to-beat intervals that lie entirely in low-motion stretches are used.
    Strictly causal: nothing after T is looked at.
    """
    fs = 1 / np.median(np.diff(t))
    b, a = butter(2, [0.7, 3.5], btype="band", fs=fs)
    noise = robust_sd(np.diff(ppg), 0.5) / np.sqrt(2)
    peaks, props = find_peaks(filtfilt(b, a, ppg), distance=int(0.33 * fs), prominence=noise)
    if len(peaks):  # keep the main beats, drop the small ripples the filter leaves between them
        peaks = peaks[props["prominences"] >= 0.4 * np.percentile(props["prominences"], 75)]
    interval = np.diff(t[peaks])
    busy_before = np.concatenate([[0], np.cumsum(busy)])
    clean = (busy_before[peaks[1:]] == busy_before[peaks[:-1]]) & (interval > 0.33) & (interval < 1.5)
    end = t[peaks[1:]]

    def check(T):
        ibi = interval[clean & (end >= T - pulse_window_s) & (end <= T)]
        if len(ibi) < pulse_min_intervals or robust_sd(ibi, 0) / np.median(ibi) > 0.2:
            return False, np.nan
        return True, 60 / np.median(ibi)

    return check


class Wearer:
    """Pulse gate, a session state built from the past only. Used by training and by the live scorer.

    "no_pulse": `alive_memory_s` of quiet, measurable time have added up without a valid pulse.
    Time in which motion hides the pulse does not count. Until then: "alive" if a valid pulse
    was ever seen, "checking" if not.
    """

    def __init__(self, alive_memory_s):
        self.memory, self.seen, self.quiet, self.bpm = alive_memory_s, False, 0.0, np.nan

    def update(self, valid, bpm, quiet_s):
        """quiet_s: measurable time since the previous update. Returns (state, bpm)."""
        if valid:
            self.seen, self.quiet, self.bpm = True, 0.0, bpm
        else:
            self.quiet += quiet_s
        if self.quiet >= self.memory:
            return "no_pulse", np.nan
        return ("alive", self.bpm) if self.seen else ("checking", np.nan)


def is_judgeable(kind, key, hand):
    """Not judgeable: keys of the hand without the band, and space (either thumb). Clicks are judged."""
    key = str(key).lower()
    return kind != "key" or (key != "space" and ("left" if key in LEFT_HAND_KEYS else "right") == hand)


class Signals:
    """Filtered signals of one recording (or of the live buffer). Training and the live
    scorer both get their event features from event_features(), so they cannot differ."""

    def __init__(self, signals, active=ACTIVE):
        self.t_ns = signals["t_ns"].to_numpy()
        self.t = (self.t_ns - self.t_ns[0]) / 1e9
        self.fs = 1 / np.median(np.diff(self.t))
        ms = self.ms
        groups = channel_groups(signals.columns, active)

        # Vibration channels: remove the slow baseline. Slow channels (bend, pressure): smoothed speed.
        self.vib, self.vib_hp, self.slow, busy = {}, {}, {}, np.zeros(len(self.t), bool)
        for c in groups.get("piezo", []):
            x = signals[c].to_numpy(float)
            x = x - uniform_filter1d(x, ms(200))
            self.vib[c] = (x, robust_sd(x, 0.5))
            hp = sosfiltfilt(butter(2, 20, btype="high", fs=self.fs, output="sos"), signals[c].to_numpy(float))
            self.vib_hp[c] = (hp, robust_sd(hp, 0.5))  # muscle vibration only, for the extra features
            busy |= np.abs(x) > 6 * self.vib[c][1]
        for c in groups.get("flex", []) + groups.get("fsr", []):
            raw = signals[c].to_numpy(float)
            level = uniform_filter1d(raw, ms(15))
            vel = np.gradient(level) * self.fs  # ADC counts per second
            vel_sd = robust_sd(vel, 0.5)
            noise = robust_sd(np.diff(raw), 0.5) / np.sqrt(2 * ms(15))
            self.slow[c] = (level, np.abs(vel), vel_sd, noise)  # abs: the sign depends on the wiring
            busy |= np.abs(vel) > 6 * vel_sd
        self.imu = {}
        for name, cols in IMU_AXES.items():
            if cols[0] in signals.columns and "imu" in active:
                x = np.linalg.norm(signals[cols].ffill().bfill().to_numpy(float), axis=1)
                x = x - uniform_filter1d(x, ms(200))
                self.imu[name] = (x, robust_sd(x, 0.1), x.std() > 0)
        self.gyro = self.tremor = None
        if "imu" in active and IMU_AXES["gyro"][0] in signals.columns and len(signals) > 100:
            self.gyro = np.linalg.norm(signals[IMU_AXES["gyro"]].ffill().bfill().to_numpy(float), axis=1)
            acc = np.linalg.norm(signals[IMU_AXES["acc"]].ffill().bfill().to_numpy(float), axis=1)
            self.tremor = np.log(np.std(sosfiltfilt(butter(2, [6, 14], btype="band", fs=self.fs, output="sos"), acc)) + 1e-3)
        self.busy = maximum_filter1d(busy.astype(int), ms(300))
        # Samples with no motion in the QUIET_MIN_S before them: there the pulse can be measured.
        busy_before, n = np.concatenate([[0], np.cumsum(self.busy)]), ms(QUIET_MIN_S * 1000)
        i = np.arange(1, len(self.t) + 1)
        self.quiet_before = np.concatenate([[0], np.cumsum((i >= n) & (busy_before[i] == busy_before[np.maximum(i - n, 0)]))])
        self.pulse = signals["pulse"].to_numpy(float) if "pulse" in active else None

    def ms(self, v):
        """Milliseconds -> samples."""
        return int(round(v * self.fs / 1000))

    def pulse_checker(self, pulse_window_s, pulse_min_intervals):
        return pulse_checker(self.t, self.pulse, self.busy, pulse_window_s, pulse_min_intervals)

    def quiet_s(self, t0, t1):
        """Seconds between t0 and t1 in which the pulse could be measured."""
        a, b = np.searchsorted(self.t, [t0, t1], side="right")
        return (self.quiet_before[b] - self.quiet_before[a]) / self.fs

    def event_features(self, time_ns, moves=None, cursor_ns=None):
        """Features of the window [-400, +150] ms around an event, or None if the window is not all there.
        Also returns "index" (sample of the event) and "onset_ms" (report only).
        moves: (t_ns, pixels) of the cursor moves (move_steps), None = no cursor data (cursor features 0).
        cursor_ns: time of the cursor path to compare with the arm, default time_ns (training shifts only the body)."""
        ms, fs = self.ms, self.fs
        i = int(np.searchsorted(self.t_ns, time_ns))
        if i - ms(400) < 0 or i + ms(150) >= len(self.t):
            return None
        out = {"index": i, "onset_ms": np.nan}
        for c, (x, sd) in self.vib.items():
            p = x[i - ms(100):i + ms(100)]
            peak = np.argmax(np.abs(p))
            out[f"{c}_energy"] = np.log1p(np.mean(p ** 2) / sd ** 2)
            out[f"{c}_peak"] = np.log1p(np.abs(p[peak]) / sd)
            out[f"{c}_peak_ms"] = (peak - ms(100)) * 1000 / fs
            hp, hp_sd = self.vib_hp[c]
            out[f"{c}_ctx"] = np.log(hp_sd)
            for w, (lo, hi) in PIEZO_WINDOWS.items():
                out[f"{c}_{w}"] = np.log1p(np.mean(hp[i + ms(lo):i + ms(hi)] ** 2) / hp_sd ** 2)
        for n, (c, (level, vel, vel_sd, noise)) in enumerate(self.slow.items()):
            v = vel[i - ms(250):i + ms(50)]
            out[f"{c}_vmax"] = np.log1p(v.max() / vel_sd)
            out[f"{c}_vmax_ms"] = (np.argmax(v) - ms(250)) * 1000 / fs
            if n == 0:  # onset (report only): walk back from the peak near the press to 10 % of the rise
                f = level[i - ms(250):i + ms(100)]
                near = f[ms(200):] - np.median(f[:ms(100)])
                f = f * np.sign(near[np.argmax(np.abs(near))] or 1)  # make the change positive
                peak = ms(200) + np.argmax(f[ms(200):])
                base = f[:peak].min()
                if f[peak] - base > 8 * noise:
                    low = np.flatnonzero(f[:peak] - base < 0.1 * (f[peak] - base))
                    out["onset_ms"] = (low[-1] - ms(250)) * 1000 / fs
        for name, (x, sd, moving) in self.imu.items():
            a = x[i - ms(100):i + ms(150)]
            out[f"{name}_energy"] = np.log1p(np.mean(a ** 2) / sd ** 2) if moving else 0.0
        if self.gyro is not None:
            g = self.gyro
            out["gyro_ctx"] = np.log(robust_sd(g, 0) + 1)
            out["gyro_pre"] = np.log1p(g[i - ms(400):i - ms(150)].mean())
            out["gyro_near"] = np.log1p(g[i - ms(150):i + ms(150)].mean())
            out["tremor"] = self.tremor
            out["gyro_stop"] = np.log((g[i - ms(150):i + ms(100)].mean() + 1) / (g[i - ms(800):i - ms(300)].mean() + 1))
            out.update(self._cursor(i, time_ns, moves, time_ns if cursor_ns is None else cursor_ns))
        return out

    def _cursor(self, i, time_ns, moves, cursor_ns):
        """Does the arm move with the cursor? Correlation of cursor speed with arm rotation (same time) and
        with piezo 1 vibration (CURSOR_BIN_MS bins, PIEZO_LEAD_MS earlier) over the CURSOR_S before the press."""
        out = {"cur_path": 0.0, "cur_r_gyro": 0.0, "cur_r_piezo": 0.0}
        n, w = int(CURSOR_S * 1000 / CURSOR_BIN_MS), self.ms(CURSOR_BIN_MS)
        lead = self.ms(PIEZO_LEAD_MS)
        if moves is None or i - n * w - lead < 0:
            return out
        t, d = moves
        edges = cursor_ns - np.arange(n, -1, -1) * CURSOR_BIN_MS * 1e6
        speed = np.histogram(t, edges, weights=d)[0]
        out["cur_path"] = float(np.log1p(speed.sum()))
        gyro = self.gyro[i - n * w:i].reshape(n, w).mean(1)
        out["cur_r_gyro"] = _corr(speed, gyro)
        if self.vib_hp:
            hp = np.abs(next(iter(self.vib_hp.values()))[0][i - n * w - lead:i - lead])
            out["cur_r_piezo"] = _corr(speed, hp.reshape(n, w).mean(1))
        return out


def window_features(table, time_ns, buffer_s, active=ACTIVE, moves=None, cursor_ns=None):
    """Features of one event, from the `buffer_s` seconds of signal that end POST_MS after it.

    Training, live.py and the relay judge all call this with the same `buffer_s`, so an event
    gets the same numbers offline and live. None while the signal does not reach that far yet.
    """
    t, end = table["t_ns"].to_numpy(), time_ns + POST_MS * 1e6
    if t[-1] < end:
        return None
    a, b = np.searchsorted(t, [end - buffer_s * 1e9, end], side="right")
    features = Signals(table.iloc[a:b], active).event_features(time_ns, moves, cursor_ns) if b - a > 1000 else None
    if features:
        del features["index"]
    return features


def segment_features(meta, signals, events, rng, hand, active, buffer_s, pulse_window_s, pulse_min_intervals, alive_memory_s):
    """One row per key_down / click_down, plus one time-shifted copy of each human event.

    Returns (table, stats about the time-shifted negatives).
    """
    stats = {"shift_draws_rejected": 0, "events_without_negative": 0}
    segment = meta["segment"]
    human = segment in INPUT_TYPE
    if not human and not segment.startswith("attack"):
        return pd.DataFrame(), stats  # rest: no events to judge
    sig = Signals(signals, active)

    # Wearer state once a second, from the past only (see Wearer). No pulse channel: no gate, always "alive".
    if sig.pulse is not None:
        check, gate = sig.pulse_checker(pulse_window_s, pulse_min_intervals), Wearer(alive_memory_s)
        states = [gate.update(*check(T), sig.quiet_s(T - 1, T)) for T in np.arange(0, sig.t[-1] + 1)]

    def wearer(T):
        return states[int(T)] if sig.pulse is not None else ("alive", np.nan)

    # Drop key auto-repeat: a second key_down with no key_up in between is not a new press.
    down, presses = set(), []
    for ev in events.itertuples():
        if ev.kind == "key_down" and ev.key not in down:
            down.add(ev.key)
            presses.append(ev)
        elif ev.kind == "key_up":
            down.discard(ev.key)
        elif ev.kind == "click_down":
            presses.append(ev)
    press_times = np.array([ev.t_ns for ev in presses], dtype=float)
    moves = move_steps(events)  # all cursor moves, the bot's too: the relay cannot tell them apart either

    def row(ev, time_ns, shifted):
        features = window_features(signals, time_ns, buffer_s, active, moves, cursor_ns=ev.t_ns)
        if features is None:
            return None
        kind = "key" if ev.kind == "key_down" else "click"
        state, bpm = wearer((time_ns - sig.t_ns[0]) / 1e9)
        return {
            "participant": meta["participant"], "segment": segment, "t_ns": int(time_ns),
            "kind": kind, "input_type": INPUT_TYPE.get(segment, "attack"),
            "label": int(human and not shifted), "shifted": int(shifted),
            "judgeable": int(is_judgeable(kind, ev.key, hand)),
            "index_finger": int(str(ev.key).lower() in INDEX_KEYS[hand]) if kind == "key" else 1,
            "wearer": state, "bpm": bpm, **features,
        }

    rows = []
    for ev in presses:
        rows.append(row(ev, ev.t_ns, False))
        if not human:
            continue
        # Synthetic negative: the same event moved 0.5-3 s away from its signals,
        # but never to within 250 ms of another real press.
        negative = None
        for _ in range(10):
            time_ns = ev.t_ns + rng.choice([-1, 1]) * rng.uniform(0.5, 3) * 1e9
            if np.abs(press_times - time_ns).min() < MIN_GAP_NS:
                stats["shift_draws_rejected"] += 1
                continue
            negative = row(ev, time_ns, True)
            if negative:
                break
        stats["events_without_negative"] += negative is None
        rows.append(negative)
    return pd.DataFrame([r for r in rows if r]), stats


def build(data_dir, hand="right", seed=0, active=ACTIVE, buffer_s=BUFFER_S, **pulse):
    """Feature table for every recording under data_dir/<participant>/<segment>/, plus an info dict."""
    pulse = {**PULSE_DEFAULTS, **pulse}
    rng = np.random.default_rng(seed)
    tables, info = [], {"synthetic": False, "hand": hand, "channels": list(active), "buffer_s": buffer_s, "shift_draws_rejected": 0, "events_without_negative": 0, **pulse}
    for meta_path in sorted(Path(data_dir).glob("*/*/meta.json")):
        meta = json.loads(meta_path.read_text())
        info["synthetic"] |= meta.get("source") in ("synthetic", "sim")
        signals = pd.read_csv(meta_path.parent / "signals.csv")
        events = pd.read_csv(meta_path.parent / "events.csv")
        if len(signals) < 2000:
            continue
        table, stats = segment_features(meta, signals, events, rng, hand, active, buffer_s, **pulse)
        table["take"] = meta_path.parent.name
        tables.append(table)
        for key, value in stats.items():
            info[key] += int(value)
        info["feature_groups"] = feature_groups(signals.columns, active)
    if not tables:
        raise SystemExit(f"No recordings found in {data_dir}")
    return pd.concat(tables, ignore_index=True), info
