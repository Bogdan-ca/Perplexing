"""Move rule: does the arm move the way the cursor moves? Twin of packages/firmware/band/move_judge.h.

Every move is judged on the trailing 5 s that end with its page (see move_judge.h for the reasoning).
`evaluate(folder)` replays a recording (band.log + events.jsonl) and reports, per 1 s page with cursor
motion, how often a real window is bound and how often a mismatched one (the cursor from >= 10 s away,
which is what a robot moving the cursor while the arm does something else looks like) would be.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

FS, WIN, BIAS_N, LAG, SMOOTH = 50, 400, 1000, 10, 5  # 8 s window (rule review: fewer fakes bound, same real)
BIN_US = 1_000_000 // FS
MOVING_PX_S, MIN_MOVING, R_MIN = 100.0, 0.10, 0.35
LITTLE_MOTION, NO_IMU, LOW_CORR = 1, 2, 4


def _smooth(x):
    return np.convolve(x, np.ones(SMOOTH) / SMOOTH, "same")


def _corr(S, W, l):
    n = WIN - abs(l)
    x = S[max(0, l):max(0, l) + n]
    y = W[max(0, -l):max(0, -l) + n]
    x = x - x.mean(); y = y - y.mean()
    d = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / d) if d > 0 else -1.0


def judge(imu_t, gyro, move_t, move_d, t_end):
    """imu_t: band µs (50 Hz), gyro: (n, 3) in 0.1 deg/s, move_t: band µs, move_d: path length per move (px)."""
    keep = imu_t < t_end  # what the band has at that moment: the last BIAS_N samples before t_end
    it, g = imu_t[keep][-BIAS_N:], gyro[keep][-BIAS_N:]
    if len(it) < WIN // 2:
        return {"r": 0.0, "moving": 0.0, "bound": False, "reasons": NO_IMU}
    bias = np.array([np.sort(g[:, c])[len(g) // 2] for c in range(3)], float)  # nth_element(n/2)
    t0 = t_end - WIN * BIN_US
    sel = (it >= t0) & (it < t_end)
    b = ((it[sel] - t0) // BIN_US).astype(int)
    mag = np.linalg.norm((g[sel] - bias) / 10.0, axis=1)
    cnt = np.bincount(b, minlength=WIN)[:WIN]
    W = np.bincount(b, mag, minlength=WIN)[:WIN]
    if (cnt > 0).sum() < WIN // 2:
        return {"r": 0.0, "moving": 0.0, "bound": False, "reasons": NO_IMU}
    W = np.where(cnt > 0, W / np.maximum(cnt, 1), 0.0)
    for i in range(1, WIN):
        if cnt[i] == 0:
            W[i] = W[i - 1]
    ms = (move_t >= t0) & (move_t < t_end)
    S = np.bincount(((move_t[ms] - t0) // BIN_US).astype(int), move_d[ms] * FS, minlength=WIN)[:WIN]
    S, W = _smooth(S), _smooth(W)
    moving = float((S > MOVING_PX_S).mean())
    r = max(_corr(S, W, l) for l in range(-LAG, LAG + 1))
    reasons = (LITTLE_MOTION if moving < MIN_MOVING else 0) | (LOW_CORR if r < R_MIN else 0)
    return {"r": r, "moving": moving, "bound": reasons == 0, "reasons": reasons}


# ---------------------------------------------------------------- replay a recording

def load(folder: Path):
    """IMU at 50 Hz (mean of 4) and cursor moves, both in band µs."""
    arr, ti, gy = [], [], []
    for line in open(folder / "band.log"):
        an, _, l = line.partition(" ")
        if l.startswith("I,"):
            try:
                v = [int(x) for x in l.strip().split(",")[1:]]
            except ValueError:
                continue
            if len(v) == 7:
                arr.append(int(an)); ti.append(v[0]); gy.append(v[4:7])
    arr, ti, gy = np.array(arr), np.array(ti, np.int64), np.array(gy, float)
    off = arr - ti * 1000  # laptop ns - band ns: lower envelope per 5 s
    blk = (arr - arr[0]) // 5_000_000_000
    u = np.unique(blk)
    lo = np.array([off[blk == x].min() for x in u])
    n4 = len(ti) // 4 * 4
    t50 = ti[3:n4:4]
    g50 = np.round(gy[:n4].reshape(-1, 4, 3).mean(1))
    ev = [json.loads(l) for l in open(folder / "events.jsonl")]
    mv = np.array([(e["t_ns"], e["x"], e["y"]) for e in ev if e["kind"] == "move"], float)
    if mv.size == 0:
        return t50, g50, np.zeros(0, np.int64), np.zeros(0)
    # laptop ns -> band µs with the offset of the nearest block
    bi = np.clip(np.searchsorted(arr, mv[:, 0]) - 1, 0, len(arr) - 1)
    mt = ((mv[:, 0] - lo[np.searchsorted(u, blk[bi])]) / 1000).astype(np.int64)
    md = np.r_[0.0, np.hypot(np.diff(mv[:, 1]), np.diff(mv[:, 2]))]
    return t50, g50, mt, md


def evaluate(folder: Path, shift_s=(10, 15, 20, 25, 30)):
    t50, g50, mt, md = load(folder)
    if mt.size == 0:
        return {"pages": 0, "bound_real": float("nan"), "bound_fake": float("nan"), "r_real_median": None, "r_fake_p95": None}
    span = (mt.max() - mt.min()) / 1e6
    ends = np.arange(int(t50[0]) + 6_000_000, int(t50[-1]), 1_000_000)
    real, fake = [], []
    for te in ends:
        if not ((mt >= te - 1_000_000) & (mt < te)).any():
            continue  # only pages that carry cursor motion
        real.append(judge(t50, g50, mt, md, te))
        for s in shift_s:  # the cursor from elsewhere in the recording, wrapped around
            sh = int(s * 1e6)
            mt2 = mt.min() + (mt - mt.min() + sh) % int(span * 1e6 + 1)
            fake.append(judge(t50, g50, mt2, md, te))
    rate = lambda xs: float(np.mean([x["bound"] for x in xs])) if xs else float("nan")
    return {"pages": len(real), "bound_real": rate(real), "bound_fake": rate(fake),
            "r_real_median": float(np.median([x["r"] for x in real])) if real else None,
            "r_fake_p95": float(np.percentile([x["r"] for x in fake], 95)) if fake else None}


if __name__ == "__main__":
    import sys
    for f in sys.argv[1:]:
        print(f, evaluate(Path(f)))
