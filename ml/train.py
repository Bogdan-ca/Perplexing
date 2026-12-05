"""Train the human-vs-bot event model and evaluate it leave-one-participant-out.

    python ml/train.py --data ml/data_sim     # synthetic participants
    python ml/train.py --data ml/data         # recorded participants

Writes ml/model.joblib (models fitted on all data) and ml/predictions.csv
(held-out probabilities for every event; report.py reads it).
"""
import argparse
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from features import PULSE_DEFAULTS, build

HERE = Path(__file__).parent
MODELS = {
    "logreg": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "hgb": lambda: HistGradientBoostingClassifier(max_iter=200, learning_rate=0.1, random_state=0),
}
WINDOW = 10  # events in the session score


def sensor_sets(feature_groups):
    """Ablation sets from the sensor groups found in the data: each body sensor alone,
    all body sensors together, then "all" (with the IMU when there is one)."""
    body = [g for g in feature_groups if g != "imu"]
    sets = {g: [g] for g in body}
    if len(body) > 1 and "imu" in feature_groups:
        sets["+".join(body)] = body
    sets["all"] = list(feature_groups)
    return {name: [c for g in groups for c in feature_groups[g]] for name, groups in sets.items()}


def session_verdicts(p_human, alive=None, window=WINDOW):
    """Score = share of human events among the last `window`. With `alive` (the pulse gate,
    a session state), no live wearer gives FARA_PULS whatever the score."""
    votes = (np.asarray(p_human) >= 0.5).astype(float)
    out = []
    for i in range(len(votes)):
        score = votes[max(0, i - window + 1):i + 1].mean()
        gated = alive is not None and not alive[i]
        out.append((score, "FARA_PULS" if gated else "OM" if score >= 0.5 else "BOT"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=HERE / "data")
    ap.add_argument("--hand", choices=["right", "left"], default="right", help="hand that wears the band")
    ap.add_argument("--alive-memory-s", type=float, default=PULSE_DEFAULTS["alive_memory_s"],
                    help="wearer is alive if a valid pulse was seen in the last N seconds")
    ap.add_argument("--pulse-window-s", type=float, default=PULSE_DEFAULTS["pulse_window_s"],
                    help="window in which a pulse is searched")
    ap.add_argument("--pulse-min-intervals", type=int, default=PULSE_DEFAULTS["pulse_min_intervals"],
                    help="clean beat-to-beat intervals needed for a valid pulse")
    args = ap.parse_args()

    table, info = build(args.data, hand=args.hand, alive_memory_s=args.alive_memory_s,
                        pulse_window_s=args.pulse_window_s, pulse_min_intervals=args.pulse_min_intervals)
    table["label"] = table["label"].astype(int)
    participants = sorted(table["participant"].unique())
    sets = sensor_sets(info["feature_groups"])
    judged = (table["judgeable"] == 1).to_numpy()  # keys of the hand without the band are not judged
    print(f"{len(table)} events ({(~judged).sum()} not judgeable), {len(participants)} participants, "
          + ("SYNTHETIC data" if info["synthetic"] else "recorded data"))
    print(f"Sensors: { {g: len(c) for g, c in info['feature_groups'].items()} } features per group")

    # Each fold holds out one participant. With a single participant: hold out the last 30 % of each take.
    if len(participants) > 1:
        evaluation = "leave-one-participant-out"
        folds = [(table["participant"] == p).to_numpy() for p in participants]
    else:
        evaluation = "single participant, last 30 % of each take held out (NOT leave-one-participant-out)"
        folds = [(table.groupby(["take", "shifted"])["t_ns"].rank(pct=True) > 0.7).to_numpy()]
    print(f"Evaluation: {evaluation}")

    y = table["label"].to_numpy()
    for model_name, make in MODELS.items():
        for set_name, cols in sets.items():
            X = table[cols].to_numpy()
            p = np.full(len(table), np.nan)
            for test in folds:
                p[test & judged] = make().fit(X[~test & judged], y[~test & judged]).predict_proba(X[test & judged])[:, 1]
            table[f"p_{model_name}_{set_name}"] = p
            done = ~np.isnan(p)
            print(f"  {model_name:7s} {set_name:11s} AUC {roc_auc_score(y[done], p[done]):.3f}")

    table.to_csv(HERE / "predictions.csv", index=False)
    joblib.dump({
        **info,
        "models": {name: make().fit(table.loc[judged, sets["all"]].to_numpy(), y[judged]) for name, make in MODELS.items()},
        "features": sets["all"], "sensor_sets": sets, "data": str(args.data),
        "evaluation": evaluation, "participants": participants,
    }, HERE / "model.joblib")
    print("Saved model.joblib and predictions.csv")


if __name__ == "__main__":
    main()
