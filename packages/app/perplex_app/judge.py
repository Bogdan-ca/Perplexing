"""The judge: decides, for every click and key press, whether the wearer's muscles made it.

Rules (the same ones validated on our recordings, packages/ml/tools/analyze.py and
docs/sensor_tests/PZ4_clicks.png, PZC2_clicks.png):

* Piezo activity per channel = trailing 50 ms RMS of |d/dt| of the 20 Hz low-passed signal. Causal
  filters only, so an onset is never smeared earlier than it happened.
* Baseline = median and MAD of that activity in the last 20 s, away (>= 0.8 s) from any click/key.
* A click or key is BOUND to the muscle when, on any piezo channel, a run above
  median + k * MAD starts 40-250 ms before it, after >= 50 ms of quiet.
* Clicks and keys are judged by the piezos only.
* Cursor movement is judged by the Core2 wrist IMU only: the OS move events are grouped into episodes
  (a pause >= 150 ms ends one); an episode is BOUND when the gyro RMS during it is >= k_imu MADs above
  the gyro's quiet baseline. "The cursor moved and so did the wrist."
* `move_rule` in calib.json: "require" = a captcha click right after an unbound cursor move fails;
  "report" = moves are only shown. Calibration picks "require" only when the IMU proves reliable.
* Pulse: 40-180 bpm with regular beats in the last 10 s. No valid pulse for 15 s -> FARA_PULS.

All thresholds come from calib.json (written by calibrate.py); the defaults below are what our
first recordings support (k = 3: 7/10 clicks bound vs 20% at random moments).
"""
from __future__ import annotations

import math
import threading
import time
from dataclasses import dataclass, field

import numpy as np
from scipy import signal

from .stream import ANALOG, Batch, Imu, Marker, Sample

FS = 1000
KEEP_S = 40.0
PIEZO = ["p1", "p2", "p3", "p4"]
CH = {c: i for i, c in enumerate(ANALOG)}

DEFAULTS = {
    "channels": ["p1", "p2", "p3"],  # piezos, as on the band (judge_core.h NP = 3; unwired ones are skipped)
    "lp_hz": 20.0,          # low-pass before the derivative
    "rms_s": 0.050,         # activity window
    "k_piezo": 3.0,         # threshold, in MADs above the quiet median
    "window_ms": [20, 300], # an onset must start this long before the input (band: judge_core.h Cfg)
    "k_imu": 3.0,           # cursor-move threshold, in MADs above the quiet gyro baseline
    "move_rule": "report",  # report | require
    "move_min_px": 40,      # shorter cursor moves are not judged
    "require_pulse": "auto",  # auto = only when the pulse channel is wired
    "verdict_events": 10,
}

QUIET_AROUND_S = 0.8
MOVE_GAP_NS = 150_000_000   # a pause this long ends a cursor-move episode
MOVE_MIN_NS = 60_000_000
BASELINE_S = 20.0
MIN_RUN_S = 0.010    # an onset run lasts >= 10 ms
QUIET_PRE_S = 0.050  # after >= 50 ms below threshold
RESET_MASK = (-0.005, 0.080)


PULSE_FRAC = 0.5  # share of 0.5-8 Hz power at the heart rate and its 2nd harmonic


def pulse_bpm(x: np.ndarray, fs: int) -> int | None:
    """Heart rate from the last ~10 s of ppg, or None if the signal is not periodic enough.
    Spectral, not peak counting: band-passed noise has peaks too (peak counting accepted pure noise
    about half the time). Hann window, 0.025 Hz bins; the same math runs on the band (judge_core.h)."""
    y = signal.sosfiltfilt(signal.butter(2, [0.7, 3.5], btype="bandpass", fs=fs, output="sos"), x - x.mean())
    nfft = 40 * fs
    p = np.abs(np.fft.rfft(y * np.hanning(len(y)), n=nfft)) ** 2
    f = np.fft.rfftfreq(nfft, 1.0 / fs)
    band = (f >= 0.67) & (f <= 3.0)  # 40-180 bpm
    i = int(np.argmax(np.where(band, p, 0.0)))
    f0 = float(f[i])
    peak = p[np.abs(f - f0) <= 0.12].sum() + p[np.abs(f - 2 * f0) <= 0.12].sum()
    total = p[(f >= 0.5) & (f <= 8.0)].sum()
    if total <= 0 or peak / total < PULSE_FRAC:
        return None
    return int(60.0 * f0 + 0.5)  # half up, as on the band


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, x))))


@dataclass
class Event:
    id: int
    perf_ns: int
    epoch_ms: int
    kind: str              # click | key
    injected: bool = False
    button: str = ""
    key_class: str = ""
    result: dict | None = None
    deadline_ns: int = 0
    probe: bool = False   # calibration probe at a random quiet moment: never excluded from baselines
    end_ns: int = 0       # move episodes: last move
    used: bool = False    # a click already spent on a captcha validation
    px: float = 0.0       # move episodes: cursor path length


@dataclass
class _ChanState:
    zi: np.ndarray | None = None
    last_y: float = 0.0
    tail: np.ndarray = field(default_factory=lambda: np.zeros(0))
    reseed: bool = True


class Judge:
    def __init__(self, calib: dict | None = None, fs: int = FS):
        self.fs = fs  # 1000 for the raw USB stream, 100 for signed pages
        self.cfg = dict(DEFAULTS)
        if calib:
            self.cfg.update({k: v for k, v in calib.items() if k in DEFAULTS})
        self.sos = signal.butter(2, min(self.cfg["lp_hz"], 0.45 * fs), fs=fs, output="sos")
        self.win = max(1, int(self.cfg["rms_s"] * fs))
        self.min_run = max(1, round(MIN_RUN_S * fs))
        self.quiet_pre = max(1, round(QUIET_PRE_S * fs))
        self.state = {c: _ChanState(tail=np.zeros(self.win)) for c in PIEZO}
        # consolidated buffers
        self.t = np.zeros(0, np.int64)             # band µs
        self.raw = np.zeros((0, len(ANALOG)), np.float32)
        self.act = np.zeros((0, len(PIEZO)), np.float32)
        self.imu_t = np.zeros(0, np.int64)
        self.imu_g = np.zeros(0, np.float32)       # gyro magnitude, deg/s
        self._chunks: list = []
        self._imu_chunks: list = []
        self.resets: list[tuple[int, int]] = []    # (t_us, channel index)
        # clock: laptop_ns = band_us * 1000 + off
        self.off_ns: int | None = None
        self._blk = (0, None, None)                # (block start ns, current min, previous min)
        self.last_seq: int | None = None
        self.gaps = 0
        self.events: list[Event] = []
        self.moves: list[tuple[int, float, float]] = []  # (perf_ns, x, y)
        self._ep: dict | None = None                       # the cursor-move episode in progress
        self._ep_lock = threading.RLock()                  # pynput mouse + keyboard threads, and poll()
        self._ever_wired: set[str] = set()                 # a channel that goes flat later is "absent", not "unwired"
        self._next_id = 1
        self.pulse_ok_ns: int | None = None
        self.bpm: int | None = None
        self.t_start_ns = time.perf_counter_ns()

    # ---------------------------------------------------------------- ingest
    def ingest(self, batch: Batch) -> None:
        samples = [x for x in batch.items if isinstance(x, Sample)]
        for x in batch.items:
            if isinstance(x, Marker) and x.id >= 200:
                self.resets.append((x.t_us, x.id - 200))
            elif isinstance(x, Imu) and x.src == "I":
                self._imu_chunks.append((x.t_us, math.sqrt(sum(g * g for g in x.g)) / 10.0))
        if not samples:
            return
        t = np.fromiter((s.t_us for s in samples), np.int64, len(samples))
        seq = [s.seq for s in samples]
        if self.last_seq is not None and seq[0] != self.last_seq + 1:
            self.gaps += 1
        self.last_seq = seq[-1]
        raw = np.array([s.v for s in samples], np.float32)
        self._clock(batch.arrival_ns, int(t[-1]))
        act = np.zeros((len(t), len(PIEZO)), np.float32)
        for j, c in enumerate(PIEZO):
            act[:, j] = self._activity(c, raw[:, CH[c]], t)
        self._chunks.append((t, raw, act))

    def _clock(self, arrival_ns: int, t_us: int) -> None:
        lat = arrival_ns - t_us * 1000
        start, cur, prev = self._blk
        if cur is None or arrival_ns - start > 5_000_000_000:
            self._blk = (arrival_ns, lat, cur)
        else:
            self._blk = (start, min(cur, lat), prev)
        _, cur, prev = self._blk
        self.off_ns = cur if prev is None else min(cur, prev)

    def _activity(self, c: str, x: np.ndarray, t: np.ndarray) -> np.ndarray:
        st = self.state[c]
        ci = PIEZO.index(c)
        mask = np.zeros(len(x), bool)
        for tr, ch in self.resets[-20:]:
            if ch == ci:
                mask |= (t >= tr + RESET_MASK[0] * 1e6) & (t < tr + RESET_MASK[1] * 1e6)
        d = np.zeros(len(x))
        i = 0
        n = len(x)
        while i < n:
            j = i
            if mask[i]:
                while j < n and mask[j]:
                    j += 1
                st.reseed = True
                i = j
                continue
            while j < n and not mask[j]:
                j += 1
            seg = x[i:j].astype(np.float64)
            if st.reseed or st.zi is None:
                st.zi = signal.sosfilt_zi(self.sos) * seg[0]
                st.last_y = float(seg[0])
                st.reseed = False
            y, st.zi = signal.sosfilt(self.sos, seg, zi=st.zi)
            d[i:j] = np.abs(np.diff(np.concatenate([[st.last_y], y]))) * self.fs
            st.last_y = float(y[-1])
            i = j
        buf = np.concatenate([st.tail, d * d])
        cs = np.concatenate([[0.0], np.cumsum(buf)])
        w = self.win
        out = np.sqrt(np.maximum(cs[w + 1:] - cs[1:len(cs) - w], 0) / w)
        st.tail = buf[-w:]
        return out.astype(np.float32)

    def _consolidate(self) -> None:
        if self._chunks:
            ts, rs, as_ = zip(*self._chunks)
            self.t = np.concatenate([self.t, *ts])
            self.raw = np.concatenate([self.raw, *rs])
            self.act = np.concatenate([self.act, *as_])
            self._chunks.clear()
            if len(self.t) and self.t[-1] - self.t[0] > KEEP_S * 1e6:
                k = np.searchsorted(self.t, self.t[-1] - KEEP_S * 1e6)
                self.t, self.raw, self.act = self.t[k:], self.raw[k:], self.act[k:]
        if self._imu_chunks:
            it, ig = zip(*self._imu_chunks)
            self.imu_t = np.concatenate([self.imu_t, np.array(it, np.int64)])
            self.imu_g = np.concatenate([self.imu_g, np.array(ig, np.float32)])
            self._imu_chunks.clear()
            if len(self.imu_t) and self.imu_t[-1] - self.imu_t[0] > KEEP_S * 1e6:
                k = np.searchsorted(self.imu_t, self.imu_t[-1] - KEEP_S * 1e6)
                self.imu_t, self.imu_g = self.imu_t[k:], self.imu_g[k:]
        self.resets = [r for r in self.resets if not len(self.t) or r[0] > self.t[0] - 1e6]

    # ---------------------------------------------------------------- inputs
    def add_event(self, perf_ns: int, kind: str, injected: bool = False, button: str = "",
                  key_class: str = "", epoch_ms: int | None = None, probe: bool = False) -> Event:
        with self._ep_lock:
            ev = Event(self._next_id, perf_ns, epoch_ms if epoch_ms is not None else int(time.time() * 1000),
                       kind, injected, button, key_class, deadline_ns=perf_ns + 2_000_000_000, probe=probe)
            self._next_id += 1
            self.events.append(ev)
            if len(self.events) > 400:
                self.events = self.events[-400:]
            return ev

    def add_move(self, perf_ns: int, x: float, y: float, injected: bool = False) -> None:
        self.moves.append((perf_ns, x, y))
        if len(self.moves) > 4000:
            self.moves = self.moves[-2000:]
        with self._ep_lock:
            ep = self._ep
            if ep and perf_ns - ep["last"] <= MOVE_GAP_NS:
                ep["px"] += math.hypot(x - ep["xy"][0], y - ep["xy"][1])
                ep["last"], ep["xy"] = perf_ns, (x, y)
                ep["inj"] = ep["inj"] or injected
                return
            self._close_episode()
            self._ep = {"start": perf_ns, "last": perf_ns, "xy": (x, y), "px": 0.0, "inj": injected}

    def _close_episode(self) -> None:  # caller holds _ep_lock
        ep, self._ep = self._ep, None
        if ep and ep["px"] >= self.cfg["move_min_px"] and ep["last"] - ep["start"] >= MOVE_MIN_NS:
            ev = self.add_event(ep["start"], "move", ep["inj"])
            ev.end_ns, ev.px = ep["last"], ep["px"]
            ev.deadline_ns = ep["last"] + 2_000_000_000

    def add_move_probe(self, perf_ns: int, dur_ns: int = 300_000_000) -> Event:
        ev = self.add_event(perf_ns, "move", probe=True)
        ev.end_ns, ev.px = perf_ns + dur_ns, 0.0
        ev.deadline_ns = ev.end_ns + 2_000_000_000
        return ev

    def band_us(self, perf_ns: int) -> float | None:
        return None if self.off_ns is None else (perf_ns - self.off_ns) / 1000.0

    # ---------------------------------------------------------------- judging
    def wired(self) -> list[str]:
        if len(self.t) < self.n(0.5):
            return []
        tail = self.raw[-self.n(3.0):]
        live = [c for c in ANALOG if tail[:, CH[c]].std() > 1.5]
        self._ever_wired.update(live)
        return live

    def poll(self, now_ns: int | None = None) -> list[Event]:
        """Judge every pending event whose data has arrived. Returns the newly judged ones."""
        now_ns = now_ns if now_ns is not None else time.perf_counter_ns()
        with self._ep_lock:
            if self._ep and now_ns - self._ep["last"] > MOVE_GAP_NS:
                self._close_episode()
        self._consolidate()
        done = []
        for ev in list(self.events):
            if ev.result is not None:
                continue
            te = self.band_us(ev.perf_ns)
            te_end = self.band_us(ev.end_ns) if ev.kind == "move" else te
            ready = te is not None and len(self.t) and self.t[-1] >= te_end + 50_000
            if ready and ev.kind == "move":
                ready = len(self.imu_t) > 0 and self.imu_t[-1] >= te_end
            if ready:
                ev.result = self._judge_move(ev, te, te_end) if ev.kind == "move" else self._judge(ev, te)
            elif now_ns > ev.deadline_ns:
                ev.result = {"human": None, "bound": False, "reasons": ["no_data"]}
            if ev.result is not None:
                done.append(ev)
        return done

    def _quiet(self, t: np.ndarray, te: float, around_s: float, moves: bool = False) -> np.ndarray:
        """Baseline samples: the last 20 s before te, away from clicks/keys (and cursor moves if asked)."""
        q = (t >= te - BASELINE_S * 1e6) & (t <= te - 400_000)
        for ev in list(self.events):
            if ev.probe:
                continue
            if ev.kind in ("click", "key"):
                tb = self.band_us(ev.perf_ns)
                if tb is not None and abs(tb - te) < (BASELINE_S + 2) * 1e6:
                    q &= np.abs(t - tb) >= around_s * 1e6
            elif moves and ev.kind == "move":
                a, b = self.band_us(ev.perf_ns), self.band_us(ev.end_ns)
                if a is not None:
                    q &= (t < a - 500_000) | (t > b + 500_000)
        if moves:  # also the episode still in progress and recent raw moves
            for tn, _, _ in self.moves[-400:]:
                tb = self.band_us(tn)
                if tb is not None and tb > te - BASELINE_S * 1e6:
                    q &= np.abs(t - tb) >= 300_000
        return q

    def _judge(self, ev: Event, te: float) -> dict:
        reasons = []
        res: dict = {"injected": ev.injected}
        w0, w1 = self.cfg["window_ms"]
        k = float(self.cfg["k_piezo"])
        chans = [c for c in self.cfg["channels"] if c in self.wired() and c in PIEZO]
        t = self.t
        best = {"z": None, "lead_ms": None, "channel": None}
        bound = False
        if not chans:
            reasons.append("no_piezo")
        else:
            q = self._quiet(t, te, QUIET_AROUND_S)
            i0, i1 = np.searchsorted(t, [te - 500_000, te + 50_000])
            for c in chans:
                a = self.act[:, PIEZO.index(c)]
                if q.sum() < self.n(2.0):
                    reasons.append("short_baseline")
                    base = a[(t < te - 400_000)]
                    if len(base) < self.n(0.5):
                        continue
                else:
                    base = a[q]
                med = float(np.median(base))
                mad = max(float(np.median(np.abs(base - med))) * 1.4826, 1e-6)
                thr = med + k * mad
                wa, wb = np.searchsorted(t, [te - w1 * 1000, te - w0 * 1000])
                zpk = float((a[wa:wb].max() - med) / mad) if wb > wa else 0.0
                lead = self._onset(t[i0:i1], a[i0:i1], te, thr)
                ok = lead is not None and w0 <= lead <= w1
                # a bound channel always beats an unbound one; among equals, the higher z wins
                if (ok, zpk) > (bound, best["z"] if best["z"] is not None else -1e9):
                    best = {"z": round(zpk, 2), "lead_ms": None if lead is None else round(lead), "channel": c}
                bound = bound or ok
        z = best["z"] or 0.0
        p_piezo = sigmoid((z - k) / (0.25 * k))
        if not bound:
            p_piezo = min(p_piezo, 0.45)
        res.update(best)
        res["bound"] = bound

        res["cursor_px"] = round(self._cursor_path(ev.perf_ns))
        human = p_piezo if chans else None
        if chans and not bound:
            reasons.append("no_muscle")
        if ev.injected:
            reasons.append("injected")
            human = 0.0 if human is not None else None
        res["human"] = None if human is None else round(human, 3)
        res["reasons"] = reasons
        return res

    def n(self, seconds: float) -> int:
        return int(seconds * self.fs)

    def _onset(self, t: np.ndarray, a: np.ndarray, te: float, thr: float) -> float | None:
        """Lead (ms) of the last >= 10 ms run above thr that starts at or before te after >= 50 ms of quiet."""
        above = np.concatenate([[False], a > thr, [False]])
        dd = np.diff(above.astype(np.int8))
        starts, ends = np.flatnonzero(dd == 1), np.flatnonzero(dd == -1)
        leads = []
        for s, e in zip(starts, ends):
            if e - s < self.min_run or s < self.quiet_pre or t[s] > te:
                continue
            if np.all(a[s - self.quiet_pre:s] <= thr):
                leads.append((te - t[s]) / 1000.0)
        return leads[-1] if leads else None

    def _judge_move(self, ev: Event, te0: float, te1: float) -> dict:
        """A cursor-move episode: did the wrist (Core2 gyro) move while the cursor did?"""
        res = {"injected": ev.injected, "px": round(ev.px), "dur_ms": round((te1 - te0) / 1000)}
        t, g = self.imu_t, self.imu_g
        if len(t) < 20 or t[-1] - t[0] < 2_000_000 or float(g[-400:].max()) == 0.0:
            return {**res, "human": None, "bound": False, "z_imu": None, "reasons": ["no_imu"]}
        wa, wb = np.searchsorted(t, [te0 - 100_000, te1])
        if wb - wa < 10:
            return {**res, "human": None, "bound": False, "z_imu": None, "reasons": ["no_data"]}
        rms = float(np.sqrt(np.mean(g[wa:wb] ** 2)))
        q = self._quiet(t, te0, QUIET_AROUND_S, moves=True)
        base = g[q]
        if len(base) < 100:
            return {**res, "human": None, "bound": False, "z_imu": None, "reasons": ["short_baseline"]}
        n = max(1, min(len(base) // 4, wb - wa))  # baseline RMS over windows as long as the episode
        r = np.sqrt(np.convolve(base ** 2, np.ones(n) / n, mode="valid"))
        med = float(np.median(r))
        mad = max(float(np.median(np.abs(r - med))) * 1.4826, 0.2)  # floor: 0.2 deg/s
        z = (rms - med) / mad
        k = float(self.cfg["k_imu"])
        bound = bool(z >= k)
        human = sigmoid((z - k) / (0.25 * k))
        if not bound:
            human = min(human, 0.45)
        reasons = [] if bound else ["cursor_without_arm"]
        if ev.injected:
            human, reasons = 0.0, reasons + ["injected"]
        return {**res, "human": round(human, 3), "bound": bound, "z_imu": round(z, 2),
                "gyro_dps": round(rms, 1), "reasons": reasons}

    def _cursor_path(self, perf_ns: int) -> float:
        pts = [(x, y) for (tn, x, y) in self.moves if perf_ns - 1_000_000_000 <= tn <= perf_ns]
        return float(sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])))

    # ---------------------------------------------------------------- pulse and verdict
    def pulse(self, now_ns: int | None = None) -> dict:
        now_ns = now_ns if now_ns is not None else time.perf_counter_ns()
        if "ppg" not in self.wired() and "ppg" not in self._ever_wired:
            self.bpm = None
            return {"state": "unwired", "bpm": None}
        x = self.raw[-self.n(10.0):, CH["ppg"]].astype(np.float64)
        if len(x) < self.n(4.0):
            return {"state": "checking", "bpm": None}
        bpm = pulse_bpm(x, self.fs)
        self.bpm = bpm
        if bpm is not None:
            self.pulse_ok_ns = now_ns
        recent = self.pulse_ok_ns is not None and now_ns - self.pulse_ok_ns < 15_000_000_000
        return {"state": "ok" if recent else "absent", "bpm": bpm}

    def verdict(self, now_ns: int | None = None) -> dict:
        p = self.pulse(now_ns)
        judged = [e for e in self.events if e.result and e.result.get("human") is not None and not e.probe]
        last = judged[-int(self.cfg["verdict_events"]):]
        score = round(sum(e.result["human"] >= 0.5 for e in last) / len(last), 3) if last else None
        need_pulse = self.cfg["require_pulse"] is True or (self.cfg["require_pulse"] == "auto" and p["state"] != "unwired")
        if need_pulse and p["state"] == "absent":
            v = "FARA_PULS"
        elif len(last) < 3:
            v = "NEVERIFICAT"
        else:
            v = "OM" if score >= 0.5 else "BOT"
        return {"score": score, "verdict": v, "bpm": p["bpm"], "pulse": p["state"]}

    def validate_click(self, ev: Event, now_ns: int | None = None) -> dict:
        """The captcha decision for one click."""
        r = ev.result or {}
        p = self.pulse(now_ns)
        need_pulse = self.cfg["require_pulse"] is True or (self.cfg["require_pulse"] == "auto" and p["state"] != "unwired")
        reasons = list(r.get("reasons", []))
        if need_pulse and p["state"] != "ok":
            reasons.append("no_pulse")
        ok = (r.get("human") is not None and r["human"] >= 0.5 and not ev.injected
              and not (need_pulse and p["state"] != "ok"))
        # the cursor move that brought the pointer to the checkbox (ended <= 1.5 s before the click)
        mv = [e for e in list(self.events) if e.kind == "move" and not e.probe and e.result is not None
              and e.perf_ns <= ev.perf_ns and ev.perf_ns - e.end_ns <= 1_500_000_000]
        move = mv[-1].result if mv else None
        if move and move.get("human") is not None and move["human"] < 0.5:
            reasons.append("cursor_without_arm")
            if self.cfg["move_rule"] == "require":
                ok = False
        return {"ok": bool(ok), "human": r.get("human"), "reasons": reasons, "lead_ms": r.get("lead_ms"),
                "z": r.get("z"), "cursor_px": r.get("cursor_px"), "injected": ev.injected, "bpm": p["bpm"],
                "move": None if move is None else {k: move.get(k) for k in ("human", "bound", "z_imu", "px")}}
