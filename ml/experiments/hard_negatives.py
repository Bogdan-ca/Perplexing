"""Hard negatives from session P01 (bot during human activity), then the same bot test on P01b."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '.')
from pathlib import Path
from scipy.signal import butter, sosfiltfilt, find_peaks
from scipy.ndimage import uniform_filter1d
import features as F
ACTIVE = ["piezo1", "piezo2", "imu"]
hp = butter(2, 20, btype="high", fs=1000, output="sos"); rng = np.random.default_rng(7)
rows = []
for seg in ["typing", "mouse_click", "touchpad"]:
    s = pd.read_csv(f"data/P01/{seg}/signals.csv"); e = pd.read_csv(f"data/P01/{seg}/events.csv"); t = s.t_ns.to_numpy()
    moves = F.move_steps(e); press = e[e.kind.isin(["key_down", "click_down"])].t_ns.to_numpy(float)
    env = uniform_filter1d(np.abs(sosfiltfilt(hp, s.piezo1.to_numpy(float))), 50)
    g = np.linalg.norm(s[["gx_ddps", "gy_ddps", "gz_ddps"]].ffill().bfill().to_numpy(float), axis=1)
    shadow = (t[::10].astype(float), g[::10] / 20)
    lo, hi = np.searchsorted(t, [t[0] + 21e9, t[-1] - 0.4e9]); kind = "key" if seg == "typing" else "click"
    far = lambda tt, d=250e6: np.abs(press - tt).min() > d
    cands = []
    inside = press[(press > t[lo]) & (press < t[hi])]
    for tp in rng.choice(inside, min(120, len(inside)), replace=False):
        cands.append((tp + rng.choice([-1, 1]) * rng.uniform(60e6, 200e6), moves))  # near miss
    pk, _ = find_peaks(env[lo:hi], distance=300)
    for p in rng.choice(t[lo + pk], min(120, len(pk)), replace=False):
        if far(p): cands.append((p + 40e6, moves if rng.random() < .5 else shadow))  # muscle burst, maybe shadow cursor
    for tt in t[rng.integers(lo, hi, 80)]:
        if far(tt): cands.append((tt, shadow))  # random time, cursor copies the arm
    for tt, mv in cands:
        f = F.window_features(s, tt, 20, ACTIVE, mv)
        if f and (kind == "click" or far(tt, 50e6)):
            rows.append({"participant": "P01", "take": seg + "_hard", "kind": kind, "label": 0, "shifted": 2, "judgeable": 1, **f})
pd.DataFrame(rows).to_csv("experiments/hard_P01.csv", index=False)
print(len(rows), "hard negatives")
