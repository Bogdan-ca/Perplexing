"""Per-wearer threshold calibration, offline: how much does a short calibration help a new wearer?

    cd ml
    python experiments/calibration.py                 # print the tables
    python experiments/calibration.py --results       # also write them into results.md
                                                      # (report.py rewrites results.md: run this after it)

Leave-one-participant-out with train.py's logistic regression on piezo1, piezo2 and the IMU.
For each held-out person:
1. Train on the other people (judged events only, as train.py does).
2. Calibration set: the real presses in the first N seconds of the held-out person's typing
   and mouse_click recordings (N s of each), plus the time-shifted negatives made from those presses.
3. Threshold = the one with the best balanced accuracy on the calibration set
   (ties: the one closest to 0.5).
4. Score every other judged event of that person (later typing / mouse_click, captcha, drag,
   touchpad, all attack segments) with 0.5 and with the calibrated threshold.
The calibration set never contains attack data, and its events are never scored.
Nothing here changes features.py, train.py, live.py or model.joblib.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ML = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ML))
from features import build  # noqa: E402
from train import MODELS, sensor_sets  # noqa: E402

CHANNELS = ["piezo1", "piezo2", "imu"]
CAL_SEGMENTS = ["typing", "mouse_click"]
NS = [30, 60, 120]
ATTACKS = ["attack_bot_rest", "attack_bot_mimic", "attack_bot_mouse", "attack_no_wearer"]
SECTION = "## Per-wearer threshold calibration"


def source_times(table):
    """Time of the real press each row comes from. A time-shifted negative directly follows its press
    in build()'s table (features.segment_features); when the press itself had no features, the
    negative stands alone and its own time is used. Returns (times, negatives that stood alone)."""
    src, alone = table["t_ns"].to_numpy(float).copy(), 0
    shifted, take, part = table["shifted"].to_numpy(), table["take"].to_numpy(), table["participant"].to_numpy()
    for i in np.flatnonzero(shifted == 1):
        prev = i - 1
        if (prev >= 0 and shifted[prev] == 0 and take[prev] == take[i] and part[prev] == part[i]
                and 0.5e9 <= abs(src[i] - src[prev]) <= 3e9):
            src[i] = src[prev]
        else:
            alone += 1
    return src, alone


def take_starts(data, participant):
    """First sample time of the first take of each calibration segment, by recording time."""
    starts = {}
    takes = sorted((data / participant).glob("*/meta.json"), key=lambda p: json.loads(p.read_text())["recorded_at"])
    for meta in takes:
        segment = json.loads(meta.read_text())["segment"]
        if segment in CAL_SEGMENTS and segment not in starts:
            t = pd.read_csv(meta.parent / "signals.csv", usecols=["t_ns"], nrows=1)["t_ns"]
            if len(t):
                starts[segment] = (meta.parent.name, float(t.iloc[0]))
    return starts


def best_threshold(p, y):
    """Threshold with the highest balanced accuracy on (p, y); ties go to the one closest to 0.5."""
    u = np.unique(p)
    cands = np.r_[u[0] - 1e-9, (u[:-1] + u[1:]) / 2, u[-1] + 1e-9]
    bal = [((p[y == 1] >= c).mean() + (p[y == 0] < c).mean()) / 2 for c in cands]
    best = np.isclose(bal, max(bal))
    return float(cands[best][np.argmin(np.abs(cands[best] - 0.5))]), float(max(bal))


def rate(accepted):
    return (accepted.mean() if len(accepted) else np.nan), int(accepted.sum()), len(accepted)


def fmt(r):
    share, k, n = r
    return "–" if not n else f"{share:.0%} ({k}/{n})"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=ML / "data")
    ap.add_argument("--results", action="store_true", help="write the section into ml/results.md (replaces an older one)")
    args = ap.parse_args()

    table, info = build(args.data, active=CHANNELS)
    table["label"] = table["label"].astype(int)
    cols = sensor_sets(info["feature_groups"])["all"]
    table["src_ns"], alone = source_times(table)
    judged = table[table["judgeable"] == 1]
    people = sorted(judged["participant"].unique())
    if len(people) < 2:
        raise SystemExit("Need at least two participants for leave-one-participant-out.")

    rows = []  # (person, N, metric, fixed, calibrated)
    meta_lines = []
    for person in people:
        train = judged[judged["participant"] != person]
        model = MODELS["logreg"]().fit(train[cols].to_numpy(), train["label"].to_numpy())
        mine = judged[judged["participant"] == person].copy()
        mine["p"] = model.predict_proba(mine[cols].to_numpy())[:, 1]
        starts = take_starts(args.data, person)
        for n in NS:
            cal = np.zeros(len(mine), bool)
            for segment, (take, t0) in starts.items():
                cal |= ((mine["take"] == take) & (mine["src_ns"] < t0 + n * 1e9)).to_numpy()
            c = mine[cal]
            if not len(c) or c["label"].nunique() < 2:
                meta_lines.append(f"- {person}, N = {n} s: no usable calibration set, skipped.")
                continue
            thr, bal = best_threshold(c["p"].to_numpy(), c["label"].to_numpy())
            s = mine[~cal]
            meta_lines.append(f"- {person}, N = {n} s: threshold {thr:.3f} (balanced accuracy {bal:.0%} on "
                              f"{int(c['label'].sum())} presses + {int((c['label'] == 0).sum())} time-shifted negatives); "
                              f"scored {len(s)} events.")
            groups = {"real presses accepted": s[(s["label"] == 1)],
                      "time-shifted negatives accepted": s[s["shifted"] == 1]}
            groups.update({f"bot events accepted: {a}": s[s["segment"] == a] for a in ATTACKS})
            groups["bot events accepted: all attacks"] = s[s["segment"].str.startswith("attack")]
            for metric, g in groups.items():
                rows.append((person, n, metric, rate(g["p"] >= 0.5), rate(g["p"] >= thr)))

    res = pd.DataFrame(rows, columns=["person", "N", "metric", "fixed", "calibrated"])
    metrics = list(dict.fromkeys(res["metric"]))
    out = [SECTION, "",
           f"**Recorded data** (not synthetic): {len(people)} people ({', '.join(people)}), right forearm, "
           f"channels {', '.join(CHANNELS)}, logistic regression from `train.py`, leave-one-participant-out. "
           f"{len(judged)} judged events: {int(judged['label'].sum())} real presses, "
           f"{int((judged['shifted'] == 1).sum())} time-shifted negatives, "
           f"{int(judged['segment'].str.startswith('attack').sum())} bot events. "
           f"With {len(people)} people each model is trained on {len(people) - 1} "
           f"{'person' if len(people) == 2 else 'people'}.", "",
           f"Calibration: the real presses in the first N s of the held-out person's typing and of their mouse_click "
           f"(N s of each), plus the time-shifted negatives made from those presses. Threshold = best balanced accuracy "
           f"on that set. No attack data in calibration; calibration events are never scored. "
           f"Scored: every other judged event of the person (later typing / mouse_click, captcha, drag, touchpad, attacks). "
           f"Accepted = called human. Cells: share (accepted / events).", "",
           *meta_lines, ""]
    for person in people:
        for n in NS:
            r = res[(res["person"] == person) & (res["N"] == n)]
            if not len(r):
                continue
            out += [f"### {person} held out, N = {n} s", "", "| | fixed 0.5 | calibrated |", "|---|---|---|"]
            out += [f"| {m} | {fmt(f)} | {fmt(c)} |" for m, f, c in zip(r["metric"], r["fixed"], r["calibrated"])]
            out.append("")
    out += [f"### Average over {len(people)} people (mean of the per-person shares)", "",
            "| | " + " | ".join(f"N = {n} s: fixed | N = {n} s: calibrated" for n in NS) + " |",
            "|---|" + "---|---|" * len(NS)]
    avg = {}
    for m in metrics:
        cells = []
        for n in NS:
            r = res[(res["metric"] == m) & (res["N"] == n)]
            f = np.nanmean([x[0] for x in r["fixed"]]) if len(r) else np.nan
            c = np.nanmean([x[0] for x in r["calibrated"]]) if len(r) else np.nan
            avg[m, n] = f, c
            cells += ["–" if np.isnan(f) else f"{f:.0%}", "–" if np.isnan(c) else f"{c:.0%}"]
        out.append(f"| {m} | " + " | ".join(cells) + " |")
    out.append("")
    for n in NS:
        (rf, rc), (sf, sc), (bf, bc) = (avg.get((m, n), (np.nan, np.nan)) for m in
                                        ("real presses accepted", "time-shifted negatives accepted", "bot events accepted: all attacks"))
        out.append(f"- On average, N = {n} s: real presses accepted {rf:.0%} -> {rc:.0%}, time-shifted negatives "
                   f"{sf:.0%} -> {sc:.0%}, bot events {bf:.0%} -> {bc:.0%}"
                   + (" (**more bots accepted**)." if bc > bf else "."))
    out.append("")
    worse = []  # fewer real presses accepted, or more negatives / bots accepted
    for (person, metric), r in res.groupby(["person", "metric"], sort=False):
        bad = [f"{f[0]:.0%} -> {c[0]:.0%} (N = {n} s)" for n, f, c in zip(r["N"], r["fixed"], r["calibrated"])
               if f[2] and (c[0] < f[0] if metric.startswith("real") else c[0] > f[0])]
        if bad:
            worse.append(f"- {person}, {metric}: " + ", ".join(bad))
    out += ["**Where calibration makes things worse** (fewer real presses accepted, or more negatives / bots accepted):", ""]
    out += worse or ["- nowhere."]
    if alone:
        out += ["", f"- {alone} time-shifted negatives had no press row before them (press without features); "
                    "their own time was used to place them."]
    text = "\n".join(out) + "\n"
    print(text)

    if args.results:
        path = ML / "results.md"
        old = path.read_text(encoding="utf-8")
        old = re.sub(rf"\n*{re.escape(SECTION)}\n.*?(?=\n## |\Z)", "", old, flags=re.S)  # replace an older run
        path.write_text(old.rstrip("\n") + "\n\n" + text, encoding="utf-8")
        print(f"Wrote the section to {path}")


if __name__ == "__main__":
    main()
