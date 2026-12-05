# ⚠️ SYNTHETIC DATA — NOT MEASUREMENTS — DO NOT USE IN THE PAPER

**Every number and figure below comes from simulated signals** (`sim_data.py` or the live simulator). They only show that the pipeline runs end to end. They say nothing about how the real band behaves.

- Data: `ml\data_sim`, participants: S01, S02, S03, S04
- Evaluation: leave-one-participant-out. All numbers are on held-out events.
- Features: body signals around each event only (piezo, flex, IMU). The injected flag, key timing, key codes and segment names are never model inputs.
- Events: 1774 human, 1633 from attack segments, 1760 time-shifted negatives.
- Decision threshold everywhere: probability ≥ 0.5 = human.

## 1. ROC per model

![ROC](figures/roc.png)

| model | AUC, all negatives | AUC vs attack segments | AUC vs time-shifted negatives |
|---|---|---|---|
| logreg | 0.805 | 0.871 | 0.744 |
| hgb | 0.918 | 0.947 | 0.891 |

## 2. Sensor ablation

![Ablation](figures/ablation.png)

| sensors | logreg AUC | logreg accuracy | hgb AUC | hgb accuracy |
|---|---|---|---|---|
| piezo | 0.788 | 80.0% | 0.901 | 87.0% |
| flex | 0.671 | 69.8% | 0.741 | 72.1% |
| piezo+flex | 0.796 | 79.8% | 0.914 | 87.7% |
| all | 0.805 | 79.7% | 0.918 | 87.9% |
| all + pulse gate |  |  | 0.635 | 78.6% |

"Pulse gate" = an event counts as human only if a valid pulse was found in the previous 15 s.

## 3. Per input type (hgb, all sensors)

| input | human events | human events accepted | AUC vs bot events of the same kind | AUC vs own time-shifted events |
|---|---|---|---|---|
| keyboard | 1421 | 65.5% | 0.935 | 0.835 |
| click | 177 | 100.0% | 1.000 | 1.000 |
| touchpad | 176 | 100.0% | 1.000 | 1.000 |

## 4. Keyboard: all keys vs right index finger

| keys | human events | accepted as human | AUC vs bot keys |
|---|---|---|---|
| all keys | 1421 | 65.5% | 0.935 |
| right index finger keys | 432 | 97.7% | 0.990 |
| other keys | 989 | 51.5% | 0.911 |

The finger is estimated from the key code (QWERTY: y u h j n m 6 7). It is used here for reporting only. The model was trained on all keys.

## 5. Lead time: when the flex starts relative to the press

![Lead time](figures/lead_time.png)

- Right index finger events with a detected flex onset: 785 of 785 (100.0%)
- Median onset -93 ms, IQR -108 to -79 ms (negative = before the press); 96.8% start before the press.
- Onset = the last moment the flex is below 10 % of its rise. This threshold reads later than the true start of the movement, so the lead is underestimated.

## 6. Rejection per attack and session verdict

| segment | truth | events | events rejected | events with valid pulse | verdict OM | verdict BOT | verdict FARA_PULS |
|---|---|---|---|---|---|---|---|
| attack_bot_mimic | bot | 658 | 97.9% | 17.6% | 0.0% | 18.6% | 81.4% |
| attack_bot_rest | bot | 674 | 99.7% | 100.0% | 0.0% | 100.0% | 0.0% |
| attack_no_wearer | bot | 301 | 99.3% | 0.0% | 0.0% | 0.0% | 100.0% |
| mouse_click | human | 177 | 0.0% | 98.3% | 97.9% | 0.0% | 2.1% |
| touchpad | human | 176 | 0.0% | 99.4% | 99.3% | 0.0% | 0.7% |
| typing | human | 1421 | 34.5% | 42.5% | 39.7% | 3.2% | 57.0% |

- Session score = share of human events among the last 10. Verdict: FARA_PULS if no valid pulse in the last 15 s, otherwise OM if score ≥ 0.5, else BOT. Verdict shares are over all events after the first 9 of each segment.
- Time-shifted human events (replay with wrong timing): 93.4% rejected (1760 events).

## 7. How many events for a correct verdict in 95 % of cases

![Events needed](figures/events_needed.png)

Majority vote over N consecutive events of one segment, without the pulse gate. "Correct" = OM on human segments and BOT on attack segments, both at least 95 %.

- All events: **15**
- Counting only right index finger keys on the keyboard: **1**
