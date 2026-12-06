"""Deep model on the raw band signal, trained on the GPU: one causal network, four questions.

    cd ml
    python experiments/deep_band.py                       # leave-one-participant-out, prints the tables
    python experiments/deep_band.py --results             # also writes its section into results.md (after report.py)
    python experiments/deep_band.py --save                # also fits on everyone: data/_models/deep_band.pt
    python experiments/deep_band.py --p02 --ablation noaug,no_imu,no_piezo   # side checks (slow)

Input: piezo1 and piezo2 at 1000 Hz and the IMU (accel, gyro), nothing else: no key codes, no timing
between events, no cursor. The network is causal with a 160 ms look-ahead (features.POST_MS): its answer
for time t uses the signal up to t + 160 ms, as a live judge would. Every 10 ms it answers:
  press     none / key / click: did the band hand press something at this moment?
            An input event is scored with P(its kind) at its time. A bot's press has no press on the arm.
  activity  still / typing / mouse / scroll / touchpad / fingers in the air / mouse faked in the air / band off.
  cursor    the cursor velocity (dx, dy) the arm implies. Trained on real mouse use only, no bot data.
            Compared with the real cursor over a window, it says whether this arm moved the cursor.
  finger    index / middle / ring / pinky, at presses of right-hand keys.
Events and the baseline scores (logreg, hgb) come from predictions.csv (train.py), the same events as results.md.
Leave-one-participant-out. Inputs are relative to the wearer (piezo / its median level over the past 20 s,
IMU minus its own recent mean). Each net holds back one training person for early stopping and its threshold,
so no threshold ever comes from the held-out person or from data the net trained on.
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from scipy.ndimage import uniform_filter1d
from sklearn.metrics import balanced_accuracy_score, confusion_matrix, roc_auc_score

ML = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ML))
from features import POST_MS, is_judgeable  # noqa: E402

FRAME = 10                 # samples per output step: 10 ms at 1000 Hz
DELAY = POST_MS // FRAME   # 16 steps of look-ahead
CROP, WARM = 1024, 200     # training crops of 10.24 s; the first 2 s of a crop only give context
PIEZO = ["piezo1", "piezo2"]
IMU = ["ax_mg", "ay_mg", "az_mg", "gx_ddps", "gy_ddps", "gz_ddps"]
PRESS = ["none", "key", "click"]
ACTIVITY = {"rest": "still", "attack_bot_rest": "still", "typing": "typing", "mouse_click": "mouse",
            "captcha": "mouse", "drag": "mouse", "cursor_trace": "mouse", "scroll": "scroll", "touchpad": "touchpad",
            "attack_bot_mimic": "fingers in the air", "attack_bot_mouse": "mouse faked in the air",
            "attack_no_wearer": "band off"}
ACT_NAMES = list(dict.fromkeys(ACTIVITY.values()))
MOUSE = {"mouse_click", "captcha", "drag", "cursor_trace"}  # real mouse in the band hand
FINGERS = {"index": set("yuhjnm67"), "middle": set("ik8,"), "ring": set("ol9.:"),
           "pinky": set("p0;'/-=[]\\") | {"enter", "backspace", "shift_r", "delete"}}
ATTACKS = ["attack_bot_rest", "attack_bot_mimic", "attack_bot_mouse", "attack_no_wearer"]
SECTION = "## Deep model on the raw band signal (GPU)"
VEL_SCALE = 3.0            # target = asinh(px per 10 ms / VEL_SCALE)
SCALE_S = 20               # piezo divided by its median level over the past 20 s (causal, like the live buffer)
ACC_HP_S, GYRO_HP_S = 1.0, 2.0  # IMU minus its own mean over the past 1 s / 2 s: no gravity, no gyro bias
FRAME_IN = 2 + len(IMU) + 2     # per-frame inputs: 2 piezo levels, 6 IMU axes, 2 IMU magnitudes
DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# ---------------------------------------------------------------- data

def finger_of(key):
    return next((i for i, keys in enumerate(FINGERS.values()) if key in keys), -1)


def load_take(folder):
    """Signals at 1000 Hz cut to whole 10 ms frames, plus per-frame targets. None if too short."""
    meta = json.loads((folder / "meta.json").read_text())
    try:
        sig = pd.read_csv(folder / "signals.csv")
    except pd.errors.EmptyDataError:
        return None
    if len(sig) < 2000:
        return None
    ev = pd.read_csv(folder / "events.csv")
    n = len(sig) // FRAME * FRAME
    sig, nf = sig.iloc[:n], n // FRAME
    t_ns = sig["t_ns"].to_numpy(np.int64)
    hp = np.stack([x - uniform_filter1d(x, 200) for x in (sig[c].to_numpy(float) for c in PIEZO)])
    rms = np.sqrt((hp.reshape(2, nf, FRAME) ** 2).mean(2))
    scale = np.maximum(np.stack([pd.Series(r).rolling(SCALE_S * 100, min_periods=1).median().to_numpy() for r in rms]), 1.0)
    piezo = hp / np.repeat(scale, FRAME, axis=1)  # relative to this wearer's recent level
    imu = sig[IMU].ffill().bfill().to_numpy(float)[FRAME - 1::FRAME].T.copy()  # value at each frame's last sample
    imu[:3] /= 1000.0  # g
    imu[3:] /= 100.0   # 100 deg/s
    past_mean = lambda a, s: pd.DataFrame(a.T).rolling(int(s * 100), min_periods=1).mean().to_numpy().T  # noqa: E731
    imu[:3] -= past_mean(imu[:3], ACC_HP_S)
    imu[3:] -= past_mean(imu[3:], GYRO_HP_S)
    segment = meta["segment"]

    def frame(times):
        return np.clip(np.searchsorted(t_ns, np.asarray(times, np.int64)) // FRAME, 0, nf - 1)

    press, ignore, finger = np.zeros(nf, np.int64), np.zeros(nf, bool), np.full(nf, -1)
    human = ev[ev["injected"] == 0]
    down, hits, skip, releases = set(), [], [], []
    for e in human.itertuples():
        key = str(e.key).lower()
        if e.kind == "key_down" and e.key not in down:
            down.add(e.key)
            (hits if is_judgeable("key", key, "right") else skip).append((e.t_ns, 1, finger_of(key)))
        elif e.kind == "key_up":
            down.discard(e.key)
            releases.append(e.t_ns)
        elif e.kind == "click_down":
            hits.append((e.t_ns, 2, -1))
        elif e.kind == "click_up":
            releases.append(e.t_ns)
    for times, r in ((releases, 3), ([t for t, _, _ in skip], 5), ([t for t, _, _ in hits], 4)):
        for f in frame(times) if len(times) else []:
            ignore[max(f - r, 0):f + r + 1] = True  # unsure frames: near releases, left-hand keys, around a press
    for t, cls, fing in hits:
        f = frame([t])[0]
        press[max(f - 1, 0):f + 2] = cls
        ignore[max(f - 1, 0):f + 2] = False
        finger[max(f - 1, 0):f + 2] = fing

    moves = ev[ev["kind"] == "move"].dropna(subset=["x", "y"])
    vel = np.zeros((2, nf))
    if len(moves) > 1:
        ft = t_ns[FRAME - 1::FRAME].astype(float)
        pos = np.stack([np.interp(ft, moves["t_ns"].to_numpy(float), moves[c].to_numpy(float)) for c in "xy"])
        vel[:, 1:] = uniform_filter1d(np.diff(pos, axis=1), 5, axis=1)  # px per 10 ms, all moves (the bot's too)
    return {"participant": meta["participant"], "take": folder.name, "segment": segment, "t_ns": t_ns, "nf": nf,
            "piezo": piezo.astype(np.float32), "pscale": np.log(scale).astype(np.float32),
            "imu": imu.astype(np.float32), "press": press, "ignore": ignore,
            "finger": finger, "act": np.full(nf, ACT_NAMES.index(ACTIVITY[segment])), "vel": vel.astype(np.float32),
            "vel_mask": np.full(nf, segment in MOUSE), "frame": frame}


def load_all(data):
    takes = [load_take(m.parent) for m in sorted(data.glob("P*/*/meta.json"))]
    return [t for t in takes if t is not None]


# ---------------------------------------------------------------- model

class CConv(nn.Conv1d):
    """Causal 1-D convolution: output n sees inputs up to n."""

    def forward(self, x):
        return super().forward(F.pad(x, ((self.kernel_size[0] - 1) * self.dilation[0], 0)))


class Block(nn.Module):
    def __init__(self, h, d, p):
        super().__init__()
        self.c1, self.c2 = CConv(h, h, 3, dilation=d), CConv(h, h, 3, dilation=d)
        self.n1, self.n2, self.drop = nn.BatchNorm1d(h), nn.BatchNorm1d(h), nn.Dropout(p)

    def forward(self, x):
        y = self.drop(F.gelu(self.n1(self.c1(x))))
        return F.gelu(x + self.drop(self.n2(self.c2(y))))


class Net(nn.Module):
    """Piezo at 1000 Hz -> causal stem -> one vector per 10 ms frame, + IMU -> causal TCN (~5 s of context) -> heads."""

    def __init__(self, h=64, p=0.15):
        super().__init__()
        self.stem = nn.Sequential(CConv(2, 16, 9), nn.GELU(), CConv(16, 32, 9, dilation=2), nn.GELU())
        self.pool = nn.Conv1d(32, 32, FRAME, stride=FRAME)  # sees only its own 10 ms frame
        self.inp = nn.Conv1d(32 + FRAME_IN, h, 1)
        self.blocks = nn.Sequential(*[Block(h, d, p) for d in [1, 2, 4, 8, 16, 32] * 2])
        self.heads = nn.ModuleDict({"press": nn.Conv1d(h, len(PRESS), 1), "act": nn.Conv1d(h, len(ACT_NAMES), 1),
                                    "vel": nn.Conv1d(h, 2, 1), "finger": nn.Conv1d(h, len(FINGERS), 1)})

    def forward(self, piezo, frame):
        x = self.blocks(self.inp(torch.cat([self.pool(self.stem(piezo)), frame], 1)))
        return {k: head(x) for k, head in self.heads.items()}


def prepare(piezo, pscale, imu, variant, aug, gen):
    """Model input: piezo relative to its recent level (1000 Hz) and per-frame inputs (log levels, IMU).
    aug: piezo gain (only the level changes), noise, a piezo dropped, band rotated up to 25 degrees."""
    if aug:
        b = piezo.shape[0]
        pscale = pscale + torch.empty(b, 2, 1, device=DEV).uniform_(np.log(1 / 3), np.log(3), generator=gen)
        keep = (torch.rand(b, 2, 1, device=DEV, generator=gen) > 0.1).float()
        noise = torch.randn(piezo.shape, device=DEV, generator=gen) * torch.rand(b, 1, 1, device=DEV, generator=gen) * 0.3
        piezo, pscale = (piezo + noise) * keep, pscale * keep
        axis = F.normalize(torch.randn(b, 3, device=DEV, generator=gen), dim=1)
        ang = (torch.rand(b, device=DEV, generator=gen) * 2 - 1) * np.radians(25)
        k = torch.zeros(b, 3, 3, device=DEV)
        k[:, 0, 1], k[:, 0, 2], k[:, 1, 2] = -axis[:, 2], axis[:, 1], -axis[:, 0]
        k = k - k.transpose(1, 2)
        rot = torch.eye(3, device=DEV) + torch.sin(ang)[:, None, None] * k + (1 - torch.cos(ang))[:, None, None] * k @ k
        g = torch.exp(torch.empty(b, 1, 1, device=DEV).uniform_(np.log(0.8), np.log(1.25), generator=gen))
        imu = torch.cat([rot @ imu[:, :3], (rot @ imu[:, 3:]) * g], 1)
    imu = torch.cat([imu, imu[:, :3].norm(dim=1, keepdim=True), imu[:, 3:].norm(dim=1, keepdim=True)], 1)
    piezo, pscale = torch.asinh(piezo), (pscale - 3) / 2
    if variant == "no_imu":
        imu = imu * 0
    if variant == "no_piezo":
        piezo, pscale = piezo * 0, pscale * 0
    return piezo, torch.cat([pscale, imu], 1)


KEYS = ("piezo", "pscale", "imu", "press", "ignore", "finger", "act", "vel", "vel_mask")


def to_dev(take):
    if "dev" not in take:
        take["dev"] = {k: torch.as_tensor(take[k], device=DEV) for k in KEYS}
    return take["dev"]


def batch(takes, b, rng):
    """Random crops of CROP frames, takes picked in proportion to their length."""
    lengths = np.array([t["nf"] - CROP for t in takes], float)
    pick = rng.choice(len(takes), size=b, p=np.clip(lengths, 1, None) / np.clip(lengths, 1, None).sum())
    out = {k: [] for k in KEYS}
    for i in pick:
        d, s = to_dev(takes[i]), int(rng.integers(0, max(lengths[i], 1)))
        for k in out:
            out[k].append(d[k][:, s * FRAME:(s + CROP) * FRAME] if k == "piezo" else d[k][..., s:s + CROP])
    return {k: torch.stack(v) for k, v in out.items()}


def losses(net, bt, variant, aug, gen):
    out = net(*prepare(bt["piezo"], bt["pscale"], bt["imu"], variant, aug, gen))
    sl = slice(WARM, CROP - DELAY)                 # target frames
    so = slice(WARM + DELAY, CROP)                 # the outputs that answer them, 160 ms later
    press = bt["press"][:, sl].clone()
    press[bt["ignore"][:, sl]] = -100
    w = torch.tensor([1.0, 5.0, 5.0], device=DEV)
    loss = F.cross_entropy(out["press"][..., so], press, weight=w, ignore_index=-100)
    loss = loss + 0.3 * F.cross_entropy(out["act"][..., so], bt["act"][:, sl])
    m = bt["vel_mask"][:, sl]
    if m.any():
        target = torch.asinh(bt["vel"][..., sl] / VEL_SCALE)
        loss = loss + ((out["vel"][..., so] - target) ** 2).sum(1)[m].mean()
    fing = bt["finger"][:, sl]
    if (fing >= 0).any():
        loss = loss + 0.3 * F.cross_entropy(out["finger"][..., so], fing, ignore_index=-1)
    return loss


@torch.no_grad()
def infer(models, take, variant):
    """Per-frame answers aligned to the frame they are about (NaN where the 160 ms after is missing).
    models: [(net, threshold)]. Activity, cursor and finger are averaged; press is kept per net."""
    d = to_dev(take)

    def align(v):
        a = np.full_like(v, np.nan)
        a[:, :-DELAY] = v[:, DELAY:]
        return a

    res, press = {}, []
    for net, _ in models:
        net.eval()
        out = net(*prepare(d["piezo"][None], d["pscale"][None], d["imu"][None], variant, False, None))
        r = {"press": out["press"].softmax(1), "act": out["act"].softmax(1), "finger": out["finger"].softmax(1),
             "vel": torch.sinh(out["vel"]) * VEL_SCALE}
        r = {k: align(v[0].float().cpu().numpy()) for k, v in r.items()}
        press.append(r["press"])
        for k, v in r.items():
            res[k] = res.get(k, 0) + v / len(models)
    res["press_each"], res["thr_each"] = press, [thr for _, thr in models]
    return res


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def event_scores(events, take, res):
    """Per net: P(the event's kind) at its frame, best of the frames 10 ms either side. The ensemble score
    is the mean margin above each net's own threshold, squashed back to 0..1: >= 0.5 = human."""
    f = take["frame"](events["t_ns"].to_numpy(np.int64))
    cls = np.where(events["kind"].to_numpy() == "key", 1, 2)
    margin = 0
    for p, thr in zip(res["press_each"], res["thr_each"]):
        cand = np.stack([p[cls, np.clip(f + o, 0, take["nf"] - 1)] for o in (-1, 0, 1)])
        margin = margin + (logit(np.nanmax(cand, axis=0)) - logit(thr)) / len(res["press_each"])
    return 1 / (1 + np.exp(-margin))


def score_events(models, takes, events, variant, keep=False):
    """Score the rows of `events` that belong to `takes` (keep=True: leave the answers on the takes as 'res')."""
    out = pd.Series(np.nan, index=events.index)
    by_take = {(t["participant"], t["take"]): t for t in takes}
    for (person, take_name), ev in events.groupby(["participant", "take"]):
        take = by_take.get((person, take_name))
        if take is None:
            continue
        res = infer(models, take, variant)
        if keep:
            take["res"] = res
        out[ev.index] = event_scores(ev, take, res)
    return out


def train_one(takes, val_takes, val_events, seed, variant, steps):
    """One net on `takes`; early stopping and its threshold from a person it never sees (val_*)."""
    torch.manual_seed(seed)
    rng, gen = np.random.default_rng(seed), torch.Generator(device=DEV).manual_seed(seed)
    net = Net().to(DEV)
    opt = torch.optim.AdamW(net.parameters(), lr=2e-3, weight_decay=0.02)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=2e-3, total_steps=steps, pct_start=0.1)
    best, best_state = -1.0, None
    for step in range(1, steps + 1):
        net.train()
        loss = losses(net, batch(takes, 32, rng), variant, variant != "noaug", gen)
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step()
        sched.step()
        if step % 250 == 0 or step == steps:
            s = score_events([(net, 0.5)], val_takes, val_events, variant)
            ok = s.notna()
            auc = roc_auc_score(val_events["label"][ok], s[ok])
            if auc > best:
                best, best_state = auc, {k: v.detach().clone() for k, v in net.state_dict().items()}
    net.load_state_dict(best_state)
    s = score_events([(net, 0.5)], val_takes, val_events, variant)
    thr = float(np.quantile(s[val_events["label"] == 0].dropna(), 0.95))  # 5 % of that person's negatives pass
    return (net, thr), best


# ---------------------------------------------------------------- evaluation helpers

CAL = (500, 3500)  # cursor calibration: 5 s to 35 s of the person's mouse_click recording (frames)


def cursor_map(takes, results):
    """Per-person linear map (ridge) from [arm velocity from the net, IMU] to the real cursor velocity, fitted on
    CAL of their mouse_click recording: absorbs how this band sits on this arm (axes, sign, gain).
    results: take name -> infer() output. None if the person has no mouse_click recording."""
    cal = next((t for t in takes if t["segment"] == "mouse_click"), None)
    if cal is None:
        return None
    x = np.vstack([results[cal["take"]]["vel"], cal["imu"]])[:, CAL[0]:CAL[1]]
    v = cal["vel"][:, CAL[0]:CAL[1]]
    ok = ~np.isnan(x).any(0)
    x, v = x[:, ok], v[:, ok]
    lam = 1e-2 * np.trace(x @ x.T) / len(x)
    return v @ x.T @ np.linalg.inv(x @ x.T + lam * np.eye(len(x)))


def apply_map(w, take, res):
    res["vel_cal"] = w @ np.vstack([res["vel"], take["imu"]]) if w is not None else res["vel"] * np.nan
    return res


def not_cal(take):
    """Frames usable for scoring the cursor: all but the calibration stretch of mouse_click."""
    keep = np.ones(take["nf"], bool)
    if take["segment"] == "mouse_click":
        keep[:CAL[1]] = False
    return keep


def cursor_windows(take, res, length, keep=None, key="vel"):
    """Cosine between the arm's cursor velocity and the real cursor over windows of `length` frames
    in which the cursor moved >= 50 px. keep: frames allowed (None = all after the first 5 s)."""
    v, p = take["vel"], res[key]
    out = []
    lo = 500
    for s in range(lo, take["nf"] - DELAY - length, length):
        if keep is not None and not keep[s:s + length].all():
            continue
        vv, pp = v[:, s:s + length], p[:, s:s + length]
        if np.abs(vv).sum() < 50 or np.isnan(pp).any():
            continue
        out.append(float((vv * pp).sum() / (np.linalg.norm(vv) * np.linalg.norm(pp) + 1e-9)))
    return out


def sessions(df, col, k):
    """Mean score of k consecutive judged events: real presses in human recordings, all events in attacks."""
    real, bot = [], []
    for _, g in df.sort_values("t_ns").groupby("take"):
        attack = g["segment"].iloc[0].startswith("attack")
        s = g[col].to_numpy() if attack else g.loc[g["label"] == 1, col].to_numpy()
        if len(s) >= k:
            (bot if attack else real).extend(np.convolve(s, np.ones(k) / k, "valid"))
    return np.array(real), np.array(bot)


def pct(x):
    return "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.0%}"


def acc_at(scores, thr):
    scores = np.asarray(scores, float)
    return (scores >= thr).mean() if len(scores) else np.nan


# ---------------------------------------------------------------- main

def run_fold(takes, events, test_people, train_people, variant, n_models, steps, log):
    """n_models nets; net i holds back training person i (round robin) for early stopping and its threshold."""
    if len(train_people) < 2:
        raise SystemExit("Need at least two training people (one is held back for validation).")
    models = []
    for i in range(n_models):
        vp = train_people[i % len(train_people)]
        t0 = time.time()
        model, auc = train_one([t for t in takes if t["participant"] in train_people and t["participant"] != vp],
                               [t for t in takes if t["participant"] == vp], events[events["participant"] == vp],
                               i, variant, steps)
        models.append(model)
        log(f"    {variant} test={','.join(test_people)} train={','.join(p for p in train_people if p != vp)} "
            f"val={vp} seed={i}: val AUC {auc:.3f}, threshold {model[1]:.3f} ({time.time() - t0:.0f} s)")
    # cursor-check thresholds: 5 % of the training people's bot-cursor windows pass (the cursor head never trains on
    # bot cursors), with the net alone and after each training person's own 30 s calibration
    bot_raw, bot_cal = [], []
    for person in train_people:
        mine = [t for t in takes if t["participant"] == person]
        results = {t["take"]: infer(models, t, variant) for t in mine}
        w = cursor_map(mine, results)
        for t in mine:
            if t["segment"].startswith("attack"):
                bot_raw += cursor_windows(t, results[t["take"]], 200)
                bot_cal += cursor_windows(t, apply_map(w, t, results[t["take"]]), 200, key="vel_cal") if w is not None else []
    cur_thr = tuple(float(np.quantile(b, 0.95)) if b else 0.5 for b in (bot_raw, bot_cal))
    test_t = [t for t in takes if t["participant"] in test_people]
    ev_test = events[events["participant"].isin(test_people)].copy()
    ev_test["p_deep"] = score_events(models, test_t, ev_test, variant, keep=True)
    for t in test_t:
        if "res" not in t:
            t["res"] = infer(models, t, variant)
    return models, 0.5, cur_thr, ev_test, test_t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=ML / "data")
    ap.add_argument("--seeds", type=int, default=3, help="nets per fold in the main run (each holds back a different training person)")
    ap.add_argument("--side-seeds", type=int, default=1, help="nets per fold for the ablation")
    ap.add_argument("--steps", type=int, default=3000)
    ap.add_argument("--ablation", default="", help="variants for the press-AUC ablation ('' = none)")
    ap.add_argument("--results", action="store_true", help="write the section into ml/results.md (replaces an older one)")
    ap.add_argument("--p02", action="store_true", help="also check training with and without P02 (band misplaced)")
    ap.add_argument("--save", action="store_true", help="also fit on everyone and save data/_models/deep_band.pt")
    args = ap.parse_args()

    lines = []

    def log(s):
        print(s, flush=True)

    log(f"device: {DEV} ({torch.cuda.get_device_name(0) if DEV.type == 'cuda' else 'cpu'}), torch {torch.__version__}")
    takes = load_all(args.data)
    events = pd.read_csv(ML / "predictions.csv")
    events = events[events["judgeable"] == 1].reset_index(drop=True)
    people = sorted({t["participant"] for t in takes} & set(events["participant"]))
    log(f"{len(takes)} recordings, people {people}, {len(events)} judged events")
    seeds, side = list(range(args.seeds)), list(range(args.side_seeds))

    # ---- main LOPO run
    rows, act_rows, vel_rows, cur_rows, fin_rows, sess_rows, all_test = [], [], [], [], [], [], []
    conf_act = np.zeros((len(ACT_NAMES), len(ACT_NAMES)), int)
    conf_fin = np.zeros((len(FINGERS), len(FINGERS)), int)
    for person in people:
        log(f"held out {person}")
        nets, thr, cur_thr, ev, test_t = run_fold(takes, events, [person], [p for p in people if p != person],
                                                  "full", args.seeds, args.steps, log)
        ev["p_deep_hgb"] = (ev["p_deep"].rank(pct=True) + ev["p_hgb_all"].rank(pct=True)) / 2
        all_test.append(ev.assign(thr=thr, thr_nets=np.mean([m[1] for m in nets])))
        ok = ev["p_deep"].notna()
        e = ev[ok]
        r = {"person": person, "events": len(e), "missing": int((~ok).sum()), "thr": np.mean([m[1] for m in nets])}
        for col in ("p_deep", "p_logreg_all", "p_hgb_all", "p_deep_hgb"):
            r[f"auc_{col}"] = roc_auc_score(e["label"], e[col])
            neg = e.loc[e["label"] == 0, col]
            r[f"oracle_{col}"] = acc_at(e.loc[e["label"] == 1, col], np.quantile(neg, 0.95))
        r["real"] = acc_at(e.loc[e["label"] == 1, "p_deep"], thr)
        r["shifted"] = acc_at(e.loc[e["shifted"] == 1, "p_deep"], thr)
        for a in ATTACKS:
            r[a] = acc_at(e.loc[e["segment"] == a, "p_deep"], thr)
        r["attacks"] = acc_at(e.loc[e["segment"].str.startswith("attack"), "p_deep"], thr)
        for kind in ("key", "click"):
            r[f"real_{kind}"] = acc_at(e.loc[(e["label"] == 1) & (e["kind"] == kind), "p_deep"], thr)
        rows.append(r)
        for k in (1, 5, 10, 20):
            for col in ("p_deep", "p_hgb_all"):
                real, bot = sessions(e, col, k)
                if len(real) and len(bot):
                    sess_rows.append({"person": person, "k": k, "model": col,
                                      "auc": roc_auc_score(np.r_[np.ones(len(real)), np.zeros(len(bot))], np.r_[real, bot]),
                                      "oracle": acc_at(real, np.quantile(bot, 0.99)),
                                      "real_at_thr": acc_at(real, thr) if col == "p_deep" else np.nan,
                                      "bot_at_thr": acc_at(bot, thr) if col == "p_deep" else np.nan})
        # activity: 2 s windows after the first 5 s
        for t in test_t:
            p = t["res"]["act"]
            for s in range(500, t["nf"] - DELAY - 200, 200):
                pred = int(np.nanmean(p[:, s:s + 200], axis=1).argmax())
                conf_act[t["act"][0], pred] += 1
                act_rows.append((person, t["act"][0], pred))
        # cursor direction on real mouse use: the net alone, and after the person's 30 s calibration
        w_map = cursor_map(test_t, {t["take"]: t["res"] for t in test_t})
        for t in test_t:
            apply_map(w_map, t, t["res"])
        for key, how in (("vel", "net alone"), ("vel_cal", "after 30 s calibration")):
            cos, quad, rx, ry = [], [], [], []
            for t in test_t:
                if t["segment"] not in MOUSE:
                    continue
                v, p = t["vel"], t["res"][key]
                m = (np.hypot(*v) >= 2) & ~np.isnan(p).any(0) & not_cal(t)
                m[:500] = False
                if m.sum() < 10:
                    continue
                vv, pp = v[:, m], p[:, m]
                c = (vv * pp).sum(0) / (np.linalg.norm(vv, axis=0) * np.linalg.norm(pp, axis=0) + 1e-9)
                cos.extend(c)
                q = lambda a: np.where(np.abs(a[0]) >= np.abs(a[1]), np.sign(a[0]) + 1, np.sign(a[1]) + 2.5)  # noqa: E731
                quad.extend(q(vv) == q(pp))
                rx.append(np.corrcoef(vv[0], pp[0])[0, 1])
                ry.append(np.corrcoef(vv[1], pp[1])[0, 1])
            if cos:
                vel_rows.append({"person": person, "how": how, "frames": len(cos), "cos": np.mean(cos),
                                 "same": np.mean(np.array(cos) > 0), "quad": np.mean(quad), "rx": np.mean(rx), "ry": np.mean(ry)})
        # cursor check: arm vs cursor windows, human mouse vs bot cursor vs a cursor replayed 3 s late
        for (key, how), thr_c in zip((("vel", "net alone"), ("vel_cal", "after 30 s calibration")), cur_thr):
            for length, name in ((200, "2 s"), (600, "6 s")):
                groups = {"real mouse": [], "touchpad (finger, not arm)": [], "real mouse, cursor 3 s late": []}
                groups.update({a: [] for a in ATTACKS})
                for t in test_t:
                    w = cursor_windows(t, t["res"], length, not_cal(t), key)
                    if t["segment"] in MOUSE:
                        groups["real mouse"] += w
                        late = dict(t, vel=np.roll(t["vel"], 300, axis=1))
                        groups["real mouse, cursor 3 s late"] += cursor_windows(late, t["res"], length, not_cal(t), key)
                    elif t["segment"] == "touchpad":
                        groups["touchpad (finger, not arm)"] += w
                    elif t["segment"] in ATTACKS:
                        groups[t["segment"]] += w
                bot = sum((groups[a] for a in ATTACKS), [])
                cur_rows.append({"person": person, "how": how, "window": name, "thr": thr_c,
                                 "auc": roc_auc_score(np.r_[np.ones(len(groups["real mouse"])), np.zeros(len(bot))],
                                                      groups["real mouse"] + bot) if bot and groups["real mouse"] else np.nan,
                                 **{g: (acc_at(w, thr_c), len(w)) for g, w in groups.items()}})
        # finger of right-hand keys
        y, yp = [], []
        for t in test_t:
            f = t["finger"]
            starts = np.flatnonzero((f >= 0) & (np.r_[-1, f[:-1]] < 0))  # first frame of each press
            for s in starts:
                p = t["res"]["finger"][:, s:s + 3]
                if np.isnan(p).any():
                    continue
                y.append(f[s])
                yp.append(int(p.mean(1).argmax()))
        if y:
            fin_rows.append({"person": person, "presses": len(y), "bal": balanced_accuracy_score(y, yp),
                             "acc": np.mean(np.array(y) == np.array(yp)),
                             "majority": np.bincount(y, minlength=len(FINGERS)).max() / len(y)})
            conf_fin += confusion_matrix(y, yp, labels=range(len(FINGERS)))
        if person == people[0] or person == "P03":
            for t in test_t:
                t["keep_res"] = True
        for t in test_t:
            if not t.get("keep_res"):
                t.pop("res", None)
        del nets
        torch.cuda.empty_cache()

    preds = pd.concat(all_test)
    (args.data / "_models").mkdir(exist_ok=True)
    preds.to_csv(args.data / "_models" / "deep_predictions.csv", index=False)

    # ---- P02 in or out (band misplaced): train on one person, or that person + P02
    p02_rows = []
    if "P02" in people and len(people) >= 4 and args.p02:
        others = [p for p in people if p != "P02"]
        for test in others:
            for train in ([p for p in others if p != test], [p for p in people if p != test]):
                log(f"P02 check: test {test}, train {train}")
                _, thr, _, ev, test_t = run_fold(takes, events, [test], train, "full", len(train), args.steps, log)
                for t in test_t:
                    if not t.get("keep_res"):
                        t.pop("res", None)
                e = ev[ev["p_deep"].notna()]
                neg = e.loc[e["label"] == 0, "p_deep"]
                p02_rows.append({"test": test, "train": "+".join(train), "auc": roc_auc_score(e["label"], e["p_deep"]),
                                 "oracle": acc_at(e.loc[e["label"] == 1, "p_deep"], np.quantile(neg, 0.95)),
                                 "real": acc_at(e.loc[e["label"] == 1, "p_deep"], thr),
                                 "attacks": acc_at(e.loc[e["segment"].str.startswith("attack"), "p_deep"], thr)})

    # ---- ablation: press AUC per held-out person
    variants = [v for v in args.ablation.split(",") if v]
    abl = {} if side != seeds and variants else {"full": {r["person"]: r["auc_p_deep"] for r in rows}}
    for variant in (["full"] if side != seeds and variants else []) + variants:
        abl[variant] = {}
        for person in people:
            log(f"ablation {variant}: held out {person}")
            _, _, _, ev, test_t = run_fold(takes, events, [person], [p for p in people if p != person], variant,
                                           args.side_seeds, args.steps, log)
            for t in test_t:
                if not t.get("keep_res"):
                    t.pop("res", None)
            e = ev[ev["p_deep"].notna()]
            abl[variant][person] = roc_auc_score(e["label"], e["p_deep"])

    # ---- figure
    fig_path = figure(takes, preds)

    # ---- report
    R = pd.DataFrame(rows)
    n_real = int((preds["label"] == 1).sum())
    out = [SECTION, "",
           f"**Recorded data**, {len(people)} people ({', '.join(people)}), leave-one-participant-out, "
           f"{len(preds)} judged events ({n_real} real presses, {int((preds['shifted'] == 1).sum())} time-shifted "
           f"negatives, {int(preds['segment'].str.startswith('attack').sum())} bot events), the same events as the sections above. "
           f"Script: `experiments/deep_band.py`, {args.seeds} nets per fold, up to {args.steps} steps each, "
           f"on {torch.cuda.get_device_name(0) if DEV.type == 'cuda' else 'CPU'}.", "",
           "One causal network (temporal convolutions, ~5 s of context, 160 ms look-ahead like the live judge) reads "
           "piezo1 and piezo2 at 1000 Hz and the IMU. No key codes, no timing between events, no cursor. "
           "Every 10 ms it gives four answers: press (none / key / click), activity, the cursor velocity the arm implies, "
           "and the finger of a right-hand key. Training augments placement: random gain per piezo (x1/3 to x3), noise, "
           "a piezo dropped, the band rotated up to 25 degrees. An event's score is P(its kind) at its time.", "",
           "Inputs are relative to the wearer: each piezo is divided by its median level over the past 20 s (that level is "
           "a separate input), and the IMU loses its own mean over the past 1-2 s (no gravity, no gyro bias). "
           f"Each fold trains {args.seeds} nets; each holds back a different training person for early stopping and for its "
           "threshold (5 % of that person's negatives pass), so a threshold always comes from someone the net has not seen, "
           "never from the held-out person. The ensemble score is the mean margin above each net's own threshold (>= 0.5 = human). "
           "\"At 5 % negatives\" columns instead fix the held-out person's own negatives at 5 %, the same for every model: "
           "they compare ranking, not a threshold you could ship.", "",
           "### Press check per held-out person", "",
           "| held out | AUC deep | AUC logreg | AUC hgb | AUC deep + hgb | real accepted at 5 % negatives: deep / logreg / hgb / deep + hgb |",
           "|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['person']} | {r['auc_p_deep']:.3f} | {r['auc_p_logreg_all']:.3f} | {r['auc_p_hgb_all']:.3f} | "
                   f"{r['auc_p_deep_hgb']:.3f} | {pct(r['oracle_p_deep'])} / {pct(r['oracle_p_logreg_all'])} / "
                   f"{pct(r['oracle_p_hgb_all'])} / {pct(r['oracle_p_deep_hgb'])} |")
    out.append(f"| mean | {R['auc_p_deep'].mean():.3f} | {R['auc_p_logreg_all'].mean():.3f} | {R['auc_p_hgb_all'].mean():.3f} | "
               f"{R['auc_p_deep_hgb'].mean():.3f} | {pct(R['oracle_p_deep'].mean())} / {pct(R['oracle_p_logreg_all'].mean())} / "
               f"{pct(R['oracle_p_hgb_all'].mean())} / {pct(R['oracle_p_deep_hgb'].mean())} |")
    out += ["", "Deep model at the threshold from the training people (accepted = called human):", "",
            "| held out | mean net threshold | real presses | keys | clicks | time-shifted | " + " | ".join(ATTACKS) + " | all attacks |",
            "|---|---|---|---|---|---|" + "---|" * len(ATTACKS) + "---|"]
    for r in rows:
        out.append(f"| {r['person']} | {r['thr']:.3f} | {pct(r['real'])} | {pct(r['real_key'])} | {pct(r['real_click'])} | "
                   f"{pct(r['shifted'])} | " + " | ".join(pct(r[a]) for a in ATTACKS) + f" | {pct(r['attacks'])} |")
    if any(r["missing"] for r in rows):
        out += ["", f"- Events without a score (signal ends < 160 ms after them): {sum(r['missing'] for r in rows)}."]
    S = pd.DataFrame(sess_rows)
    out += ["", "### Sessions: the mean score of k consecutive events", "",
            "Real = k consecutive real presses of one recording; bot = k consecutive bot events of one attack recording. "
            "\"At 1 % bots\": real sessions accepted when the held-out person's bot sessions are fixed at 1 % (ranking only).", "",
            "| k | AUC deep | AUC hgb | real at 1 % bots: deep | hgb | deep at its threshold: real / bot |", "|---|---|---|---|---|---|"]
    for k, g in S.groupby("k"):
        d, h = g[g["model"] == "p_deep"], g[g["model"] == "p_hgb_all"]
        out.append(f"| {k} | {d['auc'].mean():.3f} | {h['auc'].mean():.3f} | {pct(d['oracle'].mean())} | "
                   f"{pct(h['oracle'].mean())} | {pct(d['real_at_thr'].mean())} / {pct(d['bot_at_thr'].mean())} |")
    out += ["", "(Means over the held-out people.)", ""]

    A = pd.DataFrame(act_rows, columns=["person", "true", "pred"])
    out += ["### Activity from the band alone (2 s windows)", "",
            "| held out | windows | accuracy | balanced accuracy |", "|---|---|---|---|"]
    for person, g in A.groupby("person"):
        out.append(f"| {person} | {len(g)} | {pct((g['true'] == g['pred']).mean())} | "
                   f"{pct(balanced_accuracy_score(g['true'], g['pred']))} |")
    out += ["", "Confusion, all held-out windows (rows: what the wearer did, columns: what the model said):", "",
            "| | " + " | ".join(ACT_NAMES) + " |", "|---|" + "---|" * len(ACT_NAMES)]
    for i, name in enumerate(ACT_NAMES):
        out.append(f"| {name} | " + " | ".join(str(v) for v in conf_act[i]) + " |")

    V = pd.DataFrame(vel_rows)
    out += ["", "### Cursor direction from the arm (real mouse, cursor moving >= 2 px per 10 ms)", "",
            "\"After 30 s calibration\": a linear map from [the net's arm velocity, the IMU] to the cursor, fitted on 5-35 s of "
            "the held-out person's own mouse_click recording (those frames are not scored). It absorbs how the band sits on "
            "this arm (axes, sign, gain).", "",
            "| held out | | frames | mean cosine | same half-plane | same of 4 directions (chance 25 %) | r(dx) | r(dy) |",
            "|---|---|---|---|---|---|---|---|"]
    for v in vel_rows:
        out.append(f"| {v['person']} | {v['how']} | {v['frames']} | {v['cos']:.2f} | {pct(v['same'])} | {pct(v['quad'])} | "
                   f"{v['rx']:.2f} | {v['ry']:.2f} |")
    C = pd.DataFrame(cur_rows)
    groups = [c for c in C.columns if c not in ("person", "how", "window", "thr", "auc")]
    out += ["", "### Cursor check: did this arm move the cursor?", "",
            "Cosine between the arm's cursor velocity and the real cursor over a window in which the cursor moved >= 50 px. "
            "Threshold from the training people: 5 % of their bot-cursor windows pass (with their own calibration in the "
            "calibrated rows). Cells: windows passed (windows). AUC: real mouse vs all bot windows.", "",
            "| held out | | window | AUC | " + " | ".join(groups) + " |", "|---|---|---|---|" + "---|" * len(groups)]
    for c in cur_rows:
        out.append(f"| {c['person']} | {c['how']} | {c['window']} | {c['auc']:.3f} | " +
                   " | ".join(f"{pct(c[g][0])} ({c[g][1]})" for g in groups) + " |")
    if fin_rows:
        out += ["", "### Finger of right-hand key presses", "",
                "| held out | presses | balanced accuracy (chance 25 %) | accuracy | most common finger alone |",
                "|---|---|---|---|---|"]
        for f in fin_rows:
            out.append(f"| {f['person']} | {f['presses']} | {pct(f['bal'])} | {pct(f['acc'])} | {pct(f['majority'])} |")
        out += ["", "| | " + " | ".join(FINGERS) + " |", "|---|" + "---|" * len(FINGERS)]
        for i, name in enumerate(FINGERS):
            out.append(f"| {name} | " + " | ".join(str(v) for v in conf_fin[i]) + " |")
    if p02_rows:
        out += ["", "### P02 (band misplaced) in training or not (one net per training person)", "",
                "| test | trained on | AUC | real at 5 % negatives | real at threshold | all attacks at threshold |",
                "|---|---|---|---|---|---|"]
        for p in p02_rows:
            out.append(f"| {p['test']} | {p['train']} | {p['auc']:.3f} | {pct(p['oracle'])} | {pct(p['real'])} | {pct(p['attacks'])} |")
    if len(abl) > 1:
        names = {"full": "full", "noaug": "no augmentation", "no_imu": "piezo only", "no_piezo": "IMU only"}
        out += ["", f"### Ablation: press AUC per held-out person ({len(side)} seed{'s' if len(side) > 1 else ''} per fold, every row)", "",
                "| | " + " | ".join(people) + " | mean |", "|---|" + "---|" * (len(people) + 1)]
        for v, d in abl.items():
            out.append(f"| {names.get(v, v)} | " + " | ".join(f"{d[p]:.3f}" for p in people) + f" | {np.mean(list(d.values())):.3f} |")
    if fig_path:
        out += ["", "Figure: the first held-out person, the network alone (the cursor panel is before the 30 s calibration).",
                "", f"![deep model on held-out data]({fig_path.relative_to(ML).as_posix()})"]
    text = "\n".join(out) + "\n"
    print("\n" + text)

    if args.results:
        path = ML / "results.md"
        old = path.read_text(encoding="utf-8")
        old = re.sub(rf"\n*{re.escape(SECTION)}\n.*?(?=\n## |\Z)", "", old, flags=re.S)
        path.write_text(old.rstrip("\n") + "\n\n" + text, encoding="utf-8")
        print(f"Wrote the section to {path}")

    if args.save:
        log("fitting on everyone")
        models, _, _, _, _ = run_fold(takes, events, [], people, "full", len(people), args.steps, log)
        torch.save({"state_dicts": [m.state_dict() for m, _ in models], "thresholds": [t for _, t in models],
                    "people": people, "frame": FRAME, "delay": DELAY, "press": PRESS, "activity": ACT_NAMES,
                    "fingers": list(FINGERS), "vel_scale": VEL_SCALE, "scale_s": SCALE_S,
                    "imu_hp_s": [ACC_HP_S, GYRO_HP_S]}, args.data / "_models" / "deep_band.pt")
        log("saved data/_models/deep_band.pt")


def figure(takes, preds):
    """Held-out P03 (or the first person): typing, fingers-in-the-air bot, cursor trace."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pick = {s: next((t for t in takes if t.get("keep_res") and t["segment"] == s and "res" in t), None)
            for s in ("typing", "attack_bot_mimic", "cursor_trace")}
    if not all(pick.values()):
        return None
    fig, axes = plt.subplots(3, 1, figsize=(11, 8.5))
    for ax, (seg, t) in zip(axes[:2], list(pick.items())[:2]):
        ev = pd.read_csv(ML / "data" / t["participant"] / t["take"] / "events.csv")
        keys = ev[ev["kind"] == "key_down"]["t_ns"].to_numpy(np.int64)
        s0 = 3000  # 30 s in
        span = slice(s0, s0 + 1000)
        tt = (np.arange(t["nf"]) - s0) / 100
        x = np.abs(t["piezo"][1]).reshape(-1, FRAME).max(1)
        ax.plot(tt[span], x[span] / max(x[span].max(), 1), color="0.6", lw=0.8, label="|piezo2| (scaled)")
        ax.plot(tt[span], t["res"]["press"][1][span], color="C3", lw=1.2, label="P(key press)")
        for k in t["frame"](keys):
            if span.start <= k < span.stop:
                ax.axvline((k - s0) / 100, color="C0", lw=0.8, alpha=0.6)
        who = "bot keys (fingers wiggling in the air)" if seg.startswith("attack") else "real key presses"
        ax.set_title(f"{t['participant']} held out, {seg}: blue lines = {who}")
        ax.set_ylim(-0.05, 1.05)
        ax.legend(loc="upper right", fontsize=8)
    t = pick["cursor_trace"]
    s0, span = 3000, slice(3000, 4000)
    tt = (np.arange(t["nf"]) - s0) / 100
    ax = axes[2]
    ax.plot(tt[span], t["vel"][0][span], color="C0", lw=1, label="cursor dx (real)")
    ax.plot(tt[span], t["res"]["vel"][0][span], color="C3", lw=1, label="dx the arm implies")
    ax.set_title(f"{t['participant']} held out, cursor_trace: horizontal cursor speed (px per 10 ms)")
    ax.legend(loc="upper right", fontsize=8)
    axes[-1].set_xlabel("seconds")
    fig.tight_layout()
    path = ML / "figures" / "deep_band.png"
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


if __name__ == "__main__":
    main()
