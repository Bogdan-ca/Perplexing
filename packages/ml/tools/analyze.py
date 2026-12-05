"""Analyse a folder of sensor-test recordings and write the report.

  python analyze.py data/sensor_tests/2026-12-05/ [--date 2026-12-05] [--report-dir ../../docs/research_notes]

Reads every <stem>_meta.json (+ _sensors.parquet/csv + _events.csv) written by
capture.py. The experiment id (E0a, E0b, E1 ... E10) comes from meta["exp"].

Per channel it builds an activity envelope:
  piezo     causal band-pass 5-100 Hz, trailing 10 ms RMS
  imu_vib   Core2 accel: causal band-pass 5-100 Hz per axis, vector magnitude, trailing 10 ms RMS
  (every envelope is causal: a zero-phase filter would make onsets look early)
  imu_mot   Core2 accel: trailing 20 ms RMS of |a| minus its median (gross motion)
  gy_vib    GY-521 accel (if fitted): same as imu_vib
  fsr/flex  causal low-pass 20 Hz; activity = trailing RMS of the backward derivative
  pulse     band-pass 0.7-3.5 Hz, peaks -> BPM (liveness, not an onset channel)

Then: SNR (E2 vs E1), event-triggered averages, onset detection (the first run
of >= 10 ms above median + k*robustSD before the event), detection rate in the
[-250, -40] ms window, lead-time distribution, false detections per minute at
rest and in the confound experiments (E7*), movement correlation (E5), pulse
BPM (E10), and per-file rate/drops/clock jitter. The E0b calibration offset
(piezo snap vs. the OS click time) is applied to every event time.
"""
from __future__ import annotations

import argparse
import json
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import signal

from myoframes import fit_clock

FS = 1000.0
WINDOW = (-0.250, -0.040)  # SOFTWARE.md §7 binding window, seconds before the event
K_DEFAULT = 3.0
K_SWEEP = (2.0, 3.0, 4.0, 5.0)
MIN_RUN_S = 0.010
ENV_WIN_S = 0.010
REFRACTORY_S = 0.200
TRIG = (-0.500, 0.300)

ANALOG = {"piezo_a_mv": "piezo", "flex_mv": "slow", "fsr_mv": "slow"}


# ---------------------------------------------------------------- loading
@dataclass
class Rec:
    stem: str
    meta: dict
    t: np.ndarray            # seconds, PC clock (fitted), float64
    raw: pd.DataFrame
    events: pd.DataFrame     # t_s corrected
    env: dict = field(default_factory=dict)   # channel -> envelope (same length as t)
    bp: dict = field(default_factory=dict)    # channel -> band-passed signal (no smoothing)

    @property
    def exp(self) -> str:
        return str(self.meta.get("exp", self.stem)).upper()

    @property
    def subject(self) -> str:
        return str(self.meta.get("subject", "unknown"))


def load_folder(folder: Path) -> list[Rec]:
    recs = []
    for mp in sorted(folder.glob("*_meta.json")):
        meta = json.loads(mp.read_text() or "{}")
        files = meta.get("files") or {}
        if "sensors" not in files:
            continue
        sp = folder / files["sensors"]
        raw = pd.read_parquet(sp) if sp.suffix == ".parquet" else pd.read_csv(sp)
        if len(raw) < 100:
            continue
        if "t_pc_ns" not in raw:  # raw file: map counter -> PC time from meta, or refit
            cf = meta.get("clock_fit") or fit_clock(raw["counter"], raw["arrival_ns"]).as_dict()
            raw["t_pc_ns"] = (cf["a_ns_per_count"] * raw["counter"].astype("float64") + cf["b_ns"]).round().astype("int64")
        ev = pd.read_csv(folder / files["events"]) if files.get("events") else pd.DataFrame()
        t0 = raw["t_pc_ns"].iloc[0]
        t = (raw["t_pc_ns"].to_numpy(np.int64) - t0) / 1e9
        if len(ev):
            ev = ev.copy()
            ev["t_s"] = (ev["t_ns"].astype(np.int64) - t0) / 1e9
        recs.append(Rec(meta.get("stem", mp.stem[:-5]), meta, t, raw, ev))
    return recs


# ---------------------------------------------------------------- signal processing
def _sos(kind, f, order=4):
    return signal.butter(order, f, btype=kind, fs=FS, output="sos")


def _filt(sos, x):
    x = np.asarray(x, dtype=np.float64)
    if len(x) < 50:
        return x - x.mean()
    return signal.sosfiltfilt(sos, x)


def regularize(rec: Rec) -> None:
    """Drop gaps: interpolate missing counters onto a uniform 1 kHz grid."""
    c = rec.raw["counter"].to_numpy(np.int64)
    full = np.arange(c[0], c[-1] + 1)
    if len(full) == len(c):
        return
    df = rec.raw.set_index("counter").reindex(full).interpolate(limit_direction="both").reset_index()
    df = df.rename(columns={"index": "counter"})
    a = (rec.t[-1] - rec.t[0]) / (c[-1] - c[0])
    rec.t = rec.t[0] + (full - c[0]) * a
    rec.raw = df


def _causal(sos, x):
    """Forward-only filter: may delay an onset by a few ms, never advances it."""
    x = np.asarray(x, dtype=np.float64)
    zi = signal.sosfilt_zi(sos) * x[0]
    return signal.sosfilt(sos, x, zi=zi)[0]


def causal_rms(x: np.ndarray, win_s: float = ENV_WIN_S) -> np.ndarray:
    """Trailing moving RMS. Causal on purpose: a zero-phase (filtfilt) low-pass
    smears energy backwards in time and makes onsets look tens of ms early."""
    n = max(1, int(win_s * FS))
    c = np.cumsum(np.concatenate([[0.0], np.asarray(x, np.float64) ** 2]))
    out = np.empty(len(x))
    idx = np.arange(1, len(x) + 1)
    lo = np.maximum(idx - n, 0)
    out[:] = (c[idx] - c[lo]) / (idx - lo)
    return np.sqrt(out)


def envelopes(rec: Rec) -> None:
    r = rec.raw
    bp = _sos("bandpass", [5, 100])
    for col, kind in ANALOG.items():
        if col not in r or r[col].std() < 1e-6 or r[col].nunique() < 3:
            continue
        x = r[col].to_numpy(np.float64)
        if kind == "piezo":
            rec.bp[col.replace("_mv", "")] = _causal(bp, x)
            rec.env[col.replace("_mv", "")] = causal_rms(rec.bp[col.replace("_mv", "")])
        else:
            lev = _causal(_sos("lowpass", 20), x)  # causal: filtfilt pre-rings before a step
            rec.env[col.replace("_mv", "")] = causal_rms(np.diff(lev, prepend=lev[0]) * FS)  # backward diff
    if all(k in r for k in ("imu_x", "imu_y", "imu_z")) and r["imu_z"].std() > 0:
        a = r[["imu_x", "imu_y", "imu_z"]].to_numpy(np.float64)
        vib = np.sqrt(sum(_causal(bp, a[:, i]) ** 2 for i in range(3)))
        rec.bp["imu_vib"] = vib
        rec.env["imu_vib"] = causal_rms(vib)
        mag = np.linalg.norm(a, axis=1)
        rec.env["imu_mot"] = causal_rms(mag - np.median(mag), 0.020)
    if all(k in r for k in ("gy_x", "gy_y", "gy_z")) and r["gy_z"].std() > 0:  # GY-521, if fitted
        g = r[["gy_x", "gy_y", "gy_z"]].to_numpy(np.float64)
        rec.env["gy_vib"] = causal_rms(np.sqrt(sum(_causal(bp, g[:, i]) ** 2 for i in range(3))))


def robust_baseline(env: np.ndarray) -> tuple[float, float]:
    med = float(np.median(env))
    mad = float(np.median(np.abs(env - med))) * 1.4826
    return med, max(mad, 1e-9)


def runs_above(x: np.ndarray, thr: float, min_len: int) -> list[tuple[int, int]]:
    above = np.concatenate([[False], x > thr, [False]])
    d = np.diff(above.astype(np.int8))
    starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return [(s, e) for s, e in zip(starts, ends) if e - s >= min_len]


QUIET_S = 0.050  # an onset must follow >= 50 ms below threshold


def onset_before(t, env, t_evt, thr, search=(-0.5, 0.05)) -> float | None:
    """Lead time (s, positive = before the event) of the last >=10 ms run that
    starts before the event inside the search window and follows >= 50 ms of
    quiet; None if none. Runs already active at the window start are ignored,
    so ongoing activity (or the previous keystroke) is not counted as an onset."""
    i0, i1 = np.searchsorted(t, [t_evt + search[0], t_evt + search[1]])
    if i1 - i0 < 20:
        return None
    w = env[i0:i1]
    q = int(QUIET_S * FS)
    starts = [t[i0 + s] for s, _ in runs_above(w, thr, int(MIN_RUN_S * FS))
              if s >= q and t[i0 + s] <= t_evt and np.all(w[s - q:s] <= thr)]
    return (t_evt - starts[-1]) if starts else None


def false_onsets(t, env, thr) -> tuple[int, float]:
    """(number of onsets, minutes) with the same run rule and a 200 ms refractory."""
    runs = runs_above(env, thr, int(MIN_RUN_S * FS))
    n, last = 0, -1e9
    for s, _ in runs:
        if t[s] - last >= REFRACTORY_S:
            n += 1
            last = t[s]
    return n, (t[-1] - t[0]) / 60


def false_rate_per_min(t, env, thr) -> float:
    n, m = false_onsets(t, env, thr)
    return n / m if m > 0 else float("nan")


# ---------------------------------------------------------------- events
ISOLATION_S = 0.300
INPUT_KINDS = ("mouse_down", "mouse_up", "key_down", "key_up", "scroll")


def input_events(rec: Rec, kind: str, offset_s: float, isolated: bool = False) -> np.ndarray:
    """Event times (s). With isolated=True, drop events that have any other
    input event (down or up, any device) in the 300 ms before them: that
    activity would land in the binding window and fake an onset."""
    ev = rec.events
    if not len(ev):
        return np.array([])
    if kind == "click":
        m = (ev["kind"] == "mouse_down")
    elif kind == "key":
        m = (ev["kind"] == "key_down") & (~ev["repeat"].astype(bool))
    else:
        raise ValueError(kind)
    te = ev.loc[m, "t_s"].to_numpy(np.float64)
    if isolated and len(te):
        allt = np.sort(ev.loc[ev["kind"].isin(INPUT_KINDS), "t_s"].to_numpy(np.float64))
        keep = []
        for x in te:
            j0, j1 = np.searchsorted(allt, [x - ISOLATION_S, x])
            keep.append(j1 - j0 == 0)
        te = te[np.asarray(keep, dtype=bool)]
    return te + offset_s


def calibration_offset(recs: list[Rec]) -> tuple[float, dict]:
    """E0b: mouse on the piezo; the click snap is a sharp transient.
    offset = median(snap time - OS click time); added to every event time."""
    info = {"source": None, "n": 0, "offset_ms": 0.0, "iqr_ms": None}
    for rec in recs:
        if rec.exp != "E0B":
            continue
        # raw signal, no filter at all: the snap is a few-ms step, and any filter
        # would ring or smear it in time
        if "piezo_a_mv" in rec.raw and rec.raw["piezo_a_mv"].std() > 1:
            ch, x = "piezo_a", rec.raw["piezo_a_mv"].to_numpy(np.float64)
        elif "imu_z" in rec.raw:
            ch, x = "imu", np.linalg.norm(rec.raw[["imu_x", "imu_y", "imu_z"]].to_numpy(np.float64), axis=1)
        else:
            continue
        d = []
        for te in input_events(rec, "click", 0.0):
            i0, i1 = np.searchsorted(rec.t, [te - 0.15, te + 0.15])
            w = x[i0:i1]
            if len(w) < 200:
                continue
            pre = w[:80]  # first 80 ms of the window as the local baseline
            med, sd = robust_baseline(pre)
            runs = runs_above(np.abs(w - med), 8 * sd + 2, 2)
            if runs:
                d.append(rec.t[i0 + runs[0][0]] - te)
        if len(d) >= 5:
            d = np.array(d)
            q1, q3 = np.percentile(d, [25, 75])
            info = {"source": f"{rec.stem}:{ch}", "n": int(len(d)), "offset_ms": float(np.median(d) * 1e3),
                    "iqr_ms": float((q3 - q1) * 1e3)}
            return float(np.median(d)), info
    return 0.0, info


# ---------------------------------------------------------------- report
def pulse_bpm(rec: Rec) -> dict | None:
    if "pulse_mv" not in rec.raw or rec.raw["pulse_mv"].std() < 2:
        return None
    x = _filt(_sos("bandpass", [0.7, 3.5], order=2), rec.raw["pulse_mv"].to_numpy(np.float64))
    pk, _ = signal.find_peaks(x, distance=int(FS * 60 / 180), prominence=np.std(x) * 0.5)
    if len(pk) < 4:
        return {"bpm": None, "beats": int(len(pk))}
    ibi = np.diff(rec.t[pk])
    ibi = ibi[(ibi > 60 / 180) & (ibi < 60 / 40)]
    if len(ibi) < 3:
        return {"bpm": None, "beats": int(len(pk))}
    cv = float(np.std(ibi) / np.mean(ibi))
    dur = rec.t[-1] - rec.t[0]
    # quality gate: noise also has peaks in 0.7-3.5 Hz, but at irregular
    # intervals. A real pulse is regular (IBI CV well under 0.15 at rest) and
    # its beats cover most of the recording.
    ok = cv < 0.15 and len(ibi) >= 0.6 * dur * (60 / np.median(ibi)) / 60
    return {"bpm": float(60 / np.median(ibi)) if ok else None, "beats": int(len(pk)), "ibi_cv": cv,
            "quality": "ok" if ok else "no regular pulse"}


def analyze(folder: Path, report_dir: Path, date: str) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    recs = load_folder(folder)
    if not recs:
        raise SystemExit(f"no recordings in {folder}")
    for r in recs:
        regularize(r)
        envelopes(r)
    offset, cal = calibration_offset(recs)
    img = report_dir / "img" / f"sensor_tests_{date}"
    img.mkdir(parents=True, exist_ok=True)
    channels = sorted({c for r in recs for c in r.env})
    subjects = sorted({r.subject for r in recs if r.exp in ("E1", "E2", "E3")}) or sorted({r.subject for r in recs})
    lines: list[str] = []
    P = lines.append

    P(f"# Sensor tests, {date}\n")
    P(f"Generated by `packages/ml/tools/analyze.py` from `{folder}` on {time.strftime('%Y-%m-%d %H:%M')}.\n")
    P("## Recordings\n")
    P("| File | Exp | Subject | Placement | Tension | Samples | Rate (Hz) | Drops % | Clock jitter (ms) | Input hooks |")
    P("|---|---|---|---|---|---|---|---|---|---|")
    for r in recs:
        m = r.meta
        cf = m.get("clock_fit", {})
        P(f"| {r.stem} | {r.exp} | {r.subject} | {m.get('placement', '')} | {m.get('strap_tension', '')} | "
          f"{m.get('samples')} | {m.get('achieved_rate_hz') or 0:.1f} | {m.get('pc_drop_pct', float('nan')):.3f} | "
          f"{cf.get('jitter_ms', float('nan')):.2f} | {m.get('input_hooks_trusted', m.get('input_hooks'))} |")
    P("")
    P("## Calibration (E0b)\n")
    if cal["source"]:
        P(f"Offset {cal['offset_ms']:+.1f} ms (IQR {cal['iqr_ms']:.1f} ms, n={cal['n']}, from {cal['source']}). "
          "Added to every input event time below.\n")
    else:
        P("**No usable E0b recording: event times are uncorrected (offset 0).** Lead times below include the "
          "unknown pipeline latency.\n")

    # baselines per subject/channel from E1 (rest)
    base: dict = {}
    pool: dict = {}
    for r in recs:  # pool every E1 file of a subject (repeats included)
        if r.exp == "E1":
            for ch, env in r.env.items():
                pool.setdefault((r.subject, ch), []).append(env)
    for key, envs in pool.items():
        base[key] = robust_baseline(np.concatenate(envs))

    def thr_for(r: Rec, ch: str, k: float) -> float:
        med, sd = base.get((r.subject, ch), robust_baseline(r.env[ch]))
        return med + k * sd

    # SNR
    P("## SNR (E2 contraction vs. E1 rest)\n")
    P("Contraction RMS uses only the active half of E2 (300 ms moving mean above its median).\n")
    P("| Subject | Channel | RMS rest | RMS contraction | SNR | dB |")
    P("|---|---|---|---|---|---|")
    snr: dict = {}
    for s in subjects:
        for ch in channels:
            e1 = [r.env[ch] for r in recs if r.subject == s and r.exp == "E1" and ch in r.env]
            e2 = [r.env[ch] for r in recs if r.subject == s and r.exp == "E2" and ch in r.env]
            if not e1 or not e2:
                continue
            a = float(np.sqrt(np.mean(np.concatenate(e1) ** 2)))
            e2c = np.concatenate(e2)
            # contraction periods only: the active half of E2 (300 ms moving mean above its median)
            sm = np.convolve(e2c, np.ones(300) / 300, mode="same")
            b = float(np.sqrt(np.mean(e2c[sm > np.median(sm)] ** 2)))
            snr[(s, ch)] = b / a if a > 0 else float("nan")
            P(f"| {s} | {ch} | {a:.3g} | {b:.3g} | {snr[(s, ch)]:.2f} | {20 * np.log10(snr[(s, ch)]):.1f} |")
    if not snr:
        P("_Needs both E1 and E2._")
    P("")

    # onset detection
    P("## Onset before input\n")
    P(f"Detector: envelope > median + k·robustSD (baseline from E1 of the same subject when available), "
      f"run ≥ {MIN_RUN_S * 1e3:.0f} ms, last run starting before the event. "
      f"Bound if the onset is {-WINDOW[1] * 1e3:.0f}–{-WINDOW[0] * 1e3:.0f} ms before the input.\n")
    P(f"Events with another input in the {ISOLATION_S * 1e3:.0f} ms before them are excluded (their activity "
      "would land in the window). Chance = the same detector at random times ≥ 400 ms away from any input. "
      "Repeats of an experiment (E3, E3_2, ...) are pooled per subject.\n")
    P("| Exp | Subject | Input | Channel | n used / total | Detect % (k=3) | Chance % | Median lead (ms) | IQR (ms) | k=2 / 4 / 5 detect % |")
    P("|---|---|---|---|---|---|---|---|---|---|")
    det: dict = {}
    det_k: dict = {}  # (exp, subj, kind, ch, k) -> [n_ok, n, leads, n_rand_ok, n_rand]
    leads_all: dict = {}
    totals: dict = {}
    rng = np.random.default_rng(0)
    for r in recs:
        for kind in ("click", "key"):
            allev = input_events(r, kind, offset)
            te = input_events(r, kind, offset, isolated=True)
            if len(allev) < 3:
                continue
            tk = (r.exp, r.subject, kind)
            totals[tk] = (totals.get(tk, (0, 0))[0] + len(te), totals.get(tk, (0, 0))[1] + len(allev))
            # random comparison times, away from any input
            inp = np.sort(r.events.loc[r.events["kind"].isin(INPUT_KINDS), "t_s"].to_numpy(float) + offset)
            cand = rng.uniform(r.t[0] + 0.6, r.t[-1] - 0.1, 400)
            far = [x for x in cand if not len(inp) or np.min(np.abs(inp - x)) >= 0.4][:200]
            for ch in channels:
                if ch not in r.env:
                    continue
                for k in K_SWEEP:
                    thr = thr_for(r, ch, k)
                    leads = [onset_before(r.t, r.env[ch], x, thr) for x in te]
                    leads = [lv for lv in leads if lv is not None]
                    ok = sum(-WINDOW[0] >= lv >= -WINDOW[1] for lv in leads)
                    rl = [onset_before(r.t, r.env[ch], x, thr) for x in far]
                    rok = sum(lv is not None and -WINDOW[0] >= lv >= -WINDOW[1] for lv in rl)
                    acc = det_k.setdefault((r.exp, r.subject, kind, ch, k), [0, 0, [], 0, 0])
                    acc[0] += ok
                    acc[1] += len(te)
                    acc[2].extend(leads)
                    acc[3] += rok
                    acc[4] += len(far)
    pct = lambda a, b: 100.0 * a / b if b else float("nan")  # noqa: E731
    for (exp, s_, kind, ch, k), acc in sorted(det_k.items()):
        if k != K_DEFAULT:
            continue
        det[(exp, s_, kind, ch)] = pct(acc[0], acc[1])
        leads_all.setdefault((exp, kind, ch), []).extend(acc[2])
        q = np.percentile(np.array(acc[2]) * 1e3, [25, 50, 75]) if acc[2] else [np.nan] * 3
        other = " / ".join(f"{pct(det_k[(exp, s_, kind, ch, kk)][0], det_k[(exp, s_, kind, ch, kk)][1]):.0f}"
                           for kk in (2.0, 4.0, 5.0))
        nu, nt = totals[(exp, s_, kind)]
        P(f"| {exp} | {s_} | {kind} | {ch} | {nu} / {nt} | {det[(exp, s_, kind, ch)]:.0f} | "
          f"{pct(acc[3], acc[4]):.0f} | {q[1]:.0f} | {q[0]:.0f}–{q[2]:.0f} | {other} |")
    if not det:
        P("_No recordings with input events yet._")
    P("")
    P("Key events use the mouse calibration offset; keyboard latency is not calibrated separately, "
      "so key lead times may be overstated by a few ms.\n")

    # false detections
    P("## False detections (onsets per minute, same detector; cells: k=3 / k=4)\n")
    P("| Exp | Subject | " + " | ".join(channels) + " |")
    P("|---|---|" + "---|" * len(channels))
    fpm: dict = {}
    fpm_k: dict = {}
    cnt: dict = {}  # (exp, subj, ch, k) -> [onsets, minutes], pooled over repeats
    for r in recs:
        if r.exp in ("E1",) or r.exp.startswith("E7"):
            for ch in channels:
                if ch in r.env:
                    for k in K_SWEEP:
                        n_, m_ = false_onsets(r.t, r.env[ch], thr_for(r, ch, k))
                        acc = cnt.setdefault((r.exp, r.subject, ch, k), [0, 0.0])
                        acc[0] += n_
                        acc[1] += m_
    for key, (n_, m_) in cnt.items():
        fpm_k[key] = n_ / m_ if m_ > 0 else float("nan")
        if key[3] == K_DEFAULT:
            fpm[key[:3]] = fpm_k[key]
    for exp, s_ in sorted({(k[0], k[1]) for k in cnt}):
        cells = [f"{fpm_k[(exp, s_, ch, K_DEFAULT)]:.1f} / {fpm_k[(exp, s_, ch, 4.0)]:.1f}"
                 if (exp, s_, ch, K_DEFAULT) in fpm_k else "–" for ch in channels]
        P(f"| {exp} | {s_} | " + " | ".join(cells) + " |")
    P("")

    # E5 movement correlation
    P("## Movement correlation (E5)\n")
    e5 = [r for r in recs if r.exp == "E5" and len(r.events)]
    if e5:
        P("| Subject | Channel | Peak r | Lag (ms, + = channel leads cursor) |")
        P("|---|---|---|---|")
        for r in e5:
            mv = r.events[r.events["kind"] == "move"]
            if len(mv) < 20:
                continue
            grid = np.arange(r.t[0], r.t[-1], 0.01)
            sp = np.hypot(mv["dx"], mv["dy"]).to_numpy(float)
            idx = np.clip(np.round((mv["t_s"].to_numpy(float) + offset - grid[0]) / 0.01).astype(int), 0, len(grid) - 1)
            speed = np.zeros(len(grid))
            np.add.at(speed, idx, sp)
            speed = signal.sosfiltfilt(signal.butter(2, 5, fs=100, output="sos"), speed)
            for ch in channels:
                if ch not in r.env:
                    continue
                y = np.interp(grid, r.t, r.env[ch])
                a, b = (speed - speed.mean()) / (speed.std() + 1e-12), (y - y.mean()) / (y.std() + 1e-12)
                xc = signal.correlate(b, a, mode="full") / len(a)
                lags = signal.correlation_lags(len(b), len(a), mode="full") * 10
                m = np.abs(lags) <= 500
                i = np.argmax(xc[m])
                P(f"| {r.subject} | {ch} | {xc[m][i]:.2f} | {-lags[m][i]:+d} |")
    else:
        P("_No E5 recording._")
    P("")

    # pulse
    P("## Pulse (E10 and any file with a pulse signal)\n")
    P("| File | Placement | BPM | Peaks | IBI CV | Quality |")
    P("|---|---|---|---|---|---|")
    for r in recs:
        p = pulse_bpm(r)
        if p:
            P(f"| {r.stem} | {r.meta.get('placement', '')} | {'–' if p['bpm'] is None else round(p['bpm'], 1)} | "
              f"{p['beats']} | {p.get('ibi_cv', float('nan')):.2f} | {p.get('quality', '')} |")
    P("")

    # pass / fail: per subject and channel, k* = the smallest k whose E1 false rate is <= 2/min
    P("## Pass / fail per channel\n")
    P("Criteria: SNR ≥ 3 in E2; detection ≥ 80 % in E3 with median lead 40–250 ms; E7a ≤ 10 %; "
      "E1 false detections ≤ 2/min. Must hold for both subjects. The threshold k is chosen per subject "
      "and channel as the smallest k in {2, 3, 4, 5} that meets the E1 limit (k=3 from the spec gives "
      "~8–15 false onsets/min on pure noise), then the same k is used for E3 and E7a.\n")
    P("Also required: the E3 chance rate (random times) ≤ 20 %.\n")
    P("| Channel | Subject | k* | SNR | E1 false/min | E3 detect % | E3 chance % | E3 median lead | E7a % | Verdict |")
    P("|---|---|---|---|---|---|---|---|---|---|")
    verdicts: dict = {}
    for ch in channels:
        for s in subjects:
            ks = [k for k in K_SWEEP if fpm_k.get(("E1", s, ch, k), np.inf) <= 2]
            kstar = ks[0] if ks else None
            sn = snr.get((s, ch))
            f1 = fpm_k.get(("E1", s, ch, kstar)) if kstar else None
            a3 = det_k.get(("E3", s, "click", ch, kstar)) if kstar else None
            a7 = det_k.get(("E7A", s, "click", ch, kstar)) if kstar else None
            d3 = (pct(a3[0], a3[1]), a3[2]) if a3 and a3[1] else None
            d7 = (pct(a7[0], a7[1]), a7[2]) if a7 and a7[1] else None
            ch3 = pct(a3[3], a3[4]) if a3 and a3[4] else None
            med = float(np.median(d3[1]) * 1e3) if d3 and d3[1] else None
            checks = [
                None if sn is None else sn >= 3,
                None if ("E1", s, ch, 2.0) not in fpm_k else kstar is not None,
                None if d3 is None else d3[0] >= 80,
                None if med is None else 40 <= med <= 250,
                None if d7 is None else d7[0] <= 10,
                None if ch3 is None else ch3 <= 20,  # detection must beat chance
            ]
            checks = [None if c is None else bool(c) for c in checks]  # numpy bools are not `True`
            v = "PASS" if all(c is True for c in checks) else ("FAIL" if any(c is False for c in checks) else "incomplete")
            verdicts[(ch, s)] = v
            fmt = lambda x, f="{:.1f}": "–" if x is None else f.format(x)  # noqa: E731
            P(f"| {ch} | {s} | {fmt(kstar, '{:.0f}')} | {fmt(sn, '{:.2f}')} | {fmt(f1)} | "
              f"{fmt(d3[0] if d3 else None, '{:.0f}')} | {fmt(ch3, '{:.0f}')} | {fmt(med, '{:.0f} ms')} | {fmt(d7[0] if d7 else None, '{:.0f}')} | **{v}** |")
    P("")
    def overall(ch):
        vs = [verdicts[(ch, s)] for s in subjects]
        if any(v == "FAIL" for v in vs):
            return "FAIL"
        if all(v == "PASS" for v in vs):
            return "PASS" if len(subjects) >= 2 else "PASS for 1 subject (2 needed)"
        return "incomplete"
    P("**Overall per channel** (two subjects must pass): " + ", ".join(f"{ch}: {overall(ch)}" for ch in channels) + "\n")

    # plots
    plots = []
    plotted: set = set()
    for r in recs:  # one raw example per experiment
        if r.exp in plotted:
            continue
        plotted.add(r.exp)
        fig, axs = plt.subplots(len(r.env) + 1, 1, figsize=(11, 1.6 * (len(r.env) + 1)), sharex=True)
        axs = np.atleast_1d(axs)
        seg = (r.t >= r.t[0]) & (r.t <= r.t[0] + 20)
        if "pulse_mv" in r.raw:
            axs[0].plot(r.t[seg], r.raw["pulse_mv"].to_numpy()[seg], lw=0.6, color="tab:red")
            axs[0].set_ylabel("pulse mV", fontsize=8)
        for ax, (ch, env) in zip(axs[1:], r.env.items()):
            ax.plot(r.t[seg], env[seg], lw=0.6)
            ax.set_ylabel(ch, fontsize=8)
        if len(r.events):
            for kind, col in (("mouse_down", "k"), ("key_down", "tab:blue"), ("marker", "tab:green")):
                for x in r.events.loc[r.events["kind"] == kind, "t_s"]:
                    if r.t[0] <= x + offset <= r.t[0] + 20:
                        for ax in axs:
                            ax.axvline(x + offset, color=col, lw=0.5, alpha=0.6)
        axs[-1].set_xlabel("s")
        fig.suptitle(f"{r.exp} {r.subject} ({r.stem}) first 20 s; black = click, blue = key, green = marker")
        fig.tight_layout()
        name = f"raw_{r.exp}_{r.stem}.png"
        fig.savefig(img / name, dpi=110)
        plt.close(fig)
        plots.append(name)
    for kind in ("click", "key"):  # triggered averages
        sel = [(r, input_events(r, kind, offset)) for r in recs if r.exp in ("E3", "E4")]
        sel = [(r, te) for r, te in sel if len(te) >= 3]
        if not sel or not channels:
            continue
        fig, axs = plt.subplots(len(channels), 1, figsize=(7, 2 * len(channels)), sharex=True)
        axs = np.atleast_1d(axs)
        lag = np.arange(int(TRIG[0] * FS), int(TRIG[1] * FS)) / FS
        for ax, ch in zip(axs, channels):
            segs = []
            for r, te in sel:
                if ch not in r.env:
                    continue
                med, sd = robust_baseline(r.env[ch])
                for x in te:
                    i = np.searchsorted(r.t, x)
                    j0, j1 = i + int(TRIG[0] * FS), i + int(TRIG[1] * FS)
                    if j0 >= 0 and j1 <= len(r.t):
                        segs.append((r.env[ch][j0:j1] - med) / sd)
            if segs:
                S = np.array(segs)
                mu, s = S.mean(0), S.std(0)
                ax.plot(lag * 1e3, mu)
                ax.fill_between(lag * 1e3, mu - s, mu + s, alpha=0.25)
            ax.axvspan(WINDOW[0] * 1e3, WINDOW[1] * 1e3, color="tab:green", alpha=0.1)
            ax.axvline(0, color="k", lw=0.8)
            ax.set_ylabel(f"{ch}\n(z)", fontsize=8)
        axs[-1].set_xlabel(f"ms relative to {kind} (green = binding window)")
        fig.tight_layout()
        name = f"triggered_{kind}.png"
        fig.savefig(img / name, dpi=110)
        plt.close(fig)
        plots.append(name)
    if leads_all:
        fig, ax = plt.subplots(figsize=(7, 3))
        for (exp, kind, ch), lv in sorted(leads_all.items()):
            if exp == "E3" and kind == "click" and lv:
                ax.hist(np.array(lv) * 1e3, bins=np.arange(-50, 510, 20), alpha=0.5, label=ch)
        ax.axvspan(-WINDOW[1] * 1e3, -WINDOW[0] * 1e3, color="tab:green", alpha=0.1)
        ax.set_xlabel("lead before click (ms)")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(img / "lead_hist_E3.png", dpi=110)
        plt.close(fig)
        plots.append("lead_hist_E3.png")

    P("## Plots\n")
    rel = img.relative_to(report_dir)
    for p in plots:
        P(f"![{p}]({rel}/{p})\n")
    P("## Threats to validity\n")
    P("- Two subjects only; placement repeatability between sessions is not controlled.")
    P("- Event times come from OS hooks; residual clock jitter is listed per file above.")
    P("- The E0b offset assumes the click snap reaches the piezo/IMU with negligible delay.")
    P("- The Core2 IMU sits inside the Core2 on the strap, not directly on the muscle.")
    P("")
    out = report_dir / f"sensor_tests_{date}.md"
    if out.exists():  # never overwrite an earlier report
        k = 2
        while (report_dir / f"sensor_tests_{date}_{k}.md").exists():
            k += 1
        out = report_dir / f"sensor_tests_{date}_{k}.md"
    out.write_text("\n".join(lines))
    (img / "summary.json").write_text(json.dumps({
        "calibration": cal, "snr": {f"{s}|{c}": v for (s, c), v in snr.items()},
        "detect_pct": {"|".join(k): v for k, v in det.items()},
        "false_per_min": {"|".join(k): v for k, v in fpm.items()},
        "verdicts": {f"{c}|{s}": v for (c, s), v in verdicts.items()},
    }, indent=2))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--date", default=time.strftime("%Y-%m-%d"))
    ap.add_argument("--report-dir", default=str(Path(__file__).resolve().parents[3] / "docs" / "research_notes"))
    args = ap.parse_args()
    out = analyze(Path(args.folder), Path(args.report_dir), args.date)
    print(f"report: {out}")


if __name__ == "__main__":
    main()
