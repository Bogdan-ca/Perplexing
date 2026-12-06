"""Smarter bot, offline: the attacker reads the band stream (it is on USB) and clicks when the arm is busy.
Model: logistic regression trained on session P01 only, tested on session P01b (final placement)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '.')
from pathlib import Path
from scipy.signal import butter, sosfiltfilt, find_peaks
from scipy.ndimage import uniform_filter1d
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import features as F
ACTIVE = ["piezo1", "piezo2", "imu"]
table, info = F.build(Path("data"), active=ACTIVE)
cols = [c for g in info["feature_groups"].values() for c in g]
tr = (table.participant == "P01") & (table.judgeable == 1)
train = table.loc[tr, cols + ["label"]]
if "--hard" in sys.argv:
    train = pd.concat([train, pd.read_csv("experiments/hard_P01.csv")[cols + ["label"]]])
clf = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, class_weight="balanced")).fit(train[cols], train["label"])
THR = float(sys.argv[1]) if len(sys.argv) > 1 else 0.2
def score(f): return np.nan if f is None else clf.predict_proba(pd.DataFrame([f])[cols].to_numpy())[0, 1]
hp = butter(2, 20, btype="high", fs=1000, output="sos")
rng = np.random.default_rng(1)
res = {k: [] for k in ["you (real presses)", "bot: random time", "bot: clicks on muscle bursts",
                       "bot: bursts + cursor copies arm", "bot: replays your recorded press times +80 ms"]}
for seg in ["typing", "mouse_click"]:
    s = pd.read_csv(f"data/P01b/{seg}/signals.csv"); e = pd.read_csv(f"data/P01b/{seg}/events.csv")
    t = s.t_ns.to_numpy(); moves = F.move_steps(e)
    press = e[e.kind.isin(["key_down", "click_down"])].t_ns.to_numpy(float)
    env = uniform_filter1d(np.abs(sosfiltfilt(hp, s.piezo1.to_numpy(float))), 50)
    g = np.linalg.norm(s[["gx_ddps", "gy_ddps", "gz_ddps"]].ffill().bfill().to_numpy(float), axis=1)
    lo, hi = np.searchsorted(t, [t[0] + 21e9, t[-1] - 0.3e9])
    far = lambda tt: np.abs(press - tt).min() > 250e6
    # cursor that copies the arm: every 10 ms a step proportional to arm rotation (attacker reads the IMU live)
    tg = t[::10]; shadow = (tg.astype(float), g[::10] / 20)
    inside = press[(press > t[lo]) & (press < t[hi])]
    for tp in rng.choice(inside, min(60, len(inside)), replace=False):
        f = F.window_features(s, tp, 20, ACTIVE, moves); res["you (real presses)"].append(score(f) >= THR if True else None)
    for _ in range(60):
        tt = t[rng.integers(lo, hi)]
        if far(tt): res["bot: random time"].append(score(F.window_features(s, tt, 20, ACTIVE, moves)) >= THR if True else None)
    pk, _ = find_peaks(env[lo:hi], distance=300); pk = t[lo + pk[np.argsort(env[lo + pk])[::-1]]]
    for tt in [p for p in pk if far(p)][:60]:
        tt = tt + 40e6  # click lands 40 ms after the burst peak, like a real press
        res["bot: clicks on muscle bursts"].append(score(F.window_features(s, tt, 20, ACTIVE, moves)) >= THR if True else None)
        res["bot: bursts + cursor copies arm"].append(score(F.window_features(s, tt, 20, ACTIVE, shadow)) >= THR if True else None)
    for tp in rng.choice(inside, min(60, len(inside)), replace=False):  # late replay of a real press
        res["bot: replays your recorded press times +80 ms"].append(score(F.window_features(s, tp + 80e6, 20, ACTIVE, moves)) >= THR if True else None)
for k, v in res.items():
    v = [x for x in v if x is not None]
    print(f"{k:48} accepted {np.mean(v):4.0%}  (n={len(v)})")
