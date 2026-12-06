# Results on recorded data

- Data: `data`, participants: P02, P03, P04
- Evaluation: leave-one-participant-out. All numbers are on held-out events.
- Active channels: piezo1, piezo2, imu. Features: piezo (14 features), imu (10 features)
- Features: body signals around each event only. The injected flag, key timing, key codes and segment names are never model inputs.
- Band on the **right** hand. Keys of the other hand are **not judgeable**: they are left out of training, of every score below and of the session verdict. Not judgeable: 1140 of 2834 recorded events (40.2%); among human key presses 776 of 1460 (53.2%). The hand comes from the key code (QWERTY). Space is not judgeable (either thumb); clicks are judged.
- Judged events: 1110 human, 584 from attack segments, 757 time-shifted negatives.
- Time-shifted negatives: a shift landing within 250 ms of another real press is rejected and redrawn. Rejected draws: 10181. Human events left without a negative after 10 draws: 788.
- Decision threshold everywhere: probability ≥ 0.5 = human.

## 1. ROC per model

![ROC](figures/roc.png)

| model | AUC, all negatives | AUC vs attack segments | AUC vs time-shifted negatives |
|---|---|---|---|
| logreg | 0.902 | 0.930 | 0.881 |
| hgb | 0.934 | 0.953 | 0.919 |

## 2. Sensor ablation

![Ablation](figures/ablation.png)

| sensors | logreg AUC | logreg accuracy | hgb AUC | hgb accuracy |
|---|---|---|---|---|
| piezo | 0.891 | 79.8% | 0.903 | 78.7% |
| all | 0.902 | 81.2% | 0.934 | 83.3% |

The pulse is not an event feature. It is a session state; see section 6.

## 3. Per input type (hgb, all sensors)

| input | human events | human events accepted | AUC vs bot events of the same kind | AUC vs own time-shifted events |
|---|---|---|---|---|
| keyboard | 689 | 73.7% | 0.951 | 0.908 |
| click | 288 | 67.7% | 0.952 | 0.957 |
| touchpad | 133 | 78.2% | 0.964 | 0.898 |

## 4. Keyboard: all judged keys vs index finger of the band hand

| keys | human events | accepted as human | AUC vs bot keys |
|---|---|---|---|
| all judged keys | 689 | 73.7% | 0.951 |
| index finger keys | 395 | 75.2% | 0.954 |
| other band-hand keys | 294 | 71.8% | 0.946 |

The finger is estimated from the key code. It is used for reporting only.

## 5. Lead time: when the finger signal starts relative to the press

![Lead time](figures/lead_time.png)

No onset detected (no flex/fsr channel, or no signal).

## 6. Rejection per attack and session verdict

| segment | truth | events | judged events | judged events rejected | wearer alive | wearer checking | wearer no pulse |
|---|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 255 | 160 | 86.2% | 100.0% | 0.0% | 0.0% |
| attack_bot_mouse | bot | 242 | 147 | 94.6% | 100.0% | 0.0% | 0.0% |
| attack_bot_rest | bot | 273 | 167 | 100.0% | 100.0% | 0.0% | 0.0% |
| attack_no_wearer | bot | 178 | 110 | 100.0% | 100.0% | 0.0% | 0.0% |
| captcha | human | 60 | 60 | 43.3% | 100.0% | 0.0% | 0.0% |
| drag | human | 53 | 53 | 54.7% | 100.0% | 0.0% | 0.0% |
| mouse_click | human | 175 | 175 | 21.7% | 100.0% | 0.0% | 0.0% |
| touchpad | human | 133 | 133 | 21.8% | 100.0% | 0.0% | 0.0% |
| typing | human | 1465 | 689 | 26.3% | 100.0% | 0.0% | 0.0% |
| bot presses only unjudgeable keys (constructed) | bot | 106 | 0 | n/a | 100.0% | 0.0% | 0.0% |

Session verdict **without** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT |
|---|---|---|---|---|
| attack_bot_mimic | bot | 7.0% | 93.0% | 0.0% |
| attack_bot_mouse | bot | 0.0% | 97.7% | 2.3% |
| attack_bot_rest | bot | 0.0% | 100.0% | 0.0% |
| attack_no_wearer | bot | 0.0% | 99.3% | 0.7% |
| captcha | human | 57.6% | 42.4% | 0.0% |
| drag | human | 50.0% | 50.0% | 0.0% |
| mouse_click | human | 99.3% | 0.7% | 0.0% |
| touchpad | human | 96.2% | 3.8% | 0.0% |
| typing | human | 73.1% | 10.4% | 16.6% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% |

Session verdict **with** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT | SE_VERIFICA | FARA_PULS |
|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 7.0% | 93.0% | 0.0% | 0.0% | 0.0% |
| attack_bot_mouse | bot | 0.0% | 97.7% | 2.3% | 0.0% | 0.0% |
| attack_bot_rest | bot | 0.0% | 100.0% | 0.0% | 0.0% | 0.0% |
| attack_no_wearer | bot | 0.0% | 99.3% | 0.7% | 0.0% | 0.0% |
| captcha | human | 57.6% | 42.4% | 0.0% | 0.0% | 0.0% |
| drag | human | 50.0% | 50.0% | 0.0% | 0.0% | 0.0% |
| mouse_click | human | 99.3% | 0.7% | 0.0% | 0.0% | 0.0% |
| touchpad | human | 96.2% | 3.8% | 0.0% | 0.0% | 0.0% |
| typing | human | 73.1% | 10.4% | 16.6% | 0.0% | 0.0% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |

- Session score = share of human events among the last 10 judged events; OM if score ≥ 0.5, else BOT.
- NEVERIFICAT, never OM: more than 60 % of the last 20 events are not judgeable (or nothing was judged yet).
- Pulse gate (session state, strictly causal). A valid pulse = at least 3 regular beat-to-beat intervals from low-motion moments within the previous 15 s. FARA_PULS only when 60 s of quiet, measurable time (no motion in the previous 1.5 s) have added up without a valid pulse. Until then: SE_VERIFICA before the first valid pulse, alive after it. Time in which motion hides the pulse does not count. These parameters are placeholders to tune on real signal.
- Each segment is scored on its own and starts with no pulse history, so every segment begins in SE_VERIFICA.
- Verdict shares are over all events after the first 9 of each segment.
- Time-shifted human events (replay with wrong timing): 90.0% rejected (757 events).

## 7. How many events for a correct verdict in 95 % of cases

![Events needed](figures/events_needed.png)

Majority vote over N consecutive judged events of one segment, without the pulse gate. "Correct" = OM on human segments and BOT on attack segments, both at least 95 %.

- All judged events: **not reached within 30**
- Counting only index finger keys on the keyboard: **not reached within 30**

## 8. Keys in the relay: no key code, every key is scored

The relay (`--judge model`) gets a key class, not the key, so keys of the hand without the band and space cannot be set aside as in sections 1-7. Share of key presses that come out `bound`:

| segment | truth | key presses | bound, rule off (default) | bound, --key-context-s 1.5 |
|---|---|---|---|---|
| attack_bot_mimic | bot | 227 | 11.0% | 32.6% |
| attack_bot_mouse | bot | 213 | 6.6% | 19.7% |
| attack_bot_rest | bot | 247 | 0.0% | 0.0% |
| attack_no_wearer | bot | 162 | 0.0% | 0.0% |
| typing | human | 1460 | 49.4% | 92.9% |

- Rule (`--key-context-s`, off by default): a key press the model does not call human is still `bound` if the model called a press human in the 1.5 s before it.
- **Risk with the rule on: a USB robot passes if it types while the wearer is typing too.** The attack segments here have no wearer typing at the same time, so this table does not measure that risk.
- The verifier's exam policy needs at least 80 % of inputs `human`.

## 9. Baseline: the team's rule against the models

Share of presses (clicks and keys) that come out `bound`. High is good on human segments, low is good on attack segments. Same events for all three: the judged, recorded presses of the held-out participant.

| segment | truth | presses | bound: team rule | bound: logreg | bound: hgb |
|---|---|---|---|---|---|
| attack_bot_mimic | bot | 160 | 38.1% | 13.1% | 13.8% |
| attack_bot_mouse | bot | 147 | 47.6% | 4.8% | 5.4% |
| attack_bot_rest | bot | 167 | 35.3% | 0.6% | 0.0% |
| attack_no_wearer | bot | 110 | 19.1% | 0.0% | 0.0% |
| captcha | human | 60 | 93.3% | 75.0% | 56.7% |
| drag | human | 53 | 47.2% | 41.5% | 45.3% |
| mouse_click | human | 175 | 72.0% | 62.3% | 78.3% |
| touchpad | human | 133 | 36.1% | 74.4% | 78.2% |
| typing | human | 689 | 48.5% | 72.3% | 73.7% |
| **all human segments** | human | 1110 | 53.1% | 69.6% | 72.7% |
| **all attack segments** | bot | 584 | 36.1% | 5.0% | 5.1% |

- Team rule: `packages/app/perplex_app/judge.py`, imported unchanged and fed each recording as a live stream (`ml/baseline.py`). Bound = on any wired piezo, activity above median + 3 MAD of the quiet baseline starts 40-250 ms before the press. Their defaults, 1 kHz.
- The rule needs no training. The models are trained on the other participants.
- Models: bound = probability >= 0.5, all sensors.

## Per-wearer threshold calibration

**Recorded data** (not synthetic): 3 people (P02, P03, P04), right forearm, channels piezo1, piezo2, imu, logistic regression from `train.py`, leave-one-participant-out. 2451 judged events: 1110 real presses, 757 time-shifted negatives, 584 bot events. With 3 people each model is trained on 2 people.

Calibration: the real presses in the first N s of the held-out person's typing and of their mouse_click (N s of each), plus the time-shifted negatives made from those presses. Threshold = best balanced accuracy on that set. No attack data in calibration; calibration events are never scored. Scored: every other judged event of the person (later typing / mouse_click, captcha, drag, touchpad, attacks). Accepted = called human. Cells: share (accepted / events).

- P02, N = 30 s: threshold 0.015 (balanced accuracy 81% on 85 presses + 61 time-shifted negatives); scored 722 events.
- P02, N = 60 s: threshold 0.025 (balanced accuracy 85% on 204 presses + 94 time-shifted negatives); scored 570 events.
- P02, N = 120 s: threshold 0.023 (balanced accuracy 86% on 356 presses + 152 time-shifted negatives); scored 360 events.
- P03, N = 30 s: threshold 0.714 (balanced accuracy 90% on 60 presses + 42 time-shifted negatives); scored 638 events.
- P03, N = 60 s: threshold 0.830 (balanced accuracy 90% on 136 presses + 93 time-shifted negatives); scored 511 events.
- P03, N = 120 s: threshold 0.823 (balanced accuracy 86% on 239 presses + 151 time-shifted negatives); scored 350 events.
- P04, N = 30 s: threshold 0.208 (balanced accuracy 96% on 75 presses + 59 time-shifted negatives); scored 709 events.
- P04, N = 60 s: threshold 0.208 (balanced accuracy 98% on 155 presses + 123 time-shifted negatives); scored 565 events.
- P04, N = 120 s: threshold 0.205 (balanced accuracy 97% on 269 presses + 207 time-shifted negatives); scored 367 events.

### P02 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 47% (164/352) | 97% (341/352) |
| time-shifted negatives accepted | 4% (7/172) | 32% (55/172) |
| bot events accepted: attack_bot_rest | 2% (1/60) | 5% (3/60) |
| bot events accepted: attack_bot_mimic | 13% (7/54) | 59% (32/54) |
| bot events accepted: attack_bot_mouse | 8% (4/49) | 33% (16/49) |
| bot events accepted: attack_no_wearer | 0% (0/35) | 3% (1/35) |
| bot events accepted: all attacks | 6% (12/198) | 26% (52/198) |

### P02 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 41% (96/233) | 94% (218/233) |
| time-shifted negatives accepted | 3% (4/139) | 29% (41/139) |
| bot events accepted: attack_bot_rest | 2% (1/60) | 5% (3/60) |
| bot events accepted: attack_bot_mimic | 13% (7/54) | 50% (27/54) |
| bot events accepted: attack_bot_mouse | 8% (4/49) | 27% (13/49) |
| bot events accepted: attack_no_wearer | 0% (0/35) | 0% (0/35) |
| bot events accepted: all attacks | 6% (12/198) | 22% (43/198) |

### P02 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 27% (22/81) | 89% (72/81) |
| time-shifted negatives accepted | 2% (2/81) | 32% (26/81) |
| bot events accepted: attack_bot_rest | 2% (1/60) | 5% (3/60) |
| bot events accepted: attack_bot_mimic | 13% (7/54) | 56% (30/54) |
| bot events accepted: attack_bot_mouse | 8% (4/49) | 31% (15/49) |
| bot events accepted: attack_no_wearer | 0% (0/35) | 0% (0/35) |
| bot events accepted: all attacks | 6% (12/198) | 24% (48/198) |

### P03 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 94% (239/255) | 87% (222/255) |
| time-shifted negatives accepted | 31% (57/186) | 23% (42/186) |
| bot events accepted: attack_bot_rest | 0% (0/53) | 0% (0/53) |
| bot events accepted: attack_bot_mimic | 26% (14/54) | 19% (10/54) |
| bot events accepted: attack_bot_mouse | 0% (0/48) | 0% (0/48) |
| bot events accepted: attack_no_wearer | 0% (0/42) | 0% (0/42) |
| bot events accepted: all attacks | 7% (14/197) | 5% (10/197) |

### P03 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 93% (166/179) | 77% (137/179) |
| time-shifted negatives accepted | 33% (45/135) | 18% (24/135) |
| bot events accepted: attack_bot_rest | 0% (0/53) | 0% (0/53) |
| bot events accepted: attack_bot_mimic | 26% (14/54) | 13% (7/54) |
| bot events accepted: attack_bot_mouse | 0% (0/48) | 0% (0/48) |
| bot events accepted: attack_no_wearer | 0% (0/42) | 0% (0/42) |
| bot events accepted: all attacks | 7% (14/197) | 4% (7/197) |

### P03 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 89% (68/76) | 68% (52/76) |
| time-shifted negatives accepted | 31% (24/77) | 16% (12/77) |
| bot events accepted: attack_bot_rest | 0% (0/53) | 0% (0/53) |
| bot events accepted: attack_bot_mimic | 26% (14/54) | 13% (7/54) |
| bot events accepted: attack_bot_mouse | 0% (0/48) | 0% (0/48) |
| bot events accepted: attack_no_wearer | 0% (0/42) | 0% (0/42) |
| bot events accepted: all attacks | 7% (14/197) | 4% (7/197) |

### P04 held out, N = 30 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 86% (243/283) | 98% (277/283) |
| time-shifted negatives accepted | 4% (10/237) | 12% (28/237) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 0% (0/52) | 6% (3/52) |
| bot events accepted: attack_bot_mouse | 6% (3/50) | 22% (11/50) |
| bot events accepted: attack_no_wearer | 0% (0/33) | 9% (3/33) |
| bot events accepted: all attacks | 2% (3/189) | 9% (17/189) |

### P04 held out, N = 60 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 86% (175/203) | 97% (197/203) |
| time-shifted negatives accepted | 6% (10/173) | 16% (28/173) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 0% (0/52) | 6% (3/52) |
| bot events accepted: attack_bot_mouse | 6% (3/50) | 22% (11/50) |
| bot events accepted: attack_no_wearer | 0% (0/33) | 9% (3/33) |
| bot events accepted: all attacks | 2% (3/189) | 9% (17/189) |

### P04 held out, N = 120 s

| | fixed 0.5 | calibrated |
|---|---|---|
| real presses accepted | 85% (76/89) | 96% (85/89) |
| time-shifted negatives accepted | 10% (9/89) | 26% (23/89) |
| bot events accepted: attack_bot_rest | 0% (0/54) | 0% (0/54) |
| bot events accepted: attack_bot_mimic | 0% (0/52) | 6% (3/52) |
| bot events accepted: attack_bot_mouse | 6% (3/50) | 22% (11/50) |
| bot events accepted: attack_no_wearer | 0% (0/33) | 9% (3/33) |
| bot events accepted: all attacks | 2% (3/189) | 9% (17/189) |

### Average over 3 people (mean of the per-person shares)

| | N = 30 s: fixed | N = 30 s: calibrated | N = 60 s: fixed | N = 60 s: calibrated | N = 120 s: fixed | N = 120 s: calibrated |
|---|---|---|---|---|---|---|
| real presses accepted | 75% | 94% | 73% | 89% | 67% | 84% |
| time-shifted negatives accepted | 13% | 22% | 14% | 21% | 15% | 25% |
| bot events accepted: attack_bot_rest | 1% | 2% | 1% | 2% | 1% | 2% |
| bot events accepted: attack_bot_mimic | 13% | 28% | 13% | 23% | 13% | 25% |
| bot events accepted: attack_bot_mouse | 5% | 18% | 5% | 16% | 5% | 18% |
| bot events accepted: attack_no_wearer | 0% | 4% | 0% | 3% | 0% | 3% |
| bot events accepted: all attacks | 5% | 13% | 5% | 11% | 5% | 12% |

- On average, N = 30 s: real presses accepted 75% -> 94%, time-shifted negatives 13% -> 22%, bot events 5% -> 13% (**more bots accepted**).
- On average, N = 60 s: real presses accepted 73% -> 89%, time-shifted negatives 14% -> 21%, bot events 5% -> 11% (**more bots accepted**).
- On average, N = 120 s: real presses accepted 67% -> 84%, time-shifted negatives 15% -> 25%, bot events 5% -> 12% (**more bots accepted**).

**Where calibration makes things worse** (fewer real presses accepted, or more negatives / bots accepted):

- P02, time-shifted negatives accepted: 4% -> 32% (N = 30 s), 3% -> 29% (N = 60 s), 2% -> 32% (N = 120 s)
- P02, bot events accepted: attack_bot_rest: 2% -> 5% (N = 30 s), 2% -> 5% (N = 60 s), 2% -> 5% (N = 120 s)
- P02, bot events accepted: attack_bot_mimic: 13% -> 59% (N = 30 s), 13% -> 50% (N = 60 s), 13% -> 56% (N = 120 s)
- P02, bot events accepted: attack_bot_mouse: 8% -> 33% (N = 30 s), 8% -> 27% (N = 60 s), 8% -> 31% (N = 120 s)
- P02, bot events accepted: attack_no_wearer: 0% -> 3% (N = 30 s)
- P02, bot events accepted: all attacks: 6% -> 26% (N = 30 s), 6% -> 22% (N = 60 s), 6% -> 24% (N = 120 s)
- P03, real presses accepted: 94% -> 87% (N = 30 s), 93% -> 77% (N = 60 s), 89% -> 68% (N = 120 s)
- P04, time-shifted negatives accepted: 4% -> 12% (N = 30 s), 6% -> 16% (N = 60 s), 10% -> 26% (N = 120 s)
- P04, bot events accepted: attack_bot_mimic: 0% -> 6% (N = 30 s), 0% -> 6% (N = 60 s), 0% -> 6% (N = 120 s)
- P04, bot events accepted: attack_bot_mouse: 6% -> 22% (N = 30 s), 6% -> 22% (N = 60 s), 6% -> 22% (N = 120 s)
- P04, bot events accepted: attack_no_wearer: 0% -> 9% (N = 30 s), 0% -> 9% (N = 60 s), 0% -> 9% (N = 120 s)
- P04, bot events accepted: all attacks: 2% -> 9% (N = 30 s), 2% -> 9% (N = 60 s), 2% -> 9% (N = 120 s)

- 1 time-shifted negatives had no press row before them (press without features); their own time was used to place them.
