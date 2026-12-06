# 02. Cross-modal attribution model: design

Status: design only, no code changed. Written by the lead agent after the Codex run was blocked (see the handback). Every code claim has a file:line. Outside knowledge is marked **[ext]**. Numbers marked **est.** are my estimates, not measurements.

## 0. Summary and the blunt version

- The current judge is two one-sided tests: a piezo onset near each click (`judge_core.h:226-262`) and a speed-vs-gyro correlation for moves (`move_judge.h:48-89`). Each passes things it should not, and they never test each other.
- The headline problem is not the model. Random moments bind 21-34% of the time with one bare piezo (`docs/DATA_FORMAT.md:153-156`). Fix false binds before adding modalities.
- The jiggle hole is structural: `move_judge.h` compares **magnitudes** on both sides (`md_` at line 44, `W` at lines 67-68). Direction is thrown away, so any wrist motion that tracks cursor speed binds.
- Recommendation: rules first (a), then one logistic regression per input kind on about 10 hand features (b). Keep CNN (c) and contrastive (d) off the band and out of the 15 h.

## 1. Inputs, streams and rates in this repo

| Signal | Rate and fields | Where | Used by a judge today? |
|---|---|---|---|
| Piezo p1-p3 | 1 kHz, `S` line | `DATA_FORMAT.md:31-38`; `judge_core.h:19` (NP=3) | yes, on band and in Python |
| Piezo p4 | 1 kHz, `S` line | `DATA_FORMAT.md:31` | Python only: `judge.py:36,40` lists 4 channels. C++ judges 3. **Parity gap** |
| FSR | 1 kHz, `S` | `DATA_FORMAT.md:38` | no |
| PPG | 1 kHz, `S`; band uses 100 Hz decimated | `judge_core.h:20,139-154` | pulse only (liveness) |
| Flex | 1 kHz, `S` | `DATA_FORMAT.md:38` | no |
| Core2 wrist IMU `I` | 200 Hz, mean of 5, mg / 0.1 dps | `band.ino:16,39`; `DATA_FORMAT.md:39` | gyro only, for moves |
| Move-rule IMU | 50 Hz, mean of 4 gyro | `ble_pages.h:217`; `move_judge.h:19,35` | yes, moves on band |
| Hub forearm BMI270 `B` | 100 Hz, same fields as `I` | `band.ino:17`; `DATA_FORMAT.md:40` | **no judge reads it** (`judge.py:152` keeps only `src == "I"`) |
| Input events | `kind`, `button`, `key_class`, `dx`, `dy`, `injected`, band time | `page_relay.py:30,49-71,314-342` | yes |

Input-event details that matter for the model:
- Kinds: `move`, `btn_down`, `btn_up`, `key_down`, `key_up`, `wheel` (`page_relay.py:30`).
- Moves are summed per 16 ms (`page_relay.py:29,307`). Wheel is summed per 50 ms (`page_relay.py:36`).
- Keys carry a class only, never the key (`page_relay.py:49-50`). Identity cannot be used as a feature.
- On the band, only `BTN_DOWN`, `KEY_DOWN` and `WHEEL` enter the piezo judge (`ble_pages.h:341-345`). Wheel is judged as kind 2 (`ble_pages.h:345`). Whether `btn_up`/`key_up`/`move` events also land in the page's event array was not verified. Check `ble_pages.h` before relying on the page counts.

Clock: everything is band µs (`DATA_FORMAT.md:44-47`). Use that one clock for all alignment.

Hardware caveat **[code-derived]**: the IMU sees gross motion only. `I` is a mean of 5 readings at 200 Hz (`band.ino:39`), and `B` is 100 Hz. Muscle vibration (5-100 Hz, as in `analyze.py` `imu_vib`, `analyze.py:~30 docstring`) is above or at the edge of what these streams can represent. So "piezo activity vs IMU activity" must mean gross motion (gyro, accel magnitude), never vibration.

## 2. Feature and window definitions per input kind

Notation: t = input time (band µs). All windows are causal in the sense of `analyze.py:causal_rms` (the docstring says causal filters avoid early onsets). Negative lag means before the input.

### 2.1 Click (btn_down) and key (key_down)

Positive window: piezo onset in [-300, -20] ms (`judge_core.h:32` defaults w0=20, w1=300). The DATA_FORMAT doc says 20-250 (`DATA_FORMAT.md:58`), and `judge.py` docstring says 40-250 (`judge.py:9-10`). Pick one value and fix the docs. Recommendation: [-300, -20], and report 40-250 as a sensitivity check.

Per piezo channel c in {p1,p2,p3,(p4)}, from `act_` (`judge_core.h:85,159`):
- `z_c` = (peak activity in window − median) / MAD of the 20 s quiet baseline (`judge_core.h:229-251`). Clicks at ≥3 MAD bind today (`judge_core.h:245`).
- `lead_c` = lead of the last run above threshold that starts after ≥50 ms of quiet (`judge_core.h:272-289`).
- `dur_c` = length of the onset run (MIN_RUN = 10 ms, `judge_core.h:22`).
- `n_ch` = count of channels with an onset in the window.
- `coh` = correlation of the activity envelopes of the two strongest channels over [-300, 0] ms.
- `masked` = 1 if the input falls in a reset-mask window (`judge_core.h:25`), so a reset artefact is not counted as a burst.
- `base_ok` = quiet baseline has ≥2 s (`judge_core.h:233`).

Optional gross-motion feature, Core2 gyro (`I`), 50 Hz: `gyr_z` = z of |gyro| over [-100, +100] ms against its quiet baseline. A click may move the wrist a little. This is a weak feature and should carry low weight.

Negatives for clicks:
1. **Time-shifted inputs**: the same input moved by ±1 to 3 s, dropped if within 800 ms of any real event (`judge_core.h:24`; same rule as `judge.py` `QUIET_AROUND_S`, `judge.py:52`).
2. **Rest**: no-input recordings (the E1 rest condition, `analyze.py` pass/fail section). Use random moments in these to measure the false-bind rate.
3. **Other arm / other hand**: keys typed with the other hand, and clicks with the other hand. The band cannot see these, so they are real human inputs that look like `no_muscle` (`judge_core.h:266-267`). This is a **policy** question for the verifier, not a model feature. Do not put them in the training negatives as "bot" unless you decide that.
4. **Other person**: the same protocol with a second wearer. Not available in the repo now (one wearer, `DATA_FORMAT.md:153`).

### 2.2 Cursor move episode

Episode: the existing grouping, pause ≥150 ms ends one, under 40 px skipped (`judge.py:53,54,262`; `DATA_FORMAT.md:59`).

Window: the trailing 8 s ending at the episode end (`move_judge.h:21,48`; `move_rule.py:15`). Bins: 20 ms (`move_judge.h:19`).

Per bin b:
- `v_b` = (dx_b, dy_b), the **signed** cursor displacement summed per bin (`page_relay.py:341` gives dx,dy). Today only `|v|` is kept (`move_judge.h:44`, `move_rule.py:54`).
- `w_b` = (gx_b, gy_b, gz_b), gyro with the 20 s per-axis median bias removed (`move_judge.h:53-58,67`). Today only `|w|` is kept.
- Both smoothed over 100 ms (`move_judge.h:24`, SMOOTH=5).

Features per episode:
- `r_ax` = best correlation of each cursor axis (x, y) with each gyro axis over lags ±200 ms (`move_judge.h:23`). That gives 6 numbers. Keep the max over lags and the lag itself.
- `R2_dir` = R² of a linear fit of (dx,dy) on (gx,gy,gz) at the best lag, fitted on the window. This is the direction-aware score.
- `moving` = share of bins above 100 px/s (`move_judge.h:25-26`).
- `hub_diff` (new, optional): forearm-relative rotation = Core2 gyro minus hub gyro (`B`, 100 Hz, aligned to 50 Hz). A whole-arm motion moves both sensors together, so this difference is near zero. Hand articulation on the mouse does not. Needs one alignment check before use.

Negatives for moves:
1. Shifted cursor paths: the same wrap-around shift used in `move_rule.py:95-113` (10-30 s).
2. Rest with the cursor moved by a bot: the synthetic jiggle set in section 3.
3. Other person's cursor path against this wearer's wrist.

### 2.3 Wheel (scroll)

Treat as a low-trust kind. Judge it with the click features on the piezo (finger flexors), plus `dx,dy` only as a count. Do not give it an IMU rule: a scroll wheel is a finger motion and the wrist barely moves (**[ext]** reasonable, not measured here). Scroll events are currently judged like clicks (`ble_pages.h:343-345`), so this matches what the band does, but it is untested.

## 3. Beating the jiggle attack with the IMU axes

Threat, stated precisely: the wearer wiggles the mouse while a bot's cursor path is also applied (a hardware-level input path). Today this binds because the speed of the bot's path is not tested against direction, and the wrist moves anyway (`move_judge.h:76,67`).

Note first: a software-injected event is already caught by the OS flag (`judge_core.h:268`, `judge.py:375`, `DATA_FORMAT.md:82`). The jiggle attack only matters for hardware-level input. State this in the verifier threat model.

Defense, in order of cost:

1. **Use direction.** Replace the magnitude correlation with the per-axis fit R2_dir (section 2.2). A wrist jiggle explains only the part of the cursor motion that the wrist actually produces.
2. **Per-session gain, from calibration.** The page already runs a calibration (`DATA_FORMAT.md:111-118`: 15 s still, then 12 targets). Add 60 s of directed sweeps (left-right, up-down, diagonals). Fit the 2×3 gain matrix G and the best lag per axis, and store them in `calib.json`. The band does not do this yet (`DATA_FORMAT.md:138`).
3. **Residual test.** With the fitted G, predicted motion d̂ = G·w. Compute the unexplained share e = Σ|d − d̂|² / Σ|d|² over the episode. Bind only if e ≤ e_max and R2 ≥ R2_min. Under the jiggle attack, the bot's path is in d but not in d̂, so e rises with the bot's share of the cursor energy. Choose e_max on the synthetic jiggle set (section 6).
4. **Hub differential.** Use the forearm `B` gyro so that whole-body jiggle (shoulder, torso) cancels in the difference. This needs the mounting geometry constant between sessions. Mark as optional until checked on a recording.
5. **Attacker's best case, stated honestly.** An attacker who moves the cursor only a little relative to the wearer's own motion keeps e low. That limits influence, but it does not drop it to zero. The wearer can also choose to mimic the bot path with the wrist, and no IMU can see that. The band proves that a muscle and an arm acted. It does not prove the wearer chose the action. Say this in the verifier docs.

Why the click gate still matters: a jiggle bot can pass a move check but still needs a piezo burst before each click (`judge_core.h:254-262`). The click check is the stronger gate. Keep it primary, and do not let move attestation alone pass a captcha. (Already the case with `move_rule` = `report`, `judge.py:15-16`; keep `require` opt-in until the R2 test passes.)

## 4. Cross-modal consistency score per page

Built once per second from the same 100 Hz data the band already holds (`ble_pages.h:217`, judge history KEEP=40 s, `judge_core.h:18`). Components, all over the page window [t0, t1] (`page_core.h:9,50`):

| Component | Definition | Expected for a human | Bot signature |
|---|---|---|---|
| `pulse_ok` | spectral pulse valid in last 15 s | 1 | 0 (already a Live bit, `page_core.h:19`) |
| `contact` | piezo wired and active | 1 | 0 |
| `bursts_matched` | matched piezo onsets / input count (clicks and keys) | about 1 | << 1 (inputs with no muscle) |
| `unmatched_bursts` | onsets with no input in the next 300 ms, per minute | typing gives some | 0 with inputs present is odd |
| `move_explained` | median over episodes of (1 − e) from section 3 | high | low |
| `piezo_imu_lag_r` | corr of summed piezo activity vs |gyro| at lags 0-200 ms, over the page | positive when a click or grip happens | flat |

Score per page, S in [0,1]: S = pulse_ok × contact × (0.5·bursts_matched_clipped + 0.3·move_explained + 0.2·(piezo_imu_lag_r > 0)). The weights are placeholders until the LOSO run (section 5). Report the components, not only S.

Wire format: `page_core.h:19` already defines `CONSISTENCY_OK = 4`, but nothing in firmware sets it (grep finds only the enum). `page_core.h:75` writes `human`, `owner`, `live`. The 18 reserved zero bytes at the end (`page_core.h:9`, after `model` at 170-173) can carry a judge version byte and two counters. That changes the signed core, so the verifier schema must change with it. Coordinate with the verifier owner first (`docs/VERIFIER.md`).

Do not reuse the `model` field. It already carries the data source tag: `MYH1` for hub, `MYL1` for local, `FAKE` (`ble_pages.h:445`). A judge version belongs elsewhere (reserved bytes).

Verifier use:
1. Shadow mode first: log `S` and the components, do not gate.
2. Once LOSO AUC ≥ 0.9 for the components, require `CONSISTENCY_OK` for captcha passes, like `PULSE_OK`.
3. Rolling window: 10 judged inputs, like the existing verdict (`judge.py:452`). Use the rolling mean of S as a risk score, not a single-page verdict.
4. A page with inputs and zero bursts and zero gyro is a bot page. A page with no inputs is not evidence either way.

## 5. Model options, ranked by data need

Current numbers for context: clicks 9/10, 7/10, 4/10, 6/10 bound out of sample vs random 21-34% (`DATA_FORMAT.md:153-156`). The brief quotes 8/10, 3/10 and a chance of about 18%. **These do not reconcile** (`docs/BAND_TESTS.md` is not in this checkout, so the brief's numbers cannot be checked). Re-measure with the protocol in section 6 before trusting any figure.

### (a) Improved rules (no training beyond calibration)

- **Per-channel adaptive thresholds.** Today: one global `k_piezo` (`judge.py:43`, `judge_core.h:31`), per-channel MAD baseline (`judge_core.h:229-251`). Change: exponentially weighted baseline and MAD per channel, and k per channel from calibration. Expected gain: small to moderate on drift. Data: one calibration session. ESP32: no added cost (reuses `act_`).
- **Multi-piezo voting.** Today the judge takes the max-z channel (`judge_core.h:254-258`) and binds if any channel binds (`judge_core.h:258`). Change: bind if ≥2 channels show an onset of the same sign within ±30 ms, or if one channel has z ≥ k + 1. Expected gain: removes single-channel false binds. It does not remove common-mode noise (desk knocks hit every piezo). Test on the rest recording. Data: a rest session. ESP32: trivial.
- **Direction-aware cursor coupling.** Section 2.2 and 3. Expected gain: closes most of the speed-only hole. Data: 60 s of sweeps per session. ESP32: a 2×3 multiply and a 6-sample fit per episode, est. < 1 ms. The existing fit already runs over 400 bins (`move_judge.h:48-89`).

Ranking: do all three before anything learned.

### (b) Small learned classifier per input kind

- Clicks: logistic regression on about 8-10 features from section 2.1. Output = P(human). Replace the sigmoid in `judge_core.h:261` with the model output. Weights are constants in the header. Data: ~300 positive clicks and ~1,000 negatives per wearer, plus shifted negatives. ESP32: dot product, est. < 0.05 ms, ~200 bytes flash, no RAM beyond features.
- Moves: logistic regression on R2_dir, e, moving, lag and hub_diff. Data: the sweep and jiggle sets. ESP32: est. < 0.1 ms.
- Gradient boosting (≤50 trees, depth 3) is the next step up if LR underfits. Est. ~1 ms, ~5-10 KB flash. Needs ~1,000+ positives. Not in the 15 h.

Risk: one wearer. LR on 10 features with one wearer will look good in-sample and fail on the next person. LOSO across sessions is mandatory (section 6).

### (c) 1D-CNN / TCN on raw windows

- Input: ±400 ms at 1 kHz for piezo (3 channels), ±1 s at 50 Hz for gyro (3 axes).
- ESP32 cost (est., not measured): ~50k-200k MACs per inference, roughly 10-40 ms in float on a 240 MHz core without SIMD. Weights 20-100 KB as int8. Activations ~10 KB RAM. Flash fits, but the time budget is tight against the 100 Hz judge loop.
- Data: several thousand labelled windows across people. Not reachable in 15 h with one wearer.
- Verdict: research track, run on the laptop or the verifier, not on the band.

### (d) Joint cross-modal model (contrastive, sensor window vs input window)

- Two encoders (sensor, input) trained so that real co-occurrences are close and shifted or other-person pairs are far.
- Gain: the only option that can learn the coupling itself (which axis maps to which motion), so it could replace the hand-set G. Also the natural way to score the consistency in section 4.
- ESP32: not feasible on the band. Verifier or laptop only.
- Data: thousands of pairs across several people. Not in scope now.
- Verdict: write-up only, pursue after the demo.

## 6. Evaluation protocol (under an hour once the band is back)

Recordings, using the existing tools:

| ID | Protocol | Tool | Gives |
|---|---|---|---|
| R1 rest | 3 min, no input, arm relaxed | `capture.py --exp E1` (`capture.py:41` guide schedule, `--guide rest`) | false binds per minute, random-moment bind rate |
| R2 clicks | 20 cued clicks, right hand | `capture.py --exp E3 --guide basic` | positives, lead times |
| R3 keys | 20 keystrokes right hand, 20 left hand | `capture.py --exp E3` | key positives; left hand = policy negatives |
| R4 sweeps | 60 s directed sweeps, then 2 min free moves | `capture.py --exp E5` | G fit, move positives |
| R5 jiggle (synthetic) | offline: sum the R4 cursor path of session A with the wrist gyro of session B, keep the R4 pulse | new 20-line script using `move_rule.py:load` | the attack set |
| R6 other person | R2 and R4 with a second wearer, if one exists | same | cross-person negatives |

Metrics and pass lines (from `analyze.py:~500-528`, with the chance rule at 20%):
- Clicks: bound rate on R2 vs chance rate on R1 random moments. Pass: bound ≥ 80%, chance ≤ 20%, median lead 40-250 ms.
- ROC per kind: sweep k over {2, 2.5, 3, 3.5, 4, 5}. Positives R2 (and R3 right hand), negatives R1 random moments plus shifted inputs. Report AUC.
- Moves: AUC of R4 real episodes vs shifted (`move_rule.py:95-113`) and vs R5 synthetic jiggle. Pass: AUC ≥ 0.9 vs shift, ≥ 0.8 vs jiggle.
- LOSO: one fold per session (≥3 sessions by day or placement). Fit thresholds or LR on n−1, test on the held-out one. Report bound rate and chance per fold.
- Uncertainty: with 10 clicks, 8/10 has a 95% Wilson interval of about 49-94%. Aim for ≥50 positive clicks and ≥200 negatives per wearer before claiming a rule is better.

Time budget: recording 20 min, analysis 30 min with the existing scripts plus the R5 script.

## 7. Plan for the next ~15 hours, in order

1. **Parity and docs (firmware, 2 h).** Reconcile: click window (20-300 vs 40-250), piezo count (Python p1-p4 vs C++ p1-p3, `judge.py:36,40` vs `judge_core.h:19`), and the move rule. Python `_judge_move` is a z-threshold on RMS (`judge.py:398-426`), but the band runs the correlation rule (`ble_pages.h:55`, `move_judge.h`), and `DATA_FORMAT.md:59` describes the z-rule. Also `move_rule.py:3` says 5 s while `move_rule.py:15` uses 8 s. Pick one and add a parity test.
2. **Rules (ML, 2 h).** Per-channel adaptive baseline and multi-piezo voting, evaluated as ROC on existing recordings. Set k.
3. **Direction-aware move feature (ML, 2 h).** Signed dx,dy and signed gyro in Python, the R2_dir and e features, run on the existing MOVE2 recordings (`move_judge.h:4`) with the shifted negatives.
4. **Direction-aware move rule on band (firmware, 2 h).** Port R2_dir and e to `move_judge.h` behind a flag, with a host test against the Python version.
5. **Recording session (you, 1 h, once the band is back).** R1-R5 per section 6.
6. **Jiggle evaluation (ML, 1 h).** Build R5, pick e_max.
7. **Logistic regression for clicks (ML, 2 h).** Train with LOSO, export weights as constants into `judge_core.h`, measure time per inference with `tools/judge_host.cpp` and on the board.
8. **Consistency score in shadow mode (firmware + verifier, 2 h).** Compute components on band, log them, set `CONSISTENCY_OK` only after the verifier schema change is agreed. No gating yet.

Owner hints: firmware owns items 1, 4, 7, 8 (`judge_core.h`, `move_judge.h`, `ble_pages.h`, `band.ino`). ML (Cristiana) owns 2, 3, 6, 7 training (`packages/ml/tools/analyze.py`, `capture.py`). Verifier owns the schema change and the shadow-to-enforce switch for item 8.

Deferred, not in the 15 h: (c) CNN, (d) contrastive, gradient boosting, and any second-person data collection beyond R6 if one exists.

## 8. Open questions and unverified items

1. `docs/BAND_TESTS.md` does not exist in this checkout. The result numbers in the brief could not be checked against it.
2. Do `btn_up`, `key_up` and `move` events enter the page's event array (`ble_pages.h:341-345` routes only three kinds to the piezo judge)? This decides whether `n_ev` counts them, which affects the human score.
3. `page_core.h:64`: `human = (200·n_bound + n) / (2n)` counts move episodes in group 0 too. Confirm that a move with no judged result does not lower the score.
4. Whether the Core2 PSRAM (8 MB, `HARDWARE.md:25`) holds the judge arrays. `ble_pages.h:79,649` moves the move judge to PSRAM. The click judge's static arrays (about 112 KB: `judge_core.h:157-159` at KEEP=4000) sit in internal SRAM. **[ext]** the ESP32's internal SRAM is about 520 KB, so this matters once a model is added.
5. The hub BMI270 forearm stream is not used by any judge. Its alignment to the Core2 IMU is untested.

*Sources: all code claims are from the files named above, read in this session. Outside facts are marked [ext]. Estimates are marked est.*
