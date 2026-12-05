# Mechanomyography (MMG) as a cheap sEMG replacement on the forearm, for proving PC input came from the wearer's muscles

Scope: ESP32 + MPU6050-class IMU + electret mic with LM358 preamp + optical pulse sensor + 3D printer, no EMG. Research date 2026-12-05. About 19 search/fetch calls. Several primary papers were paywalled; where I read only an abstract or a secondary summary, that is flagged.

## 1. Timing: EMD partitioning, MMG lead over movement or force, and whether it survives 5–20 ms jitter

### Takeaway
Electromechanical delay (EMD) splits into roughly 9–20 ms from EMG to MMG and 8–29 ms from MMG to force. So MMG onset comes only about 10–30 ms before force or movement onset, which is too close to separate reliably under 5–20 ms jitter. For keystrokes and clicks, though, the comparison that matters is MMG onset against the OS input event (key bottom-out or switch closure). Muscle activity starts about 150 ms before the key bottoms out and the finger starts moving about 83 ms before it, so the MMG-to-event lead should be about 100 ms. That is comfortably above 5–20 ms jitter, provided the wearable and PC clocks are synchronised and the onset detector's own latency is kept small.

### Cited Findings
- Cè/Esposito group (Univ. Milan), electrically evoked contractions, three-stage EMD partitioning: total ~27.5 ms = synaptic (stim→EMG) ~1.4 ms + EMG→MMG ~9.2 ms + MMG→force ~16.8 ms. Abstract only; muscle not confirmed from the snippet. — [AIR Unimi 2434/225818](https://air.unimi.it/handle/2434/225818)
- Same group, 2017 *Eur J Appl Physiol*, evoked contractions before/after fatigue: total EMD 25.8 → 29.0 ms. The electrochemical part (EMG→MMG) went 11.2 → 12.4 ms and the mechanical part (MMG→force) 13.1 → 17.2 ms, with peak force −48%. The mechanical component was the one most affected by fatigue. — [AIR Unimi 2434/456153](https://air.unimi.it/handle/2434/456153)
- Same group, 2014 *Acta Physiologica*, relaxation phase (delay before force decay, "R-EMD"): total ~82.7 ms, of which EMG→MMG ~13 ms (16%), MMG→force-decay ~7.5 ms (9%) and force-decay→end ~62 ms (75%). — [AIR Unimi 2434/228722](https://air.unimi.it/handle/2434/228722)
- 2019 study, vastus lateralis, 180 participants: differences in EMD by sex, age and activity level came from the mechanical (MMG→force) part, not the EMG→MMG part. — [AIR Unimi 2434/655367](https://air.unimi.it/handle/2434/655367)
- Review: Cè, Rampichini, Esposito, "Novel insights into skeletal muscle function by mechanomyography: from the laboratory to the field," *Sport Sci Health* 2015, DOI 10.1007/s11332-015-0219-z. Full text not retrieved. — [AIR Unimi listing](https://air.unimi.it/handle/2434/272720)
- Voluntary isometric contraction, rectus femoris, 14 men (Begovic et al., *Front Physiol* 2014). Accelerometer MMG, 4 kHz sampling, MMG band-pass 5–1000 Hz. EMG→MMG 20.5 ± 4.73 ms (41%), MMG→force 28.63 ± 6.31 ms (57%), total EMD 49.73 ± 6.99 ms. MMG timing repeatability was only moderate: ICC 0.48 for EMG→MMG and ~0.57 for MMG→force, versus 0.71–0.75 for ultrafast ultrasound. The authors note that subcutaneous tissue low-pass filters MMG and that crosstalk from neighbouring muscles occurs. — [PMC4274888](https://pmc.ncbi.nlm.nih.gov/articles/PMC4274888)
- One study measured EMD (EMG onset → MMG/mechanical onset) as falling within 40 ms (isometric leg, not wrist). — summarised in search results from [PMC5623687 / related](https://pmc.ncbi.nlm.nih.gov/articles/PMC5623687) (secondary snippet, not verified in full text)
- Voluntary elbow flexion, sEMG onset vs motion onset: median 96 ms (IQR 121) by automated detection and 48 ms (IQR 72) by visual detection. Motion onset was detected before local EMG onset in 17% (computed) or 23% (visual) of trials. Earlier studies report 10–70% of trials with motion before EMG. — [Sci Rep 2017, srep42011](https://link.springer.com/article/10.1038/srep42011) / [PMC5296741](https://pmc.ncbi.nlm.nih.gov/articles/PMC5296741)
- Typing (literature cited by Gazzari et al., IMWUT 2021): forearm EMG bursts occur ~150 ms before and ~50 ms after the key bottoms out, and the finger starts moving down ~83 ms before the key is fully depressed. These are values that paper cites from its reference 5, not its own measurements. — [Gazzari et al., arXiv 2112.02382](https://ar5iv.labs.arxiv.org/html/2112.02382)
- I found no forearm- or finger-specific MMG→movement delay in ms for voluntary contractions. Searches for wrist/finger EMD values turned up nothing usable. — (gap, see below)

### Inferences
- MMG onset should precede force or movement onset by roughly 8–30 ms (MMG→force values above). That lead is about the size of 5–20 ms BLE/clock jitter, so "MMG before finger motion seen by the IMU" is a weak test on its own.
- Against OS events the lead is much larger. If muscle activation starts ~150 ms before key bottom-out and EMG→MMG is ~10–20 ms, MMG onset should come about 120–140 ms before keydown and about 60–80 ms before the finger starts to move. This is my estimate from the cited numbers and has not been measured. A window of "MMG burst within [−200, −20] ms of each keydown/click" should be robust to 5–20 ms jitter.
- Timing variability is large: the IQR of 72–121 ms for EMG-vs-motion onset and the low MMG ICC (0.48). So test timing statistically, over many events (for example the distribution of onset→event lags, or the fraction of events with a preceding burst), and do not pass or fail single events.
- Onset-detector latency can swamp the physiology. Ding et al. used a 400 ms RMS window, which is far too coarse. Use a short-window detector such as Teager–Kaiser energy or a 10–20 ms RMS with a fixed threshold, and timestamp on the ESP32 at the sample. Do not timestamp at BLE arrival.
- Clock sync: timestamp on-device and run NTP-style ping exchanges with the PC (or USB serial instead of BLE) to get the offset error below ~5 ms. BLE connection intervals (7.5 ms+) add latency, but on-device timestamps make that irrelevant.

### Gaps
- No peer-reviewed ms values for EMG→MMG→movement in forearm finger flexors or extensors (FDS, FDP, ED) during voluntary keystrokes. This should be measured in the hackathon itself: IMU-MMG onset vs keydown timestamps.
- The muscle and protocol for AIR Unimi 2434/225818 were not confirmed. All Cè/Esposito numbers come from abstracts or repository records, not full text.
- The "83 ms" and "150 ms" typing figures are second-hand (cited inside Gazzari et al.). The original reference 5 was not retrieved.

## 2. Sensors: accelerometer vs microphone MMG, chamber geometry, band, sampling, artefact rejection, DIY designs

### Takeaway
The MPU6050 is the lowest-effort route. Ding et al. (2017) classified individual finger taps from two MPU6050s on the extensor digitorum, sampled at 1 kHz with a 200 Hz on-chip low-pass filter. For a microphone, the best-documented geometry is Posatskiy & Chau's rigid conical chamber, 7 mm diameter × 5 mm height, sealed with a thin membrane. A small side vent cuts sensitivity to how hard the sensor is pressed against the skin, at about 5.5 dB gain cost. Use about 5–100 Hz (up to 200 Hz at most), sample at ≥500 Hz–1 kHz, and reject gross movement with a ~5 Hz high-pass plus IMU-gyro gating.

### Cited Findings
- Posatskiy & Chau 2012, *Med Eng Phys* 34: a rigid conical chamber 7 mm in diameter and 5 mm high gave the highest gain and flattest frequency response. The best cylindrical chamber was 10 mm in diameter and 5–7 mm high. Conical chambers averaged +6.79 ± 1.06 dB/Hz gain over cylindrical ones. They used a low-frequency MEMS microphone with a 4 µm aluminised Mylar membrane, and recommended the design for applications with substantial limb movement. Abstract-level details. — [PubMed 22227245](https://pubmed.ncbi.nlm.nih.gov/22227245/); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S1350453311003213)
- Alternative design (Chau group, silicone-embedded microphone): an optimised cylindrical air chamber 13 mm in diameter and 2 mm high inside an embedding capsule. — [ResearchGate 365854512](https://www.researchgate.net/publication/365854512_Microphone_Mechanomyography_Sensors_for_Movement_Analysis_and_Identification) (secondary snippet)
- Side-vent preprint (Liu, Jin, Yu; arXiv Oct 2026, submitted to *IEEE Sensors J.*, NOT peer-reviewed). At 100 Hz, a side vent reduced simulated gain variation across 0.10–0.50 mm skin–rim clearances from 25.8 dB to 10.0 dB, at a cost of ~5.5 dB gain at 0.20 mm clearance. Bench sweeps covered 10–200 Hz. In a single-participant elbow test, vented and unvented envelopes correlated at 0.935. Dimensions were not given in the abstract. — [arXiv 2610.15600](https://arxiv.org/abs/2610.15600)
- Body-conduction microphone (not MMG): a horn-shaped chamber 1 mm high × 15 mm in diameter amplified best below 3 kHz. — [Sensors 2023, 23(9):4565](https://mdpi.com/1424-8220/23/9/4565)
- Frequency response of a condenser-microphone MMG sensor falls as chamber diameter and length decrease. — [student slideshare review, low authority](https://de.slideshare.net/chandrasenvikram/mechanomyogram-chandra-sen-vikram)
- Terminology review (*J Phys Ther Sci* 2012): 100% of "phonomyography" and 54% of "acoustic myography" studies used microphones, and 91% of "vibromyography" studies used accelerometers. It found no distinct frequency range tied to each sensor type. — [J Phys Ther Sci 24(12):1359](https://www.jstage.jst.go.jp/article/jpts/24/12/24_1359/_article)
- There is a direct microphone-vs-accelerometer motion-artefact comparison ("The effects of motion artifact on mechanomyography: A comparative study of microphones and accelerometers," JEK 2012) and Watakabe et al. 2001 (*Med Biol Eng Comput*, condenser mic vs accelerometer, biceps). Full results not retrieved. — [Scilit record](https://www.scilit.net/publications/781ba8c650aed34f193dbe0010327d8e); [SciELO review](https://www.scielo.br/j/rbeb/a/5mGdpfjnYY9xrntWm3G5TDj/?lang=en)
- Accelerometer MMG on the forearm (Ding et al. 2017): MPU6050 ("MUP6050" in the paper), Z-axis only, two sensors on the extensor digitorum belly. Sampled at 1 kHz with a 200 Hz sensor low-pass, 4th-order Butterworth band-pass 0.1–50 Hz, forearm resting on the desk to limit artefact. — [Frontiers in Neurology 2017, 10.3389/fneur.2017.00573](https://www.frontiersin.org/journals/neurology/articles/10.3389/fneur.2017.00573/full)
- Begovic 2014 used a 5–1000 Hz analogue band-pass and 4 kHz sampling for accelerometer MMG. — [PMC4274888](https://pmc.ncbi.nlm.nih.gov/articles/PMC4274888)
- Accelerometers without an anti-alias LPF before the ADC alias content above Nyquist (general point from smartphone sensing, not MMG). — [WearID, arXiv 2003.09083](https://arxiv.org/pdf/2003.09083)
- Inertial segmentation of MMG: Vaidyanathan/Stokes (Southampton/Imperial) used inertial data to segment MMG muscle-activity phases, and released the data on Zenodo (DOI 10.5281/zenodo.1299882). — [eprints.soton 471621](https://eprints.soton.ac.uk/471621/)
- DIY electret MMG (Hackaday.io 11501): an electret mic potted in two-part casting silicone, strapped on with Velcro, with an LF347 Butterworth low-pass at ~200 Hz. Forearm tests showed amplitude spikes at movement start and stop. It was noisy from grip pressure and probe sliding. No 3D-printed chamber, no MCU, no code. — [hackaday.io/project/11501](https://hackaday.io/project/11501-acoustic-myographymechanomyography-mmg)
- A coupled piezoelectric-disc MMG sensor classified 8 hand motions from a single forearm site at 94.3% accuracy (secondary snippet; authors not verified). — [PMC8705252](https://pmc.ncbi.nlm.nih.gov/articles/PMC8705252)

### Inferences
- Recipe with your parts (inference): 3D-print a rigid conical cup with a 7 mm mouth at the skin and 5 mm depth, apex toward the electret capsule (about 6–10 mm capsules fit). Print solid (100% infill or resin) so the walls don't flex. Seal the mic back with silicone or hot glue. Add an optional ~0.5–1 mm side vent if contact pressure varies. Cover the mouth with thin film (cling film or Mylar, mirroring the 4 µm Mylar) or press it directly against the skin. Hold it with an elastic strap at constant pressure.
- An electret's internal FET and the ~20 Hz+ high-pass of a typical mic-module coupling cap may cut the low MMG band (5–20 Hz). Check or enlarge the coupling capacitors in the LM358 stage. The LM358 is slow and noisy but adequate below 200 Hz. Bias it at mid-rail for the ESP32 ADC (0–3.3 V) and add an RC anti-alias filter around 200 Hz.
- ESP32 ADC sampling at 1–2 kHz with I2S/DMA or a timer is easy. The MPU6050 can run at 1 kHz over I2C (400 kHz bus) with its DLPF at 188–260 Hz. Ding et al. used exactly this part.
- Artefact separation: (a) high-pass at ~5 Hz, since gross limb motion sits mostly below ~5 Hz; (b) use a second IMU on the wrist or hand (or the same IMU's gyro) as a motion reference and gate or regress it out; (c) the microphone in a sealed chamber picks up less whole-limb acceleration than an accelerometer does, but more contact and strap-rub noise (Hackaday report). With an accelerometer, mount it on the muscle belly, separate from the wrist IMU used for motion.
- The 0.1 Hz low cut in Ding et al. is low for a moving user. It worked because the forearm rested on the desk, which happens to match keyboard and mouse use.

### Gaps
- Exact accelerometer-vs-microphone SNR and motion-artefact numbers from the JEK 2012 comparison were not retrieved (paywalled).
- No published 3D-printed MMG chamber STL or design files were found. The Posatskiy & Chau geometry is the best spec to copy.
- No data on electret (vs MEMS or condenser) performance in the Posatskiy & Chau geometry.

## 3. Forearm placement and detection of finger taps, keystrokes, clicks and trackpad movements

### Takeaway
Individual-finger tap classification from forearm MMG is published: 87.9% average and 94% peak for 5 fingers, using 2 MPU6050s on the extensor digitorum, 12 subjects, paced taps with the forearm resting. Older work reached 75–82% for 3–4 classes. Detecting that a keystroke or click happened (event detection) is easier than identifying which key, and forearm EMG/IMU keystroke detection reached ~94% balanced accuracy with 50 ms tolerance. Small trackpad glides with little force are the weakest case, and there is no MMG literature on them.

### Cited Findings
- Ding et al. 2017 (*Front Neurol*): 12 subjects, 5 fingers (thumb to little), 30 bpm metronome, 125 taps per subject. Wavelet-packet (5 levels) + SVD features, 64 total. Naive Bayes reached 94.0% peak with 4 features per channel and 87.9% average across subjects. Automatic tap-event detection had false detection ratios of 1.5% (RMS, 400 ms window) and 2.2% (difference-template). Accuracy correlated with a fat/BMI-related ratio (r = 0.728, tentative). — [Frontiers 10.3389/fneur.2017.00573](https://www.frontiersin.org/journals/neurology/articles/10.3389/fneur.2017.00573/full)
- Prior work cited by Ding: Grossman et al. 2004, mic-accelerometer, thumb / pinkie / middle-three flexion, 76.2%. Yu et al. 2010, index / middle / ring taps, two tri-axial accelerometers, 75%. Saha 2013 (thesis), 4 thumb motions, 81.5%. Xie et al. 2009, wrist flexion/extension and hand open/close, 89.7%. — [Frontiers 10.3389/fneur.2017.00573](https://www.frontiersin.org/journals/neurology/articles/10.3389/fneur.2017.00573/full)
- Single-site forearm piezo MMG: 8 hand motions at 94.3%. — [PMC8705252](https://pmc.ncbi.nlm.nih.gov/articles/PMC8705252) (snippet only)
- Keystroke inference from forearm EMG+IMU (Gazzari et al., IMWUT 2021): two Myo armbands (8 EMG at 200 Hz + IMU at 50 Hz), 37 subjects, ~310k keystrokes, public dataset. Keystroke detection reached 76.1% balanced accuracy on raw data, rising to ~94% balanced accuracy and F1 ~80% with 50 ms temporal tolerance. Key identification over 52 keys reached ~32% top-3 (chance ~6%). EMG was the most informative sensor, then the gyroscope. — [arXiv 2112.02382](https://ar5iv.labs.arxiv.org/html/2112.02382)
- Another wrist-EMG keystroke study reported up to 89.5% / 89.4% accuracy on printed and physical keyboards (search-snippet level, source not opened). — [cl.cam.ac.uk ArmIn, Mobiquitous 2018](https://www.cl.cam.ac.uk/~qy258/assets/files/paper/18-Mobiquitous-ArmIn.pdf)
- Meta's wrist sEMG work positions it as input when keyboard and mouse are unavailable. It is input control, not verification. — [Meta sEMG whitepaper](https://about.fb.com/wp-content/uploads/2025/03/sEMG_121924_final-2.pdf)

### Inferences
- Placement (anatomical inference, consistent with Ding et al.): extensor digitorum on the dorsal proximal forearm, about 1/3 of the way from elbow to wrist, for taps and keystrokes. Key presses involve extensor lift and flexor press, and Ding got 94% from extensors alone. Add a flexor-side sensor (FDS, ventral mid-forearm) for clicks and grip. Two sites (one MPU6050 on ED, one mic chamber on FDS) is a sensible minimum.
- For human verification you need event-level binding ("this keydown had a preceding muscle burst"), not 52-way key identification. That is a binary detection problem, where published detection rates are high (~94% with 50 ms tolerance, using EMG). MMG should be somewhat worse because it has lower SNR.
- Mouse clicks are brief index-finger flexions, so they should behave like taps. Mouse movement is mostly wrist/forearm motion, which the wrist IMU sees directly and can be cross-correlated with the cursor delta stream. Light trackpad glides may produce MMG near the noise floor, so rely on the IMU there.

### Gaps
- No MMG study specifically on real keyboard typing at natural speed (5–8 keys/s), on mouse clicks, or on trackpad gestures. At fast typing, MMG bursts from consecutive keys overlap. Ding's 30 bpm paced taps are far slower than real typing.
- No cross-subject or day-to-day MMG finger-classification results were found.

## 4. MMG as a biometric, and for fatigue and liveness; spoofing

### Takeaway
I found no MMG-specific user identification or spoofing study. sEMG biometrics are established (EER ~3.5% with a single gesture), and EMG + keystroke fusion has been proposed explicitly as spoof-resistant. MMG timing parameters shift with fatigue (mechanical delay +31%), so fatigue is a measurable signature, but MMG liveness or anti-spoofing is unstudied.

### Cited Findings
- sEMG biometrics: with a single fixed gesture and 0.8 s of data, verification EER averaged 3.5% and rank-1 identification averaged 90.3%. Across 16 wrist/hand gestures, sEMG proved effective for both verification and identification. — [Frontiers Bioeng Biotechnol 2020, PMC7033497](https://pmc.ncbi.nlm.nih.gov/articles/PMC7033497)
- IEEE paper on a "finger muscle isometric contraction password" (FMICP) using sEMG plus neuromuscular biometrics. — [IEEE 9115220](https://ieeexplore.ieee.org/document/9115220)
- Patent: user identification and authentication with neuromuscular signatures. — [US10970374B2](https://patents.google.com/patent/US10970374)
- Venugopalan, Juefei-Xu, Cowley, Savvides, "Electromyograph and Keystroke Dynamics for Spoof-Resistant Biometric Authentication," CVPR Workshops 2015, pp. 109–118. They argue keystroke timing alone is easy to spoof and fuse it with forearm EMG while users type a fixed passphrase. They used subspace and Bayesian classifiers and report "high verification rates"; exact numbers were not retrieved because the PDF returned 403. — [CVF open access](https://openaccess.thecvf.com/content_cvpr_workshops_2015/W02/html/Venugopalan_Electromyograph_and_Keystroke_2015_CVPR_paper.html)
- Fatigue: total EMD 25.8 → 29.0 ms, with the mechanical (MMG→force) part 13.1 → 17.2 ms, after fatiguing stimulation. — [AIR Unimi 2434/456153](https://air.unimi.it/handle/2434/456153). Relaxation-delay components also change with fatigue (biceps MVC study, *Muscle & Nerve* 2015). — [AIR Unimi 2434/242293](https://air.unimi.it/handle/2434/242293) (record only)

### Inferences
- Spoofing threat (inference): an MMG microphone or accelerometer is a vibration sensor, so a small vibration motor or speaker pressed against it could inject fake bursts. The side-vent paper itself drives MMG housings with a speaker for bench tests, which shows the sensor responds to such actuators. Mitigations: (a) multi-sensor consistency, since MMG at two forearm sites, wrist-IMU kinematics and the optical pulse sensor (PPG proves living, perfused tissue under the band) should all agree; (b) the timing pattern, MMG burst → finger kinematics → OS event, with physiologically plausible lags; (c) a per-user template of burst spectra.
- The optical pulse sensor is a cheap liveness add-on: a heartbeat at 40–180 bpm plus a perfusion signal is hard to fake on the same band without a human wearing it. It still does not prove the human is the one typing. The MMG-to-event binding is what does that.

### Gaps
- No MMG biometric identification, MMG liveness detection or MMG spoofing studies were found. This is an open gap and possibly a novelty point.
- Venugopalan et al.'s EER and accuracy figures were not retrieved.

## 5. Prior work binding muscle signals to mouse or keyboard events for human verification or bot detection (novelty check)

### Takeaway
The closest prior art is Venugopalan et al. 2015, which fused forearm EMG with keystroke timings for spoof-resistant authentication of who is typing. It did not test whether each OS input event was physically produced by the wearer as opposed to injected by software. Bot detection patents and products use only software-side input statistics. Keystroke-triggered wearable authentication exists (a pressure-sensor glove, *IEEE Access* 2026) but uses no EMG or MMG and does not address automation. I found no paper or patent that uses EMG or MMG to verify, event by event, that mouse, trackpad and keyboard input is human rather than AI-injected. This looks novel, but the search was limited (no IEEE Xplore full-text or Google Patents deep search).

### Cited Findings
- EMG + keystroke dynamics fusion for spoof-resistant authentication (fixed passphrase). — [Venugopalan et al., CVPRW 2015](https://openaccess.thecvf.com/content_cvpr_workshops_2015/W02/html/Venugopalan_Electromyograph_and_Keystroke_2015_CVPR_paper.html); [dblp](https://dblp.uni-trier.de/rec/conf/cvpr/VenugopalanJCS15.html)
- Hyakuda & Jing, "Multimodal User Authentication via Keystroke-Triggered Fusion of Glove-Based Finger Pressure and Hand Kinematics" (*IEEE Access* 14, 2026, pp. 163209–163221; arXiv 2607.24747). A glove with 10 piezoresistive sensors and a 9-axis IMU is sampled around each keystroke. Ten participants, one genuine user, leave-one-impostor-out evaluation. Mean EER was 0.53 ± 0.42% after 3 keystrokes and 0.18 ± 0.22% after 5. No EMG or MMG, and no human-vs-automation question. — [arXiv 2607.24747](https://arxiv.org/abs/2607.24747)
- Gazzari et al. 2021: forearm EMG+IMU aligned to keystrokes, framed as a privacy attack. It shows the muscle-to-keystroke temporal alignment is learnable, with a public dataset. — [arXiv 2112.02382](https://ar5iv.labs.arxiv.org/html/2112.02382)
- Software-only bot detection patents: flagging untrusted (synthetic) input events, and classifying input as physically impossible for a human. — [USPTO 12375516 "Human or bot activity detection"](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12375516); [USPTO 12063239](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12063239); [USPTO 10069852](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10069852)
- A patent describes EMG-based login using electrodes on the input-device keys themselves (snippet-level, number not captured). — search result summary for "mechanomyography biometric user identification"; see [US10970374B2](https://patents.google.com/patent/US10970374) for the neuromuscular-signature patent.

### Inferences
- Novelty framing for the paper: "physiological provenance of HID events". Each keydown/click/scroll must be preceded, within a plausible lag window (around −200 to −20 ms), by a muscle-mechanical burst at the right forearm site, plus consistent wrist kinematics, plus a live PPG. Report precision and recall of binding, and the false-accept rate for injected events (for example scripted SendInput/xdotool at human-like timing) with and without the band worn.
- Expected weak points for reviewers: replay or relay attacks (a human wears the band while the AI types: binding catches this unless the human mimics in sync), actuator spoofing of MMG, and fast-typing burst overlap.

### Gaps
- No IEEE Xplore or ACM full-text search was done, and no patent claim analysis. A deeper prior-art search (Google Patents: "electromyography" AND "input event" AND "bot"; CHI/UIST "proof of human" wearables) is recommended before claiming novelty in a paper.

## 6. Open-source code and datasets for MMG

### Takeaway
There are a few open MMG datasets, mostly accelerometer or IMU-based, plus one large public forearm EMG+IMU keystroke dataset. I found no mature open-source MMG firmware or library on GitHub.

### Cited Findings
- HGAG-DATA (Abbas, Rashid, Fortuna; *Data in Brief* 2025): MMG of 11 hand gestures recorded with a 6-axis accelerometer+gyroscope, 43 participants aged 18–69, CC BY. — [PMC12175236](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12175236/)
- Vaidyanathan/Stokes inertial-segmented MMG data: Zenodo DOI 10.5281/zenodo.1299882 (README describes the structure). — [eprints.soton 471621](https://eprints.soton.ac.uk/471621/)
- Zhou, MMG + sEMG of the deltoid for rehabilitation assessment, Mendeley Data 2026, DOI 10.17632/bwvn4zby8m.1. — [Mendeley Data](https://data.mendeley.com/datasets/bwvn4zby8m/1)
- Gazzari et al. keystroke EMG+IMU dataset (37 subjects, ~310k keystrokes) is stated to be publicly available. — [arXiv 2112.02382](https://ar5iv.labs.arxiv.org/html/2112.02382)
- MMG review (Islam et al., PMC3594217) is a general reference for sensors and signal processing. — [PMC3594217](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3594217/)
- Sensors (MDPI) 2025, 25(7):2257 surfaced as MMG-related in search (content not verified). — [mdpi.com/1424-8220/25/7/2257](https://mdpi.com/1424-8220/25/7/2257)
- DIY electret MMG write-up without code. — [hackaday.io/project/11501](https://hackaday.io/project/11501-acoustic-myographymechanomyography-mmg)

### Inferences
- The Gazzari dataset is the most useful for prototyping the binding model offline: muscle signal vs keystroke timestamps. Its EMG is at 200 Hz, so treat its timing resolution as ~5 ms.
- Firmware has to be written from scratch: ESP32 timer-driven ADC (mic) + MPU6050 FIFO at 1 kHz, on-device timestamps, BLE or USB-serial streaming.

### Gaps
- No GitHub repository with MMG acquisition firmware, 3D-printable chamber files or onset-detection code was found. A direct GitHub search ("mechanomyography", "MMG sensor", "acoustic myography") was not done because of the tool-call budget.
