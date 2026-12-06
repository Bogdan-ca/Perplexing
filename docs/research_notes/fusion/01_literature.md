# Fusion 01: literature on linking muscle, motion, pulse and input streams

Date: 2026-12-06. Scope: methods that bind each PC input (click, key, cursor move, scroll) to a
muscle event on the wearer, and make the band's modalities (4 piezo MMG at 1 kHz, FSR, flex,
PPG, wrist IMU) cross-check each other. It does not repeat `mmg_forearm.md` (MMG physics) or the
proof-of-humanity notes. Lines marked **(proposal)** are our reasoning, not a cited finding.

## 0. Bottom line

- The closest prior systems are ZEBRA (IEEE S&P 2014) and Hacksaw (WiSec 2020). They correlate wrist
  IMU with keyboard and mouse events. ZEBRA was broken by humans who copied only part of the
  victim's activity (NDSS 2016). Our jiggle hole is the same class of flaw: the input stream being
  checked is "tainted", because the attacker picks which part of it the band sees.
- The fix is not a bigger model. It is a richer test: event-locked templates, 2D direction and
  lag sign for the cursor, and a null distribution built from time-shifted data. Large neural
  decoders (Meta, Nature 2025) need thousands of users, and when tested on someone they have not
  seen they generalise poorly.

## 1. Decoding keystrokes, clicks and gestures from forearm signals

| Work | Signal | Data | Model | Result | Source |
|---|---|---|---|---|---|
| Meta CTRL-labs, "A generic non-invasive neuromotor interface", Nature 645, 2025 | sEMG wristband, 16 bipolar ch (48 pins), 2 kHz | 162 to 6,627 participants per task | wrist: MPF features + LSTM; discrete gestures: 1D conv + LSTM; handwriting: MPF + conformer | >90% offline accuracy on held-out people; closed loop 0.88 gesture detections/s, 20.9 WPM handwriting; 20 min of personal data gives 16% better handwriting | https://repository.cshl.edu/id/eprint/42049/ (PDF: https://repository.cshl.edu/id/eprint/42049/1/10.1038.s41586-025-09255-w.pdf) |
| Same paper: single-user vs cross-user | | 100 users with ≥5 sessions | per-user models | Per-user models improve with more sessions. Models trained on one person and tested on another stay poor, so the shift across people is larger than across sessions | same PDF, "Single-participant models do not generalize" |
| Public release of the above | | 100 users per task: 51 h gestures, 99 h handwriting, 60 h wrist (training split) | reference code | 2 kHz, high-pass at 40 Hz; each gesture labelled with a time | https://github.com/facebookresearch/generic-neuromotor-interface |
| emg2qwerty (NeurIPS 2024 D&B) | 2 × 16 ch sEMG, 2 kHz | 108 users, 1,135 sessions, 346 h | log-spectrogram + rotation-invariance + TDS conv, CTC, 6-gram LM | CER on unseen users 51.8% with LM; fine-tuned per user 6.95% | https://arxiv.org/abs/2410.20081 , https://arxiv.org/html/2410.20081v1 |
| TapType (CHI 2022) | inertial bands on both wrists, taps on a surface | user study | Bayesian NN gives finger probabilities, fused with an n-gram LM | 19 WPM at 0.6% CER after 30 min; experts >25 WPM | https://arxiv.org/abs/2410.06001v1 |
| "When Good Becomes Evil" (CCS 2015) | smartwatch accelerometer | lab study | movement between keystrokes + k-NN + scoring | PIN in top-3 candidates 65%; QWERTY words in top-10 about 50% better than earlier work | https://staff.ie.cuhk.edu.hk/~khzhang/my-papers/2015-ccs-swatch.pdf |
| Maiti et al. (ISWC 2015; TMC 2018) | smartwatch motion | | | Numeric-keypad inference from smartwatch motion beats the same attacks done with smartphone sensors | https://research.google/pubs/smart-watch-your-taps-side-channel-keystroke-inference-attacks-using-smartwatches/ |
| Deep-Spying (2015) | smartwatch IMU | | LSTM on raw data | keylogging and touchlogging on 12-key keypads | https://arxiv.org/abs/1512.05616 |
| Snoopy (2017) | watch motion sensors | | deep sequence model | infers watch passwords within 20 attempts | https://researchportal.hw.ac.uk/en/publications/snoopy-sniffing-your-smartwatch-passwords-via-deep-sequence-learn/ |
| Szumilas et al., Sensors 21:8380 (2021) | 2 coupled 20 mm piezo discs at one forearm site (MMG) | | NN/CNN | 94.3% on 8 hand motions from a single site; MMG grows exponentially with force up to 60% MVC | https://www.mdpi.com/1424-8220/21/24/8380 |
| Wattanasiri, Wilson, Huo, Vaidyanathan, IEEE JBHI 29(4), 2025 | MMG with no skin contact | 5 gestures × 10 arm postures | CWT + domain-adversarial CNN | 200 ms windows: 87.4% in the same posture, 64.3% across postures (600 ms windows: 92.3% / 71.8%) | https://spiral.imperial.ac.uk/entities/publication/934bfd69-399a-4518-ae45-b61f992c5b43 |
| MMG armband, ADXL354 accelerometers (2024) | accelerometer MMG | 10 days of training data | | 99.57% once trained on 10 days; donning/doffing and drift lower accuracy | https://link.springer.com/article/10.1007/s40747-024-01541-w |
| EMG vs IMU at wrist and forearm (2025) | | | | IMU alone carries enough information for static gestures | https://arxiv.org/html/2512.07997 |

Takeaways:
- Inferring key identity from the wrist is a well-proven attack (CCS'15, Maiti, Snoopy). The
  defensive mirror image works too: the same motion that leaks which key was pressed can confirm
  that a given key or button event matches the wrist's motion signature **(proposal)**.
- With one wearer and tens of minutes of data we are in the per-user regime. Meta shows it works
  within one person and fails across people. Fit per-user (or per-session) templates, not a
  generic network.
- Posture is the dominant nuisance for MMG: Wattanasiri lose 23 points across postures. Record
  calibration data in the actual desk posture.
- **Directly reusable:** Meta's "discrete-gesture time alignment" (Methods). Prompts are
  re-timed to true gesture times by EM, alternating two steps: estimate per-gesture spatiotemporal
  templates by regression (an rERP analogue that separates overlapping events), then re-infer the
  event times by minimising ∫(x(t) − Σ φ_k(t − t_k))² dt with beam search. Time shifts are bounded
  by a protocol prior, and a final step re-centres each template by maximum correlation with a
  global template (same PDF, Methods). We can do the same with OS click and key timestamps instead
  of prompts.

## 2. Linking a wearable stream to an interaction log

| Method | What it gives | Fit for "this input was caused by this wearer" | Source |
|---|---|---|---|
| ZEBRA (IEEE S&P 2014) | Bracelet IMU is classified into typing, scrolling and mouse-to-keyboard events, then compared with the terminal's event sequence | Direct ancestor. 85% correct-user verification; every adversary caught within 11 s (90% and 50 s at a looser threshold) | https://www.ieee-security.org/TC/SP2014/papers/ZEBRA_c_Zero-EffortBilateralRecurringAuthentication.pdf |
| Hacksaw (WiSec 2020) | Watch IMU at 200 Hz; per-interaction feature vector compared by cosine similarity with generic (not per-user) templates; window of w=18 interactions, window threshold 60%; "bonus window" tolerance | Per-interaction FNR 0.06 / FPR 0.11 (desktop); window TNR 0.96; attackers caught within 15 to 20 s; 25 participants | https://nsaxena.engr.tamu.edu/wp-content/uploads/sites/238/2020/05/ss-wisec20.pdf |
| WACA (TMC 2020) | Smartwatch keystroke dynamics during typing, checked continuously | Identity on top of binding | https://arxiv.org/abs/1802.10417 |
| Event-onset detection with TKEO | Teager-Kaiser conditioning improves threshold-based EMG onset accuracy at any SNR | Cheap MMG onset per channel. A 2021 comparison says automatic onsets are still too coarse for very short motor events, so use a window, not a point | https://link.springer.com/doi/10.1007/s00421-010-1521-8 ; https://pure.ul.ie/en/publications/onset-detection-in-surface-electromyographic-signals-across-isome/ ; review: https://link.springer.com/10.1186/s12984-023-01268-8 |
| Lag-scan cross-correlation | The peak of normalised cross-correlation gives synchrony and phase lag at once | Core of the cursor check (section 3) | https://pmc.ncbi.nlm.nih.gov/articles/PMC3724402 |
| SyncNet ("Out of time", ACCV-W 2016) | Two-stream ConvNet embeds audio and mouth into a shared space and scans offsets. The same net decides "who is speaking" | The best analogy: active-speaker detection is "which wearer caused this input". A two-tower sensor↔event network with an offset scan is the paper-grade version of our rule | https://link.springer.com/chapter/10.1007/978-3-319-54427-4_19 |
| IMU2CLIP (EMNLP Findings 2023) | IMU encoder trained with InfoNCE against frozen CLIP video and text towers | Shows that a CLIP-style IMU embedding is feasible. Needs far more data than we have | https://arxiv.org/abs/2210.14395 |
| MoBind (2026) | Hierarchical contrastive IMU↔pose alignment at the token level. Gives retrieval and time sync without calibration; notes that repetitive motion produces ambiguous sync cues | Closest to fine-grained "is this motion the same event". The warning about periodic motion applies to typing rhythms | https://arxiv.org/html/2602.19004 |
| C3T (2024) | Aligns sets of temporal latents rather than one vector per clip; robust to time distortion | Useful when lag jitters | https://arxiv.org/pdf/2407.16803v4 |
| Multivariate Hawkes / temporal point processes | Each event's rate = baseline + triggering kernels from other streams; the branching structure assigns each event a parent | Principled per-input posterior P(muscle-triggered) vs background. Small-data variants exist (latent-variable and regularised estimators) | https://arxiv.org/pdf/1401.0903 ; https://arxiv.org/html/2510.08916v2 |
| DTW and event-based sync with clock drift | Nearest Advocate: event-based offset plus linear and non-linear drift, for sparse or missing events; says DTW is expensive | Use for clock alignment between hub, band and laptop, not for the verdict. DTW warping would also absorb an attacker's lag (proposal) | https://link.springer.com/article/10.1186/s13634-024-01143-1 ; EventDTW: https://pmc.ncbi.nlm.nih.gov/articles/PMC7273204 |

**(proposal)** For the verdict, an event-locked likelihood ratio beats every method above. For
each input event e of type k, score s = max over τ ∈ [−300, −20] ms of the normalised correlation
between the piezo envelope (and gyro) and template φ_k. Compare s with a null distribution of s at
random non-event times on the same wearer (time-shift surrogates), and report LLR = log
p(s|caused) / p(s|null). This turns today's "burst in window" rule into a calibrated FAR. The
~18% chance binding becomes a measured null, not a guess.

## 3. Cursor kinematics vs arm kinematics: beating the jiggle attack

Why speed-only fails: |ω| vs |v_cursor| correlation is invariant to direction. A human jiggling
the mouse while a bot drives the page gives correlated magnitudes **(proposal; it matches the
measured hole in BAND_TESTS)**. Cursor-only bot detectors are beatable too: BeCAPTCHA-Mouse reaches
about 93% on single trajectories against GAN and heuristic bots
(https://arxiv.org/abs/2005.00890v1), but the diffusion generator DMTG lowers detection accuracy
by 4.75 to 9.73% (https://arxiv.org/pdf/2410.18233). The cross-modal check matters because the
bot does not control the wrist.

Methods, ordered by cost:

1. **Per-bin 2D velocity agreement.** In 20 to 50 ms bins, fit a per-session linear map
   [dx, dy] ≈ A·[ω_yaw, ω_pitch, (a_x, a_y)] + b by least squares on calibration data. Patent
   US11422623 describes exactly this kind of linear wrist-IMU-to-cursor map
   (https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11422623). Score held-out
   windows by R² or by the mean cosine of the angle between predicted and actual velocity. A
   jiggle has the right speed and random direction, so its cosine is about 0 **(proposal)**.
   MouseRing (CHI 2024) does the same thing in reverse: it predicts cursor velocity from a ring
   IMU and uses a velocity-consistency confidence to weight it, which shows that IMU-predicted
   velocity tracks fine pointing (https://doi.org/10.1145/3613904.3642225). TraceRing (2026)
   reports 33.9% better velocity prediction
   (https://pi.cs.tsinghua.edu.cn/wp-content/uploads/2026/04/3772318.3790463.pdf).
2. **Lag sign.** If the arm causes the cursor, IMU motion leads the cursor by only the USB and OS
   latency. A human copying a bot-driven cursor lags it by the visuomotor feedback delay: at least
   about 100 ms, typically 100 to 200 ms, depending on how predictable the target is
   (https://link.springer.com/article/10.1007/s00221-020-05962-0 ;
   https://pmc.ncbi.nlm.nih.gov/articles/PMC3724402). Retina 50 to 70 ms plus motor output about
   70 ms (same sources). **(proposal)** Require the cross-correlation peak at τ ∈ [−40, +10] ms
   (IMU leading). Peaks at +100 to +250 ms flag "human following the screen", the
   human-relay attack described in section 6.
3. **Submovement correspondence.** Pointing is a primary movement plus error-correcting
   submovements, and Fitts' law captures only the gross timing
   (https://link.springer.com/content/pdf/10.1007/978-3-642-03655-2_33.pdf). Decompose cursor
   speed into submovements, using SSSUMO for real-time semi-supervised decomposition
   (https://arxiv.org/pdf/2507.08028) or wavelet-style detection
   (https://arxiv.org/pdf/2604.20673). Then require one wrist-gyro (or MMG) burst per cursor
   submovement. Arm biomechanics shape endpoint kinematics
   (https://link.springer.com/doi/10.1007/s00221-005-2271-4).
4. **Click-approach coupling (proposal).** Before a click the cursor decelerates to the target,
   the wrist gyro goes quiet, and a flexor MMG burst follows. Check that order: decel → still →
   burst → click.

Caveat: mouse use is driven largely by wrist flexion/extension and deviation, with forearm
muscles holding posture. One summary reports ulnar deviation of 17.6° during mouse use against
1.8° without it (unverified secondary figure;
https://www.academia.edu/56016521/Comparative_Study_of_Two_Computer_Mouse_Designs). A design
study argues cursor motion should come from wrist flexion/extension
(https://stacks.cdc.gov/view/cdc/191620/cdc_191620_DS1.pdf). A
watch-position IMU above the wrist joint may under-sense pure wrist rotation, and finger-only
micro-moves will be nearly invisible to it. The piezos and the flex sensor must cover those bins
**(proposal)**. Measure the IMU's sensitivity per movement type before trusting R².

## 4. Liveness and identity across modalities

- **Timing priors between modalities.** In tibialis anterior, EMG onset leads MMG onset by about
  43 ms and force onset by about 73 ms
  (https://link.springer.com/article/10.1038/srep42011). EMG-to-MMG delay shrinks with intensity
  and stays within about 40 ms (https://pmc.ncbi.nlm.nih.gov/articles/PMC6587080). The absolute
  EMD value is partly a measurement artifact (https://pure.psu.edu/en/publications/electromechanical-delay-an-experimental-artifact/).
  For us: an MMG burst should lead the key or switch closure by tens of ms. Our 20 to 300 ms
  window is wide enough; 300 ms is generous and raises chance binding **(proposal: learn the
  per-type lag distribution and shrink the window)**.
- **Pulse cross-check.** Piezo forcecardiography and PPG agree with normalised cross-correlation
  above 0.98 at a consistent delay (Sensors 22:7566,
  https://iris.unina.it/retrieve/24d11eae-04ec-4278-b6be-ecc5e66e7322/sensors-22-07566-v2.pdf).
  Pulse transit time is the foot-to-foot delay between sites
  (https://iris.polito.it/retrieve/f043ebd9-6d17-4a9e-8a94-95628d5d8ec6/Development_of_a_PPG-based_hardware_and_software_system_deployable_on_elbow_and_thumb_for_real-time_estimation_of_pulse_transit_time.pdf).
  **(proposal)** During rest, a forearm piezo over the radial or ulnar artery should show a
  ballistic pulse phase-locked to the PPG at a stable lag. A band on a shaker, a dummy arm, or one
  whose piezos are driven by an actuator will not reproduce that lock.
- **PPG identity.** "Know Me by My Pulse" (NDSS 2026): wrist PPG at 25 Hz, 4 channels, Bi-LSTM
  with attention on 4 s windows; EER 2.76%, FAR 0.48%, FRR 11.8%, 26 subjects. Models trained
  only on resting data fail under motion (https://arxiv.org/abs/2508.13690). PPG authentication
  survey: https://arxiv.org/pdf/2201.11291 . Smartwatch replay attacks and the difficulty of
  liveness checks: https://cis.temple.edu/~jiewu/research/publications/Publication_files/shang_CNS_2019.pdf
- **Muscle identity.** sEMG gestures as a biometric: 16 gestures and 0.8 s of data give EER 3.5%,
  rank-1 identification 90.3% (https://pmc.ncbi.nlm.nih.gov/articles/PMC7033497). A 4-channel
  variant gives EER about 4% (https://arxiv.org/pdf/2103.06015v1.pdf). Myo rhythm gestures give
  EER 1.32%, tested against mimicry
  (https://ir.library.osaka-u.ac.jp/repo/ouka/all/89580/32993_Dissertation.pdf). No MMG-identity
  numbers found; treat this as open.

## 5. TinyML on the band (M5Stack Core2)

- Hardware: ESP32-D0WDQ6-V3, dual-core Xtensa LX6 at 240 MHz, 520 KB SRAM, 8 MB PSRAM, 16 MB
  flash (https://docs.m5stack.com/en/core/core2).
- 1D-CNN vs LSTM on an ESP32 at 240 MHz with TFLM, INT8 (preprint, March 2026): a depthwise-
  separable 1D-CNN (3 layers, 32/48/72 filters, k=3) averages 27.6 ms per inference, about 20 KB
  RAM and about 95 KB flash, at about 95% accuracy on HAR datasets. The LSTM takes about 2,038 ms
  (https://arxiv.org/abs/2603.04860 ; https://arxiv.org/html/2603.04860v1). Use convolutions or a
  TCN, never recurrent layers, on this chip.
- TFLM has no native 1D convolution, so 1D-CNNs run as 2D convolutions
  (https://arxiv.org/html/2501.17269v1).
- ESP-DL also supports the original ESP32, but its operators there are plain C, "significantly
  slower" than on the S3 or P4. Quantise with ESP-PPQ
  (https://docs.espressif.com/projects/esp-dl/en/latest/esp-dl-en-v3.3.0-6-g9a86552cf8.pdf). On
  an ESP32-C6 a small int8 classifier ran at 16.7 ms on TFLM vs 9.4 ms on ESP-DL
  (https://arxiv.org/pdf/2606.22939).
- **(proposal)** Budget: one input event times a window of 4 piezo channels × 256 samples
  (decimated to 500 Hz) plus 6 IMU channels × 25 samples is a few kMAC for a TKEO/template score
  and roughly 1 to 5 MMAC for a tiny separable CNN. That fits well under the 20 to 30 ms per event
  reported above. Clicks arrive at most a few per second, so per-event inference is cheap. Run
  feature-based logistic regression on the band first, with the CNN optional.

## 6. Adversarial robustness and spoofing

| Attack | Evidence | Relevance to us | Source |
|---|---|---|---|
| Opportunistic partial mimicry / tainted input | Against ZEBRA, a human who copies only the victim's typing beats full mimicry. Root cause: the verifier lets the attacker choose which input events are checked | Same flaw as our jiggle hole and as "bot clicks right after the wearer's natural bursts". Every input must be bound, and unbound inputs must count against the session | https://arxiv.org/pdf/1505.05779 ; https://www.ndss-symposium.org/wp-content/uploads/2017/09/pitfalls-designing-zero-effort-deauthentication-opportunistic-human-observation-attacks.pdf |
| Imitation with feedback | Treadmill-assisted gait spoofing raises average FAR from 4% to 26% | A human relay with screen feedback (copy the bot's cursor) is the analogue. Lag sign (section 3.2) is the counter | https://arxiv.org/abs/2012.09950v1 |
| Typing-speed tell | Hacksaw flags opportunistic attackers because they type far slower than real users | Rate and rhythm features are cheap extra checks | Hacksaw PDF above |
| Acoustic injection into MEMS accelerometers | WALNUT: resonant sound gives output biasing or control; defences include randomised and 180° out-of-phase sampling | The IMU can be spoofed at close range. The piezo discs are themselves transducers and can be driven by an external vibrator (proposal). Cross-modal consistency with PPG lock and gyro is the defence | https://rtg.cis.upenn.edu/cis700-002/talks/walnut.pdf ; https://arxiv.org/pdf/1806.07558 |
| RF injection into EMG front ends | ERa: first RF adversarial attack on EMG gesture networks via intentional EMI | Analogue for the piezo analogue chain | https://arxiv.org/pdf/2507.21387 |
| Adversarial perturbations / synthetic signals | Universal perturbations drop HD-sEMG CNNs from >90% to <20%. Style-transfer synthetic EMG fools EMG biometric ID models | Only matters if the attacker can write the sensor stream. Sign at the hub and keep the model simple and calibrated | https://ouci.dntb.gov.ua/works/4EkBo3z9 ; https://www.biorxiv.org/content/10.1101/2022.10.14.512221.full.pdf |
| Accelerometer gesture-auth GAN attacks | DC-GAN adversarial samples; the deep model proved surprisingly robust | Weak evidence that well-trained detectors survive naive generators | https://arxiv.org/pdf/2110.14597 |
| Human-like cursor synthesis | GAN and diffusion mouse generators evade cursor-only detectors | Do not rely on cursor-shape features alone | https://arxiv.org/abs/2005.00890v1 ; https://arxiv.org/pdf/2410.18233 |
| Proximity correlation done right | Move2Auth needs a large RSS change plus a match between RSS and sensor trace; FPR <0.5% against an active attacker | Pattern: require both a strong local signal and a cross-modal match, not either alone | https://www.microsoft.com/en-us/research/?p=365594 |

## 7. Ranked shortlist

### Next ~15 hours (one wearer, tens of minutes of data)

1. **Event-locked template LLR for clicks and keys.** Build per-type MMG plus gyro templates with
   a 2-iteration version of Meta's EM time alignment: average around OS timestamps, then re-time
   each event by max correlation within a bounded window, then re-average. Score each input by its
   max normalised correlation over the lead window, with TKEO-conditioned envelopes. Calibrate
   against time-shifted nulls to report a real FAR and a learned lag window instead of 20 to
   300 ms. Sources: Meta Methods, TKEO (Solnik), Hacksaw cosine templates.
2. **Directional cursor binding with lag sign.** Fit a per-session least-squares map from gyro
   and accelerometer to cursor (dx, dy) in 20 to 50 ms bins. Bind on held-out R² or mean velocity
   cosine plus a cross-correlation peak at IMU-leads (τ ≤ +10 ms). Reject peaks at +100 to
   +250 ms as screen-following. This closes the jiggle hole and flags the human-relay attack.
   Sources: US11422623, MouseRing, tracking-lag literature.
3. **Fused per-input score with session accounting.** Naive-Bayes sum of per-modality LLRs: MMG
   template, cursor direction, FSR/flex agreement, and a PPG↔piezo pulse phase-lock liveness bit
   once per 10 s. Add a Hacksaw/ZEBRA-style session rule: any unbound input lowers trust, so the
   attacker cannot choose which inputs get checked (Huhta NDSS 2016). This is cheap and directly
   answers the tainted-input critique.

### For the paper / later

1. **Contrastive two-tower sync model** (SyncNet/IMU2CLIP style): sensor window ↔ input-event
   window, InfoNCE with time-shifted and cross-user negatives. Decide by offset scan. Needs
   multi-user data; report AUC against jiggle, relay and replay attackers.
2. **Point-process attribution:** a multivariate Hawkes or branching model in which each input
   event's parent is a muscle event or background. It gives a per-input posterior and a
   principled chance rate, and it can learn per-type lag kernels from little data.
3. **Adversarial evaluation plus identity binding:** a human relay (copy-the-screen) study,
   vibration and acoustic injection into piezos and IMU (WALNUT-style), band-on-another-arm and
   band-on-shaker tests, and an MMG/PPG wearer-identity check (EER target in line with sEMG ~3.5%,
   PPG ~2.8%), with a separable 1D-CNN on the Core2 (~30 ms, ~20 KB RAM).
