# Results on recorded data

- Data: `data`, participants: P02, P03, P04, P05, P06
- Evaluation: leave-one-participant-out. All numbers are on held-out events.
- Active channels: piezo1, piezo2, imu. Features: piezo (14 features), imu (10 features)
- Features: body signals around each event only. The injected flag, key timing, key codes and segment names are never model inputs.
- Band on the **right** hand. Keys of the other hand are **not judgeable**: they are left out of training, of every score below and of the session verdict. Not judgeable: 1732 of 4463 recorded events (38.8%); among human key presses 1146 of 2195 (52.2%). The hand comes from the key code (QWERTY). Space is not judgeable (either thumb); clicks are judged.
- Judged events: 1756 human, 975 from attack segments, 1359 time-shifted negatives.
- Time-shifted negatives: a shift landing within 250 ms of another real press is rejected and redrawn. Rejected draws: 12911. Human events left without a negative after 10 draws: 895.
- Decision threshold everywhere: probability ≥ 0.5 = human.
- scikit-learn 1.9.1 (the version train.py fitted the models with).

## Dataset per participant

Judged events per segment: recorded presses (keys of the band hand and clicks) that have features and a held-out score, as in sections 1-9. Lost samples: gaps in the band's sequence counter. CRC errors: band frames with a bad CRC (or unreadable lines, for a band in text mode), dropped by the recorder. Both summed over the takes used.

| segment | P02 | P03 | P04 | P05 | P06 |
|---|---|---|---|---|---|
| typing | 296 | 194 | 199 | 134 | 231 |
| mouse_click | 60 | 45 | 70 | 51 | 73 |
| captcha | 21 | 15 | 24 | 21 | 24 |
| drag | 19 | 17 | 17 | 13 | 19 |
| touchpad | 41 | 44 | 48 | 29 | 51 |
| attack_bot_rest | 60 | 53 | 54 | 50 | 63 |
| attack_bot_mimic | 54 | 54 | 52 | 54 | 46 |
| attack_bot_mouse | 49 | 48 | 50 | 55 | 58 |
| attack_no_wearer | 35 | 42 | 33 | 36 | 29 |
| **all judged events** | 635 | 512 | 547 | 443 | 594 |
| lost samples | 0 | 0 | 0 | 0 | 0 |
| CRC errors | 0 | 0 | 0 | 0 | 12 |
| takes used | 12 | 12 | 12 | 12 | 12 |

- No judged presses in: rest, cursor_trace, scroll (no presses, or only cursor and scroll events).

- Skipped take `P04/attack_no_wearer` (attack_no_wearer): no signal, band error: ClearCommError failed (PermissionError(13, 'Access is denied.', None, 5)). Not used anywhere in this report.

### Piezo response on mouse clicks

Median RMS of the 20 Hz high-passed piezo from 250 ms before to 100 ms after each real mouse click, divided by the RMS of the same channel over that person's rest recording. 1x = no rise above rest noise.

| participant | piezo1 | piezo2 | clicks |
|---|---|---|---|
| P02 | 1.6x | 1.4x | 60 |
| P03 | 2.8x | 2.5x | 45 |
| P04 | 1.1x | 3.9x | 70 |
| P05 | 0.9x | 0.6x | 51 |
| P06 | 0.9x | 1.3x | 73 |

- The rest recording is the person's own noise floor: if they moved during rest, the noise is higher and the ratio lower.

## 1. ROC per model

![ROC](figures/roc.png)

| model | AUC, all negatives | AUC vs attack segments | AUC vs time-shifted negatives |
|---|---|---|---|
| logreg | 0.893 | 0.914 | 0.877 |
| hgb | 0.935 | 0.945 | 0.928 |

### AUC per held-out participant

Each row: the models trained on the other participants, scored on this one.

| held out | human events | attack events | time-shifted negatives | logreg: all negatives | logreg: vs attacks | logreg: vs time-shifted | hgb: all negatives | hgb: vs attacks | hgb: vs time-shifted |
|---|---|---|---|---|---|---|---|---|---|
| P02 | 437 | 198 | 233 | 0.877 | 0.890 | 0.867 | 0.889 | 0.916 | 0.866 |
| P03 | 315 | 197 | 228 | 0.936 | 0.973 | 0.903 | 0.944 | 0.965 | 0.926 |
| P04 | 358 | 189 | 296 | 0.976 | 0.987 | 0.968 | 0.986 | 0.991 | 0.983 |
| P05 | 248 | 195 | 241 | 0.863 | 0.880 | 0.849 | 0.917 | 0.904 | 0.927 |
| P06 | 398 | 196 | 361 | 0.936 | 0.958 | 0.924 | 0.965 | 0.995 | 0.949 |

## 2. Sensor ablation

![Ablation](figures/ablation.png)

| sensors | logreg AUC | logreg accuracy | hgb AUC | hgb accuracy |
|---|---|---|---|---|
| piezo | 0.877 | 78.7% | 0.864 | 74.4% |
| all | 0.893 | 79.4% | 0.935 | 81.8% |

The pulse is not an event feature. It is a session state; see section 6.

## 3. Per input type (hgb, all sensors)

| input | human events | human events accepted | AUC vs bot events of the same kind | AUC vs own time-shifted events |
|---|---|---|---|---|
| keyboard | 1054 | 72.3% | 0.953 | 0.946 |
| click | 489 | 53.4% | 0.931 | 0.923 |
| touchpad | 213 | 56.8% | 0.929 | 0.856 |

## 4. Keyboard: all judged keys vs index finger of the band hand

| keys | human events | accepted as human | AUC vs bot keys |
|---|---|---|---|
| all judged keys | 1054 | 72.3% | 0.953 |
| index finger keys | 604 | 72.7% | 0.956 |
| other band-hand keys | 450 | 71.8% | 0.950 |

The finger is estimated from the key code. It is used for reporting only.

## 5. Lead time: when the finger signal starts relative to the press

![Lead time](figures/lead_time.png)

No onset detected (no flex/fsr channel, or no signal).

## 6. Rejection per attack and session verdict

| segment | truth | events | judged events | judged events rejected | wearer alive | wearer checking | wearer no pulse |
|---|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 420 | 260 | 87.3% | 100.0% | 0.0% | 0.0% |
| attack_bot_mouse | bot | 417 | 260 | 97.3% | 100.0% | 0.0% | 0.0% |
| attack_bot_rest | bot | 445 | 280 | 98.2% | 100.0% | 0.0% | 0.0% |
| attack_no_wearer | bot | 279 | 175 | 100.0% | 100.0% | 0.0% | 0.0% |
| captcha | human | 105 | 105 | 62.9% | 100.0% | 0.0% | 0.0% |
| drag | human | 85 | 85 | 55.3% | 100.0% | 0.0% | 0.0% |
| mouse_click | human | 299 | 299 | 38.5% | 100.0% | 0.0% | 0.0% |
| touchpad | human | 213 | 213 | 43.2% | 100.0% | 0.0% | 0.0% |
| typing | human | 2200 | 1054 | 27.7% | 100.0% | 0.0% | 0.0% |
| bot presses only unjudgeable keys (constructed) | bot | 165 | 0 | n/a | 100.0% | 0.0% | 0.0% |

Session verdict **without** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT |
|---|---|---|---|---|
| attack_bot_mimic | bot | 8.0% | 91.7% | 0.3% |
| attack_bot_mouse | bot | 0.0% | 98.7% | 1.3% |
| attack_bot_rest | bot | 0.0% | 100.0% | 0.0% |
| attack_no_wearer | bot | 0.0% | 99.6% | 0.4% |
| captcha | human | 16.7% | 83.3% | 0.0% |
| drag | human | 50.0% | 50.0% | 0.0% |
| mouse_click | human | 77.2% | 22.8% | 0.0% |
| touchpad | human | 64.9% | 35.1% | 0.0% |
| typing | human | 66.5% | 18.7% | 14.8% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% |

Session verdict **with** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT | SE_VERIFICA | FARA_PULS |
|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 8.0% | 91.7% | 0.3% | 0.0% | 0.0% |
| attack_bot_mouse | bot | 0.0% | 98.7% | 1.3% | 0.0% | 0.0% |
| attack_bot_rest | bot | 0.0% | 100.0% | 0.0% | 0.0% | 0.0% |
| attack_no_wearer | bot | 0.0% | 99.6% | 0.4% | 0.0% | 0.0% |
| captcha | human | 16.7% | 83.3% | 0.0% | 0.0% | 0.0% |
| drag | human | 50.0% | 50.0% | 0.0% | 0.0% | 0.0% |
| mouse_click | human | 77.2% | 22.8% | 0.0% | 0.0% | 0.0% |
| touchpad | human | 64.9% | 35.1% | 0.0% | 0.0% | 0.0% |
| typing | human | 66.5% | 18.7% | 14.8% | 0.0% | 0.0% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |

- Session score = share of human events among the last 10 judged events; OM if score ≥ 0.5, else BOT.
- NEVERIFICAT, never OM: more than 60 % of the last 20 events are not judgeable (or nothing was judged yet).
- Pulse gate (session state, strictly causal). A valid pulse = at least 3 regular beat-to-beat intervals from low-motion moments within the previous 15 s. FARA_PULS only when 60 s of quiet, measurable time (no motion in the previous 1.5 s) have added up without a valid pulse. Until then: SE_VERIFICA before the first valid pulse, alive after it. Time in which motion hides the pulse does not count. These parameters are placeholders to tune on real signal.
- Each segment is scored on its own and starts with no pulse history, so every segment begins in SE_VERIFICA.
- Verdict shares are over all events after the first 9 of each segment.
- Time-shifted human events (replay with wrong timing): 93.7% rejected (1359 events).

## 7. How many events for a correct verdict in 95 % of cases

![Events needed](figures/events_needed.png)

Majority vote over N consecutive judged events of one segment, without the pulse gate. "Correct" = OM on human segments and BOT on attack segments, both at least 95 %.

- All judged events: **not reached within 30**
- Counting only index finger keys on the keyboard: **not reached within 30**

## 8. Keys in the relay: no key code, every key is scored

The relay (`--judge model`) gets a key class, not the key, so keys of the hand without the band and space cannot be set aside as in sections 1-7. Share of key presses that come out `bound`:

| segment | truth | key presses | bound, rule off (default) | bound, --key-context-s 1.5 |
|---|---|---|---|---|
| attack_bot_mimic | bot | 372 | 12.1% | 35.5% |
| attack_bot_mouse | bot | 368 | 3.5% | 13.0% |
| attack_bot_rest | bot | 399 | 2.3% | 7.8% |
| attack_no_wearer | bot | 248 | 0.0% | 0.0% |
| touchpad | human | 1 | 0.0% | 0.0% |
| typing | human | 2194 | 53.7% | 94.2% |

- Rule (`--key-context-s`, off by default): a key press the model does not call human is still `bound` if the model called a press human in the 1.5 s before it.
- **Risk with the rule on: a USB robot passes if it types while the wearer is typing too.** The attack segments here have no wearer typing at the same time, so this table does not measure that risk.
- The verifier's exam policy needs at least 80 % of inputs `human`.

## 9. Baseline: the team's rule against the models

Share of presses (clicks and keys) that come out `bound`. High is good on human segments, low is good on attack segments. Same events for all three: the judged, recorded presses of the held-out participant.

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 260 | 35.0% | 18.1% | 12.7% |
| attack_bot_mouse | bot | 260 | 42.3% | 7.7% | 2.7% |
| attack_bot_rest | bot | 280 | 32.5% | 3.2% | 1.8% |
| attack_no_wearer | bot | 175 | 18.3% | 0.0% | 0.0% |
| captcha | human | 105 | 78.1% | 81.9% | 37.1% |
| drag | human | 85 | 32.9% | 57.6% | 44.7% |
| mouse_click | human | 299 | 52.2% | 70.2% | 61.5% |
| touchpad | human | 213 | 32.9% | 63.4% | 56.8% |
| typing | human | 1054 | 47.5% | 65.7% | 72.3% |
| **all human segments** | human | 1756 | 47.7% | 66.8% | 65.1% |
| **all attack segments** | bot | 975 | 33.2% | 7.8% | 4.6% |

- Team rule: `packages/app/perplex_app/judge.py`, imported unchanged and fed each recording as a live stream (`ml/baseline.py`). Bound = on any wired piezo, activity above median + 3 MAD of the quiet baseline starts 20-300 ms before the press. Their defaults, 1 kHz.
- The rule needs no training. The models are trained on the other participants.
- Models: bound = probability >= 0.5, all sensors.

### 9. P02 held out

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 54 | 27.8% | 9.3% | 16.7% |
| attack_bot_mouse | bot | 49 | 55.1% | 14.3% | 4.1% |
| attack_bot_rest | bot | 60 | 43.3% | 3.3% | 0.0% |
| attack_no_wearer | bot | 35 | 17.1% | 0.0% | 0.0% |
| captcha | human | 21 | 95.2% | 85.7% | 23.8% |
| drag | human | 19 | 26.3% | 47.4% | 15.8% |
| mouse_click | human | 60 | 70.0% | 61.7% | 56.7% |
| touchpad | human | 41 | 14.6% | 39.0% | 80.5% |
| typing | human | 296 | 44.6% | 48.6% | 64.2% |
| **all human segments** | human | 437 | 46.9% | 51.3% | 60.6% |
| **all attack segments** | bot | 198 | 37.4% | 7.1% | 5.6% |

### 9. P03 held out

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 54 | 44.4% | 31.5% | 24.1% |
| attack_bot_mouse | bot | 48 | 41.7% | 4.2% | 0.0% |
| attack_bot_rest | bot | 53 | 32.1% | 0.0% | 0.0% |
| attack_no_wearer | bot | 42 | 16.7% | 0.0% | 0.0% |
| captcha | human | 15 | 93.3% | 93.3% | 73.3% |
| drag | human | 17 | 70.6% | 94.1% | 64.7% |
| mouse_click | human | 45 | 75.6% | 88.9% | 77.8% |
| touchpad | human | 44 | 63.6% | 88.6% | 70.5% |
| typing | human | 194 | 58.8% | 92.8% | 87.6% |
| **all human segments** | human | 315 | 64.1% | 91.7% | 81.9% |
| **all attack segments** | bot | 197 | 34.5% | 9.6% | 6.6% |

### 9. P04 held out

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 52 | 42.3% | 9.6% | 1.9% |
| attack_bot_mouse | bot | 50 | 46.0% | 14.0% | 4.0% |
| attack_bot_rest | bot | 54 | 29.6% | 0.0% | 0.0% |
| attack_no_wearer | bot | 33 | 24.2% | 0.0% | 0.0% |
| captcha | human | 24 | 91.7% | 100.0% | 33.3% |
| drag | human | 17 | 47.1% | 41.2% | 58.8% |
| mouse_click | human | 70 | 71.4% | 80.0% | 70.0% |
| touchpad | human | 48 | 29.2% | 100.0% | 77.1% |
| typing | human | 199 | 44.2% | 100.0% | 97.0% |
| **all human segments** | human | 358 | 50.8% | 93.3% | 83.0% |
| **all attack segments** | bot | 189 | 36.5% | 6.3% | 1.6% |

### 9. P05 held out

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 54 | 25.9% | 37.0% | 18.5% |
| attack_bot_mouse | bot | 55 | 38.2% | 7.3% | 5.5% |
| attack_bot_rest | bot | 50 | 28.0% | 14.0% | 10.0% |
| attack_no_wearer | bot | 36 | 22.2% | 0.0% | 0.0% |
| captcha | human | 21 | 33.3% | 47.6% | 38.1% |
| drag | human | 13 | 15.4% | 61.5% | 53.8% |
| mouse_click | human | 51 | 31.4% | 45.1% | 51.0% |
| touchpad | human | 29 | 55.2% | 48.3% | 37.9% |
| typing | human | 134 | 61.9% | 98.5% | 94.8% |
| **all human segments** | human | 248 | 50.0% | 75.4% | 72.2% |
| **all attack segments** | bot | 195 | 29.2% | 15.9% | 9.2% |

### 9. P06 held out

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 46 | 34.8% | 0.0% | 0.0% |
| attack_bot_mouse | bot | 58 | 32.8% | 0.0% | 0.0% |
| attack_bot_rest | bot | 63 | 28.6% | 0.0% | 0.0% |
| attack_no_wearer | bot | 29 | 10.3% | 0.0% | 0.0% |
| captcha | human | 24 | 79.2% | 83.3% | 29.2% |
| drag | human | 19 | 5.3% | 47.4% | 36.8% |
| mouse_click | human | 73 | 19.2% | 74.0% | 54.8% |
| touchpad | human | 51 | 11.8% | 35.3% | 17.6% |
| typing | human | 231 | 36.4% | 16.5% | 35.5% |
| **all human segments** | human | 398 | 31.2% | 34.9% | 36.4% |
| **all attack segments** | bot | 196 | 28.6% | 0.0% | 0.0% |

## Per-wearer threshold calibration

**Recorded data** (not synthetic): 5 people (P02, P03, P04, P05, P06), right forearm, channels piezo1, piezo2, imu, logistic regression from `train.py`, leave-one-participant-out. 4090 judged events: 1756 real presses, 1359 time-shifted negatives, 975 bot events. With 5 people each model is trained on 4 people.

Calibration: the real presses in the first N s of the held-out person's typing and of their mouse_click (N s of each), plus the time-shifted negatives made from those presses. Threshold = best balanced accuracy on that set. No attack data in calibration; calibration events are never scored. Scored: every other judged event of the person (later typing / mouse_click, captcha, drag, touchpad, attacks). Accepted = called human. Cells: share (accepted / events).

- P02, N = 30 s: threshold 0.219 (balanced accuracy 75% on 85 presses + 61 time-shifted negatives); scored 722 events.
- P02, N = 60 s: threshold 0.040 (balanced accuracy 78% on 204 presses + 94 time-shifted negatives); scored 570 events.
- P02, N = 120 s: threshold 0.040 (balanced accuracy 81% on 356 presses + 152 time-shifted negatives); scored 360 events.
- P03, N = 30 s: threshold 0.691 (balanced accuracy 91% on 60 presses + 42 time-shifted negatives); scored 638 events.
- P03, N = 60 s: threshold 0.686 (balanced accuracy 88% on 136 presses + 93 time-shifted negatives); scored 511 events.
- P03, N = 120 s: threshold 0.687 (balanced accuracy 85% on 239 presses + 151 time-shifted negatives); scored 350 events.
- P04, N = 30 s: threshold 0.157 (balanced accuracy 94% on 75 presses + 59 time-shifted negatives); scored 709 events.
- P04, N = 60 s: threshold 0.204 (balanced accuracy 97% on 155 presses + 123 time-shifted negatives); scored 565 events.
- P04, N = 120 s: threshold 0.278 (balanced accuracy 95% on 269 presses + 207 time-shifted negatives); scored 367 events.
- P05, N = 30 s: threshold 0.696 (balanced accuracy 85% on 52 presses + 51 time-shifted negatives); scored 581 events.
- P05, N = 60 s: threshold 0.703 (balanced accuracy 81% on 118 presses + 113 time-shifted negatives); scored 453 events.
- P05, N = 120 s: threshold 0.703 (balanced accuracy 82% on 185 presses + 178 time-shifted negatives); scored 321 events.
- P06, N = 30 s: threshold 0.064 (balanced accuracy 85% on 94 presses + 83 time-shifted negatives); scored 778 events.
- P06, N = 60 s: threshold 0.068 (balanced accuracy 85% on 177 presses + 153 time-shifted negatives); scored 625 events.
- P06, N = 120 s: threshold 0.067 (balanced accuracy 87% on 304 presses + 267 time-shifted negatives); scored 384 events.

### P02 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 46% (163/352) | 66% (231/352) |
| time-shifted negatives accepted | 3% (6/172) | 10% (17/172) |
| bot events accepted: attack_bot_rest | 3% (2/60) | 5% (3/60) |
| bot events accepted: attack_bot_mimic | 9% (5/54) | 20% (11/54) |
| bot events accepted: attack_bot_mouse | 14% (7/49) | 18% (9/49) |
| bot events accepted: attack_no_wearer | 0% (0/35) | 0% (0/35) |
| bot events accepted: all attacks | 7% (14/198) | 12% (23/198) |

### P02 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 47% (110/233) | 91% (212/233) |
| time-shifted negatives accepted | 4% (6/139) | 27% (37/139) |
| bot events accepted: attack_bot_rest | 3% (2/60) | 7% (4/60) |
| bot events accepted: attack_bot_mimic | 9% (5/54) | 44% (24/54) |
| bot events accepted: attack_bot_mouse | 14% (7/49) | 45% (22/49) |
| bot events accepted: attack_no_wearer | 0% (0/35) | 3% (1/35) |
| bot events accepted: all attacks | 7% (14/198) | 26% (51/198) |

### P02 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 53% (43/81) | 93% (75/81) |
| time-shifted negatives accepted | 7% (6/81) | 33% (27/81) |
| bot events accepted: attack_bot_rest | 3% (2/60) | 7% (4/60) |
| bot events accepted: attack_bot_mimic | 9% (5/54) | 44% (24/54) |
| bot events accepted: attack_bot_mouse | 14% (7/49) | 45% (22/49) |
| bot events accepted: attack_no_wearer | 0% (0/35) | 3% (1/35) |
| bot events accepted: all attacks | 7% (14/198) | 26% (51/198) |

### P03 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 90% (229/255) | 83% (212/255) |
| time-shifted negatives accepted | 27% (51/186) | 19% (36/186) |
| bot events accepted: attack_bot_rest | 0% (0/53) | 0% (0/53) |
| bot events accepted: attack_bot_mimic | 31% (17/54) | 20% (11/54) |
| bot events accepted: attack_bot_mouse | 4% (2/48) | 2% (1/48) |
| bot events accepted: attack_no_wearer | 0% (0/42) | 0% (0/42) |
| bot events accepted: all attacks | 10% (19/197) | 6% (12/197) |

### P03 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 89% (159/179) | 83% (149/179) |
| time-shifted negatives accepted | 30% (40/135) | 22% (30/135) |
| bot events accepted: attack_bot_rest | 0% (0/53) | 0% (0/53) |
| bot events accepted: attack_bot_mimic | 31% (17/54) | 20% (11/54) |
| bot events accepted: attack_bot_mouse | 4% (2/48) | 2% (1/48) |
| bot events accepted: attack_no_wearer | 0% (0/42) | 0% (0/42) |
| bot events accepted: all attacks | 10% (19/197) | 6% (12/197) |

### P03 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 91% (69/76) | 82% (62/76) |
| time-shifted negatives accepted | 31% (24/77) | 22% (17/77) |
| bot events accepted: attack_bot_rest | 0% (0/53) | 0% (0/53) |
| bot events accepted: attack_bot_mimic | 31% (17/54) | 20% (11/54) |
| bot events accepted: attack_bot_mouse | 4% (2/48) | 2% (1/48) |
| bot events accepted: attack_no_wearer | 0% (0/42) | 0% (0/42) |
| bot events accepted: all attacks | 10% (19/197) | 6% (12/197) |

### P04 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 95% (269/283) | 99% (279/283) |
| time-shifted negatives accepted | 13% (30/237) | 23% (55/237) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 10% (5/52) | 25% (13/52) |
| bot events accepted: attack_bot_mouse | 14% (7/50) | 36% (18/50) |
| bot events accepted: attack_no_wearer | 0% (0/33) | 0% (0/33) |
| bot events accepted: all attacks | 6% (12/189) | 16% (31/189) |

### P04 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 94% (190/203) | 98% (198/203) |
| time-shifted negatives accepted | 17% (30/173) | 28% (49/173) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 10% (5/52) | 17% (9/52) |
| bot events accepted: attack_bot_mouse | 14% (7/50) | 30% (15/50) |
| bot events accepted: attack_no_wearer | 0% (0/33) | 0% (0/33) |
| bot events accepted: all attacks | 6% (12/189) | 13% (24/189) |

### P04 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 89% (79/89) | 93% (83/89) |
| time-shifted negatives accepted | 25% (22/89) | 33% (29/89) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 10% (5/52) | 12% (6/52) |
| bot events accepted: attack_bot_mouse | 14% (7/50) | 26% (13/50) |
| bot events accepted: attack_no_wearer | 0% (0/33) | 0% (0/33) |
| bot events accepted: all attacks | 6% (12/189) | 10% (19/189) |

### P05 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 73% (143/196) | 59% (116/196) |
| time-shifted negatives accepted | 21% (40/190) | 12% (22/190) |
| bot events accepted: attack_bot_rest | 14% (7/50) | 12% (6/50) |
| bot events accepted: attack_bot_mimic | 37% (20/54) | 24% (13/54) |
| bot events accepted: attack_bot_mouse | 7% (4/55) | 4% (2/55) |
| bot events accepted: attack_no_wearer | 0% (0/36) | 0% (0/36) |
| bot events accepted: all attacks | 16% (31/195) | 11% (21/195) |

### P05 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 69% (90/130) | 50% (65/130) |
| time-shifted negatives accepted | 20% (25/128) | 9% (11/128) |
| bot events accepted: attack_bot_rest | 14% (7/50) | 10% (5/50) |
| bot events accepted: attack_bot_mimic | 37% (20/54) | 24% (13/54) |
| bot events accepted: attack_bot_mouse | 7% (4/55) | 4% (2/55) |
| bot events accepted: attack_no_wearer | 0% (0/36) | 0% (0/36) |
| bot events accepted: all attacks | 16% (31/195) | 10% (20/195) |

### P05 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 51% (32/63) | 21% (13/63) |
| time-shifted negatives accepted | 17% (11/63) | 8% (5/63) |
| bot events accepted: attack_bot_rest | 14% (7/50) | 10% (5/50) |
| bot events accepted: attack_bot_mimic | 37% (20/54) | 24% (13/54) |
| bot events accepted: attack_bot_mouse | 7% (4/55) | 4% (2/55) |
| bot events accepted: attack_no_wearer | 0% (0/36) | 0% (0/36) |
| bot events accepted: all attacks | 16% (31/195) | 10% (20/195) |

### P06 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 36% (108/304) | 91% (277/304) |
| time-shifted negatives accepted | 2% (5/278) | 18% (49/278) |
| bot events accepted: attack_bot_rest | 0% (0/63) | 13% (8/63) |
| bot events accepted: attack_bot_mimic | 0% (0/46) | 17% (8/46) |
| bot events accepted: attack_bot_mouse | 0% (0/58) | 0% (0/58) |
| bot events accepted: attack_no_wearer | 0% (0/29) | 38% (11/29) |
| bot events accepted: all attacks | 0% (0/196) | 14% (27/196) |

### P06 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 34% (75/221) | 90% (199/221) |
| time-shifted negatives accepted | 2% (4/208) | 16% (33/208) |
| bot events accepted: attack_bot_rest | 0% (0/63) | 13% (8/63) |
| bot events accepted: attack_bot_mimic | 0% (0/46) | 17% (8/46) |
| bot events accepted: attack_bot_mouse | 0% (0/58) | 0% (0/58) |
| bot events accepted: attack_no_wearer | 0% (0/29) | 31% (9/29) |
| bot events accepted: all attacks | 0% (0/196) | 13% (25/196) |

### P06 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 50% (47/94) | 88% (83/94) |
| time-shifted negatives accepted | 3% (3/94) | 18% (17/94) |
| bot events accepted: attack_bot_rest | 0% (0/63) | 13% (8/63) |
| bot events accepted: attack_bot_mimic | 0% (0/46) | 17% (8/46) |
| bot events accepted: attack_bot_mouse | 0% (0/58) | 0% (0/58) |
| bot events accepted: attack_no_wearer | 0% (0/29) | 31% (9/29) |
| bot events accepted: all attacks | 0% (0/196) | 13% (25/196) |

### Average over 5 people (mean of the per-person shares)

| | N = 30 s: fixed | N = 30 s: calibrated | N = 60 s: fixed | N = 60 s: calibrated | N = 120 s: fixed | N = 120 s: calibrated |
|---|---|---|---|---|---|---|
| real presses accepted | 68% | 80% | 67% | 82% | 67% | 75% |
| time-shifted negatives accepted | 13% | 16% | 15% | 20% | 17% | 23% |
| bot events accepted: attack_bot_rest | 3% | 6% | 3% | 6% | 3% | 6% |
| bot events accepted: attack_bot_mimic | 17% | 21% | 17% | 25% | 17% | 24% |
| bot events accepted: attack_bot_mouse | 8% | 12% | 8% | 16% | 8% | 15% |
| bot events accepted: attack_no_wearer | 0% | 8% | 0% | 7% | 0% | 7% |
| bot events accepted: all attacks | 8% | 12% | 8% | 14% | 8% | 13% |

- On average, N = 30 s: real presses accepted 68% -> 80%, time-shifted negatives 13% -> 16%, bot events 8% -> 12% (**more bots accepted**).
- On average, N = 60 s: real presses accepted 67% -> 82%, time-shifted negatives 15% -> 20%, bot events 8% -> 14% (**more bots accepted**).
- On average, N = 120 s: real presses accepted 67% -> 75%, time-shifted negatives 17% -> 23%, bot events 8% -> 13% (**more bots accepted**).

**Where calibration makes things worse** (fewer real presses accepted, or more negatives / bots accepted):

- P02, time-shifted negatives accepted: 3% -> 10% (N = 30 s), 4% -> 27% (N = 60 s), 7% -> 33% (N = 120 s)
- P02, bot events accepted: attack_bot_rest: 3% -> 5% (N = 30 s), 3% -> 7% (N = 60 s), 3% -> 7% (N = 120 s)
- P02, bot events accepted: attack_bot_mimic: 9% -> 20% (N = 30 s), 9% -> 44% (N = 60 s), 9% -> 44% (N = 120 s)
- P02, bot events accepted: attack_bot_mouse: 14% -> 18% (N = 30 s), 14% -> 45% (N = 60 s), 14% -> 45% (N = 120 s)
- P02, bot events accepted: attack_no_wearer: 0% -> 3% (N = 60 s), 0% -> 3% (N = 120 s)
- P02, bot events accepted: all attacks: 7% -> 12% (N = 30 s), 7% -> 26% (N = 60 s), 7% -> 26% (N = 120 s)
- P03, real presses accepted: 90% -> 83% (N = 30 s), 89% -> 83% (N = 60 s), 91% -> 82% (N = 120 s)
- P04, time-shifted negatives accepted: 13% -> 23% (N = 30 s), 17% -> 28% (N = 60 s), 25% -> 33% (N = 120 s)
- P04, bot events accepted: attack_bot_mimic: 10% -> 25% (N = 30 s), 10% -> 17% (N = 60 s), 10% -> 12% (N = 120 s)
- P04, bot events accepted: attack_bot_mouse: 14% -> 36% (N = 30 s), 14% -> 30% (N = 60 s), 14% -> 26% (N = 120 s)
- P04, bot events accepted: all attacks: 6% -> 16% (N = 30 s), 6% -> 13% (N = 60 s), 6% -> 10% (N = 120 s)
- P05, real presses accepted: 73% -> 59% (N = 30 s), 69% -> 50% (N = 60 s), 51% -> 21% (N = 120 s)
- P06, time-shifted negatives accepted: 2% -> 18% (N = 30 s), 2% -> 16% (N = 60 s), 3% -> 18% (N = 120 s)
- P06, bot events accepted: attack_bot_rest: 0% -> 13% (N = 30 s), 0% -> 13% (N = 60 s), 0% -> 13% (N = 120 s)
- P06, bot events accepted: attack_bot_mimic: 0% -> 17% (N = 30 s), 0% -> 17% (N = 60 s), 0% -> 17% (N = 120 s)
- P06, bot events accepted: attack_no_wearer: 0% -> 38% (N = 30 s), 0% -> 31% (N = 60 s), 0% -> 31% (N = 120 s)
- P06, bot events accepted: all attacks: 0% -> 14% (N = 30 s), 0% -> 13% (N = 60 s), 0% -> 13% (N = 120 s)

- 1 time-shifted negatives had no press row before them (press without features); their own time was used to place them.

## Deep model on the raw band signal (GPU)

**Recorded data**, 5 people (P02, P03, P04, P05, P06), leave-one-participant-out, 4090 judged events (1756 real presses, 1359 time-shifted negatives, 975 bot events), the same events as the sections above. Script: `experiments/deep_band.py`, 3 nets per fold, up to 3000 steps each, on NVIDIA RTX 2000 Ada Generation Laptop GPU.

One causal network (temporal convolutions, ~5 s of context, 160 ms look-ahead like the live judge) reads piezo1 and piezo2 at 1000 Hz and the IMU. No key codes, no timing between events, no cursor. Every 10 ms it gives four answers: press (none / key / click), activity, the cursor velocity the arm implies, and the finger of a right-hand key. Training augments placement: random gain per piezo (x1/3 to x3), noise, a piezo dropped, the band rotated up to 25 degrees. An event's score is P(its kind) at its time.

Inputs are relative to the wearer: each piezo is divided by its median level over the past 20 s (that level is a separate input), and the IMU loses its own mean over the past 1-2 s (no gravity, no gyro bias). Each fold trains 3 nets; each holds back a different training person for early stopping and for its threshold (5 % of that person's negatives pass), so a threshold always comes from someone the net has not seen, never from the held-out person. The ensemble score is the mean margin above each net's own threshold (>= 0.5 = human). "At 5 % negatives" columns instead fix the held-out person's own negatives at 5 %, the same for every model: they compare ranking, not a threshold you could ship.

### Press check per held-out person

| held out | AUC deep | AUC logreg | AUC hgb | AUC deep + hgb | real accepted at 5 % negatives: deep / logreg / hgb / deep + hgb |
|---|---|---|---|---|---|
| P02 | 0.775 | 0.877 | 0.889 | 0.879 | 22% / 27% / 42% / 38% |
| P03 | 0.905 | 0.936 | 0.944 | 0.955 | 63% / 63% / 67% / 80% |
| P04 | 0.985 | 0.976 | 0.986 | 0.996 | 94% / 87% / 92% / 99% |
| P05 | 0.852 | 0.863 | 0.917 | 0.925 | 52% / 53% / 62% / 67% |
| P06 | 0.844 | 0.936 | 0.965 | 0.959 | 39% / 63% / 81% / 73% |
| mean | 0.872 | 0.918 | 0.940 | 0.943 | 54% / 59% / 69% / 72% |

Deep model at the threshold from the training people (accepted = called human):

| held out | mean net threshold | real presses | keys | clicks | time-shifted | attack_bot_rest | attack_bot_mimic | attack_bot_mouse | attack_no_wearer | all attacks |
|---|---|---|---|---|---|---|---|---|---|---|
| P02 | 0.073 | 18% | 13% | 27% | 3% | 0% | 13% | 4% | 0% | 5% |
| P03 | 0.021 | 64% | 76% | 46% | 11% | 0% | 2% | 2% | 0% | 1% |
| P04 | 0.056 | 84% | 89% | 78% | 2% | 0% | 0% | 0% | 0% | 0% |
| P05 | 0.051 | 21% | 33% | 6% | 2% | 0% | 4% | 0% | 0% | 1% |
| P06 | 0.101 | 21% | 32% | 7% | 1% | 0% | 4% | 0% | 0% | 1% |

### Sessions: the mean score of k consecutive events

Real = k consecutive real presses of one recording; bot = k consecutive bot events of one attack recording. "At 1 % bots": real sessions accepted when the held-out person's bot sessions are fixed at 1 % (ranking only).

| k | AUC deep | AUC hgb | real at 1 % bots: deep | hgb | deep at its threshold: real / bot |
|---|---|---|---|---|---|
| 1 | 0.918 | 0.954 | 43% | 59% | 42% / 2% |
| 5 | 0.955 | 0.986 | 57% | 83% | 42% / 1% |
| 10 | 0.965 | 0.991 | 69% | 87% | 43% / 1% |
| 20 | 0.976 | 0.998 | 78% | 95% | 42% / 0% |

(Means over the held-out people.)

### Activity from the band alone (2 s windows)

| held out | windows | accuracy | balanced accuracy |
|---|---|---|---|
| P02 | 296 | 28% | 30% |
| P03 | 297 | 54% | 46% |
| P04 | 297 | 72% | 52% |
| P05 | 293 | 46% | 41% |
| P06 | 295 | 64% | 49% |

Confusion, all held-out windows (rows: what the wearer did, columns: what the model said):

| | still | typing | mouse | scroll | touchpad | fingers in the air | mouse faked in the air | band off |
|---|---|---|---|---|---|---|---|---|
| still | 121 | 0 | 52 | 1 | 0 | 0 | 13 | 10 |
| typing | 0 | 150 | 66 | 0 | 7 | 30 | 32 | 0 |
| mouse | 102 | 35 | 385 | 6 | 2 | 9 | 4 | 0 |
| scroll | 2 | 0 | 56 | 0 | 0 | 0 | 2 | 0 |
| touchpad | 0 | 35 | 72 | 0 | 14 | 7 | 7 | 0 |
| fingers in the air | 0 | 11 | 65 | 0 | 1 | 14 | 8 | 0 |
| mouse faked in the air | 20 | 8 | 26 | 0 | 0 | 6 | 39 | 0 |
| band off | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 60 |

### Cursor direction from the arm (real mouse, cursor moving >= 2 px per 10 ms)

"After 30 s calibration": a linear map from [the net's arm velocity, the IMU] to the cursor, fitted on 5-35 s of the held-out person's own mouse_click recording (those frames are not scored). It absorbs how the band sits on this arm (axes, sign, gain).

| held out | | frames | mean cosine | same half-plane | same of 4 directions (chance 25 %) | r(dx) | r(dy) |
|---|---|---|---|---|---|---|---|
| P02 | net alone | 11366 | -0.15 | 41% | 22% | -0.33 | -0.10 |
| P02 | after 30 s calibration | 11366 | 0.13 | 57% | 39% | 0.27 | 0.13 |
| P03 | net alone | 7773 | -0.05 | 46% | 29% | 0.05 | -0.07 |
| P03 | after 30 s calibration | 7773 | 0.23 | 64% | 41% | 0.31 | 0.23 |
| P04 | net alone | 11144 | 0.01 | 51% | 31% | 0.04 | 0.02 |
| P04 | after 30 s calibration | 11144 | 0.16 | 60% | 30% | 0.07 | 0.14 |
| P05 | net alone | 12105 | -0.34 | 30% | 15% | -0.38 | -0.07 |
| P05 | after 30 s calibration | 12105 | 0.37 | 73% | 46% | 0.56 | 0.15 |
| P06 | net alone | 11327 | -0.48 | 22% | 11% | -0.60 | 0.03 |
| P06 | after 30 s calibration | 11327 | 0.48 | 78% | 59% | 0.83 | 0.22 |

### Cursor check: did this arm move the cursor?

Cosine between the arm's cursor velocity and the real cursor over a window in which the cursor moved >= 50 px. Threshold from the training people: 5 % of their bot-cursor windows pass (with their own calibration in the calibrated rows). Cells: windows passed (windows). AUC: real mouse vs all bot windows.

| held out | | window | AUC | real mouse | touchpad (finger, not arm) | real mouse, cursor 3 s late | attack_bot_rest | attack_bot_mimic | attack_bot_mouse | attack_no_wearer |
|---|---|---|---|---|---|---|---|---|---|---|
| P02 | net alone | 2 s | 0.276 | 2% (92) | 4% (27) | 1% (93) | 14% (7) | 14% (7) | 9% (11) | 0% (6) |
| P02 | net alone | 6 s | 0.204 | 0% (30) | 0% (9) | 0% (30) | 0% (4) | 25% (4) | 0% (5) | 0% (2) |
| P02 | after 30 s calibration | 2 s | 0.697 | 18% (92) | 4% (27) | 9% (93) | 0% (7) | 0% (7) | 0% (11) | 0% (6) |
| P02 | after 30 s calibration | 6 s | 0.787 | 10% (30) | 0% (9) | 0% (30) | 0% (4) | 0% (4) | 0% (5) | 0% (2) |
| P03 | net alone | 2 s | 0.422 | 4% (84) | 7% (27) | 3% (90) | 0% (9) | 0% (8) | 11% (9) | 33% (3) |
| P03 | net alone | 6 s | 0.500 | 0% (30) | 0% (9) | 0% (30) | 0% (4) | 0% (4) | 0% (3) | 0% (2) |
| P03 | after 30 s calibration | 2 s | 0.805 | 18% (84) | 4% (27) | 0% (90) | 0% (9) | 0% (8) | 0% (9) | 0% (3) |
| P03 | after 30 s calibration | 6 s | 0.900 | 10% (30) | 0% (9) | 0% (30) | 0% (4) | 0% (4) | 0% (3) | 0% (2) |
| P04 | net alone | 2 s | 0.509 | 8% (93) | 12% (26) | 4% (91) | 22% (9) | 0% (10) | 11% (9) | 33% (6) |
| P04 | net alone | 6 s | 0.589 | 0% (30) | 0% (9) | 0% (30) | 0% (5) | 0% (5) | 0% (5) | 0% (3) |
| P04 | after 30 s calibration | 2 s | 0.581 | 10% (93) | 0% (26) | 3% (91) | 0% (9) | 0% (10) | 11% (9) | 17% (6) |
| P04 | after 30 s calibration | 6 s | 0.630 | 0% (30) | 0% (9) | 0% (30) | 0% (5) | 0% (5) | 0% (5) | 0% (3) |
| P05 | net alone | 2 s | 0.196 | 1% (92) | 7% (27) | 0% (92) | 0% (9) | 11% (9) | 10% (10) | 0% (5) |
| P05 | net alone | 6 s | 0.123 | 0% (30) | 0% (9) | 0% (30) | 0% (4) | 0% (5) | 0% (5) | 0% (2) |
| P05 | after 30 s calibration | 2 s | 0.837 | 43% (92) | 11% (27) | 3% (92) | 0% (9) | 11% (9) | 10% (10) | 20% (5) |
| P05 | after 30 s calibration | 6 s | 0.969 | 47% (30) | 0% (9) | 0% (30) | 0% (4) | 0% (5) | 0% (5) | 0% (2) |
| P06 | net alone | 2 s | 0.109 | 0% (94) | 0% (27) | 2% (93) | 0% (9) | 0% (9) | 0% (8) | 0% (9) |
| P06 | net alone | 6 s | 0.000 | 0% (30) | 0% (9) | 0% (30) | 0% (5) | 0% (5) | 0% (3) | 0% (4) |
| P06 | after 30 s calibration | 2 s | 0.977 | 77% (94) | 19% (27) | 1% (93) | 0% (9) | 0% (9) | 0% (8) | 0% (9) |
| P06 | after 30 s calibration | 6 s | 1.000 | 93% (30) | 11% (9) | 0% (30) | 0% (5) | 0% (5) | 0% (3) | 0% (4) |

### Finger of right-hand key presses

| held out | presses | balanced accuracy (chance 25 %) | accuracy | most common finger alone |
|---|---|---|---|---|
| P02 | 291 | 32% | 40% | 54% |
| P03 | 191 | 35% | 56% | 58% |
| P04 | 198 | 30% | 60% | 62% |
| P05 | 133 | 33% | 55% | 59% |
| P06 | 230 | 29% | 43% | 56% |

| | index | middle | ring | pinky |
|---|---|---|---|---|
| index | 452 | 41 | 57 | 48 |
| middle | 160 | 14 | 23 | 21 |
| ring | 77 | 15 | 13 | 29 |
| pinky | 50 | 3 | 4 | 36 |

Figure: the first held-out person (P02, band misplaced), the network alone (the cursor panel is before the 30 s calibration).

![deep model on held-out data](figures/deep_band.png)
