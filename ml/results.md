# Results on recorded data

- Data: `data`, participants: P02, P04
- Evaluation: leave-one-participant-out. All numbers are on held-out events.
- Active channels: piezo1, piezo2, imu. Features: piezo (14 features), imu (10 features)
- Features: body signals around each event only. The injected flag, key timing, key codes and segment names are never model inputs.
- Band on the **right** hand. Keys of the other hand are **not judgeable**: they are left out of training, of every score below and of the session verdict. Not judgeable: 790 of 1972 recorded events (40.1%); among human key presses 560 of 1050 (53.3%). The hand comes from the key code (QWERTY). Space is not judgeable (either thumb); clicks are judged.
- Judged events: 795 human, 387 from attack segments, 521 time-shifted negatives.
- Time-shifted negatives: a shift landing within 250 ms of another real press is rejected and redrawn. Rejected draws: 7614. Human events left without a negative after 10 draws: 610.
- Decision threshold everywhere: probability ≥ 0.5 = human.

## 1. ROC per model

![ROC](figures/roc.png)

| model | AUC, all negatives | AUC vs attack segments | AUC vs time-shifted negatives |
|---|---|---|---|
| logreg | 0.865 | 0.896 | 0.842 |
| hgb | 0.829 | 0.823 | 0.834 |

## 2. Sensor ablation

![Ablation](figures/ablation.png)

| sensors | logreg AUC | logreg accuracy | hgb AUC | hgb accuracy |
|---|---|---|---|---|
| piezo | 0.827 | 77.9% | 0.839 | 65.4% |
| all | 0.865 | 78.0% | 0.829 | 66.4% |

The pulse is not an event feature. It is a session state; see section 6.

## 3. Per input type (hgb, all sensors)

| input | human events | human events accepted | AUC vs bot events of the same kind | AUC vs own time-shifted events |
|---|---|---|---|---|
| keyboard | 495 | 13.3% | 0.761 | 0.889 |
| click | 211 | 78.2% | 0.932 | 0.978 |
| touchpad | 89 | 65.2% | 0.886 | 0.707 |

## 4. Keyboard: all judged keys vs index finger of the band hand

| keys | human events | accepted as human | AUC vs bot keys |
|---|---|---|---|
| all judged keys | 495 | 13.3% | 0.761 |
| index finger keys | 284 | 14.4% | 0.764 |
| other band-hand keys | 211 | 11.8% | 0.757 |

The finger is estimated from the key code. It is used for reporting only.

## 5. Lead time: when the finger signal starts relative to the press

![Lead time](figures/lead_time.png)

No onset detected (no flex/fsr channel, or no signal).

## 6. Rejection per attack and session verdict

| segment | truth | events | judged events | judged events rejected | wearer alive | wearer checking | wearer no pulse |
|---|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 159 | 106 | 84.0% | 100.0% | 0.0% | 0.0% |
| attack_bot_mouse | bot | 160 | 99 | 90.9% | 100.0% | 0.0% | 0.0% |
| attack_bot_rest | bot | 190 | 114 | 98.2% | 100.0% | 0.0% | 0.0% |
| attack_no_wearer | bot | 108 | 68 | 100.0% | 100.0% | 0.0% | 0.0% |
| captcha | human | 45 | 45 | 26.7% | 100.0% | 0.0% | 0.0% |
| drag | human | 36 | 36 | 63.9% | 100.0% | 0.0% | 0.0% |
| mouse_click | human | 130 | 130 | 8.5% | 100.0% | 0.0% | 0.0% |
| touchpad | human | 89 | 89 | 34.8% | 100.0% | 0.0% | 0.0% |
| typing | human | 1055 | 495 | 86.7% | 100.0% | 0.0% | 0.0% |
| bot presses only unjudgeable keys (constructed) | bot | 76 | 0 | n/a | 100.0% | 0.0% | 0.0% |

Session verdict **without** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT |
|---|---|---|---|---|
| attack_bot_mimic | bot | 6.4% | 93.6% | 0.0% |
| attack_bot_mouse | bot | 0.0% | 97.9% | 2.1% |
| attack_bot_rest | bot | 0.0% | 100.0% | 0.0% |
| attack_no_wearer | bot | 0.0% | 98.9% | 1.1% |
| captcha | human | 100.0% | 0.0% | 0.0% |
| drag | human | 22.2% | 77.8% | 0.0% |
| mouse_click | human | 100.0% | 0.0% | 0.0% |
| touchpad | human | 59.2% | 40.8% | 0.0% |
| typing | human | 5.2% | 77.1% | 17.6% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% |

Session verdict **with** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT | SE_VERIFICA | FARA_PULS |
|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 6.4% | 93.6% | 0.0% | 0.0% | 0.0% |
| attack_bot_mouse | bot | 0.0% | 97.9% | 2.1% | 0.0% | 0.0% |
| attack_bot_rest | bot | 0.0% | 100.0% | 0.0% | 0.0% | 0.0% |
| attack_no_wearer | bot | 0.0% | 98.9% | 1.1% | 0.0% | 0.0% |
| captcha | human | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| drag | human | 22.2% | 77.8% | 0.0% | 0.0% | 0.0% |
| mouse_click | human | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| touchpad | human | 59.2% | 40.8% | 0.0% | 0.0% | 0.0% |
| typing | human | 5.2% | 77.1% | 17.6% | 0.0% | 0.0% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |

- Session score = share of human events among the last 10 judged events; OM if score ≥ 0.5, else BOT.
- NEVERIFICAT, never OM: more than 60 % of the last 20 events are not judgeable (or nothing was judged yet).
- Pulse gate (session state, strictly causal). A valid pulse = at least 3 regular beat-to-beat intervals from low-motion moments within the previous 15 s. FARA_PULS only when 60 s of quiet, measurable time (no motion in the previous 1.5 s) have added up without a valid pulse. Until then: SE_VERIFICA before the first valid pulse, alive after it. Time in which motion hides the pulse does not count. These parameters are placeholders to tune on real signal.
- Each segment is scored on its own and starts with no pulse history, so every segment begins in SE_VERIFICA.
- Verdict shares are over all events after the first 9 of each segment.
- Time-shifted human events (replay with wrong timing): 92.5% rejected (521 events).

## 7. How many events for a correct verdict in 95 % of cases

![Events needed](figures/events_needed.png)

Majority vote over N consecutive judged events of one segment, without the pulse gate. "Correct" = OM on human segments and BOT on attack segments, both at least 95 %.

- All judged events: **not reached within 30**
- Counting only index finger keys on the keyboard: **not reached within 30**

## 8. Keys in the relay: no key code, every key is scored

The relay (`--judge model`) gets a key class, not the key, so keys of the hand without the band and space cannot be set aside as in sections 1-7. Share of key presses that come out `bound`:

| segment | truth | key presses | bound, rule off (default) | bound, --key-context-s 1.5 |
|---|---|---|---|---|
| attack_bot_mimic | bot | 139 | 12.9% | 50.4% |
| attack_bot_mouse | bot | 140 | 8.6% | 31.4% |
| attack_bot_rest | bot | 174 | 0.6% | 5.2% |
| attack_no_wearer | bot | 96 | 0.0% | 0.0% |
| typing | human | 1050 | 7.3% | 40.4% |

- Rule (`--key-context-s`, off by default): a key press the model does not call human is still `bound` if the model called a press human in the 1.5 s before it.
- **Risk with the rule on: a USB robot passes if it types while the wearer is typing too.** The attack segments here have no wearer typing at the same time, so this table does not measure that risk.
- The verifier's exam policy needs at least 80 % of inputs `human`.

## 9. Baseline: the team's rule against the models

Share of presses (clicks and keys) that come out `bound`. High is good on human segments, low is good on attack segments. Same events for all three: the judged, recorded presses of the held-out participant.

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 106 | 34.9% | 17.0% | 16.0% |
| attack_bot_mouse | bot | 99 | 50.5% | 23.2% | 9.1% |
| attack_bot_rest | bot | 114 | 36.8% | 1.8% | 1.8% |
| attack_no_wearer | bot | 68 | 20.6% | 1.5% | 0.0% |
| captcha | human | 45 | 93.3% | 77.8% | 73.3% |
| drag | human | 36 | 36.1% | 55.6% | 36.1% |
| mouse_click | human | 130 | 70.8% | 76.9% | 91.5% |
| touchpad | human | 89 | 22.5% | 71.9% | 65.2% |
| typing | human | 495 | 44.4% | 76.8% | 13.3% |
| **all human segments** | human | 795 | 48.7% | 75.3% | 36.4% |
| **all attack segments** | bot | 387 | 37.0% | 11.4% | 7.2% |

- Team rule: `packages/app/perplex_app/judge.py`, imported unchanged and fed each recording as a live stream (`ml/baseline.py`). Bound = on any wired piezo, activity above median + 3 MAD of the quiet baseline starts 40-250 ms before the press. Their defaults, 1 kHz.
- The rule needs no training. The models are trained on the other participants.
- Models: bound = probability >= 0.5, all sensors.

## Per-wearer threshold calibration

**Recorded data** (not synthetic): 2 people (P02, P04), right forearm, channels piezo1, piezo2, imu, logistic regression from `train.py`, leave-one-participant-out. 1703 judged events: 795 real presses, 521 time-shifted negatives, 387 bot events. With 2 people each model is trained on 1 person.

Calibration: the real presses in the first N s of the held-out person's typing and of their mouse_click (N s of each), plus the time-shifted negatives made from those presses. Threshold = best balanced accuracy on that set. No attack data in calibration; calibration events are never scored. Scored: every other judged event of the person (later typing / mouse_click, captcha, drag, touchpad, attacks). Accepted = called human. Cells: share (accepted / events).

- P02, N = 30 s: threshold 0.020 (balanced accuracy 86% on 85 presses + 61 time-shifted negatives); scored 722 events.
- P02, N = 60 s: threshold 0.020 (balanced accuracy 89% on 204 presses + 94 time-shifted negatives); scored 570 events.
- P02, N = 120 s: threshold 0.020 (balanced accuracy 90% on 356 presses + 152 time-shifted negatives); scored 360 events.
- P04, N = 30 s: threshold 0.737 (balanced accuracy 96% on 75 presses + 55 time-shifted negatives); scored 705 events.
- P04, N = 60 s: threshold 0.838 (balanced accuracy 97% on 155 presses + 119 time-shifted negatives); scored 561 events.
- P04, N = 120 s: threshold 0.811 (balanced accuracy 97% on 269 presses + 199 time-shifted negatives); scored 367 events.

### P02 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 59% (207/352) | 92% (323/352) |
| time-shifted negatives accepted | 8% (13/172) | 20% (35/172) |
| bot events accepted: attack_bot_rest | 3% (2/60) | 5% (3/60) |
| bot events accepted: attack_bot_mimic | 15% (8/54) | 43% (23/54) |
| bot events accepted: attack_bot_mouse | 8% (4/49) | 20% (10/49) |
| bot events accepted: attack_no_wearer | 0% (0/35) | 3% (1/35) |
| bot events accepted: all attacks | 7% (14/198) | 19% (37/198) |

### P02 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 52% (121/233) | 90% (209/233) |
| time-shifted negatives accepted | 7% (10/139) | 22% (30/139) |
| bot events accepted: attack_bot_rest | 3% (2/60) | 5% (3/60) |
| bot events accepted: attack_bot_mimic | 15% (8/54) | 43% (23/54) |
| bot events accepted: attack_bot_mouse | 8% (4/49) | 20% (10/49) |
| bot events accepted: attack_no_wearer | 0% (0/35) | 3% (1/35) |
| bot events accepted: all attacks | 7% (14/198) | 19% (37/198) |

### P02 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 37% (30/81) | 79% (64/81) |
| time-shifted negatives accepted | 10% (8/81) | 27% (22/81) |
| bot events accepted: attack_bot_rest | 3% (2/60) | 5% (3/60) |
| bot events accepted: attack_bot_mimic | 15% (8/54) | 43% (23/54) |
| bot events accepted: attack_bot_mouse | 8% (4/49) | 20% (10/49) |
| bot events accepted: attack_no_wearer | 0% (0/35) | 3% (1/35) |
| bot events accepted: all attacks | 7% (14/198) | 19% (37/198) |

### P04 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 100% (283/283) | 99% (281/283) |
| time-shifted negatives accepted | 45% (104/233) | 23% (54/233) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 19% (10/52) | 10% (5/52) |
| bot events accepted: attack_bot_mouse | 38% (19/50) | 26% (13/50) |
| bot events accepted: attack_no_wearer | 3% (1/33) | 0% (0/33) |
| bot events accepted: all attacks | 16% (30/189) | 10% (18/189) |

### P04 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 100% (203/203) | 97% (196/203) |
| time-shifted negatives accepted | 47% (80/169) | 20% (33/169) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 19% (10/52) | 4% (2/52) |
| bot events accepted: attack_bot_mouse | 38% (19/50) | 18% (9/50) |
| bot events accepted: attack_no_wearer | 3% (1/33) | 0% (0/33) |
| bot events accepted: all attacks | 16% (30/189) | 6% (11/189) |

### P04 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 100% (89/89) | 96% (85/89) |
| time-shifted negatives accepted | 52% (46/89) | 34% (30/89) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 19% (10/52) | 8% (4/52) |
| bot events accepted: attack_bot_mouse | 38% (19/50) | 22% (11/50) |
| bot events accepted: attack_no_wearer | 3% (1/33) | 0% (0/33) |
| bot events accepted: all attacks | 16% (30/189) | 8% (15/189) |

### Average over 2 people (mean of the per-person shares)

| | N = 30 s: fixed | N = 30 s: calibrated | N = 60 s: fixed | N = 60 s: calibrated | N = 120 s: fixed | N = 120 s: calibrated |
|---|---|---|---|---|---|---|
| real presses accepted | 79% | 96% | 76% | 93% | 69% | 87% |
| time-shifted negatives accepted | 26% | 22% | 27% | 21% | 31% | 30% |
| bot events accepted: attack_bot_rest | 2% | 2% | 2% | 2% | 2% | 2% |
| bot events accepted: attack_bot_mimic | 17% | 26% | 17% | 23% | 17% | 25% |
| bot events accepted: attack_bot_mouse | 23% | 23% | 23% | 19% | 23% | 21% |
| bot events accepted: attack_no_wearer | 2% | 1% | 2% | 1% | 2% | 1% |
| bot events accepted: all attacks | 11% | 14% | 11% | 12% | 11% | 13% |

- On average, N = 30 s: real presses accepted 79% -> 96%, time-shifted negatives 26% -> 22%, bot events 11% -> 14% (**more bots accepted**).
- On average, N = 60 s: real presses accepted 76% -> 93%, time-shifted negatives 27% -> 21%, bot events 11% -> 12% (**more bots accepted**).
- On average, N = 120 s: real presses accepted 69% -> 87%, time-shifted negatives 31% -> 30%, bot events 11% -> 13% (**more bots accepted**).

**Where calibration makes things worse** (fewer real presses accepted, or more negatives / bots accepted):

- P02, time-shifted negatives accepted: 8% -> 20% (N = 30 s), 7% -> 22% (N = 60 s), 10% -> 27% (N = 120 s)
- P02, bot events accepted: attack_bot_rest: 3% -> 5% (N = 30 s), 3% -> 5% (N = 60 s), 3% -> 5% (N = 120 s)
- P02, bot events accepted: attack_bot_mimic: 15% -> 43% (N = 30 s), 15% -> 43% (N = 60 s), 15% -> 43% (N = 120 s)
- P02, bot events accepted: attack_bot_mouse: 8% -> 20% (N = 30 s), 8% -> 20% (N = 60 s), 8% -> 20% (N = 120 s)
- P02, bot events accepted: attack_no_wearer: 0% -> 3% (N = 30 s), 0% -> 3% (N = 60 s), 0% -> 3% (N = 120 s)
- P02, bot events accepted: all attacks: 7% -> 19% (N = 30 s), 7% -> 19% (N = 60 s), 7% -> 19% (N = 120 s)
- P04, real presses accepted: 100% -> 99% (N = 30 s), 100% -> 97% (N = 60 s), 100% -> 96% (N = 120 s)
