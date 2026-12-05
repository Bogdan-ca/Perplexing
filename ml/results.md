# ⚠️ SYNTHETIC DATA — NOT MEASUREMENTS — DO NOT USE IN THE PAPER

**Every number and figure below comes from simulated signals** (`sim_data.py` or the live simulator). They only show that the pipeline runs end to end. They say nothing about how the real band behaves.

- Data: `ml\data_sim`, participants: S01, S02, S03, S04
- Evaluation: leave-one-participant-out. All numbers are on held-out events.
- Sensors found in the data: piezo (3 features), flex (2 features), imu (1 features)
- Features: body signals around each event only. The injected flag, key timing, key codes and segment names are never model inputs.
- Band on the **right** hand. Keys of the other hand are **not judgeable**: they are left out of training, of every score below and of the session verdict. Not judgeable: 1007 of 3407 recorded events (29.6%); among human key presses 484 of 1421 (34.1%). The hand comes from the key code (QWERTY); space and clicks count as the band hand.
- Judged events: 1290 human, 1110 from attack segments, 1077 time-shifted negatives.
- Time-shifted negatives: a shift landing within 250 ms of another real press is rejected and redrawn. Rejected draws: 5629. Human events left without a negative after 10 draws: 312.
- Decision threshold everywhere: probability ≥ 0.5 = human.

## 1. ROC per model

![ROC](figures/roc.png)

| model | AUC, all negatives | AUC vs attack segments | AUC vs time-shifted negatives |
|---|---|---|---|
| logreg | 1.000 | 1.000 | 1.000 |
| hgb | 1.000 | 1.000 | 1.000 |

## 2. Sensor ablation

![Ablation](figures/ablation.png)

| sensors | logreg AUC | logreg accuracy | hgb AUC | hgb accuracy |
|---|---|---|---|---|
| piezo | 1.000 | 99.7% | 1.000 | 100.0% |
| flex | 0.814 | 82.2% | 0.837 | 80.2% |
| piezo+flex | 1.000 | 99.7% | 1.000 | 100.0% |
| all | 1.000 | 99.7% | 1.000 | 100.0% |

The pulse is not an event feature. It is a session state; see section 6.

## 3. Per input type (hgb, all sensors)

| input | human events | human events accepted | AUC vs bot events of the same kind | AUC vs own time-shifted events |
|---|---|---|---|---|
| keyboard | 937 | 100.0% | 1.000 | 1.000 |
| click | 177 | 100.0% | 1.000 | 1.000 |
| touchpad | 176 | 100.0% | 1.000 | 1.000 |

## 4. Keyboard: all judged keys vs index finger of the band hand

| keys | human events | accepted as human | AUC vs bot keys |
|---|---|---|---|
| all judged keys | 937 | 100.0% | 1.000 |
| index finger keys | 432 | 100.0% | 1.000 |
| other band-hand keys | 505 | 100.0% | 1.000 |

The finger is estimated from the key code. It is used for reporting only.

## 5. Lead time: when the finger signal starts relative to the press

![Lead time](figures/lead_time.png)

- Index finger events with a detected onset: 785 of 785 (100.0%)
- Median onset -93 ms, IQR -108 to -79 ms (negative = before the press); 96.8% start before the press.
- Measured on the first flex/fsr channel. Onset = the last moment the signal is below 10 % of its rise. This threshold reads later than the true start of the movement, so the lead is underestimated.

## 6. Rejection per attack and session verdict

| segment | truth | events | events rejected | wearer alive | no gate: OM | no gate: BOT | gate: OM | gate: BOT | gate: FARA_PULS |
|---|---|---|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 446 | 99.8% | 33.0% | 0.0% | 100.0% | 0.0% | 35.9% | 64.1% |
| attack_bot_rest | bot | 453 | 100.0% | 100.0% | 0.0% | 100.0% | 0.0% | 100.0% | 0.0% |
| attack_no_wearer | bot | 211 | 100.0% | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | 100.0% |
| mouse_click | human | 177 | 0.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0.0% | 0.0% |
| touchpad | human | 176 | 0.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0.0% | 0.0% |
| typing | human | 937 | 0.0% | 81.3% | 100.0% | 0.0% | 83.6% | 0.0% | 16.4% |

- Session score = share of human events among the last 10 judged events; OM if score ≥ 0.5, else BOT.
- Pulse gate (session state): the wearer is alive if a valid pulse was seen at least once in the last 60 s. A valid pulse = at least 3 regular beat-to-beat intervals from low-motion moments within 15 s. Not alive → FARA_PULS. These parameters are placeholders to tune on real signal.
- Each segment is scored on its own, so "the last 60 s" never reaches back into the previous segment.
- Verdict shares are over all judged events after the first 9 of each segment.
- Time-shifted human events (replay with wrong timing): 100.0% rejected (1077 events).

## 7. How many events for a correct verdict in 95 % of cases

![Events needed](figures/events_needed.png)

Majority vote over N consecutive judged events of one segment, without the pulse gate. "Correct" = OM on human segments and BOT on attack segments, both at least 95 %.

- All judged events: **1**
- Counting only index finger keys on the keyboard: **1**
