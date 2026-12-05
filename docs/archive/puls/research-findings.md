# Pulse key research (2026-12-05)
## Prior art
- Combination (contact PPG + random breathing challenge + RSA check + secure-element-signed token) not found anywhere. Pieces exist: Goodix live finger detection (passive PPG), Forouzanfar 2021 RSA anti-spoof (passive, radar+PPG, 95.3% acc), Capital One patent US10621322 ("instruct user to alter heart rate/respiratory rate" to tell human from machine; active ~2038), Apple PAT (blind RSA signed attestation replaced CAPTCHA), World Orb.
- Nymi ECG band spoofed 81% (Eberz NDSS 2017, even .wav playback). Nymi Band 4 demoted ECG to session-keepalive.
- PPG identification EER 2-14% (Know Me by My Pulse 2.76%, 26 users) vs FIDO FAR <=1/10000 -> pulse = liveness, NOT identity.
- RISK: PMC11101548 (2024): PRV alone couldn't reliably detect breath-pacer non-compliance, 65-67% accuracy.
## Crypto/hardware
- pico-fido v8.0 supports ESP32-S3 (AGPLv3); UP hook check_user_presence_internal() -> could gate on pulse. WebAuthn carries only UP/UV bits.
- Web Serial: Chrome/Edge 89+, Firefox 151, no Safari.
- ESP32-S3: RSA DS peripheral only (ECDSA HW on H2). ATECC608 (cryptoauthlib v3.9.0), config lock permanent -> spare chip. WROOM-32SE has ATECC608A onboard (no native USB).
- Secure element stops key cloning, NOT reflashed firmware signing fakes -> secure boot + flash encryption (irreversible eFuses, production only).
## Attacks (cheapest first)
1 reflash firmware ($0) 2 I2C sensor emulation at 0x57 (~$3; LED challenge doesn't help, MCU writes LED regs over same bus) 3 paid human (~$30, World ID black market) 4 FakePPG LC-shutter finger (TIFS 2025, 91.2% identity spoof; MAX30101 85.9%; CANNOT fake SpO2 changes) 5 external LED injection (blunted by ambient cancellation) 6 cardiac replay (Nymi 81%) 7 chip attacks (ESP32 CVE-2019-17391, ATECC608A laser <$10k).
Defenses for 20h: red/IR consistency + SpO2 plausibility; raw high-rate samples (artifacts); nonce-derived pattern + tight window; nonce-derived LED current slots; rate-limit per key.
## Codex red team: see redteam-codex.md
Pitch wording: "raises cost from a free API call to physical hardware per identity + live signal synthesis, or a paid human". Never "cannot be faked".
## Design decision (user, 2026-12-05): CAPTCHA-style, verdict computed LOCALLY on device; raw pulse never leaves; site gets signed token only.

## Architecture (fido-hw agent, revised for local verdict)
Tier 1 (~6-8h): GET /challenge {nonce 32B, exp} -> Web Serial -> device derives breathing schedule seed=HKDF(nonce,"pace") (5-7 cycles, 4-8s), shows on OLED, records ~40s PPG, local verdict (coherence>=thr, lag 1-5s, quality, plausible IBI variability), wipes raw data -> token CBOR{v:1,nonce,verdict:1,t,batch_id} + ECDSA-P256(batch_key) -> site verifies w/ batch pubkey, nonce single-use.
Privacy: one BATCH key shared by all units (FIDO batch attestation, UAF >=100k devices/cert); NO per-device counter/serial in token (tracking ID). Batch key leak = whole batch compromised.
Tier 2 (+3-4h): Privacy Pass (RFC 9576-9578, type 0x0002 blind RSA, RFC 9474) with @cloudflare/privacypass-ts + blindrsa-ts; our Issuer verifies device token, blind-signs; site never sees device data.
Pitch: "PAT proves a real Apple device. We prove a live human body, same token plumbing."
FIDO2 via pico-fido possible but wrong tool (only UP/UV bits, per-site credentials, registration).

## Is the pulse unique? (papers agent)
Verdict: only weakly, and only same-session. Cross-day PPG EER ~6-26%: Sancho 2018 (Sensors, PMC5981424) 1-8% -> 19.8-23.2% at 1-7 days; Yadav 2018 best case 5.9-8.8% at 2+ weeks (curated); Seeing Red 2020 8% -> ~20% ("systems distinguish measurement sessions, rather than individuals"); MTL-RAPID 2025 3.5% -> 26.1% (1 day) / 33.2% (3 days); "What the Heart Can(not) Tell" 2025 temporal split MCC 0.07-0.08 ~ chance. Only MAX30102 biometric paper (Sensors 2024, 99%) = single session random split (leaky). ECG also degrades: 0.37% -> 5.58% (Odinaka), 4.4% -> 18.4% over 4.3 yr.
Not secret: rPPG from video spoofs PPG authenticators 25-61% (Video is All You Need, arXiv 2203.00928).
Use: liveness + at most a soft identity score. Better: PPGTransID-style real-time sync (arXiv 2602.08972, 95.5% bal acc, N=33).
Team can measure MAX30102 cross-session themselves: enroll morning, test evening.

## On-device signal algorithm (signal agent)
Acq: SparkFun MAX3010x lib, ledMode=2 (Red+IR), sampleRate=400, sampleAverage=4 (100Hz out), pulseWidth=411, adcRange=16384; auto-tune LED so IR DC 30-70% of 262143; FIFO via INT pin; ring 48KB/60s. Ref: faizusmn/esp32s3-max30102-vital-sign-monitor, aromring/MAX30102_by_RF.
Contact gate: IR DC ON>=72k / OFF<50k; PI 0.2-15% (unverified norms); pulse-band SNR>=8dB; red vs IR AC r>0.9.
Beats: invert IR, bandpass 0.5-5Hz, max upslope fiducial, adaptive thr 0.5x running max, 300ms refractory, parabolic interp; IBI 300-1500ms, +-25% of median5; abort >15% flagged. Don't use heartRate.cpp for IBIs.
Cue from nonce: inhale 3-5s, exhale 4-6.5s (period 7-11.5s), 6-8 breaths/60s; half-cosine c(t) at 4Hz. Keep jitter modest (RSA strongest near 5.5/min resonance).
RSA stat: HR 4Hz resample, detrend + 0.03Hz HP; r(tau) tau 0-4s step .25; r*=max; permutation vs K=200 decoy schedules; ACCEPT r*>=0.45 AND p<=0.01 AND tau<=3s AND HR p2p>=2bpm; borderline p<=0.05 -> extend 30s. Min ~45s, discard first breath.
Physiology: deep breathing 6/min HR swing mean 31+-9 bpm (Ewing), age floors <=40y 7bpm ... >=70y 2bpm (O'Brien 1986). T1DM CAN ~25.8%. AF/transplant/fixed pacemaker -> fallback path.
Thresholds untested -> log r*, p, amplitude per trial tonight with 3-4 people.

## Sourcing (Sat 2026-12-05)
No same-day pickup in Bucharest: Optimus Digital (Iuliu Maniu 7) Mon-Fri only, Conex (Maica Domnului 48) closed weekends. Others ship from Cluj/Sibiu/Iasi/Tg Jiu.
Fastest: eMAG, seller "Galactronice Romania FBE" (eMAG warehouse): MAX30102 30.99 lei (DJSGW8YBM), OLED SSD1306 30.00 (DQ4HZF3BM), Dupont wires 30.00 (DM7KZVYBM), mini breadboard 24.99 (DVKBKS3BM), ESP32-S2 Mini native USB 34.99 (D4Z4RF3BM). ESP32-S3 DevKitC-1 only seller-shipped (Elektroweb 74.43, DMXKML3BM) -> likely Monday.
ATECC608: not stocked in RO -> use ESP32-S2/S3 HMAC/DS peripheral or mbedTLS key in NVS for demo.
GSR (138.73) and MR60BHA2 (442.32) via LARIE seller, speed unknown -> stretch only.

## Payment + heartbeat (PDFs in payment/)
No peer-reviewed study on heartbeat auth in an actual payment flow. Slide cites:
1 Cao et al., PPGPass, IEEE INFOCOM 2020: wrist PPG 2FA, F1 95.3% (N=7).
2 Eberz et al., Broken Hearted, NDSS 2017: spoofed Nymi payment band 81%.
3 Lin et al., Cardiac Scan, ACM MobiCom 2017: radar heartbeat auth, BAC 98.61%, EER 4.42% (N=78).
4 Liu, Tang et al., PPGTransID, arXiv 2602.08972 (2026, w/ Ant Group): BAC 95.5% (N=33).
5 Nymi/MasterCard/TD pilot 2015 (100+ users) -> Nymi pivoted to enterprise; Band 4 (2025) fingerprint ID + ECG liveness only.
Amazon One palm retail shut down (announced Jan 2026, eff. 3 Jun 2026, "limited customer adoption"). MUFG palm-vein ended May 2023. Hitachi finger-vein still in JP/TR ATMs.
No fingertip reflective (MAX30102) EER published -> quote only our own demo numbers.
## IMU-mouse correlation idea: ZEBRA (Mare et al., IEEE S&P 2014): 85% acc, adversaries flagged within 11 s; attack Huhta et al. arXiv 1505.05779 ("tainted input"). Agent researching algorithm.

## Real vs synthetic pulse detector (synthetic agent; PDFs in synthetic/)
No paper builds a dedicated synthetic-PPG detector (Krish et al. USENIX Sec 2024: "detection of synthetic data is likely a difficult challenge").
Layered detector (fixed-point C, ~10 features):
0 Platform: secure boot + flash encryption (nothing else stops I2C emulation / reflash).
1 Physics gate: IR DC contact; PI plausible; red/IR AC r>0.9; ratio-of-ratios R in human band (~0.4-0.7; calibrate), low beat-to-beat CV; nonce-driven LED current slots -> DC tracks current r>0.99, PI invariant +-10% (catches active emitters, not LC shutter / I2C emu).
2 Raw-sample gate: max sample rate, NO filtering; HF(>10Hz)/pulse-band energy, kurtosis of first difference (FakePPG: raw FFT 99.3% vs filtered 81.9%).
3 Challenge gate: RSA r*/permutation p/lag + RIAV/RIIV coherence with schedule; >=2 of 3 modulations agree within 4 br/min (NeuroKit2 ppg_simulate has no amplitude modulation).
4 Plausibility: IBI 300-1500ms, RMSSD>~5ms; logistic regression on gate margins trained on own genuine+attack recordings.
Drop: DFA a1, SampEn, LF/HF (need 120-180s+), time irreversibility.
Eval (ISO/IEC 30107-3): PAIs P1 DAC-LED replay, P2 LC shutter/LCD, P3 silicone finger, P4 live person ignoring cue, P5 digital (sinusoid, ppg_simulate, ECGSYN, dataset replay, schedule-aware synth). APCER per PAI (worst), BPCER >=10 people multi-session, APCER@BPCER10%, held-out people, 95% CI (rule of 3).

## Wristband IMU <-> mouse correlation (imu agent; PDFs in imu/)
Prior: ZEBRA S&P'14 (500Hz, 85% acc, adversaries within 11s; deliberately DROPPED cursor motion); Huhta NDSS'16 opportunistic mimic FPR 70% -> fix "trusted input"; SAW IMWUT'18 tap-5x/mouse-wiggle FNR 2.5% FPR 1.8% (n=17) in ~2s / 4.5s. No published numbers for continuous cursor-vs-wrist correlation -> measure ourselves.
Algorithm (DECIDE ON DEVICE; page streams mouse trace in, IMU never leaves band -> prevents puppet attack):
1 server nonce + random target, ideally 2 waypoints (A then B) -> >=2 sub-movements
2 page: pointerrawupdate/pointermove + getCoalescedEvents (~125Hz-1kHz), batches 20-40ms; optional pointer lock unadjustedMovement
3 clock sync: 5 ping-pongs, median offset (+-10-20ms)
4 device: IMU 200Hz FIFO, 10s ring; resample 100Hz, LP 8Hz; mouse speed + |accel|; wrist |gyro| + |accel| gravity-removed (magnitudes = orientation-free)
5 gates: wrist RMS |w|>15deg/s and |a|>0.05g; path>=300px, 0.6-3s; wrist motion onset within +-150ms of first mouse move (device picks window = trusted input); reject keyboard events in window
6 score: lags -40..+120ms step 10; r1=corr(|w|, log(1+speed)), r2=corr(|a_w|,|a_m|) (+Spearman); S=max (r1+r2)/2
7 accept S>=0.6, lag not at edge, >=2 velocity peaks matched; sign {nonce, SHA256(trace), S, lag, pulse_ok, t}
8 thresholds are guesses: collect ~20 genuine + 20 bot/fidget traces tonight
HW: S2 has NO BLE -> S3/C3/C6. IMU: MPU6050 ok; ICM-42688-P / LSM6DS3 better. 100-200Hz enough. Web Serial for demo first, BLE later.
Mount IMU on back of hand / in finger clip (wrist band barely moves on wrist pivots; trackpads won't work). Read pulse before/after movement (motion artifacts). Same housing for IMU+PPG -> PPG motion artifacts must align with IMU (robot-arm defense).
Attacks: still wrist (gate), opportunistic coincidence (trusted window, random target, 2 sub-moves, tight lag), human mimicking cursor (~200ms+ visuomotor lag > gate), relay/remote desktop (passes - live human elsewhere; say so), robot arm (only pulse binding).

## Offline experiment (research/ppg-spoof-experiment/results.md; rerun verified exit 0, BIDMC sha256 matches, 2026-12-05)
BIDMC (ICU, single-channel PPG, 46 subjects, subject-wise split, 60s windows).
Synthetic (F1 fixed template, F2 NeuroKit2, F3 shuffled real IBIs): depth-3 tree accepted 0/0/0% fakes but rejected 27.9% genuine. Without residual flatness (may encode recording chain): genuine reject 11.6%, fakes accepted 3.1/15.5/3.9%. Best features: residual flatness, Poincare SD1/SD2, RIAV/RIIV.
Replay of another real person: passive features AUC 0.5 (blind, as predicted).
Breathing alignment (observational, spontaneous breathing, NOT a prompted cue): AUC ~0.83; at 5.4% genuine reject, 77.5-84.5% replays accepted; strict cutoff 7% replays accepted but 41.9% genuine rejected -> not usable as-is. Must test PROMPTED slow paced breathing live (much larger RSA).
Not tested: red/IR physics, LED challenge, optical injection, MAX30102, ESP32 timing.

## EMG / muscle (emg agent)
Skip EMG: eMAG Galactronice FBE AD8232 kit shows "Ajunge: Incepand cu 07 Dec 2026" (after hackathon). No MyoWare sensor on eMAG; wet electrodes 30-60s prep breaks "fast".
Use ring IMU instead: A-Live (arXiv 2606.05126) IMU micro-motion liveness >99.5%, 1s windows. Check: ring motion onset leads cursor by ~0-60ms; reject cursor-leads-ring, lag >~100ms (relay), missing 8-12Hz tremor power. Needs clock-sync jitter << 20ms.
EMD 30-100ms (Cavanagh & Komi 1979), inter-individual 45-120ms. Monkey EMG leads cursor 95-185ms.
!! FBE delivery date 07 Dec implies the whole eMAG FBE basket may arrive AFTER the hackathon.
