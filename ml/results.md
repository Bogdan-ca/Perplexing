# ⚠️ SYNTHETIC DATA — NOT MEASUREMENTS — DO NOT USE IN THE PAPER

**Every number and figure below comes from simulated signals** (`sim_data.py` or the live simulator). They only show that the pipeline runs end to end. They say nothing about how the real band behaves.

- Data: `ml\data_sim`, participants: S01, S02, S03, S04
- Evaluation: leave-one-participant-out. All numbers are on held-out events.
- Sensors found in the data: piezo (12 features), flex (2 features), fsr (2 features), imu (2 features)
- Features: body signals around each event only. The injected flag, key timing, key codes and segment names are never model inputs.
- Band on the **right** hand. Keys of the other hand are **not judgeable**: they are left out of training, of every score below and of the session verdict. Not judgeable: 1529 of 3343 recorded events (45.7%); among human key presses 762 of 1432 (53.2%). The hand comes from the key code (QWERTY). Space is not judgeable (either thumb); clicks are judged.
- Judged events: 1030 human, 784 from attack segments, 882 time-shifted negatives.
- Time-shifted negatives: a shift landing within 250 ms of another real press is rejected and redrawn. Rejected draws: 5829. Human events left without a negative after 10 draws: 313.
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
| piezo | 1.000 | 99.9% | 1.000 | 100.0% |
| flex | 0.870 | 88.8% | 0.901 | 86.2% |
| fsr | 0.715 | 67.3% | 0.749 | 67.3% |
| piezo+flex+fsr | 1.000 | 99.9% | 1.000 | 100.0% |
| all | 1.000 | 99.9% | 1.000 | 100.0% |

The pulse is not an event feature. It is a session state; see section 6.

## 3. Per input type (hgb, all sensors)

| input | human events | human events accepted | AUC vs bot events of the same kind | AUC vs own time-shifted events |
|---|---|---|---|---|
| keyboard | 670 | 100.0% | 1.000 | 1.000 |
| click | 186 | 100.0% | 1.000 | 1.000 |
| touchpad | 174 | 100.0% | 1.000 | 1.000 |

## 4. Keyboard: all judged keys vs index finger of the band hand

| keys | human events | accepted as human | AUC vs bot keys |
|---|---|---|---|
| all judged keys | 670 | 100.0% | 1.000 |
| index finger keys | 435 | 100.0% | 1.000 |
| other band-hand keys | 235 | 100.0% | 1.000 |

The finger is estimated from the key code. It is used for reporting only.

## 5. Lead time: when the finger signal starts relative to the press

![Lead time](figures/lead_time.png)

- Index finger events with a detected onset: 795 of 795 (100.0%)
- Median onset -83 ms, IQR -92 to -75 ms (negative = before the press); 96.4% start before the press.
- Measured on the first flex/fsr channel. Onset = the last moment the signal is below 10 % of its rise. This threshold reads later than the true start of the movement, so the lead is underestimated.

## 6. Rejection per attack and session verdict

| segment | truth | events | judged events | judged events rejected | wearer alive | wearer checking | wearer no pulse |
|---|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 595 | 299 | 100.0% | 75.5% | 24.5% | 0.0% |
| attack_bot_rest | bot | 639 | 323 | 100.0% | 93.6% | 6.4% | 0.0% |
| attack_no_wearer | bot | 317 | 162 | 100.0% | 0.0% | 100.0% | 0.0% |
| mouse_click | human | 186 | 186 | 0.0% | 92.5% | 7.5% | 0.0% |
| touchpad | human | 174 | 174 | 0.0% | 93.7% | 6.3% | 0.0% |
| typing | human | 1432 | 670 | 0.0% | 48.2% | 36.4% | 15.4% |
| bot presses only unjudgeable keys (constructed) | bot | 316 | 0 | n/a | 93.0% | 7.0% | 0.0% |

Session verdict **without** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT |
|---|---|---|---|---|
| attack_bot_mimic | bot | 0.0% | 89.1% | 10.9% |
| attack_bot_rest | bot | 0.0% | 94.5% | 5.5% |
| attack_no_wearer | bot | 0.0% | 89.7% | 10.3% |
| mouse_click | human | 100.0% | 0.0% | 0.0% |
| touchpad | human | 100.0% | 0.0% | 0.0% |
| typing | human | 92.0% | 0.0% | 8.0% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% |

Session verdict **with** the pulse gate:

| segment | truth | OM | BOT | NEVERIFICAT | SE_VERIFICA | FARA_PULS |
|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 0.0% | 76.2% | 4.1% | 19.7% | 0.0% |
| attack_bot_rest | bot | 0.0% | 93.9% | 5.3% | 0.8% | 0.0% |
| attack_no_wearer | bot | 0.0% | 0.0% | 0.0% | 100.0% | 0.0% |
| mouse_click | human | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| touchpad | human | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| typing | human | 46.0% | 0.0% | 3.4% | 34.7% | 15.8% |
| bot presses only unjudgeable keys (constructed) | bot | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% |

- Session score = share of human events among the last 10 judged events; OM if score ≥ 0.5, else BOT.
- NEVERIFICAT, never OM: more than 60 % of the last 20 events are not judgeable (or nothing was judged yet).
- Pulse gate (session state, strictly causal). A valid pulse = at least 3 regular beat-to-beat intervals from low-motion moments within the previous 15 s. Before the first valid pulse the state is SE_VERIFICA, and FARA_PULS once 60 s have passed. After a valid pulse the wearer stays alive until 60 s of quiet, measurable time (no motion in the previous 1.5 s) add up without another valid pulse; only then FARA_PULS. Time in which motion hides the pulse does not count. These parameters are placeholders to tune on real signal.
- Each segment is scored on its own and starts with no pulse history, so every segment begins in SE_VERIFICA.
- Verdict shares are over all events after the first 9 of each segment.
- Time-shifted human events (replay with wrong timing): 100.0% rejected (882 events).

## 7. How many events for a correct verdict in 95 % of cases

![Events needed](figures/events_needed.png)

Majority vote over N consecutive judged events of one segment, without the pulse gate. "Correct" = OM on human segments and BOT on attack segments, both at least 95 %.

- All judged events: **1**
- Counting only index finger keys on the keyboard: **1**
