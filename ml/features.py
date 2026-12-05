"""Per-event features from the body signals around each key press / click.

The model may only see what the body did around the event. NOT allowed as features:
the injected flag, timing between keys, the key code, the segment name. Those columns
exist in the table only for labels, filtering and reporting.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, filtfilt, find_peaks

FEATURE_GROUPS = {
    "piezo": ["piezo_energy", "piezo_peak", "piezo_peak_ms"],
    "flex": ["flex_vmax", "flex_vmax_ms"],
    "imu": ["imu_energy"],
}
INPUT_TYPE = {"typing": "keyboard", "mouse_click": "click", "touchpad": "touchpad"}  # human segments
RIGHT_INDEX_KEYS = set("yuhjnm67")  # QWERTY keys pressed by the right index finger
PULSE_WINDOW_S = 15
MIN_BEAT_INTERVALS = 3  # clean beat-to-beat intervals needed in the window


def robust_sd(x, floor):
    return max(1.4826 * np.median(np.abs(x - np.median(x))), floor)


def pulse_checker(t, ppg, busy):
    """Return f(T) -> (valid, bpm): is there a live pulse in the 15 s before time T (seconds)?

    Only beat-to-beat intervals that lie entirely in low-motion stretches are used.
    At the start of a segment the window is the first 15 s.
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
        hi = max(T, t[0] + PULSE_WINDOW_S)
        ibi = interval[clean & (end >= hi - PULSE_WINDOW_S) & (end <= hi)]
        if len(ibi) < MIN_BEAT_INTERVALS or robust_sd(ibi, 0) / np.median(ibi) > 0.2:
            return 0, np.nan
        return 1, 60 / np.median(ibi)

    return check


def segment_features(meta, signals, events, rng):
    """One row per key_down / click_down, plus one time-shifted copy of each human event."""
    segment = meta["segment"]
    human = segment in INPUT_TYPE
    if not human and not segment.startswith("attack"):
        return pd.DataFrame()  # rest: no events to judge

    t_ns = signals["t_ns"].to_numpy()
    t = (t_ns - t_ns[0]) / 1e9
    fs = 1 / np.median(np.diff(t))
    ms = lambda v: int(round(v * fs / 1000))  # milliseconds -> samples

    piezo = signals["piezo"].to_numpy(float)
    piezo = piezo - uniform_filter1d(piezo, ms(200))
    piezo_sd = robust_sd(piezo, 0.5)
    flex = uniform_filter1d(signals["flex"].to_numpy(float), ms(15))
    flex_noise = robust_sd(np.diff(signals["flex"].to_numpy(float)), 0.5) / np.sqrt(2 * ms(15))
    vel = np.gradient(flex) * fs  # ADC counts per second
    vel_sd = robust_sd(vel, 0.5)
    vel = np.abs(vel)  # the sign depends on the wiring
    acc = np.linalg.norm(signals[["ax", "ay", "az"]].to_numpy(float), axis=1)
    acc = acc - uniform_filter1d(acc, ms(200))
    acc_sd = robust_sd(acc, 1e-4)
    has_imu = acc.std() > 0

    busy = maximum_filter1d(((np.abs(piezo) > 6 * piezo_sd) | (vel > 6 * vel_sd)).astype(int), ms(300))
    pulse = pulse_checker(t, signals["ppg"].to_numpy(float), busy)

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

    rows = []
    for ev in presses:
        shifts = [0.0]
        if human:  # synthetic negative: same event, moved 0.5-3 s away from its signals
            shifts.append(rng.choice([-1, 1]) * rng.uniform(0.5, 3))
        for shift in shifts:
            i = np.searchsorted(t_ns, ev.t_ns + shift * 1e9)
            if i - ms(400) < 0 and shift:
                i = np.searchsorted(t_ns, ev.t_ns - shift * 1e9)
            if i - ms(400) < 0 or i + ms(150) >= len(t):
                continue
            p = piezo[i - ms(100):i + ms(100)]
            p_peak = np.argmax(np.abs(p))
            v = vel[i - ms(250):i + ms(50)]
            a = acc[i - ms(100):i + ms(150)]

            # Flex onset (report only): walk back from the peak near the press to 10 % of the rise.
            f = flex[i - ms(250):i + ms(100)]
            near = f[ms(200):] - np.median(f[:ms(100)])
            f = f * np.sign(near[np.argmax(np.abs(near))] or 1)  # make the bend positive
            peak = ms(200) + np.argmax(f[ms(200):])
            base = f[:peak].min()
            onset_ms = np.nan
            if f[peak] - base > 8 * flex_noise:
                low = np.flatnonzero(f[:peak] - base < 0.1 * (f[peak] - base))
                onset_ms = (low[-1] - ms(250)) * 1000 / fs

            is_key = ev.kind == "key_down"
            valid, bpm = pulse(t[i])
            rows.append({
                "participant": meta["participant"], "segment": segment, "t_ns": int(t_ns[i]),
                "kind": "key" if is_key else "click",
                "input_type": INPUT_TYPE.get(segment, "attack"),
                "label": int(human and not shift), "shifted": int(bool(shift)),
                "right_index": int(str(ev.key).lower() in RIGHT_INDEX_KEYS) if is_key else 1,
                "pulse_valid": valid, "bpm": bpm, "flex_onset_ms": onset_ms,
                "piezo_energy": np.log1p(np.mean(p ** 2) / piezo_sd ** 2),
                "piezo_peak": np.log1p(np.abs(p[p_peak]) / piezo_sd),
                "piezo_peak_ms": (p_peak - ms(100)) * 1000 / fs,
                "flex_vmax": np.log1p(v.max() / vel_sd),
                "flex_vmax_ms": (np.argmax(v) - ms(250)) * 1000 / fs,
                "imu_energy": np.log1p(np.mean(a ** 2) / acc_sd ** 2) if has_imu else 0.0,
            })
    return pd.DataFrame(rows)


def build(data_dir, seed=0):
    """Feature table for every recorded segment under data_dir/<participant>/<segment>/."""
    rng = np.random.default_rng(seed)
    tables, synthetic = [], False
    for meta_path in sorted(Path(data_dir).glob("*/*/meta.json")):
        meta = json.loads(meta_path.read_text())
        synthetic |= meta.get("source") in ("synthetic", "sim")
        signals = pd.read_csv(meta_path.parent / "signals.csv")
        events = pd.read_csv(meta_path.parent / "events.csv")
        if len(signals) < 2000:
            continue
        table = segment_features(meta, signals, events, rng)
        table["take"] = meta_path.parent.name
        tables.append(table)
    if not tables:
        raise SystemExit(f"No recordings found in {data_dir}")
    return pd.concat(tables, ignore_index=True), synthetic


if __name__ == "__main__":
    import sys
    table, synthetic = build(sys.argv[1])
    print("SYNTHETIC data" if synthetic else "recorded data")
    print(table.groupby(["segment", "label", "shifted"])[
        ["piezo_peak", "flex_vmax", "imu_energy", "pulse_valid", "flex_onset_ms"]].mean().round(2))
