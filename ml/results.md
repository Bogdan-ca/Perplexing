# Results on recorded data

- Data: `data`, participants: P02, P03, P04, P05
- Evaluation: leave-one-participant-out. All numbers are on held-out events.
- Active channels: piezo1, piezo2, imu. Features: piezo (14 features), imu (10 features)
- Features: body signals around each event only. The injected flag, key timing, key codes and segment names are never model inputs.
- Band on the **right** hand. Keys of the other hand are **not judgeable**: they are left out of training, of every score below and of the session verdict. Not judgeable: 1396 of 3533 recorded events (39.5%); among human key presses 929 of 1748 (53.1%). The hand comes from the key code (QWERTY). Space is not judgeable (either thumb); clicks are judged.
- Judged events: 1358 human, 779 from attack segments, 998 time-shifted negatives.
- Time-shifted negatives: a shift landing within 250 ms of another real press is rejected and redrawn. Rejected draws: 10915. Human events left without a negative after 10 draws: 810.
- Decision threshold everywhere: probability ≥ 0.5 = human.
- scikit-learn 1.9.1 (the version train.py fitted the models with).

## Dataset per participant

Judged events per segment: recorded presses (keys of the band hand and clicks) that have features and a held-out score, as in sections 1-9. Lost samples: gaps in the band's sequence counter. CRC errors: band frames with a bad CRC (or unreadable lines, for a band in text mode), dropped by the recorder. Both summed over the takes used.

| segment | P02 | P03 | P04 | P05 |
|---|---|---|---|---|
| typing | 296 | 194 | 199 | 134 |
| mouse_click | 60 | 45 | 70 | 51 |
| captcha | 21 | 15 | 24 | 21 |
| drag | 19 | 17 | 17 | 13 |
| touchpad | 41 | 44 | 48 | 29 |
| attack_bot_rest | 60 | 53 | 54 | 50 |
| attack_bot_mimic | 54 | 54 | 52 | 54 |
| attack_bot_mouse | 49 | 48 | 50 | 55 |
| attack_no_wearer | 35 | 42 | 33 | 36 |
| **all judged events** | 635 | 512 | 547 | 443 |
| lost samples | 0 | 0 | 0 | 0 |
| CRC errors | 0 | 0 | 0 | 0 |
| takes used | 12 | 12 | 12 | 12 |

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

- The rest recording is the person's own noise floor: if they moved during rest, the noise is higher and the ratio lower.

## 1. ROC per model

![ROC](figures/roc.png)

| model | AUC, all negatives | AUC vs attack segments | AUC vs time-shifted negatives |
|---|---|---|---|
| logreg | 0.908 | 0.934 | 0.888 |
| hgb | 0.932 | 0.943 | 0.924 |

### AUC per held-out participant

Each row: the models trained on the other participants, scored on this one.

| held out | human events | attack events | time-shifted negatives | logreg: all negatives | logreg: vs attacks | logreg: vs time-shifted | hgb: all negatives | hgb: vs attacks | hgb: vs time-shifted |
|---|---|---|---|---|---|---|---|---|---|
| P02 | 437 | 198 | 233 | 0.891 | 0.907 | 0.877 | 0.899 | 0.925 | 0.877 |
| P03 | 315 | 197 | 228 | 0.939 | 0.980 | 0.904 | 0.945 | 0.962 | 0.931 |
| P04 | 358 | 189 | 296 | 0.972 | 0.981 | 0.967 | 0.985 | 0.990 | 0.982 |
| P05 | 248 | 195 | 241 | 0.866 | 0.881 | 0.853 | 0.906 | 0.884 | 0.923 |

## 2. Sensor ablation

![Ablation](figures/ablation.png)

| sensors | logreg AUC | logreg accuracy | hgb AUC | hgb accuracy |
|---|---|---|---|---|
| piezo | 0.888 | 81.5% | 0.878 | 76.7% |
| all | 0.908 | 81.7% | 0.932 | 83.1% |

The pulse is not an event feature. It is a session state; see section 6.

## 3. Per input type (hgb, all sensors)

| input | human events | human events accepted | AUC vs bot events of the same kind | AUC vs own time-shifted events |
|---|---|---|---|---|
| keyboard | 823 | 78.6% | 0.958 | 0.948 |
| click | 373 | 49.1% | 0.914 | 0.907 |
| touchpad | 162 | 67.3% | 0.948 | 0.855 |

## 4. Keyboard: all judged keys vs index finger of the band hand

| keys | human events | accepted as human | AUC vs bot keys |
|---|---|---|---|
| all judged keys | 823 | 78.6% | 0.958 |
| index finger keys | 474 | 81.6% | 0.962 |
| other band-hand keys | 349 | 74.5% | 0.952 |

The finger is estimated from the key code. It is used for reporting only.

## 5. Lead time: when the finger signal starts relative to the press

![Lead time](figures/lead_time.png)

No onset detected (no flex/fsr channel, or no signal).

## 6. Rejection per attack and session verdict

| segment | truth | events | judged events | judged events rejected | wearer alive | wearer checking | wearer no pulse |
|---|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 341 | 214 | 82.7% | 100.0% | 0.0% | 0.0% |
| attack_bot_mouse | bot | 322 | 202 | 97.5% | 100.0% | 0.0% | 0.0% |
| attack_bot_rest | bot | 350 | 217 | 97.7% | 100.0% | 0.0% | 0.0% |
| attack_no_wearer | bot | 233 | 146 | 100.0% | 100.0% | 0.0% | 0.0% |
| captcha | human | 81 | 81 | 56.8% | 100.0% | 0.0% | 0.0% |
| drag | human | 66 | 66 | 65.2% | 100.0% | 0.0% | 0.0% |
| mouse_click | human | 226 | 226 | 44.7% | 100.0% | 0.0% | 0.0% |
| touchpad | human | 162 | 162 | 32.7% | 100.0% | 0.0% | 0.0% |
| typing | human | 1752 | 823 | 21.4% | 100.0% | 0.0% | 0.0% |
| bot presses only unjudgeable keys (constructed) | bot | 133 | 0 | n/a | 100.0% | 0.0% | 0.0% |

Session verdict **without** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT |
|---|---|---|---|---|
| attack_bot_mimic | bot | 17.4% | 82.6% | 0.0% |
| attack_bot_mouse | bot | 0.0% | 98.3% | 1.7% |
| attack_bot_rest | bot | 0.0% | 100.0% | 0.0% |
| attack_no_wearer | bot | 0.0% | 99.5% | 0.5% |
| captcha | human | 28.9% | 71.1% | 0.0% |
| drag | human | 43.3% | 56.7% | 0.0% |
| mouse_click | human | 65.8% | 34.2% | 0.0% |
| touchpad | human | 82.5% | 17.5% | 0.0% |
| typing | human | 74.4% | 9.9% | 15.7% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% |

Session verdict **with** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT | SE_VERIFICA | FARA_PULS |
|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 17.4% | 82.6% | 0.0% | 0.0% | 0.0% |
| attack_bot_mouse | bot | 0.0% | 98.3% | 1.7% | 0.0% | 0.0% |
| attack_bot_rest | bot | 0.0% | 100.0% | 0.0% | 0.0% | 0.0% |
| attack_no_wearer | bot | 0.0% | 99.5% | 0.5% | 0.0% | 0.0% |
| captcha | human | 28.9% | 71.1% | 0.0% | 0.0% | 0.0% |
| drag | human | 43.3% | 56.7% | 0.0% | 0.0% | 0.0% |
| mouse_click | human | 65.8% | 34.2% | 0.0% | 0.0% | 0.0% |
| touchpad | human | 82.5% | 17.5% | 0.0% | 0.0% | 0.0% |
| typing | human | 74.4% | 9.9% | 15.7% | 0.0% | 0.0% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |

- Session score = share of human events among the last 10 judged events; OM if score ≥ 0.5, else BOT.
- NEVERIFICAT, never OM: more than 60 % of the last 20 events are not judgeable (or nothing was judged yet).
- Pulse gate (session state, strictly causal). A valid pulse = at least 3 regular beat-to-beat intervals from low-motion moments within the previous 15 s. FARA_PULS only when 60 s of quiet, measurable time (no motion in the previous 1.5 s) have added up without a valid pulse. Until then: SE_VERIFICA before the first valid pulse, alive after it. Time in which motion hides the pulse does not count. These parameters are placeholders to tune on real signal.
- Each segment is scored on its own and starts with no pulse history, so every segment begins in SE_VERIFICA.
- Verdict shares are over all events after the first 9 of each segment.
- Time-shifted human events (replay with wrong timing): 93.6% rejected (998 events).

## 7. How many events for a correct verdict in 95 % of cases

![Events needed](figures/events_needed.png)

Majority vote over N consecutive judged events of one segment, without the pulse gate. "Correct" = OM on human segments and BOT on attack segments, both at least 95 %.

- All judged events: **not reached within 30**
- Counting only index finger keys on the keyboard: **not reached within 30**

## 8. Keys in the relay: no key code, every key is scored

The relay (`--judge model`) gets a key class, not the key, so keys of the hand without the band and space cannot be set aside as in sections 1-7. Share of key presses that come out `bound`:

| segment | truth | key presses | bound, rule off (default) | bound, --key-context-s 1.5 |
|---|---|---|---|---|
| attack_bot_mimic | bot | 303 | 16.8% | 45.2% |
| attack_bot_mouse | bot | 282 | 2.1% | 11.3% |
| attack_bot_rest | bot | 314 | 1.9% | 7.6% |
| attack_no_wearer | bot | 211 | 0.0% | 0.0% |
| touchpad | human | 1 | 0.0% | 0.0% |
| typing | human | 1747 | 56.6% | 96.9% |

- Rule (`--key-context-s`, off by default): a key press the model does not call human is still `bound` if the model called a press human in the 1.5 s before it.
- **Risk with the rule on: a USB robot passes if it types while the wearer is typing too.** The attack segments here have no wearer typing at the same time, so this table does not measure that risk.
- The verifier's exam policy needs at least 80 % of inputs `human`.

## 9. Baseline: the team's rule against the models

Share of presses (clicks and keys) that come out `bound`. High is good on human segments, low is good on attack segments. Same events for all three: the judged, recorded presses of the held-out participant.

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 214 | 35.0% | 14.0% | 17.3% |
| attack_bot_mouse | bot | 202 | 45.0% | 5.4% | 2.5% |
| attack_bot_rest | bot | 217 | 33.6% | 4.1% | 2.3% |
| attack_no_wearer | bot | 146 | 19.9% | 0.7% | 0.0% |
| captcha | human | 81 | 77.8% | 67.9% | 43.2% |
| drag | human | 66 | 40.9% | 51.5% | 34.8% |
| mouse_click | human | 226 | 62.8% | 62.8% | 55.3% |
| touchpad | human | 162 | 39.5% | 63.6% | 67.3% |
| typing | human | 823 | 50.7% | 78.6% | 78.6% |
| **all human segments** | human | 1358 | 52.5% | 72.2% | 69.1% |
| **all attack segments** | bot | 779 | 34.4% | 6.5% | 6.0% |

- Team rule: `packages/app/perplex_app/judge.py`, imported unchanged and fed each recording as a live stream (`ml/baseline.py`). Bound = on any wired piezo, activity above median + 3 MAD of the quiet baseline starts 20-300 ms before the press. Their defaults, 1 kHz.
- The rule needs no training. The models are trained on the other participants.
- Models: bound = probability >= 0.5, all sensors.

### 9. P02 held out

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 54 | 27.8% | 9.3% | 18.5% |
| attack_bot_mouse | bot | 49 | 55.1% | 10.2% | 0.0% |
| attack_bot_rest | bot | 60 | 43.3% | 6.7% | 0.0% |
| attack_no_wearer | bot | 35 | 17.1% | 2.9% | 0.0% |
| captcha | human | 21 | 95.2% | 81.0% | 38.1% |
| drag | human | 19 | 26.3% | 52.6% | 10.5% |
| mouse_click | human | 60 | 70.0% | 71.7% | 58.3% |
| touchpad | human | 41 | 14.6% | 43.9% | 82.9% |
| typing | human | 296 | 44.6% | 55.7% | 56.1% |
| **all human segments** | human | 437 | 46.9% | 57.9% | 56.1% |
| **all attack segments** | bot | 198 | 37.4% | 7.6% | 5.1% |

### 9. P03 held out

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 54 | 44.4% | 27.8% | 33.3% |
| attack_bot_mouse | bot | 48 | 41.7% | 0.0% | 0.0% |
| attack_bot_rest | bot | 53 | 32.1% | 0.0% | 0.0% |
| attack_no_wearer | bot | 42 | 16.7% | 0.0% | 0.0% |
| captcha | human | 15 | 93.3% | 93.3% | 86.7% |
| drag | human | 17 | 70.6% | 88.2% | 70.6% |
| mouse_click | human | 45 | 75.6% | 91.1% | 80.0% |
| touchpad | human | 44 | 63.6% | 88.6% | 79.5% |
| typing | human | 194 | 58.8% | 94.8% | 88.7% |
| **all human segments** | human | 315 | 64.1% | 93.0% | 85.1% |
| **all attack segments** | bot | 197 | 34.5% | 7.6% | 9.1% |

### 9. P04 held out

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 52 | 42.3% | 0.0% | 0.0% |
| attack_bot_mouse | bot | 50 | 46.0% | 10.0% | 6.0% |
| attack_bot_rest | bot | 54 | 29.6% | 0.0% | 0.0% |
| attack_no_wearer | bot | 33 | 24.2% | 0.0% | 0.0% |
| captcha | human | 24 | 91.7% | 91.7% | 54.2% |
| drag | human | 17 | 47.1% | 47.1% | 52.9% |
| mouse_click | human | 70 | 71.4% | 68.6% | 67.1% |
| touchpad | human | 48 | 29.2% | 87.5% | 77.1% |
| typing | human | 199 | 44.2% | 84.4% | 94.5% |
| **all human segments** | human | 358 | 50.8% | 80.4% | 82.1% |
| **all attack segments** | bot | 189 | 36.5% | 2.6% | 1.6% |

### 9. P05 held out

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 54 | 25.9% | 18.5% | 16.7% |
| attack_bot_mouse | bot | 55 | 38.2% | 1.8% | 3.6% |
| attack_bot_rest | bot | 50 | 28.0% | 10.0% | 10.0% |
| attack_no_wearer | bot | 36 | 22.2% | 0.0% | 0.0% |
| captcha | human | 21 | 33.3% | 9.5% | 4.8% |
| drag | human | 13 | 15.4% | 7.7% | 0.0% |
| mouse_click | human | 51 | 31.4% | 19.6% | 13.7% |
| touchpad | human | 29 | 55.2% | 13.8% | 10.3% |
| typing | human | 134 | 61.9% | 97.0% | 90.3% |
| **all human segments** | human | 248 | 50.0% | 59.3% | 53.2% |
| **all attack segments** | bot | 195 | 29.2% | 8.2% | 8.2% |

## Per-wearer threshold calibration

**Recorded data** (not synthetic): 4 people (P02, P03, P04, P05), right forearm, channels piezo1, piezo2, imu, logistic regression from `train.py`, leave-one-participant-out. 3135 judged events: 1358 real presses, 998 time-shifted negatives, 779 bot events. With 4 people each model is trained on 3 people.

Calibration: the real presses in the first N s of the held-out person's typing and of their mouse_click (N s of each), plus the time-shifted negatives made from those presses. Threshold = best balanced accuracy on that set. No attack data in calibration; calibration events are never scored. Scored: every other judged event of the person (later typing / mouse_click, captcha, drag, touchpad, attacks). Accepted = called human. Cells: share (accepted / events).

- P02, N = 30 s: threshold 0.286 (balanced accuracy 77% on 85 presses + 61 time-shifted negatives); scored 722 events.
- P02, N = 60 s: threshold 0.107 (balanced accuracy 80% on 204 presses + 94 time-shifted negatives); scored 570 events.
- P02, N = 120 s: threshold 0.106 (balanced accuracy 83% on 356 presses + 152 time-shifted negatives); scored 360 events.
- P03, N = 30 s: threshold 0.820 (balanced accuracy 93% on 60 presses + 42 time-shifted negatives); scored 638 events.
- P03, N = 60 s: threshold 0.728 (balanced accuracy 88% on 136 presses + 93 time-shifted negatives); scored 511 events.
- P03, N = 120 s: threshold 0.728 (balanced accuracy 85% on 239 presses + 151 time-shifted negatives); scored 350 events.
- P04, N = 30 s: threshold 0.223 (balanced accuracy 96% on 75 presses + 59 time-shifted negatives); scored 709 events.
- P04, N = 60 s: threshold 0.223 (balanced accuracy 98% on 155 presses + 123 time-shifted negatives); scored 565 events.
- P04, N = 120 s: threshold 0.186 (balanced accuracy 97% on 269 presses + 207 time-shifted negatives); scored 367 events.
- P05, N = 30 s: threshold 0.345 (balanced accuracy 84% on 52 presses + 51 time-shifted negatives); scored 581 events.
- P05, N = 60 s: threshold 0.510 (balanced accuracy 82% on 118 presses + 113 time-shifted negatives); scored 453 events.
- P05, N = 120 s: threshold 0.393 (balanced accuracy 84% on 185 presses + 178 time-shifted negatives); scored 321 events.

### P02 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 55% (194/352) | 68% (241/352) |
| time-shifted negatives accepted | 8% (14/172) | 12% (21/172) |
| bot events accepted: attack_bot_rest | 7% (4/60) | 7% (4/60) |
| bot events accepted: attack_bot_mimic | 9% (5/54) | 15% (8/54) |
| bot events accepted: attack_bot_mouse | 10% (5/49) | 14% (7/49) |
| bot events accepted: attack_no_wearer | 3% (1/35) | 3% (1/35) |
| bot events accepted: all attacks | 8% (15/198) | 10% (20/198) |

### P02 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 54% (126/233) | 87% (203/233) |
| time-shifted negatives accepted | 8% (11/139) | 19% (27/139) |
| bot events accepted: attack_bot_rest | 7% (4/60) | 7% (4/60) |
| bot events accepted: attack_bot_mimic | 9% (5/54) | 33% (18/54) |
| bot events accepted: attack_bot_mouse | 10% (5/49) | 16% (8/49) |
| bot events accepted: attack_no_wearer | 3% (1/35) | 6% (2/35) |
| bot events accepted: all attacks | 8% (15/198) | 16% (32/198) |

### P02 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 56% (45/81) | 91% (74/81) |
| time-shifted negatives accepted | 11% (9/81) | 27% (22/81) |
| bot events accepted: attack_bot_rest | 7% (4/60) | 7% (4/60) |
| bot events accepted: attack_bot_mimic | 9% (5/54) | 33% (18/54) |
| bot events accepted: attack_bot_mouse | 10% (5/49) | 16% (8/49) |
| bot events accepted: attack_no_wearer | 3% (1/35) | 6% (2/35) |
| bot events accepted: all attacks | 8% (15/198) | 16% (32/198) |

### P03 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 91% (233/255) | 78% (200/255) |
| time-shifted negatives accepted | 31% (58/186) | 18% (34/186) |
| bot events accepted: attack_bot_rest | 0% (0/53) | 0% (0/53) |
| bot events accepted: attack_bot_mimic | 28% (15/54) | 11% (6/54) |
| bot events accepted: attack_bot_mouse | 0% (0/48) | 0% (0/48) |
| bot events accepted: attack_no_wearer | 0% (0/42) | 0% (0/42) |
| bot events accepted: all attacks | 8% (15/197) | 3% (6/197) |

### P03 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 91% (162/179) | 83% (148/179) |
| time-shifted negatives accepted | 34% (46/135) | 23% (31/135) |
| bot events accepted: attack_bot_rest | 0% (0/53) | 0% (0/53) |
| bot events accepted: attack_bot_mimic | 28% (15/54) | 17% (9/54) |
| bot events accepted: attack_bot_mouse | 0% (0/48) | 0% (0/48) |
| bot events accepted: attack_no_wearer | 0% (0/42) | 0% (0/42) |
| bot events accepted: all attacks | 8% (15/197) | 5% (9/197) |

### P03 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 89% (68/76) | 78% (59/76) |
| time-shifted negatives accepted | 34% (26/77) | 22% (17/77) |
| bot events accepted: attack_bot_rest | 0% (0/53) | 0% (0/53) |
| bot events accepted: attack_bot_mimic | 28% (15/54) | 17% (9/54) |
| bot events accepted: attack_bot_mouse | 0% (0/48) | 0% (0/48) |
| bot events accepted: attack_no_wearer | 0% (0/42) | 0% (0/42) |
| bot events accepted: all attacks | 8% (15/197) | 5% (9/197) |

### P04 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 85% (241/283) | 98% (277/283) |
| time-shifted negatives accepted | 8% (18/237) | 15% (35/237) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 0% (0/52) | 4% (2/52) |
| bot events accepted: attack_bot_mouse | 10% (5/50) | 24% (12/50) |
| bot events accepted: attack_no_wearer | 0% (0/33) | 9% (3/33) |
| bot events accepted: all attacks | 3% (5/189) | 9% (17/189) |

### P04 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 85% (172/203) | 97% (197/203) |
| time-shifted negatives accepted | 10% (18/173) | 20% (35/173) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 0% (0/52) | 4% (2/52) |
| bot events accepted: attack_bot_mouse | 10% (5/50) | 24% (12/50) |
| bot events accepted: attack_no_wearer | 0% (0/33) | 9% (3/33) |
| bot events accepted: all attacks | 3% (5/189) | 9% (17/189) |

### P04 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 81% (72/89) | 98% (87/89) |
| time-shifted negatives accepted | 16% (14/89) | 34% (30/89) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 0% (0/52) | 6% (3/52) |
| bot events accepted: attack_bot_mouse | 10% (5/50) | 26% (13/50) |
| bot events accepted: attack_no_wearer | 0% (0/33) | 9% (3/33) |
| bot events accepted: all attacks | 3% (5/189) | 10% (19/189) |

### P05 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 55% (108/196) | 67% (132/196) |
| time-shifted negatives accepted | 9% (17/190) | 17% (32/190) |
| bot events accepted: attack_bot_rest | 10% (5/50) | 12% (6/50) |
| bot events accepted: attack_bot_mimic | 19% (10/54) | 33% (18/54) |
| bot events accepted: attack_bot_mouse | 2% (1/55) | 2% (1/55) |
| bot events accepted: attack_no_wearer | 0% (0/36) | 0% (0/36) |
| bot events accepted: all attacks | 8% (16/195) | 13% (25/195) |

### P05 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 45% (59/130) | 45% (58/130) |
| time-shifted negatives accepted | 7% (9/128) | 7% (9/128) |
| bot events accepted: attack_bot_rest | 10% (5/50) | 10% (5/50) |
| bot events accepted: attack_bot_mimic | 19% (10/54) | 19% (10/54) |
| bot events accepted: attack_bot_mouse | 2% (1/55) | 2% (1/55) |
| bot events accepted: attack_no_wearer | 0% (0/36) | 0% (0/36) |
| bot events accepted: all attacks | 8% (16/195) | 8% (16/195) |

### P05 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 11% (7/63) | 24% (15/63) |
| time-shifted negatives accepted | 8% (5/63) | 11% (7/63) |
| bot events accepted: attack_bot_rest | 10% (5/50) | 12% (6/50) |
| bot events accepted: attack_bot_mimic | 19% (10/54) | 28% (15/54) |
| bot events accepted: attack_bot_mouse | 2% (1/55) | 2% (1/55) |
| bot events accepted: attack_no_wearer | 0% (0/36) | 0% (0/36) |
| bot events accepted: all attacks | 8% (16/195) | 11% (22/195) |

### Average over 4 people (mean of the per-person shares)

| | N = 30 s: fixed | N = 30 s: calibrated | N = 60 s: fixed | N = 60 s: calibrated | N = 120 s: fixed | N = 120 s: calibrated |
|---|---|---|---|---|---|---|
| real presses accepted | 72% | 78% | 69% | 78% | 59% | 73% |
| time-shifted negatives accepted | 14% | 16% | 15% | 17% | 17% | 24% |
| bot events accepted: attack_bot_rest | 4% | 5% | 4% | 4% | 4% | 5% |
| bot events accepted: attack_bot_mimic | 14% | 16% | 14% | 18% | 14% | 21% |
| bot events accepted: attack_bot_mouse | 6% | 10% | 6% | 11% | 6% | 11% |
| bot events accepted: attack_no_wearer | 1% | 3% | 1% | 4% | 1% | 4% |
| bot events accepted: all attacks | 7% | 9% | 7% | 9% | 7% | 11% |

- On average, N = 30 s: real presses accepted 72% -> 78%, time-shifted negatives 14% -> 16%, bot events 7% -> 9% (**more bots accepted**).
- On average, N = 60 s: real presses accepted 69% -> 78%, time-shifted negatives 15% -> 17%, bot events 7% -> 9% (**more bots accepted**).
- On average, N = 120 s: real presses accepted 59% -> 73%, time-shifted negatives 17% -> 24%, bot events 7% -> 11% (**more bots accepted**).

**Where calibration makes things worse** (fewer real presses accepted, or more negatives / bots accepted):

- P02, time-shifted negatives accepted: 8% -> 12% (N = 30 s), 8% -> 19% (N = 60 s), 11% -> 27% (N = 120 s)
- P02, bot events accepted: attack_bot_mimic: 9% -> 15% (N = 30 s), 9% -> 33% (N = 60 s), 9% -> 33% (N = 120 s)
- P02, bot events accepted: attack_bot_mouse: 10% -> 14% (N = 30 s), 10% -> 16% (N = 60 s), 10% -> 16% (N = 120 s)
- P02, bot events accepted: attack_no_wearer: 3% -> 6% (N = 60 s), 3% -> 6% (N = 120 s)
- P02, bot events accepted: all attacks: 8% -> 10% (N = 30 s), 8% -> 16% (N = 60 s), 8% -> 16% (N = 120 s)
- P03, real presses accepted: 91% -> 78% (N = 30 s), 91% -> 83% (N = 60 s), 89% -> 78% (N = 120 s)
- P04, time-shifted negatives accepted: 8% -> 15% (N = 30 s), 10% -> 20% (N = 60 s), 16% -> 34% (N = 120 s)
- P04, bot events accepted: attack_bot_mimic: 0% -> 4% (N = 30 s), 0% -> 4% (N = 60 s), 0% -> 6% (N = 120 s)
- P04, bot events accepted: attack_bot_mouse: 10% -> 24% (N = 30 s), 10% -> 24% (N = 60 s), 10% -> 26% (N = 120 s)
- P04, bot events accepted: attack_no_wearer: 0% -> 9% (N = 30 s), 0% -> 9% (N = 60 s), 0% -> 9% (N = 120 s)
- P04, bot events accepted: all attacks: 3% -> 9% (N = 30 s), 3% -> 9% (N = 60 s), 3% -> 10% (N = 120 s)
- P05, real presses accepted: 45% -> 45% (N = 60 s)
- P05, time-shifted negatives accepted: 9% -> 17% (N = 30 s), 8% -> 11% (N = 120 s)
- P05, bot events accepted: attack_bot_rest: 10% -> 12% (N = 30 s), 10% -> 12% (N = 120 s)
- P05, bot events accepted: attack_bot_mimic: 19% -> 33% (N = 30 s), 19% -> 28% (N = 120 s)
- P05, bot events accepted: all attacks: 8% -> 13% (N = 30 s), 8% -> 11% (N = 120 s)

- 1 time-shifted negatives had no press row before them (press without features); their own time was used to place them.
