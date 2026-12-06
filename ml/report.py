"""Build ml/results.md and ml/figures/ from the held-out predictions of train.py.

    python ml/train.py --data ml/data_sim && python ml/report.py
"""
import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from scipy.signal import butter, sosfiltfilt
from sklearn.metrics import roc_auc_score, roc_curve

from features import QUIET_MIN_S
from train import MODELS, WINDOW, session_verdicts

HERE = Path(__file__).parent
FIGURES = HERE / "figures"
MAIN = "p_hgb_all"  # model used for everything after the ROC and ablation sections
KEY_CONTEXT_S = 1.5  # value of the relay's --key-context-s shown in section 8
MAX_EVENTS = 30
MIN_SAMPLES = 2000  # features.build() skips takes with fewer samples
PIEZO_HP_HZ = 20  # piezo response: high-pass before the RMS
PRESS_MS = (-250, 100)  # piezo response: window around each click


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


def data_folder(info):
    """train.py's --data, relative to where train.py ran (usually ml/), else to ml/."""
    path = Path(info["data"])
    return path if path.is_dir() else HERE / path


def recorded_takes(folder):
    """Takes per participant, in recording order, as features.build() reads them; and the takes it skips."""
    used, skipped = {}, []
    for meta_path in sorted(folder.glob("*/*/meta.json")):
        meta = {**json.loads(meta_path.read_text()), "dir": meta_path.parent}
        n = meta.get("n_samples")
        if n is None:
            n = sum(1 for _ in open(meta_path.parent / "signals.csv")) - 1
        if n < MIN_SAMPLES:
            skipped.append(meta)
        else:
            used.setdefault(meta_path.parent.parent.name, []).append(meta)
    for takes in used.values():
        takes.sort(key=lambda m: m.get("recorded_at", ""))
    return used, skipped


def dataset_table(real, used):
    """Judged events per segment (rows) and participant (columns), then lost samples and CRC errors."""
    people = sorted(used)
    segments = list(dict.fromkeys(m["segment"] for p in people for m in used[p]))
    counts = real.groupby(["segment", "participant"]).size()
    rows = [[seg] + [int(counts.get((seg, p), 0)) for p in people] for seg in segments if seg in counts.index.get_level_values(0)]
    rows.append(["**all judged events**"] + [int(counts.xs(p, level=1).sum()) if p in counts.index.get_level_values(1) else 0
                                             for p in people])
    def total(p, key):
        values = [m.get(key) for m in used[p]]
        return "?" if any(v is None for v in values) else sum(values)
    rows.append(["lost samples"] + [total(p, "dropped_samples") for p in people])
    rows.append(["CRC errors"] + [total(p, "crc_errors") for p in people])
    rows.append(["takes used"] + [len(used[p]) for p in people])
    no_presses = [seg for seg in segments if seg not in counts.index.get_level_values(0)]
    return md_table(rows, ["segment"] + people), no_presses


def piezo_response(used, channels):
    """Per participant and piezo: median RMS of the high-passed signal in PRESS_MS around each real mouse
    click, divided by the RMS of the same channel over the rest recording. 1 = no response."""
    rows = []
    for person in sorted(used):
        rest = [m for m in used[person] if m["segment"] == "rest"]
        clicks = [m for m in used[person] if m["segment"] == "mouse_click"]
        if not rest or not clicks:
            continue
        fs = float(rest[0].get("rate_hz") or 1000.0)
        hp = butter(2, PIEZO_HP_HZ, btype="high", fs=fs, output="sos")
        a, b = int(-PRESS_MS[0] * fs / 1000), int(PRESS_MS[1] * fs / 1000)
        row, n_clicks = [person], 0
        for ch in channels:
            noise = np.sqrt(np.mean(np.concatenate(
                [sosfiltfilt(hp, pd.read_csv(m["dir"] / "signals.csv", usecols=[ch])[ch].to_numpy(float)) ** 2 for m in rest])))
            press_rms = []
            for m in clicks:
                s = pd.read_csv(m["dir"] / "signals.csv", usecols=["t_ns", ch])
                e = pd.read_csv(m["dir"] / "events.csv")
                x, t = sosfiltfilt(hp, s[ch].to_numpy(float)), s["t_ns"].to_numpy()
                idx = np.searchsorted(t, e[(e["kind"] == "click_down") & (e["injected"] == 0)]["t_ns"].to_numpy())
                idx = idx[(idx >= a) & (idx < len(x) - b)]
                press_rms += [np.sqrt(np.mean(x[i - a:i + b] ** 2)) for i in idx]
            n_clicks = len(press_rms)
            row.append(f"{np.median(press_rms) / noise:.1f}x" if press_rms else "n/a")
        rows.append(row + [n_clicks])
    return rows


def baseline_rows(events, methods):
    """Section 9's table: share bound per segment, then all human and all attack segments."""
    rows = [[segment, "human" if sub["label"].iloc[0] else "bot", len(sub)] + [pct(m[sub.index].mean()) for m in methods.values()]
            for segment, sub in events.groupby("segment")]
    for truth, label in (("all human segments", 1), ("all attack segments", 0)):
        sub = events[events["label"] == label]
        rows.append([f"**{truth}**", "human" if label else "bot", len(sub)]
                    + [pct(m[sub.index].mean()) if len(sub) else "n/a" for m in methods.values()])
    return rows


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
            f"- Active channels: {', '.join(info['channels'])}. Features: " + ", ".join(f"{g} ({len(c)} features)" for g, c in info["feature_groups"].items()),
            "- Features: body signals around each event only. The injected flag, key timing, key codes and "
            "segment names are never model inputs.",
            f"- Band on the **{info['hand']}** hand. Keys of the other hand are **not judgeable**: they are left out "
            "of training, of every score below and of the session verdict. "
            f"Not judgeable: {len(unjudged)} of {len(recorded)} recorded events ({pct(len(unjudged) / len(recorded))}); "
            f"among human key presses {int((human_keys['judgeable'] == 0).sum())} of {len(human_keys)} "
            f"({pct((human_keys['judgeable'] == 0).mean()) if len(human_keys) else 'n/a'}). "
            "The hand comes from the key code (QWERTY). Space is not judgeable (either thumb); clicks are judged.",
            f"- Judged events: {int((real['label'] == 1).sum())} human, {len(attacks)} from attack segments, "
            f"{int((df['shifted'] == 1).sum())} time-shifted negatives.",
            f"- Time-shifted negatives: a shift landing within 250 ms of another real press is rejected and redrawn. "
            f"Rejected draws: {info['shift_draws_rejected']}. Human events left without a negative after 10 draws: "
            f"{info['events_without_negative']}.",
            "- Decision threshold everywhere: probability ≥ 0.5 = human.",
            f"- scikit-learn {info['sklearn_version']} (the version train.py fitted the models with)."
            if "sklearn_version" in info else
            f"- scikit-learn {sklearn.__version__} (version at report time; this model.joblib does not record it).", ""]

    # Dataset per participant
    folder = data_folder(info)
    if folder.is_dir() and not info["synthetic"]:
        used, skipped = recorded_takes(folder)
        table, no_presses = dataset_table(real, used)
        out += ["## Dataset per participant", "",
                "Judged events per segment: recorded presses (keys of the band hand and clicks) that have features "
                "and a held-out score, as in sections 1-9. Lost samples: gaps in the band's sequence counter. "
                "CRC errors: band frames with a bad CRC (or unreadable lines, for a band in text mode), dropped by the recorder. Both summed over the takes used.", "",
                table, ""]
        if no_presses:
            out += [f"- No judged presses in: {', '.join(no_presses)} (no presses, or only cursor and scroll events).", ""]
        for m in skipped:
            out += [f"- Skipped take `{m['dir'].parent.name}/{m['dir'].name}` ({m['segment']}): no signal"
                    + (f", band error: {m['band_error']}" if m.get("band_error") else "")
                    + ". Not used anywhere in this report.", ""]
        piezos = [c for c in info["channels"] if c.startswith("piezo")]
        rows = piezo_response(used, piezos)
        if rows:
            out += ["### Piezo response on mouse clicks", "",
                    f"Median RMS of the {PIEZO_HP_HZ} Hz high-passed piezo from {-PRESS_MS[0]} ms before to {PRESS_MS[1]} ms "
                    "after each real mouse click, divided by the RMS of the same channel over that person's rest recording. "
                    "1x = no rise above rest noise.", "",
                    md_table(rows, ["participant"] + piezos + ["clicks"]), "",
                    "- The rest recording is the person's own noise floor: if they moved during rest, the noise is higher "
                    "and the ratio lower.", ""]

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
    rows = []
    for person, sub in df.groupby("participant"):
        vs_attacks, vs_shifted = sub[sub["shifted"] == 0], sub[(sub["label"] == 1) | (sub["shifted"] == 1)]
        rows.append([person, int(((sub["label"] == 1) & (sub["shifted"] == 0)).sum()), int((vs_attacks["label"] == 0).sum()),
                     int((sub["shifted"] == 1).sum())]
                    + [auc(part, f"p_{model}_all") for model in MODELS for part in (sub, vs_attacks, vs_shifted)])
    out += ["### AUC per held-out participant", "",
            "Each row: the models trained on the other participants, scored on this one.", "",
            md_table(rows, ["held out", "human events", "attack events", "time-shifted negatives"]
                     + [f"{model}: {neg}" for model in MODELS for neg in ("all negatives", "vs attacks", "vs time-shifted")]), ""]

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
    rule = {"unjudged_window": info["unjudged_window"], "unjudged_max_share": info["unjudged_max_share"]}
    sessions = {key: sub for key, sub in recorded.groupby(["segment", "label"])}
    # Constructed attack: the bot of attack_bot_rest presses only keys that cannot be judged.
    dodge = recorded[(recorded["segment"] == "attack_bot_rest") & (recorded["judgeable"] == 0)]
    if len(dodge):
        sessions[("bot presses only unjudgeable keys (constructed)", 0)] = dodge
    states, plain_names, gated_names = ["alive", "checking", "no_pulse"], ["OM", "BOT", "NEVERIFICAT"],         ["OM", "BOT", "NEVERIFICAT", "SE_VERIFICA", "FARA_PULS"]
    event_rows, plain_rows, gated_rows = [], [], []
    for (segment, label), sub in sessions.items():
        plain, gated = [], []
        for _, take in sub.sort_values("t_ns").groupby(["participant", "take"]):
            args = (take[MAIN].to_numpy(), take["judgeable"].to_numpy())
            plain += session_verdicts(*args, **rule)[WINDOW - 1:]
            gated += session_verdicts(*args, wearer=take["wearer"].to_numpy(), **rule)[WINDOW - 1:]
        plain = pd.Series(plain, dtype=object).value_counts(normalize=True)
        gated = pd.Series(gated, dtype=object).value_counts(normalize=True)
        judged = sub[sub["judgeable"] == 1]
        truth = "human" if label else "bot"
        event_rows.append([segment, truth, len(sub), len(judged),
                           pct((judged[MAIN] < 0.5).mean()) if len(judged) else "n/a"]
                          + [pct((sub["wearer"] == state).mean()) for state in states])
        plain_rows.append([segment, truth] + [pct(plain.get(v, 0.0)) for v in plain_names])
        gated_rows.append([segment, truth] + [pct(gated.get(v, 0.0)) for v in gated_names])
    shifted = df[df["shifted"] == 1]
    out += ["## 6. Rejection per attack and session verdict", "",
            md_table(event_rows, ["segment", "truth", "events", "judged events", "judged events rejected",
                                  "wearer alive", "wearer checking", "wearer no pulse"]), "",
            "Session verdict **without** the pulse gate:", "",
            md_table(plain_rows, ["segment", "truth"] + plain_names), "",
            "Session verdict **with** the pulse gate:", "",
            md_table(gated_rows, ["segment", "truth"] + gated_names), "",
            f"- Session score = share of human events among the last {WINDOW} judged events; OM if score ≥ 0.5, else BOT.",
            f"- NEVERIFICAT, never OM: more than {100 * info['unjudged_max_share']:g} % of the last "
            f"{info['unjudged_window']} events are not judgeable (or nothing was judged yet).",
            f"- Pulse gate (session state, strictly causal). A valid pulse = at least {info['pulse_min_intervals']} regular "
            f"beat-to-beat intervals from low-motion moments within the previous {info['pulse_window_s']:g} s. "
            f"FARA_PULS only when {info['alive_memory_s']:g} s of quiet, measurable time (no motion in the previous "
            f"{QUIET_MIN_S:g} s) have added up without a valid pulse. Until then: SE_VERIFICA before the first valid pulse, "
            "alive after it. "
            "Time in which motion hides the pulse does not count. These parameters are placeholders to tune on real signal.",
            "- Each segment is scored on its own and starts with no pulse history, so every segment begins in SE_VERIFICA.",
            f"- Verdict shares are over all events after the first {WINDOW - 1} of each segment.",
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

    # 8. Keys in the relay, where the key code is not known and every key gets the model's score
    key_rows = []
    for segment, sub in recorded[recorded["p_every_event"].notna()].groupby("segment"):
        off = with_rule = keys = 0
        for _, take in sub.sort_values("t_ns").groupby(["participant", "take"]):
            human = take["p_every_event"].to_numpy() >= 0.5
            t = take["t_ns"].to_numpy()
            last_human = np.maximum.accumulate(np.where(human, t, -np.inf))  # last press the model called human
            before = np.concatenate([[-np.inf], last_human[:-1]])
            is_key = (take["kind"] == "key").to_numpy()
            keys += is_key.sum()
            off += (human & is_key).sum()
            with_rule += ((human | (t - before <= KEY_CONTEXT_S * 1e9)) & is_key).sum()
        if keys:
            key_rows.append([segment, "human" if sub["label"].iloc[0] else "bot", keys, pct(off / keys), pct(with_rule / keys)])
    out += ["## 8. Keys in the relay: no key code, every key is scored", "",
            "The relay (`--judge model`) gets a key class, not the key, so keys of the hand without the band and "
            "space cannot be set aside as in sections 1-7. Share of key presses that come out `bound`:", "",
            md_table(key_rows, ["segment", "truth", "key presses", "bound, rule off (default)",
                                f"bound, --key-context-s {KEY_CONTEXT_S:g}"]), "",
            f"- Rule (`--key-context-s`, off by default): a key press the model does not call human is still `bound` "
            f"if the model called a press human in the {KEY_CONTEXT_S:g} s before it.",
            "- **Risk with the rule on: a USB robot passes if it types while the wearer is typing too.** "
            "The attack segments here have no wearer typing at the same time, so this table does not measure that risk.",
            "- The verifier's exam policy needs at least 80 % of inputs `human`.", ""]

    # 9. Baseline: the team's rule against the two models, on the same held-out events
    methods = {"team rule": real["rule_bound"] == 1, "logreg": real["p_logreg_all"] >= 0.5, "hgb": real[MAIN] >= 0.5}
    header = ["segment", "truth", "presses", "bound: team rule", "bound: logreg", "bound: hgb"]
    out += ["## 9. Baseline: the team's rule against the models", "",
            "Share of presses (clicks and keys) that come out `bound`. High is good on human segments, low is good on attack segments. "
            "Same events for all three: the judged, recorded presses of the held-out participant.", "",
            md_table(baseline_rows(real, methods), header), "",
            "- Team rule: `packages/app/perplex_app/judge.py`, imported unchanged and fed each recording as a live stream "
            "(`ml/baseline.py`). Bound = on any wired piezo, activity above median + 3 MAD of the quiet baseline starts "
            "20-300 ms before the press. Their defaults, 1 kHz.",
            "- The rule needs no training. The models are trained on the other participants.",
            "- Models: bound = probability >= 0.5, all sensors.", ""]
    for person, events in real.groupby("participant"):
        out += [f"### 9. {person} held out", "", md_table(baseline_rows(events, methods), header), ""]
    if info["synthetic"]:
        out += ["**On this synthetic data the comparison says nothing about the rule.** `sim_data.py` puts the piezo signal "
                "at the moment of impact, not 20-300 ms before it, so the rule has nothing to find in the window it looks at. "
                "The table only shows that the comparison runs.", ""]

    (HERE / "results.md").write_text("\n".join(out), encoding="utf-8")
    plt.close("all")
    print(f"Wrote {HERE / 'results.md'} and {len(list(FIGURES.glob('*.png')))} figures in {FIGURES}")


if __name__ == "__main__":
    main()
