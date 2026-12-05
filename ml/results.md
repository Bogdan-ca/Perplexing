# ⚠️ SYNTHETIC DATA — NOT MEASUREMENTS — DO NOT USE IN THE PAPER

**Every number and figure below comes from simulated signals** (`sim_data.py` or the live simulator). They only show that the pipeline runs end to end. They say nothing about how the real band behaves.

- Data: `ml\data_sim`, participants: S01, S02, S03, S04
- Evaluation: leave-one-participant-out. All numbers are on held-out events.
- Sensors found in the data: piezo (3 features), flex (2 features), imu (1 features)
- Features: body signals around each event only. The injected flag, key timing, key codes and segment names are never model inputs.
- Band on the **right** hand. Keys of the other hand are **not judgeable**: they are left out of training, of every score below and of the session verdict. Not judgeable: 1575 of 3407 recorded events (46.2%); among human key presses 756 of 1421 (53.2%). The hand comes from the key code (QWERTY). Space is not judgeable (either thumb); clicks are judged.
- Judged events: 1018 human, 814 from attack segments, 874 time-shifted negatives.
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
| flex | 0.873 | 85.7% | 0.892 | 83.5% |
| piezo+flex | 1.000 | 99.7% | 1.000 | 100.0% |
| all | 1.000 | 99.7% | 1.000 | 100.0% |

The pulse is not an event feature. It is a session state; see section 6.

## 3. Per input type (hgb, all sensors)

| input | human events | human events accepted | AUC vs bot events of the same kind | AUC vs own time-shifted events |
|---|---|---|---|---|
| keyboard | 665 | 99.8% | 1.000 | 1.000 |
| click | 177 | 100.0% | 1.000 | 1.000 |
| touchpad | 176 | 100.0% | 1.000 | 1.000 |

## 4. Keyboard: all judged keys vs index finger of the band hand

| keys | human events | accepted as human | AUC vs bot keys |
|---|---|---|---|
| all judged keys | 665 | 99.8% | 1.000 |
| index finger keys | 432 | 100.0% | 1.000 |
| other band-hand keys | 233 | 99.6% | 1.000 |

The finger is estimated from the key code. It is used for reporting only.

## 5. Lead time: when the finger signal starts relative to the press

![Lead time](figures/lead_time.png)

- Index finger events with a detected onset: 785 of 785 (100.0%)
- Median onset -93 ms, IQR -108 to -79 ms (negative = before the press); 96.8% start before the press.
- Measured on the first flex/fsr channel. Onset = the last moment the signal is below 10 % of its rise. This threshold reads later than the true start of the movement, so the lead is underestimated.

## 6. Rejection per attack and session verdict

| segment | truth | events | judged events | judged events rejected | wearer alive | wearer checking | wearer no pulse |
|---|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 658 | 328 | 100.0% | 32.7% | 67.3% | 0.0% |
| attack_bot_rest | bot | 674 | 333 | 100.0% | 93.3% | 6.7% | 0.0% |
| attack_no_wearer | bot | 301 | 153 | 100.0% | 0.0% | 100.0% | 0.0% |
| mouse_click | human | 177 | 177 | 0.0% | 93.2% | 6.8% | 0.0% |
| touchpad | human | 176 | 176 | 0.0% | 89.8% | 10.2% | 0.0% |
| typing | human | 1421 | 665 | 0.2% | 79.7% | 20.3% | 0.0% |
| bot presses only unjudgeable keys (constructed) | bot | 341 | 0 | n/a | 91.8% | 8.2% | 0.0% |

Session verdict **without** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT |
|---|---|---|---|---|
| attack_bot_mimic | bot | 0.0% | 90.2% | 9.8% |
| attack_bot_rest | bot | 0.0% | 84.2% | 15.8% |
| attack_no_wearer | bot | 0.0% | 93.2% | 6.8% |
| mouse_click | human | 100.0% | 0.0% | 0.0% |
| touchpad | human | 100.0% | 0.0% | 0.0% |
| typing | human | 91.9% | 0.0% | 8.1% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% |

Session verdict **with** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT | SE_VERIFICA | FARA_PULS |
|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 0.0% | 34.4% | 0.2% | 65.4% | 0.0% |
| attack_bot_rest | bot | 0.0% | 83.7% | 14.7% | 1.6% | 0.0% |
| attack_no_wearer | bot | 0.0% | 0.0% | 0.0% | 100.0% | 0.0% |
| mouse_click | human | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| touchpad | human | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| typing | human | 76.5% | 0.0% | 5.2% | 18.3% | 0.0% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |

- Session score = share of human events among the last 10 judged events; OM if score ≥ 0.5, else BOT.
- NEVERIFICAT, never OM: more than 60 % of the last 20 events are not judgeable (or nothing was judged yet).
- Pulse gate (session state, strictly causal): the wearer is alive if a valid pulse was seen at least once in the last 60 s. A valid pulse = at least 3 regular beat-to-beat intervals from low-motion moments within the previous 15 s. Before the first valid pulse the state is SE_VERIFICA; after 60 s with no valid pulse it is FARA_PULS. These parameters are placeholders to tune on real signal.
- Each segment is scored on its own and starts with no pulse history, so every segment begins in SE_VERIFICA.
- Verdict shares are over all events after the first 9 of each segment.
- Time-shifted human events (replay with wrong timing): 100.0% rejected (874 events).

## 7. How many events for a correct verdict in 95 % of cases

![Events needed](figures/events_needed.png)

Majority vote over N consecutive judged events of one segment, without the pulse gate. "Correct" = OM on human segments and BOT on attack segments, both at least 95 %.

- All judged events: **1**
- Counting only index finger keys on the keyboard: **1**
