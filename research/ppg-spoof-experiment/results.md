# Offline PPG spoof experiment

The strongest selected features by mean held-out F1–F3 AUC were Residual flatness (0.94), Poincaré SD1/SD2 (0.85), RIIV relative RMS (0.81). These estimates apply to the BIDMC split and the generators below. F4 passive AUC was 0.500 because the replay used the same held-out waveforms under different subject assignments.

Recorded respiration gave a held-out AUC of **0.833** against a different subject's replay under the same recorded cue, and **0.824** against replay under a randomized cue. At the train-calibrated threshold, the two replay acceptance rates were **77.5%** and **84.5%**, with **5.4%** genuine rejection among scorable windows. This was an observational alignment test. No participants received cues.

## Data and split

The verified public BIDMC v1.0.0 MATLAB file contains 53 eight-minute recordings from critically ill patients with single-channel pulse-oximeter PPG and impedance respiration at 125 Hz. The experiment used the coded MIMIC-II subject identifier for grouping. It resampled whole records to 100 Hz with a 4:5 polyphase FIR and cut them into non-overlapping 60 s windows, omitting the sample at exactly 480 s. [PhysioNet BIDMC v1.0.0](https://physionet.org/content/bidmc/1.0.0/)

| Partition | Subjects before gate | Subjects represented | Real windows attempted | Real passing | F1 passing | F2 passing | F3 passing | F4 passing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Train | 32 | 31 | 288 | 258 | 258 | 258 | 258 | 258 |
| Test | 14 | 14 | 136 | 129 | 129 | 129 | 129 | 129 |

A single 70:30 group shuffle split used seed 20261205. The peak gate required finite samples, at least 26 peaks at least 300 ms apart, at least 54 s from first to last peak, and no gap above 2 s. It used a 0.45–8 Hz filtered signal and prominence at 32% of its 10th-to-90th percentile span. These checks cannot verify beat accuracy. Every passing real window produced one attempt in each fake class.

Median absolute difference from the monitor's median pulse rate was 0.5 bpm across 129 scorable test windows. The monitor rate was used only for this check.

- **F1** used a fixed Gaussian-sum template with constant pulse rate matched to the paired real window, plus white noise.
- **F2** used NeuroKit2 `ppg_simulate` with a random permutation of measured pulse rates within each partition, ±5% random jitter clipped to 40–160 bpm, randomized frequency modulation and IBI jitter, and randomized motion and 50 Hz noise. The 1 kHz simulation was anti-aliased to 125 Hz first. NeuroKit2 v0.2.10's modulation is centered at 0.05 Hz and its 50 Hz component is near the final resampler's cutoff. [NeuroKit2 source](https://raw.githubusercontent.com/neuropsychology/NeuroKit/v0.2.10/neurokit2/ppg/ppg_simulate.py)
- **F3** used the F1 template and paired noise level with independent draws with replacement from the paired real window's detected IBIs. This retains the empirical marginal as the sampling distribution and removes the original ordering. Finite draws and waveform redetection can shift the realized mean and SD.
- **F4** assigned each window to a different subject within its partition using each donor exactly once. Its feature and score multisets therefore equal those of Real.

On 129 passing F3 test windows, the median absolute differences between the source and rendered intervals were 1.02 ms for mean IBI and 1.70 ms for IBI SD after peak redetection.

![Eight seconds of representative waveforms](waveforms.png)

## Feature separability

AUC uses genuine as positive. Arrows mark whether higher or lower values indicated genuine in training for that attack. The holdout keeps that sign. An AUC below 0.5 indicates a reversal. Each AUC uses finite feature values by class, with coverage counts shown. Bold features had the six highest mean direction-free training AUCs across F1–F3, excluding F4 from selection. Holdout values played no role in fitting, feature selection, sign choice, or threshold calibration.

| Feature | F1 AUC | F2 AUC | F3 AUC | F4 AUC | Test finite counts Real / F1 / F2 / F3 / F4 |
|---|---:|---:|---:|---:|---:|
| Mean pulse rate (bpm) | 0.500 ↑ | 0.504 ↑ | 0.497 ↓ | 0.500 | 129 / 129 / 129 / 129 / 129 |
| SDNN (ms) | 0.989 ↑ | 0.242 ↑ | 0.446 ↑ | 0.500 | 129 / 129 / 129 / 129 / 129 |
| RMSSD (ms) | 0.854 ↑ | 0.333 ↑ | 0.597 ↓ | 0.500 | 129 / 129 / 129 / 129 / 129 |
| Poincaré SD1 (ms) | 0.854 ↑ | 0.334 ↑ | 0.597 ↓ | 0.500 | 129 / 129 / 129 / 129 / 129 |
| Poincaré SD2 (ms) | 1.000 ↑ | 0.779 ↓ | 0.491 ↑ | 0.500 | 129 / 129 / 129 / 129 / 129 |
| **Poincaré SD1/SD2** | 0.950 ↓ | 0.935 ↑ | 0.651 ↓ | 0.500 | 129 / 126 / 129 / 129 / 129 |
| Sample entropy | 0.933 ↑ | 0.820 ↓ | 0.661 ↓ | 0.500 | 129 / 129 / 121 / 128 / 129 |
| **DFA alpha1** | 0.943 ↑ | 0.969 ↓ | 0.456 ↓ | 0.500 | 129 / 126 / 129 / 129 / 129 |
| **Template correlation variance** | 0.868 ↑ | 0.676 ↑ | 0.712 ↑ | 0.500 | 129 / 129 / 129 / 129 / 129 |
| **RIAV relative RMS** | 0.998 ↑ | 0.423 ↑ | 0.996 ↑ | 0.500 | 129 / 129 / 129 / 129 / 129 |
| RIFV relative RMS | 0.979 ↑ | 0.401 ↑ | 0.585 ↓ | 0.500 | 129 / 129 / 129 / 129 / 129 |
| **RIIV relative RMS** | 0.994 ↑ | 0.439 ↑ | 0.991 ↑ | 0.500 | 129 / 129 / 129 / 129 / 129 |
| Mean respiratory coherence | 0.718 ↑ | 0.745 ↑ | 0.707 ↑ | 0.500 | 129 / 126 / 129 / 129 / 129 |
| **Residual flatness** | 1.000 ↓ | 0.834 ↑ | 1.000 ↓ | 0.500 | 129 / 129 / 129 / 129 / 129 |

SDNN, RMSSD and Poincaré features use detected pulse intervals in milliseconds as pulse-rate variability surrogates. No ECG-based ectopic-beat correction was applied. Sample entropy uses m=2 and r=0.2 × SDNN, with undefined results for no length-3 matches. DFA alpha1 fits the log fluctuation slope over 4–16 beats. Both nonlinear metrics are exploratory at 60 s. Morphology is the sample variance of per-beat correlations to leave-one-out templates, each beat normalized to 32 phase bins. [Ultra-short PPG variability study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9611389/)

RIAV uses the beat peak minus the preceding trough, RIFV uses instantaneous pulse rate, and RIIV uses beat peak height. Each is interpolated to 4 Hz, band-passed at 0.10–0.50 Hz, and summarized by RMS. RIAV and RIIV scale by median pulse amplitude and RIFV by median pulse rate. Mutual coherence averages the three pairwise magnitude-squared coherences across that band with 16 s Welch segments and 50% overlap. Flatness is the geometric-to-arithmetic PSD mean in 10–35 Hz for the residual after subtracting 8 Hz low-passed PPG. [PPG respiratory modulation definitions](https://pmc.ncbi.nlm.nih.gov/articles/PMC6058306/)

![Held-out per-feature AUC](feature_auc.png)

## Passive models

Both models use train-median imputation and balanced class weights. Logistic regression also standardizes features using train means and SDs. The depth-3 tree requires at least eight training windows per leaf. A score at or above the cutoff accepts. Each cutoff is the highest observed training genuine score giving at most 10% BPCER on passing training windows. A fake window that fails peak quality is rejected.

| Model | Cutoff | Accuracy F1–F3 | Accuracy F1–F4 | BPCER passing real | BPCER all raw real | APCER F1 | APCER F2 | APCER F3 | APCER F4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Logistic | 0.520625 | 90.7% | 76.9% | 21.7% | 25.7% | 0.0% | 15.5% | 0.0% | 78.3% |
| Depth-3 tree | 1.000000 | 93.0% | 80.0% | 27.9% | 31.6% | 0.0% | 0.0% | 0.0% | 72.1% |

Accuracy uses one eligible-real attempt per fake attempt in each included class. BPCER is the proportion of genuine attempts rejected and APCER is the proportion of fake attempts accepted. In the exact F4 reassignment, APCER equals the genuine acceptance rate at every passive cutoff.

![Passive ROC curves and operating points](passive_roc.png)

Residual flatness can encode the recording chain. Refitting on the same split after dropping it from the selected set gives this sensitivity check. Each model retains its train-only cutoff policy.

| Model without flatness | Cutoff | BPCER passing real | APCER F1 | APCER F2 | APCER F3 |
|---|---:|---:|---:|---:|---:|
| Logistic | 0.377025 | 37.2% | 0.0% | 17.1% | 0.0% |
| Depth-3 tree | 0.789474 | 11.6% | 3.1% | 15.5% | 3.9% |

## Breathing alignment proxy

The score is the largest absolute Pearson correlation between the 4 Hz, respiratory-band PPG-derived pulse rate and a respiratory trace leading it by 0 to 4 s in 0.25 s steps. Each lag uses the same HR samples from 6 s through just before 58 s. Absolute correlation accommodates impedance polarity and raises the chance of coincidental matches. The independent random cue is a sinusoid whose rate varies between 0.14 and 0.38 Hz with randomized knots 7–12 s apart. The foreign recorded cue comparison uses each claim window's own respiration in both the genuine and replay cases, replacing only the pulse trace.

Complete scores for all three comparisons were available on 258/258 train windows and 129/129 test windows. The train-only threshold was **0.143194**, targeting at most 10% genuine rejection among scorable train windows.

| Test comparison | Windows | Median | 10th–90th pct | AUC vs genuine | Rejected genuine / accepted replay |
|---|---:|---:|---:|---:|---:|
| Own recorded respiration | 129 | 0.444 | 0.187–0.802 | — | 5.4% |
| Replay vs other recorded respiration | 129 | 0.211 | 0.097–0.370 | 0.833 | 77.5% |
| Replay vs random schedule | 129 | 0.209 | 0.138–0.357 | 0.824 | 84.5% |

A stricter cutoff of **0.384269** was set using training scores to accept at most 10% of each replay condition. On the holdout it accepted 7.0% of replays with another subject's measured cue and 7.0% with a random cue, while rejecting 41.9% of genuine windows. Neither operating point supports a liveness decision.

![Cumulative score distributions for the breathing alignment proxy](breathing_proxy.png)

## On-device verdict

The features with one genuine direction and AUC of at least 0.70 against all three synthetic classes on held-out subjects were Mean respiratory coherence (worst-class AUC 0.71). This tests new subjects under the same generators.

**First hardware trial.** Apply the pulse-quality gate and use the tree with residual flatness removed. Its offline cutoff of **≥ 0.789474** rejected 11.6% of quality-passing genuine windows and accepted 3.1%, 15.5%, and 3.9% of F1, F2, and F3. This candidate avoids dependence on the residual noise spectrum. Refit and calibrate on the target sensor before using its output for liveness.

**Full-feature synthetic-spoof benchmark.** The depth-3 tree used a genuine score cutoff of **≥ 1.000000**. On this holdout it accepted 0.0%, 0.0%, and 0.0% of F1, F2, and F3 respectively and rejected 27.9% of quality-passing genuine windows. A passing window may proceed to a live challenge in the demo. Treat poor signal quality as a retry.

**Replay needs independent evidence.** The current passive screen sees genuine physiology in a replay. Use the correlation cutoff **≥ 0.143194** only to reproduce the offline proxy. Leave liveness inconclusive for the device until a real randomized prompt-and-response trial yields a usable operating point on new volunteers and captured replays. The trace a participant actually breathes may differ from the displayed prompt. Impedance can carry cardiac artifacts. The data cannot establish that breathing alone will stop replay.

**Adaptive limits.** Pulse rate and marginal HRV can be matched, as F1 and F3 illustrate. A fixed-template generator makes morphology unusually stable. Synthetic residual flatness can reflect a different noise or filter chain. Short-term variability, beat shape, noise and coupled respiratory envelopes are all properties a more adaptive synthetic source could share with genuine PPG. Replay already contains them.

The ICU sample and single PPG channel limit generalization to young healthy fingertip measurements on the red/IR MAX30102. There was no optical injection, sensor replay, participant compliance test, cross-device validation, or ESP32 timing/RAM measurement. The desktop uses forward/backward filters, floating-point processing, and buffered windows. Approximating them with causal filters or fixed-point math requires recalibration. Two 60 s, 100 Hz channels need 36 kB in packed FIFO format or 48 kB in 32-bit arrays before scratch space. A tree needs at most three comparisons after feature extraction. Pulse-interval statistics are inexpensive. Template and spectral features add buffering and transforms, and sample entropy adds a quadratic beat-pair scan. Window counts exceed the number of independent subjects. [MAX30102 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX30102.pdf#page=14)

### Full-feature benchmark tree

The desktop tree uses these train medians when a feature is undefined.

| Feature | Training median |
|---|---:|
| Residual flatness | 0.560327843 |
| RIAV relative RMS | 0.0185136017 |
| RIIV relative RMS | 0.0105484198 |
| Template correlation variance | 1.4397183e-05 |
| DFA alpha1 | 0.555505611 |
| Poincaré SD1/SD2 | 1.02813209 |

```text
if RIAV relative RMS <= 0.0673276484013
  if Residual flatness <= 0.518074020743
    if Residual flatness <= 0.24111443758
      reject  (genuine score 0.12)
    else
      accept  (genuine score 1)
  else
    reject  (genuine score 0)
else
  if Residual flatness <= 0.251282125711
    if Template correlation variance <= 1.98533571165e-05
      reject  (genuine score 0)
    else
      reject  (genuine score 0.3)
  else
    accept  (genuine score 1)
```

### Hardware trial candidate tree

The desktop tree uses these train medians when a feature is undefined.

| Feature | Training median |
|---|---:|
| RIAV relative RMS | 0.0185136017 |
| RIIV relative RMS | 0.0105484198 |
| Template correlation variance | 1.4397183e-05 |
| DFA alpha1 | 0.555505611 |
| Poincaré SD1/SD2 | 1.02813209 |

```text
if RIAV relative RMS <= 0.0673276484013
  if RIIV relative RMS <= 0.00959557760507
    reject  (genuine score 0)
  else
    if DFA alpha1 <= 1.00729393959
      accept  (genuine score 0.789473684211)
    else
      reject  (genuine score 0.103896103896)
else
  if Template correlation variance <= 6.08497812209e-05
    if DFA alpha1 <= 1.22153508663
      reject  (genuine score 0.5)
    else
      reject  (genuine score 0)
  else
    accept  (genuine score 1)
```

Leaf genuine score equals the weighted real count divided by both weighted counts combined.

## Reproduction and checks

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
mkdir -p data
curl -fL -o data/bidmc_data.mat https://physionet.org/files/bidmc/1.0.0/bidmc_data.mat
.venv/bin/python -B experiment.py --check
```

The final command runs deterministic fixtures, verifies the data digest, fits both models, audits split and metric invariants, and regenerates this report plus its four plots entirely offline.

Recorded run `.venv/bin/python -B experiment.py --check` → exit status `0`.

Data SHA-256 `91865c2fffff70868875545f897542003d376a53262c7c0ead5b6e9109e884db`. [PhysioNet checksum](https://physionet.org/files/bidmc/1.0.0/SHA256SUMS.txt)

Runtime Python 3.9.6, numpy 1.26.4, scipy 1.13.1, scikit-learn 1.6.1, matplotlib 3.9.4, neurokit2 0.2.10.
