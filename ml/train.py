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

from features import FEATURE_GROUPS, build

HERE = Path(__file__).parent
SENSOR_SETS = {  # ablation: which sensors the model may see
    "piezo": ["piezo"],
    "flex": ["flex"],
    "piezo+flex": ["piezo", "flex"],
    "all": ["piezo", "flex", "imu"],
}
MODELS = {
    "logreg": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "hgb": lambda: HistGradientBoostingClassifier(max_iter=200, learning_rate=0.1, random_state=0),
}
WINDOW = 10  # events in the session score


def columns(sensor_set):
    return [c for group in SENSOR_SETS[sensor_set] for c in FEATURE_GROUPS[group]]


def session_verdicts(p_human, pulse_valid, window=WINDOW):
    """Score = share of human events among the last `window`; the pulse gate comes first."""
    votes = (np.asarray(p_human) >= 0.5).astype(float)
    out = []
    for i in range(len(votes)):
        score = votes[max(0, i - window + 1):i + 1].mean()
        verdict = "FARA_PULS" if not pulse_valid[i] else "OM" if score >= 0.5 else "BOT"
        out.append((score, verdict))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=HERE / "data")
    args = ap.parse_args()

    table, synthetic = build(args.data)
    table["label"] = table["label"].astype(int)
    participants = sorted(table["participant"].unique())
    print(f"{len(table)} events, {len(participants)} participants, " + ("SYNTHETIC data" if synthetic else "recorded data"))

    # Each fold holds out one participant. With a single participant: hold out the last 30 % of each take.
    if len(participants) > 1:
        evaluation = "leave-one-participant-out"
        folds = [table["participant"] == p for p in participants]
    else:
        evaluation = "single participant, last 30 % of each take held out (NOT leave-one-participant-out)"
        rank = table.groupby(["take", "shifted"])["t_ns"].rank(pct=True)
        folds = [rank > 0.7]
    print(f"Evaluation: {evaluation}")

    y = table["label"].to_numpy()
    for model_name, make in MODELS.items():
        for sensor_set in SENSOR_SETS:
            X = table[columns(sensor_set)].to_numpy()
            p = np.full(len(table), np.nan)
            for test in folds:
                test = test.to_numpy()
                p[test] = make().fit(X[~test], y[~test]).predict_proba(X[test])[:, 1]
            table[f"p_{model_name}_{sensor_set}"] = p
            done = ~np.isnan(p)
            print(f"  {model_name:7s} {sensor_set:11s} AUC {roc_auc_score(y[done], p[done]):.3f}")

    table.to_csv(HERE / "predictions.csv", index=False)
    joblib.dump({
        "models": {name: make().fit(table[columns("all")].to_numpy(), y) for name, make in MODELS.items()},
        "features": columns("all"), "data": str(args.data), "synthetic": synthetic,
        "evaluation": evaluation, "participants": participants,
    }, HERE / "model.joblib")
    print("Saved model.joblib and predictions.csv")


if __name__ == "__main__":
    main()
