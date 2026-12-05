"""Reproduce the offline BIDMC spoof experiment and write its report."""

import argparse
from dataclasses import dataclass
from hashlib import sha256
from importlib.metadata import version
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".tmp" / "matplotlib"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.io import loadmat
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

import ppg


SEED = 20261205
DATA = ROOT / "data" / "bidmc_data.mat"
DATA_HASH = "91865c2fffff70868875545f897542003d376a53262c7c0ead5b6e9109e884db"
CLASSES = ("Real", "F1", "F2", "F3", "F4")
COLORS = ("#156f67", "#b27320", "#98556b", "#586cae", "#475569")
CHALLENGES = ("Own recorded respiration", "Replay vs other recorded respiration", "Replay vs random schedule")
TARGET_BPCER = 0.10


@dataclass
class Window:
    subject: int
    wave: np.ndarray
    peaks: np.ndarray
    features: np.ndarray
    cue: np.ndarray
    monitor_rate: float


@dataclass
class Partition:
    subjects: int
    attempted: int
    windows: list
    features: np.ndarray
    quality: np.ndarray
    cue_scores: np.ndarray
    examples: list
    mimic_diagnostics: np.ndarray


def subject_id(record):
    ids = set(re.findall(r"(?<![A-Za-z0-9])s\d{5,}", str(record["fix"]["id"]), re.I))
    if len(ids) != 1:
        raise ValueError("Expected exactly one coded MIMIC-II subject ID per BIDMC record")
    return ids.pop().lower()


def load_records():
    if sha256(DATA.read_bytes()).hexdigest() != DATA_HASH:
        raise ValueError("BIDMC data checksum differs from PhysioNet SHA256SUMS.txt")
    records = loadmat(DATA, simplify_cells=True)["data"]
    assert len(records) == 53
    _, groups = np.unique([subject_id(record) for record in records], return_inverse=True)
    return records, groups


def real_windows(records, groups, indices):
    attempted = 0
    candidates = []
    length = ppg.HZ * ppg.SECONDS
    nominal_length = 8 * length
    for index in indices:
        record = records[index]
        optical = record["ppg"]
        respiration = record["ref"]["resp_sig"]["imp"]
        assert optical["fs"] == respiration["fs"] == ppg.SOURCE_HZ
        wave = ppg.resample_recording(optical["v"])
        cue = ppg.resample_recording(respiration["v"])
        assert len(wave) == len(cue) and len(wave) in (nominal_length, nominal_length + 1)
        monitor = record["ref"]["params"]["pr"]
        monitor_time = np.asarray(monitor["t"])
        monitor_values = np.asarray(monitor["v"])
        monitor_valid = np.isfinite(monitor_values) & (monitor_values > 0)
        # BIDMC includes the sample at exactly 480 s. Windows are half-open.
        for start in range(0, nominal_length, length):
            attempted += 1
            samples = slice(start, start + length)
            optical_window = wave[samples]
            peaks = ppg.detect_peaks(optical_window)
            if peaks is not None:
                minute_start = start / ppg.HZ
                in_window = (monitor_time >= minute_start) & (monitor_time < minute_start + ppg.SECONDS)
                reference = monitor_values[monitor_valid & in_window]
                candidates.append(Window(
                    groups[index], optical_window, peaks, ppg.extract_features(optical_window, peaks),
                    ppg.respiration_trace(cue[samples]),
                    np.median(reference) if len(reference) else np.nan,
                ))
    return sorted(candidates, key=lambda window: window.subject), attempted


def replay_indices(windows, rng):
    # Rotate contiguous subject groups by at least the largest group size.
    # This uses every donor exactly once and keeps each donor away from their own group.
    subjects = np.array([window.subject for window in windows])
    _, counts = np.unique(subjects, return_counts=True)
    largest = max(counts)
    if largest > len(windows) // 2:
        raise ValueError("Cannot assign every window to a different subject")
    offset = rng.integers(largest, len(windows) - largest + 1)
    donors = np.roll(np.arange(len(windows)), offset)
    assert np.all(subjects != subjects[donors])
    return donors


def evaluate_partition(records, groups, indices, rng):
    windows, attempted = real_windows(records, groups, indices)
    donors = replay_indices(windows, rng)
    n = len(windows)
    features = np.full((len(CLASSES), n, len(ppg.FEATURES)), np.nan)
    quality = np.zeros((len(CLASSES), n), dtype=bool)
    cue_scores = np.full((len(CHALLENGES), n), np.nan)
    pulse_traces = [ppg.pulse_trace(window.peaks) for window in windows]
    f2_rates = rng.permutation([window.features[0] for window in windows])
    examples = None
    mimic_diagnostics = []
    for i, window in enumerate(windows):
        donor = donors[i]
        features[0, i] = window.features
        features[4, i] = windows[donor].features
        quality[[0, 4], i] = True
        ibi = np.diff(window.peaks) / ppg.HZ
        iid_intervals = rng.choice(ibi, size=ppg.SECONDS * 4, replace=True)
        noise = rng.uniform(0.008, 0.045)
        waves = (
            ppg.fixed_template(np.array([np.mean(ibi)]), noise, rng),
            ppg.parametric_ppg(np.clip(f2_rates[i] * rng.uniform(0.95, 1.05), 40, 160), rng),
            ppg.fixed_template(iid_intervals, noise, rng),
        )
        for cls, wave in enumerate(waves, start=1):
            assert len(wave) == ppg.SECONDS * ppg.HZ and np.isfinite(wave).all()
            peaks = ppg.detect_peaks(wave)
            if peaks is not None:
                quality[cls, i] = True
                features[cls, i] = ppg.extract_features(wave, peaks)
                if cls == 3:
                    detected = np.diff(peaks) / ppg.HZ
                    mimic_diagnostics.append((
                        1000 * (np.mean(detected) - np.mean(ibi)),
                        1000 * (np.std(detected, ddof=1) - np.std(ibi, ddof=1)),
                    ))
        if examples is None and np.all(quality[:, i]):
            examples = [window.wave, *waves, windows[donor].wave]
        cue_scores[:, i] = (
            ppg.lag_score(pulse_traces[i], window.cue),
            ppg.lag_score(pulse_traces[donor], window.cue),
            ppg.lag_score(pulse_traces[donor], ppg.random_cue(rng)),
        )
    assert np.allclose(features[0], features[4, donors.argsort()], equal_nan=True)
    return Partition(len(set(groups[indices])), attempted, windows, features, quality,
                     cue_scores, examples, np.array(mimic_diagnostics))


def auc(live, fake):
    live = live[np.isfinite(live)]
    fake = fake[np.isfinite(fake)]
    if not len(live) or not len(fake):
        return np.nan
    return roc_auc_score(np.r_[np.ones(len(live)), np.zeros(len(fake))], np.r_[live, fake])


def feature_aucs(partition):
    return np.array([[auc(real, fake) for real, fake in zip(partition.features[0].T, features.T)]
                     for features in partition.features[1:]]).T


def cutoff(real):
    # Largest observed score with at most 10% of calibration live scores strictly below it.
    return np.sort(real)[int(np.floor(TARGET_BPCER * len(real)))]


def operating_rates(scores, threshold):
    accepted = scores >= threshold
    bpc = np.mean(~accepted[0])
    apc = np.mean(accepted[1:], axis=1)
    return bpc, apc


def fit_models(train, test, selected):
    models = {
        "Logistic": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                                  LogisticRegression(class_weight="balanced", random_state=SEED)),
        "Depth-3 tree": make_pipeline(SimpleImputer(strategy="median"),
                                      DecisionTreeClassifier(max_depth=3, min_samples_leaf=8,
                                                             class_weight="balanced", random_state=SEED)),
    }
    valid_train = train.quality[:4]
    live = np.broadcast_to(np.arange(4)[:, None] == 0, valid_train.shape)
    fitted = []
    for name, model in models.items():
        model.fit(train.features[:4, :, selected][valid_train], live[valid_train])
        train_scores = model.predict_proba(train.features[0][:, selected])[:, 1]
        scores = np.full(test.quality.shape, -1.0)
        scores[test.quality] = model.predict_proba(test.features[:, :, selected][test.quality])[:, 1]
        threshold = cutoff(train_scores)
        assert np.mean(train_scores < threshold) <= TARGET_BPCER
        assert np.array_equal(np.sort(scores[0]), np.sort(scores[4]))
        bpc, apc = operating_rates(scores, threshold)
        assert np.isclose(apc[3], 1 - bpc)
        fitted.append((name, model, scores, threshold))
    return fitted


def save_figures(test, oriented, selected, fitted, challenges, cue_threshold):
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

    fig, axes = plt.subplots(5, 1, figsize=(9, 6), sharex=True, layout="constrained")
    for axis, wave, label, color in zip(axes, test.examples, CLASSES, COLORS):
        axis.plot(np.arange(8 * ppg.HZ) / ppg.HZ, ((wave - np.median(wave)) / np.std(wave))[:8 * ppg.HZ],
                  color=color, linewidth=1)
        axis.set_ylabel(label, rotation=0, labelpad=19, va="center")
    axes[-1].set_xlabel("Time (s)")
    fig.suptitle("Example held-out waveforms · each scaled to unit SD")
    fig.savefig(ROOT / "waveforms.png", dpi=150)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(8, 6.7), layout="constrained")
    image = axis.imshow(oriented, cmap="RdBu", vmin=0, vmax=1, aspect="auto")
    axis.set_xticks(np.arange(4), CLASSES[1:])
    axis.set_yticks(np.arange(len(ppg.FEATURES)),
                    [f"{name} *" if i in selected else name for i, name in enumerate(ppg.FEATURES)])
    for i, row in enumerate(oriented):
        for j, value in enumerate(row):
            axis.text(j, i, f"{value:.2f}", ha="center", va="center",
                      color="white" if abs(value - 0.5) > 0.32 else "#17212b")
    fig.colorbar(image, ax=axis, label="AUC · direction fixed on train")
    axis.set_title("Held-out feature separability (* selected on train)")
    fig.savefig(ROOT / "feature_auc.png", dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True, layout="constrained")
    for axis, (name, _, scores, threshold) in zip(axes, fitted):
        for cls, color, fake in zip(CLASSES[1:], COLORS[1:], scores[1:]):
            x, y, _ = roc_curve(np.r_[np.ones(len(fake)), np.zeros(len(fake))], np.r_[scores[0], fake])
            axis.plot(x, y, color=color, label=f"{cls}  {auc(scores[0], fake):.2f}")
            axis.scatter(np.mean(fake >= threshold), np.mean(scores[0] >= threshold), s=19, color=color)
        axis.plot([0, 1], [0, 1], linestyle=":", color="#9ca3af")
        axis.set_title(name)
        axis.set_xlabel("Fake acceptance rate")
        axis.legend(title="Class / AUC", loc="lower right")
    axes[0].set_ylabel("Real acceptance rate")
    fig.suptitle("Passive classifiers on held-out subjects · dots mark train-calibrated thresholds")
    fig.savefig(ROOT / "passive_roc.png", dpi=150)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(8.5, 4.5), layout="constrained")
    for label, color, scores in zip(CHALLENGES, (COLORS[0], COLORS[4], COLORS[1]), challenges):
        axis.step(np.sort(scores), np.arange(1, len(scores) + 1) / len(scores), where="post",
                  label=label, color=color, linewidth=2)
    axis.axvline(cue_threshold, color="#475569", linestyle="--", label=f"Train threshold  {cue_threshold:.3f}")
    axis.set(xlabel="Maximum absolute lagged correlation (0–4 s)", ylabel="Fraction at or below score",
             xlim=(0, 1), ylim=(0, 1.02), title="Held-out breathing proxy scores")
    axis.legend(loc="lower right")
    fig.savefig(ROOT / "breathing_proxy.png", dpi=150)
    plt.close(fig)


def pct(value):
    return f"{100 * value:.1f}%"


def tree_rule(tree, feature_names, cutoff_score, node=0, depth=0):
    pad = "  " * depth
    left = tree.children_left[node]
    if left == tree.children_right[node]:
        score = tree.value[node, 0, 1]
        decision = "accept" if score >= cutoff_score else "reject"
        return [f"{pad}{decision}  (genuine score {score:.12g})"]
    feature = feature_names[tree.feature[node]]
    boundary = tree.threshold[node]
    return [
        f"{pad}if {feature} <= {boundary:.12g}",
        *tree_rule(tree, feature_names, cutoff_score, left, depth + 1),
        f"{pad}else",
        *tree_rule(tree, feature_names, cutoff_score, tree.children_right[node], depth + 1),
    ]


def write_report(train, test, oriented, direction, selected, fitted, without_flatness,
                 train_challenge, challenges, cue_threshold, checked):
    lines = ["# Offline PPG spoof experiment", ""]
    add = lines.extend
    top = sorted(selected, key=lambda i: np.nanmean(oriented[i, :3]), reverse=True)
    consistent = [i for i in np.argsort(-np.min(oriented[:, :3], axis=1))
                  if np.min(oriented[i, :3]) >= 0.70 and np.all(direction[i, :3] == direction[i, 0])]
    _, _, passive_scores, passive_threshold = fitted[1]
    passive_bpc, passive_apc = operating_rates(passive_scores, passive_threshold)
    cue_bpc, cue_apc = operating_rates(challenges, cue_threshold)
    cue_auc = [auc(challenges[0], scores) for scores in challenges[1:]]
    allowed_replays = int(np.floor(0.10 * train_challenge.shape[1]))
    training_replay_limit = np.max(np.sort(train_challenge[1:], axis=1)[:, -1 - allowed_replays])
    strict_cue_threshold = np.nextafter(training_replay_limit, np.inf)
    assert np.all(operating_rates(train_challenge, strict_cue_threshold)[1] <= 0.10)
    strict_bpc, strict_apc = operating_rates(challenges, strict_cue_threshold)
    top_summary = ", ".join(f"{ppg.FEATURES[i]} ({np.nanmean(oriented[i, :3]):.2f})" for i in top[:3])
    pulse_errors = np.asarray([abs(w.features[0] - w.monitor_rate) for w in test.windows
                              if np.isfinite(w.monitor_rate)])
    pulse_check = (f"Median absolute difference from the monitor's median pulse rate was "
                   f"{np.median(pulse_errors):.1f} bpm across {len(pulse_errors)} scorable test windows."
                   if len(pulse_errors) else "No test windows had a usable monitor pulse-rate reference.")
    add([
        f"The strongest selected features by mean held-out F1–F3 AUC were {top_summary}. "
        "These estimates apply to the BIDMC split and the generators below. F4 passive AUC was 0.500 "
        "because the replay used the same held-out waveforms under different subject assignments.",
        "",
        f"Recorded respiration gave a held-out AUC of **{cue_auc[0]:.3f}** against a different subject's replay "
        f"under the same recorded cue, and **{cue_auc[1]:.3f}** against replay under a randomized cue. "
        f"At the train-calibrated threshold, the two replay acceptance rates were **{pct(cue_apc[0])}** and "
        f"**{pct(cue_apc[1])}**, with **{pct(cue_bpc)}** genuine rejection among scorable windows. "
        "This was an observational alignment test. No participants received cues.",
        "",
        "## Data and split",
        "",
        "The verified public BIDMC v1.0.0 MATLAB file contains 53 eight-minute recordings from critically ill patients "
        "with single-channel pulse-oximeter PPG and impedance respiration at 125 Hz. The experiment used the coded "
        "MIMIC-II subject identifier for grouping. It resampled whole records to 100 Hz with a 4:5 polyphase FIR and "
        "cut them into non-overlapping 60 s windows, omitting the sample at exactly 480 s. "
        "[PhysioNet BIDMC v1.0.0](https://physionet.org/content/bidmc/1.0.0/)",
        "",
        "| Partition | Subjects before gate | Subjects represented | Real windows attempted | Real passing | F1 passing | F2 passing | F3 passing | F4 passing |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for name, part in (("Train", train), ("Test", test)):
        counts = " | ".join(str(count) for count in part.quality.sum(axis=1))
        represented = len({window.subject for window in part.windows})
        add([f"| {name} | {part.subjects} | {represented} | {part.attempted} | {counts} |"])
    add([
        "",
        f"A single 70:30 group shuffle split used seed {SEED}. The peak gate required finite samples, at least "
        "26 peaks at least 300 ms apart, at least 54 s from first to last peak, and no gap above 2 s. "
        "It used a 0.45–8 Hz filtered signal and prominence at 32% of its 10th-to-90th percentile span. "
        "These checks cannot verify beat accuracy. Every passing real window produced one attempt in each fake class.",
        "",
        f"{pulse_check} The monitor rate was used only for this check.",
        "",
        "- **F1** used a fixed Gaussian-sum template with constant pulse rate matched to the paired real window, plus white noise.",
        "- **F2** used NeuroKit2 `ppg_simulate` with a random permutation of measured pulse rates within each partition, "
        "±5% random jitter clipped to 40–160 bpm, randomized frequency modulation and IBI jitter, and randomized motion "
        "and 50 Hz noise. The 1 kHz simulation was anti-aliased to 125 Hz first. NeuroKit2 v0.2.10's modulation is centered "
        "at 0.05 Hz and its 50 Hz component is near the final resampler's cutoff. "
        "[NeuroKit2 source](https://raw.githubusercontent.com/neuropsychology/NeuroKit/v0.2.10/neurokit2/ppg/ppg_simulate.py)",
        "- **F3** used the F1 template and paired noise level with independent draws with replacement from the "
        "paired real window's detected IBIs. This retains the empirical marginal as the sampling distribution "
        "and removes the original ordering. Finite draws and waveform redetection can shift the realized mean and SD.",
        "- **F4** assigned each window to a different subject within its partition using each donor exactly once. "
        "Its feature and score multisets therefore equal those of Real.",
        "",
        f"On {len(test.mimic_diagnostics)} passing F3 test windows, the median absolute differences between the "
        f"source and rendered intervals were {np.median(np.abs(test.mimic_diagnostics[:, 0])):.2f} ms for mean IBI "
        f"and {np.median(np.abs(test.mimic_diagnostics[:, 1])):.2f} ms for IBI SD after peak redetection.",
        "",
        "![Eight seconds of representative waveforms](waveforms.png)",
        "",
        "## Feature separability",
        "",
        "AUC uses genuine as positive. Arrows mark whether higher or lower values indicated genuine in training "
        "for that attack. The holdout keeps that sign. An AUC below 0.5 indicates a reversal. Each AUC uses finite "
        "feature values by class, with coverage counts shown. Bold features had the six highest mean direction-free "
        "training AUCs across F1–F3, excluding F4 from selection. Holdout values played no role in fitting, "
        "feature selection, sign choice, or threshold calibration.",
        "",
        "| Feature | F1 AUC | F2 AUC | F3 AUC | F4 AUC | Test finite counts Real / F1 / F2 / F3 / F4 |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    coverage = np.isfinite(test.features).sum(axis=1)
    for i, name in enumerate(ppg.FEATURES):
        label = f"**{name}**" if i in selected else name
        cells = [f"{value:.3f} {'↑' if sign > 0 else '↓'}" if j < 3 else f"{value:.3f}"
                 for j, (value, sign) in enumerate(zip(oriented[i], direction[i]))]
        counts = " / ".join(str(n) for n in coverage[:, i])
        add([f"| {label} | {' | '.join(cells)} | {counts} |"])
    add([
        "",
        "SDNN, RMSSD and Poincaré features use detected pulse intervals in milliseconds as pulse-rate variability "
        "surrogates. No ECG-based ectopic-beat correction was applied. Sample entropy uses "
        "m=2 and r=0.2 × SDNN, with undefined results for no length-3 matches. DFA alpha1 fits the log fluctuation "
        "slope over 4–16 beats. Both nonlinear metrics are exploratory at 60 s. Morphology is the sample variance of "
        "per-beat correlations to leave-one-out templates, each beat normalized to 32 phase bins. "
        "[Ultra-short PPG variability study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9611389/)",
        "",
        "RIAV uses the beat peak minus the preceding trough, RIFV uses instantaneous pulse rate, and RIIV uses "
        "beat peak height. Each is interpolated to 4 Hz, band-passed at 0.10–0.50 Hz, and summarized by RMS. "
        "RIAV and RIIV scale by median pulse amplitude and RIFV by median pulse rate. Mutual coherence averages "
        "the three pairwise magnitude-squared coherences across that band with 16 s Welch segments and 50% overlap. "
        "Flatness is the geometric-to-arithmetic PSD mean in 10–35 Hz for the residual after subtracting "
        "8 Hz low-passed PPG. [PPG respiratory modulation definitions](https://pmc.ncbi.nlm.nih.gov/articles/PMC6058306/)",
        "",
        "![Held-out per-feature AUC](feature_auc.png)",
        "",
        "## Passive models",
        "",
        "Both models use train-median imputation and balanced class weights. Logistic regression also standardizes "
        "features using train means and SDs. The depth-3 tree requires at least eight training windows per leaf. "
        "A score at or above the cutoff accepts. Each cutoff is the highest observed training genuine score giving "
        "at most 10% BPCER on passing training windows. A fake window that fails peak quality is rejected.",
        "",
        "| Model | Cutoff | Accuracy F1–F3 | Accuracy F1–F4 | BPCER passing real | BPCER all raw real | APCER F1 | APCER F2 | APCER F3 | APCER F4 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for name, _, scores, threshold in fitted:
        bpc, apc = operating_rates(scores, threshold)
        eligible = len(test.windows)
        overall_bpc = 1 - eligible * (1 - bpc) / test.attempted
        accuracies = [(1 - bpc + np.sum(1 - apc[:n])) / (n + 1) for n in (3, 4)]
        values = " | ".join(pct(v) for v in [*accuracies, bpc, overall_bpc, *apc])
        add([f"| {name} | {threshold:.6f} | {values} |"])
    add([
        "",
        "Accuracy uses one eligible-real attempt per fake attempt in each included class. BPCER is the proportion "
        "of genuine attempts rejected and APCER is the proportion of fake attempts accepted. In the exact F4 "
        "reassignment, APCER equals the genuine acceptance rate at every passive cutoff.",
        "",
        "![Passive ROC curves and operating points](passive_roc.png)",
        "",
    ])
    if without_flatness:
        add([
            "Residual flatness can encode the recording chain. Refitting on the same split after dropping it "
            "from the selected set gives this sensitivity check. Each model retains its train-only cutoff policy.",
            "",
            "| Model without flatness | Cutoff | BPCER passing real | APCER F1 | APCER F2 | APCER F3 |",
            "|---|---:|---:|---:|---:|---:|",
        ])
        for name, _, scores, threshold in without_flatness:
            bpc, apc = operating_rates(scores, threshold)
            add([f"| {name} | {threshold:.6f} | {pct(bpc)} | {' | '.join(pct(rate) for rate in apc[:3])} |"])
        add([""])
    add([
        "## Breathing alignment proxy",
        "",
        "The score is the largest absolute Pearson correlation between the 4 Hz, respiratory-band PPG-derived "
        "pulse rate and a respiratory trace leading it by 0 to 4 s in 0.25 s steps. Each lag uses the same HR samples "
        "from 6 s through just before 58 s. Absolute correlation accommodates impedance polarity and raises "
        "the chance of coincidental matches. The independent random cue is a sinusoid whose rate varies between "
        "0.14 and 0.38 Hz with randomized knots 7–12 s apart. The foreign recorded cue comparison uses each claim "
        "window's own respiration in both the genuine and replay cases, replacing only the pulse trace.",
        "",
        f"Complete scores for all three comparisons were available on {train_challenge.shape[1]}/{len(train.windows)} "
        f"train windows and {challenges.shape[1]}/{len(test.windows)} test windows. The train-only threshold was "
        f"**{cue_threshold:.6f}**, targeting at most 10% genuine rejection among scorable train windows.",
        "",
        "| Test comparison | Windows | Median | 10th–90th pct | AUC vs genuine | Rejected genuine / accepted replay |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for i, (label, scores) in enumerate(zip(CHALLENGES, challenges)):
        low, med, high = np.quantile(scores, [0.1, 0.5, 0.9])
        area = "—" if i == 0 else f"{cue_auc[i - 1]:.3f}"
        rate = pct(cue_bpc if i == 0 else cue_apc[i - 1])
        add([f"| {label} | {len(scores)} | {med:.3f} | {low:.3f}–{high:.3f} | {area} | {rate} |"])
    add([
        "",
        f"A stricter cutoff of **{strict_cue_threshold:.6f}** was set using training scores to accept at most "
        f"10% of each replay condition. On the holdout it accepted {pct(strict_apc[0])} of replays with another "
        f"subject's measured cue and {pct(strict_apc[1])} with a random cue, while rejecting "
        f"{pct(strict_bpc)} of genuine windows. Neither operating point supports a liveness decision.",
        "",
        "![Cumulative score distributions for the breathing alignment proxy](breathing_proxy.png)",
        "",
        "## On-device verdict",
        "",
    ])
    if consistent:
        names = ", ".join(f"{ppg.FEATURES[i]} (worst-class AUC {np.min(oriented[i, :3]):.2f})" for i in consistent)
        add([f"The features with one genuine direction and AUC of at least 0.70 against all three synthetic classes "
             f"on held-out subjects were {names}. This tests new subjects under the same generators.", ""])
    else:
        add(["Every feature either fell below 0.70 AUC on at least one synthetic class or required a different "
             "genuine direction across classes. This tests new subjects under the same generators.", ""])
    if without_flatness:
        _, _, candidate_scores, candidate_cutoff = without_flatness[1]
        candidate_bpc, candidate_apc = operating_rates(candidate_scores, candidate_cutoff)
        add([
            f"**First hardware trial.** Apply the pulse-quality gate and use the tree with residual flatness "
            f"removed. Its offline cutoff of **≥ {candidate_cutoff:.6f}** rejected {pct(candidate_bpc)} of "
            f"quality-passing genuine windows and accepted {pct(candidate_apc[0])}, {pct(candidate_apc[1])}, "
            f"and {pct(candidate_apc[2])} of F1, F2, and F3. This candidate avoids dependence on the residual "
            "noise spectrum. Refit and calibrate on the target sensor before using its output for liveness.",
            "",
        ])
    add([
        f"**Full-feature synthetic-spoof benchmark.** The depth-3 tree used a genuine score cutoff of "
        f"**≥ {passive_threshold:.6f}**. On this holdout it accepted "
        f"{pct(passive_apc[0])}, {pct(passive_apc[1])}, and {pct(passive_apc[2])} of F1, F2, and F3 respectively "
        f"and rejected {pct(passive_bpc)} of quality-passing genuine windows. A passing window may proceed to a "
        "live challenge in the demo. Treat poor signal quality as a retry.",
        "",
        "**Replay needs independent evidence.** The current passive screen sees genuine physiology in a replay. "
        f"Use the correlation cutoff **≥ {cue_threshold:.6f}** only to reproduce the offline proxy. "
        "Leave liveness inconclusive for the device until a real randomized prompt-and-response trial yields a "
        "usable operating point on new volunteers and captured replays. The trace a participant actually breathes "
        "may differ from the displayed prompt. Impedance can carry cardiac artifacts. The data cannot establish "
        "that breathing alone will stop replay.",
        "",
        "**Adaptive limits.** Pulse rate and marginal HRV can be matched, as F1 and F3 illustrate. A fixed-template "
        "generator makes morphology unusually stable. Synthetic residual flatness can reflect a different noise or "
        "filter chain. Short-term variability, beat shape, noise and coupled respiratory envelopes are all "
        "properties a more adaptive synthetic source could share with genuine PPG. Replay already contains them.",
        "",
        "The ICU sample and single PPG channel limit generalization to young healthy fingertip measurements on "
        "the red/IR MAX30102. There was no optical injection, sensor replay, participant compliance test, "
        "cross-device validation, or ESP32 timing/RAM measurement. The desktop uses forward/backward filters, "
        "floating-point processing, and buffered windows. Approximating them with causal filters or fixed-point "
        "math requires recalibration. Two 60 s, 100 Hz channels need 36 kB in packed FIFO format or 48 kB in "
        "32-bit arrays before scratch space. A tree needs at most three comparisons after feature extraction. "
        "Pulse-interval statistics are inexpensive. Template and spectral features add buffering and transforms, "
        "and sample entropy adds a quadratic beat-pair scan. Window counts exceed the number of independent "
        "subjects. [MAX30102 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX30102.pdf#page=14)",
        "",
    ])
    trees = [("Full-feature benchmark", fitted[1], selected)]
    if without_flatness:
        trees.append(("Hardware trial candidate", without_flatness[1],
                      [i for i in selected if ppg.FEATURES[i] != "Residual flatness"]))
    for label, (_, tree, _, threshold), feature_indices in trees:
        add([
            f"### {label} tree", "",
            "The desktop tree uses these train medians when a feature is undefined.", "",
            "| Feature | Training median |", "|---|---:|",
        ])
        medians = tree.named_steps["simpleimputer"].statistics_
        feature_names = [ppg.FEATURES[i] for i in feature_indices]
        for name, median in zip(feature_names, medians):
            add([f"| {name} | {median:.9g} |"])
        add([
            "", "```text",
            *tree_rule(tree.named_steps["decisiontreeclassifier"].tree_, feature_names, threshold),
            "```", "",
        ])
    add([
        "Leaf genuine score equals the weighted real count divided by both weighted counts combined.",
        "",
        "## Reproduction and checks",
        "",
        "```sh",
        "python3 -m venv .venv",
        ".venv/bin/python -m pip install -r requirements.txt",
        "mkdir -p data",
        "curl -fL -o data/bidmc_data.mat https://physionet.org/files/bidmc/1.0.0/bidmc_data.mat",
        ".venv/bin/python -B experiment.py --check",
        "```",
        "",
        "The final command runs deterministic fixtures, verifies the data digest, fits both models, "
        "audits split and metric invariants, and regenerates this report plus its four plots entirely offline.",
        "",
        f"Recorded run `.venv/bin/python -B experiment.py{' --check' if checked else ''}` → exit status `0`.",
        "",
        f"Data SHA-256 `{DATA_HASH}`. [PhysioNet checksum](https://physionet.org/files/bidmc/1.0.0/SHA256SUMS.txt)",
        "",
        f"Runtime Python {sys.version.split()[0]}, " + ", ".join(
            f"{package} {version(package)}" for package in ("numpy", "scipy", "scikit-learn", "matplotlib", "neurokit2")
        ) + ".",
    ])
    (ROOT / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def check_fixtures():
    constant = np.ones(60)
    assert ppg.sample_entropy(constant) == 0 and np.isnan(ppg.dfa_alpha1(constant))
    assert ppg.detect_peaks(np.zeros(ppg.SECONDS * ppg.HZ)) is None
    rng = np.random.default_rng(SEED)
    wave = ppg.fixed_template(np.array([0.75]), 0, rng)
    peaks = ppg.detect_peaks(wave)
    features = ppg.extract_features(wave, peaks)
    assert abs(features[0] - 80) < 0.2 and features[1] < 6
    cue = ppg.random_cue(rng)
    lagged = np.r_[np.zeros(9), -cue[:-9]]
    assert np.isclose(ppg.lag_score(lagged, cue), 1)
    assert ppg.lag_score(lagged, ppg.random_cue(rng)) < 0.75
    assert np.isnan(ppg.lag_score(np.zeros_like(cue), cue))
    assert auc(np.array([0, 1]), np.array([0, 1])) == 0.5
    assert cutoff(np.arange(10)) == 1


def audit(partition):
    assert partition.attempted >= len(partition.windows) > 0
    for i, (low, high) in {
        0: (30, 200), 1: (0, 2000), 2: (0, 2000), 3: (0, 2000), 4: (0, 2000),
        5: (0, np.inf), 6: (0, np.inf), 7: (-np.inf, np.inf), 8: (0, 2),
        9: (0, np.inf), 10: (0, np.inf), 11: (0, np.inf), 12: (0, 1), 13: (0, 1),
    }.items():
        values = partition.features[:, :, i]
        assert not np.isinf(values).any()
        observed = values[np.isfinite(values)]
        assert np.all((observed >= low - 1e-10) & (observed <= high + 1e-10)), ppg.FEATURES[i]
    assert np.any(partition.quality[1:4], axis=1).all()
    assert np.allclose(feature_aucs(partition)[:, 3], 0.5)
    observed = partition.cue_scores[np.isfinite(partition.cue_scores)]
    assert np.all((observed >= 0) & (observed <= 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Run extra numerical fixtures before the experiment")
    args = parser.parse_args()
    if args.check:
        check_fixtures()
    records, groups = load_records()
    split = GroupShuffleSplit(n_splits=1, test_size=0.30, random_state=SEED)
    train_ids, test_ids = next(split.split(records, groups=groups))
    assert not set(groups[train_ids]) & set(groups[test_ids])
    train_rng, test_rng = [np.random.default_rng(seed) for seed in np.random.SeedSequence(SEED).spawn(2)]
    train = evaluate_partition(records, groups, train_ids, train_rng)
    test = evaluate_partition(records, groups, test_ids, test_rng)
    audit(train)
    audit(test)
    train_auc = feature_aucs(train)
    direction = np.where(train_auc >= 0.5, 1, -1)
    ranked = np.nanmean(np.abs(train_auc[:, :3] - 0.5), axis=1)
    selected = np.argsort(-ranked, kind="stable")[:6]
    oriented = 0.5 + direction * (feature_aucs(test) - 0.5)
    fitted = fit_models(train, test, selected)
    flatness = ppg.FEATURES.index("Residual flatness")
    without_flatness = fit_models(train, test, selected[selected != flatness]) if flatness in selected else []
    train_challenge = train.cue_scores[:, np.isfinite(train.cue_scores).all(axis=0)]
    challenges = test.cue_scores[:, np.isfinite(test.cue_scores).all(axis=0)]
    cue_threshold = cutoff(train_challenge[0])
    assert np.mean(train_challenge[0] < cue_threshold) <= TARGET_BPCER
    save_figures(test, oriented, selected, fitted, challenges, cue_threshold)
    write_report(train, test, oriented, direction, selected, fitted, without_flatness, train_challenge,
                 challenges, cue_threshold, args.check)
    print(f"BIDMC {train.subjects} train / {test.subjects} test subjects")
    print(f"Quality-passing windows {len(train.windows)}/{train.attempted} train, "
          f"{len(test.windows)}/{test.attempted} test")
    print("Wrote results.md and four PNGs. Split, replay, and metric checks passed.")


if __name__ == "__main__":
    main()
