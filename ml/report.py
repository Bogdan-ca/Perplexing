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

from train import MODELS, WINDOW, session_verdicts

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
    for _, take in df.sort_values("t_ns").groupby(["participant", "take"]):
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
    everything = pd.read_csv(HERE / "predictions.csv")
    recorded = everything[everything["shifted"] == 0]
    unjudged = recorded[recorded["judgeable"] == 0]
    df = everything[(everything["judgeable"] == 1) & everything[MAIN].notna()]
    real = df[df["shifted"] == 0]  # judged recorded events: human segments and attack segments
    attacks = real[real["label"] == 0]
    out = []

    if info["synthetic"]:
        out += ["# ⚠️ SYNTHETIC DATA — NOT MEASUREMENTS — DO NOT USE IN THE PAPER", "",
                "**Every number and figure below comes from simulated signals** (`sim_data.py` or the live "
                "simulator). They only show that the pipeline runs end to end. They say nothing about how the "
                "real band behaves.", ""]
    else:
        out += ["# Results on recorded data", ""]
    human_keys = recorded[(recorded["label"] == 1) & (recorded["kind"] == "key")]
    out += [f"- Data: `{info['data']}`, participants: {', '.join(info['participants'])}",
            f"- Evaluation: {info['evaluation']}. All numbers are on held-out events.",
            "- Sensors found in the data: " + ", ".join(f"{g} ({len(c)} features)" for g, c in info["feature_groups"].items()),
            "- Features: body signals around each event only. The injected flag, key timing, key codes and "
            "segment names are never model inputs.",
            f"- Band on the **{info['hand']}** hand. Keys of the other hand are **not judgeable**: they are left out "
            "of training, of every score below and of the session verdict. "
            f"Not judgeable: {len(unjudged)} of {len(recorded)} recorded events ({pct(len(unjudged) / len(recorded))}); "
            f"among human key presses {int((human_keys['judgeable'] == 0).sum())} of {len(human_keys)} "
            f"({pct((human_keys['judgeable'] == 0).mean()) if len(human_keys) else 'n/a'}). "
            "The hand comes from the key code (QWERTY); space and clicks count as the band hand.",
            f"- Judged events: {int((real['label'] == 1).sum())} human, {len(attacks)} from attack segments, "
            f"{int((df['shifted'] == 1).sum())} time-shifted negatives.",
            f"- Time-shifted negatives: a shift landing within 250 ms of another real press is rejected and redrawn. "
            f"Rejected draws: {info['shift_draws_rejected']}. Human events left without a negative after 10 draws: "
            f"{info['events_without_negative']}.",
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

    # 2. Sensor ablation, on the sensor groups that exist in the data
    rows, bars = [], {}
    for set_name in info["sensor_sets"]:
        row = [set_name]
        for model in MODELS:
            col = f"p_{model}_{set_name}"
            row += [auc(df, col), pct(((df[col] >= 0.5) == df["label"]).mean())]
        bars[set_name] = float(roc_auc_score(df["label"], df[f"p_hgb_{set_name}"]))
        rows.append(row)
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.bar(list(bars), list(bars.values()))
    ax.set(ylabel="AUC (hgb)", ylim=(0.5, 1), title="Sensor ablation")
    fig.savefig(FIGURES / "ablation.png", dpi=130, bbox_inches="tight")
    out += ["## 2. Sensor ablation", "", "![Ablation](figures/ablation.png)", "",
            md_table(rows, ["sensors", "logreg AUC", "logreg accuracy", "hgb AUC", "hgb accuracy"]), "",
            "The pulse is not an event feature. It is a session state; see section 6.", ""]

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

    # 4. All judged keys vs index finger of the band hand
    keys = real[real["input_type"] == "keyboard"]
    bot_keys = attacks[attacks["kind"] == "key"]
    rows = [[name, len(sub), pct((sub[MAIN] >= 0.5).mean()), auc(pd.concat([sub, bot_keys]))]
            for name, sub in [("all judged keys", keys), ("index finger keys", keys[keys["index_finger"] == 1]),
                              ("other band-hand keys", keys[keys["index_finger"] == 0])] if len(sub)]
    out += ["## 4. Keyboard: all judged keys vs index finger of the band hand", "",
            md_table(rows, ["keys", "human events", "accepted as human", "AUC vs bot keys"]), "",
            "The finger is estimated from the key code. It is used for reporting only.", ""]

    # 5. Lead time
    index = real[(real["label"] == 1) & (real["index_finger"] == 1)]
    lead = index["onset_ms"].dropna()
    fig, ax = plt.subplots(figsize=(6, 3.5))
    for input_type, sub in index.groupby("input_type"):
        ax.hist(sub["onset_ms"].dropna(), bins=np.arange(-250, 105, 10), alpha=0.6, label=input_type)
    ax.axvline(0, color="gray", linestyle="--")
    ax.set(xlabel="onset relative to the press (ms)", ylabel="events", title="Lead time")
    ax.legend()
    fig.savefig(FIGURES / "lead_time.png", dpi=130, bbox_inches="tight")
    out += ["## 5. Lead time: when the finger signal starts relative to the press", "",
            "![Lead time](figures/lead_time.png)", ""]
    if len(lead):
        q1, med, q3 = np.percentile(lead, [25, 50, 75])
        out += [f"- Index finger events with a detected onset: {len(lead)} of {len(index)} ({pct(len(lead) / len(index))})",
                f"- Median onset {med:.0f} ms, IQR {q1:.0f} to {q3:.0f} ms (negative = before the press); "
                f"{pct((lead < 0).mean())} start before the press.",
                "- Measured on the first flex/fsr channel. Onset = the last moment the signal is below 10 % of its "
                "rise. This threshold reads later than the true start of the movement, so the lead is underestimated.", ""]
    else:
        out += ["No onset detected (no flex/fsr channel, or no signal).", ""]

    # 6. Attacks and session verdict, without and with the pulse gate
    rows = []
    for (segment, label), sub in real.groupby(["segment", "label"]):
        plain, gated = [], []
        for _, take in sub.sort_values("t_ns").groupby(["participant", "take"]):
            plain += [v for _, v in session_verdicts(take[MAIN])][WINDOW - 1:]
            gated += [v for _, v in session_verdicts(take[MAIN], take["wearer_alive"].to_numpy())][WINDOW - 1:]
        plain = pd.Series(plain, dtype=object).value_counts(normalize=True)
        gated = pd.Series(gated, dtype=object).value_counts(normalize=True)
        rows.append([segment, "human" if label else "bot", len(sub), pct((sub[MAIN] < 0.5).mean()),
                     pct(sub["wearer_alive"].mean()), pct(plain.get("OM", 0.0)), pct(plain.get("BOT", 0.0)),
                     pct(gated.get("OM", 0.0)), pct(gated.get("BOT", 0.0)), pct(gated.get("FARA_PULS", 0.0))])
    shifted = df[df["shifted"] == 1]
    out += ["## 6. Rejection per attack and session verdict", "",
            md_table(rows, ["segment", "truth", "events", "events rejected", "wearer alive", "no gate: OM",
                            "no gate: BOT", "gate: OM", "gate: BOT", "gate: FARA_PULS"]), "",
            f"- Session score = share of human events among the last {WINDOW} judged events; OM if score ≥ 0.5, else BOT.",
            f"- Pulse gate (session state): the wearer is alive if a valid pulse was seen at least once in the last "
            f"{info['alive_memory_s']:g} s. A valid pulse = at least {info['pulse_min_intervals']} regular beat-to-beat "
            f"intervals from low-motion moments within {info['pulse_window_s']:g} s. Not alive → FARA_PULS. "
            "These parameters are placeholders to tune on real signal.",
            "- Each segment is scored on its own, so \"the last 60 s\" never reaches back into the previous segment.",
            f"- Verdict shares are over all judged events after the first {WINDOW - 1} of each segment.",
            f"- Time-shifted human events (replay with wrong timing): {pct((shifted[MAIN] < 0.5).mean())} rejected "
            f"({len(shifted)} events).", ""]

    # 7. Events needed
    fig, ax = plt.subplots(figsize=(7, 4))
    n_all = events_needed(real, "all judged events", ax)
    n_index = events_needed(real[(real["input_type"] != "keyboard") | (real["index_finger"] == 1)],
                            "keyboard: index finger keys only", ax)
    ax.axhline(0.95, color="gray", linestyle=":")
    ax.set(xlabel="events in the vote", ylabel="share of correct verdicts", title="Events needed for a verdict")
    ax.legend(fontsize=8)
    fig.savefig(FIGURES / "events_needed.png", dpi=130, bbox_inches="tight")
    out += ["## 7. How many events for a correct verdict in 95 % of cases", "",
            "![Events needed](figures/events_needed.png)", "",
            "Majority vote over N consecutive judged events of one segment, without the pulse gate. "
            "\"Correct\" = OM on human segments and BOT on attack segments, both at least 95 %.", "",
            f"- All judged events: **{n_all}**",
            f"- Counting only index finger keys on the keyboard: **{n_index}**", ""]

    (HERE / "results.md").write_text("\n".join(out), encoding="utf-8")
    plt.close("all")
    print(f"Wrote {HERE / 'results.md'} and {len(list(FIGURES.glob('*.png')))} figures in {FIGURES}")


if __name__ == "__main__":
    main()
