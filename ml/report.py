"""Build ml/results.md and ml/figures/ from the held-out predictions of train.py.

    python ml/train.py --data ml/data_sim && python ml/report.py
"""
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve

from train import MODELS, SENSOR_SETS, WINDOW, session_verdicts

HERE = Path(__file__).parent
FIGURES = HERE / "figures"
MAIN = "p_hgb_all"  # model used for everything after the ROC and ablation sections
MAX_EVENTS = 30


def md_table(rows, header):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def auc(df, col=MAIN):
    if df["label"].nunique() < 2:
        return "n/a"
    return f"{roc_auc_score(df['label'], df[col]):.3f}"


def pct(x):
    return "n/a" if np.isnan(x) else f"{100 * x:.1f}%"


def majority_correct(df, n, col=MAIN):
    """Share of windows of n consecutive events whose majority vote matches the segment's truth."""
    hits = {1: [], 0: []}
    for (_, _), take in df.sort_values("t_ns").groupby(["participant", "take"]):
        votes = (take[col] >= 0.5).to_numpy(float)
        if len(votes) < n:
            continue
        share = np.convolve(votes, np.ones(n) / n, mode="valid")
        truth = int(take["label"].iloc[0])
        hits[truth] += list((share >= 0.5) == bool(truth))
    return np.mean(hits[1]) if hits[1] else np.nan, np.mean(hits[0]) if hits[0] else np.nan


def events_needed(df, name, ax):
    curve = np.array([majority_correct(df, n) for n in range(1, MAX_EVENTS + 1)])
    ax.plot(range(1, MAX_EVENTS + 1), curve[:, 0], label=f"human sessions ({name})")
    ax.plot(range(1, MAX_EVENTS + 1), curve[:, 1], linestyle="--", label=f"attack sessions ({name})")
    good = np.flatnonzero((curve >= 0.95).all(axis=1))
    return f"{good[0] + 1}" if len(good) else f"not reached within {MAX_EVENTS}"


def main():
    FIGURES.mkdir(exist_ok=True)
    info = joblib.load(HERE / "model.joblib")
    df = pd.read_csv(HERE / "predictions.csv")
    df = df[df[MAIN].notna()]
    real = df[df["shifted"] == 0]  # recorded events only: human segments and attack segments
    attacks = real[real["label"] == 0]
    out = []

    if info["synthetic"]:
        out += ["# ⚠️ SYNTHETIC DATA — NOT MEASUREMENTS — DO NOT USE IN THE PAPER", "",
                "**Every number and figure below comes from simulated signals** (`sim_data.py` or the live "
                "simulator). They only show that the pipeline runs end to end. They say nothing about how the "
                "real band behaves.", ""]
    else:
        out += ["# Results on recorded data", ""]
    out += [f"- Data: `{info['data']}`, participants: {', '.join(info['participants'])}",
            f"- Evaluation: {info['evaluation']}. All numbers are on held-out events.",
            "- Features: body signals around each event only (piezo, flex, IMU). The injected flag, key timing, "
            "key codes and segment names are never model inputs.",
            f"- Events: {int((real['label'] == 1).sum())} human, {len(attacks)} from attack segments, "
            f"{int((df['shifted'] == 1).sum())} time-shifted negatives.",
            "- Decision threshold everywhere: probability ≥ 0.5 = human.", ""]

    # 1. ROC per model
    fig, ax = plt.subplots(figsize=(5, 5))
    rows = []
    for model in MODELS:
        col = f"p_{model}_all"
        fpr, tpr, _ = roc_curve(df["label"], df[col])
        ax.plot(fpr, tpr, label=f"{model} (AUC {auc(df, col)})")
        rows.append([model, auc(df, col), auc(real, col), auc(df[(df["label"] == 1) | (df["shifted"] == 1)], col)])
    ax.plot([0, 1], [0, 1], color="gray", linewidth=0.5)
    ax.set(xlabel="false positive rate", ylabel="true positive rate", title="ROC, held-out events")
    ax.legend()
    fig.savefig(FIGURES / "roc.png", dpi=130, bbox_inches="tight")
    out += ["## 1. ROC per model", "", "![ROC](figures/roc.png)", "",
            md_table(rows, ["model", "AUC, all negatives", "AUC vs attack segments", "AUC vs time-shifted negatives"]), ""]

    # 2. Sensor ablation
    rows, bars = [], {}
    for sensor_set in SENSOR_SETS:
        row = [sensor_set]
        for model in MODELS:
            col = f"p_{model}_{sensor_set}"
            row += [auc(df, col), pct(((df[col] >= 0.5) == df["label"]).mean())]
        bars[sensor_set] = float(roc_auc_score(df["label"], df[f"p_hgb_{sensor_set}"]))
        rows.append(row)
    gated = df.assign(g=df[MAIN] * df["pulse_valid"])
    rows.append(["all + pulse gate", "", "", auc(gated, "g"), pct(((gated["g"] >= 0.5) == gated["label"]).mean())])
    bars["all + pulse"] = float(roc_auc_score(gated["label"], gated["g"]))
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.bar(list(bars), list(bars.values()))
    ax.set(ylabel="AUC (hgb)", ylim=(0.5, 1), title="Sensor ablation")
    fig.savefig(FIGURES / "ablation.png", dpi=130, bbox_inches="tight")
    out += ["## 2. Sensor ablation", "", "![Ablation](figures/ablation.png)", "",
            md_table(rows, ["sensors", "logreg AUC", "logreg accuracy", "hgb AUC", "hgb accuracy"]), "",
            "\"Pulse gate\" = an event counts as human only if a valid pulse was found in the previous 15 s.", ""]

    # 3. Per input type
    rows = []
    for input_type, kind in [("keyboard", "key"), ("click", "click"), ("touchpad", "click")]:
        human = real[real["input_type"] == input_type]
        if human.empty:
            continue
        shifted = df[(df["input_type"] == input_type) & (df["shifted"] == 1)]
        rows.append([input_type, len(human), pct((human[MAIN] >= 0.5).mean()),
                     auc(pd.concat([human, attacks[attacks["kind"] == kind]])),
                     auc(pd.concat([human, shifted]))])
    out += ["## 3. Per input type (hgb, all sensors)", "",
            md_table(rows, ["input", "human events", "human events accepted", "AUC vs bot events of the same kind",
                            "AUC vs own time-shifted events"]), ""]

    # 4. All keys vs right index finger only
    keys = real[real["input_type"] == "keyboard"]
    bot_keys = attacks[attacks["kind"] == "key"]
    rows = [[name, len(sub), pct((sub[MAIN] >= 0.5).mean()), auc(pd.concat([sub, bot_keys]))]
            for name, sub in [("all keys", keys), ("right index finger keys", keys[keys["right_index"] == 1]),
                              ("other keys", keys[keys["right_index"] == 0])] if len(sub)]
    out += ["## 4. Keyboard: all keys vs right index finger", "",
            md_table(rows, ["keys", "human events", "accepted as human", "AUC vs bot keys"]), "",
            "The finger is estimated from the key code (QWERTY: y u h j n m 6 7). It is used here for reporting "
            "only. The model was trained on all keys.", ""]

    # 5. Lead time
    index = real[(real["label"] == 1) & (real["right_index"] == 1)]
    lead = index["flex_onset_ms"].dropna()
    fig, ax = plt.subplots(figsize=(6, 3.5))
    for input_type, sub in index.groupby("input_type"):
        ax.hist(sub["flex_onset_ms"].dropna(), bins=np.arange(-250, 105, 10), alpha=0.6, label=input_type)
    ax.axvline(0, color="gray", linestyle="--")
    ax.set(xlabel="flex onset relative to the press (ms)", ylabel="events", title="Lead time")
    ax.legend()
    fig.savefig(FIGURES / "lead_time.png", dpi=130, bbox_inches="tight")
    out += ["## 5. Lead time: when the flex starts relative to the press", "", "![Lead time](figures/lead_time.png)", ""]
    if len(lead):
        q1, med, q3 = np.percentile(lead, [25, 50, 75])
        out += [f"- Right index finger events with a detected flex onset: {len(lead)} of {len(index)} ({pct(len(lead) / len(index))})",
                f"- Median onset {med:.0f} ms, IQR {q1:.0f} to {q3:.0f} ms (negative = before the press); "
                f"{pct((lead < 0).mean())} start before the press.",
                "- Onset = the last moment the flex is below 10 % of its rise. This threshold reads later than "
                "the true start of the movement, so the lead is underestimated.", ""]
    else:
        out += ["No flex onset detected.", ""]

    # 6. Attacks and session verdict
    rows = []
    for (segment, label), sub in real.groupby(["segment", "label"]):
        verdicts = []
        for _, take in sub.sort_values("t_ns").groupby(["participant", "take"]):
            verdicts += [v for _, v in session_verdicts(take[MAIN], take["pulse_valid"].to_numpy())][WINDOW - 1:]
        share = pd.Series(verdicts).value_counts(normalize=True) if verdicts else pd.Series(dtype=float)
        rows.append([segment, "human" if label else "bot", len(sub), pct((sub[MAIN] < 0.5).mean()),
                     pct(sub["pulse_valid"].mean())] + [pct(share.get(v, 0.0)) for v in ("OM", "BOT", "FARA_PULS")])
    shifted = df[df["shifted"] == 1]
    out += ["## 6. Rejection per attack and session verdict", "",
            md_table(rows, ["segment", "truth", "events", "events rejected", "events with valid pulse",
                            "verdict OM", "verdict BOT", "verdict FARA_PULS"]), "",
            f"- Session score = share of human events among the last {WINDOW}. Verdict: FARA_PULS if no valid pulse "
            "in the last 15 s, otherwise OM if score ≥ 0.5, else BOT. Verdict shares are over all events after "
            f"the first {WINDOW - 1} of each segment.",
            f"- Time-shifted human events (replay with wrong timing): {pct((shifted[MAIN] < 0.5).mean())} rejected "
            f"({len(shifted)} events).", ""]

    # 7. Events needed
    fig, ax = plt.subplots(figsize=(7, 4))
    n_all = events_needed(real, "all events", ax)
    n_index = events_needed(real[(real["input_type"] != "keyboard") | (real["right_index"] == 1)],
                            "keyboard: right index keys only", ax)
    ax.axhline(0.95, color="gray", linestyle=":")
    ax.set(xlabel="events in the vote", ylabel="share of correct verdicts", title="Events needed for a verdict")
    ax.legend(fontsize=8)
    fig.savefig(FIGURES / "events_needed.png", dpi=130, bbox_inches="tight")
    out += ["## 7. How many events for a correct verdict in 95 % of cases", "",
            "![Events needed](figures/events_needed.png)", "",
            "Majority vote over N consecutive events of one segment, without the pulse gate. "
            "\"Correct\" = OM on human segments and BOT on attack segments, both at least 95 %.", "",
            f"- All events: **{n_all}**",
            f"- Counting only right index finger keys on the keyboard: **{n_index}**", ""]

    (HERE / "results.md").write_text("\n".join(out), encoding="utf-8")
    plt.close("all")
    print(f"Wrote {HERE / 'results.md'} and {len(list(FIGURES.glob('*.png')))} figures in {FIGURES}")


if __name__ == "__main__":
    main()
