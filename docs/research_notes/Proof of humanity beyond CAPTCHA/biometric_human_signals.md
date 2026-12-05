# Physiological and Behavioural Biometric Signals for Telling a Live Human from an AI/Bot (browser/phone-prototypable, as of December 2026)

Scope note: covers 7 signal families plus a cross-family comparison. GitHub star counts, licenses and "last pushed" dates were pulled from the GitHub REST API on 2026-12-05 (repo URL given for each). Vendor numbers are labelled as vendor claims. Older facts carry their year.

---

## 1. Mouse, touch and motion dynamics (accelerometer/gyroscope, tremor, Fitts-style movement): can they separate humans from bots, and how are they attacked?

### Takeaway
Pointer and touch dynamics catch naive and mid-level bots well. BeCAPTCHA-Mouse (2020) reached about 93% accuracy from a single trajectory. In 2026 these signals are also the main way to spot AI browser agents, because more than 98% of agent requests carry little or no mouse movement. But GAN, RL and diffusion trajectory generators, plus popular libraries such as ghost-cursor, already imitate human paths. So these signals raise the cost of an attack rather than prove humanity.

### Cited Findings

**Science and detection results**
- BeCAPTCHA-Mouse (Acien, Morales, Fierrez, Vera-Rodriguez; arXiv 2005.00890, 2020, journal version 2022) combines neuromotor-model features with synthetic bot trajectories made by heuristic functions and GANs. It detects highly realistic bot trajectories with about 93% average accuracy from a single mouse trajectory, and improves bot-detection accuracy by more than 36% (relative) when fused with standard mouse-dynamics features. The v2 benchmark has 15,000 trajectories, with real data from 58 users. — [arXiv 2005.00890](https://arxiv.org/abs/2005.00890); [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2005.00890)
- BeCAPTCHA-Mouse code and data: BiDAlab/BeCAPTCHA-Mouse, 51 stars, no license declared, last pushed 2026-10-01. — [GitHub](https://github.com/BiDAlab/BeCAPTCHA-Mouse)
- BeCAPTCHA for smartphones (2020): combining touch and accelerometer features cut bot-detection error by more than 50% compared with earlier results. — [arXiv 2002.00918](https://arxiv.org/abs/2002.00918)
- BeCAPTCHA on HuMIdb (Engineering Applications of AI vol. 98, 2021) classifies a single drag-and-drop gesture as human or bot using touchscreen and accelerometer data. Bots were synthesised with GANs and handcrafted methods. HuMIdb is public: 14 mobile sensors, 600 users. The abstract gives no accuracy figure. — [arXiv 2005.13655](https://arxiv.org/abs/2005.13655)
- Touchalytics (Frank et al., IEEE TIFS 2013) used 30 swipe features. Median EER was 0% within a session, 2–3% across sessions and under 4% one week after enrolment. The authors judged it unsuitable as a standalone authenticator. — [arXiv 1207.6231](https://arxiv.org/abs/1207.6231)
- A 2022 review (FETA) found that all 30 touch-dynamics papers it examined had at least one evaluation pitfall, so published EERs are hard to compare. — [arXiv 2201.10606](https://arxiv.org/abs/2201.10606)
- Physiological tremor and phones:
  - Smartphone accelerometry has been validated against lab accelerometers and clinical ratings for tremor measurement. — [PMC3548411](https://pmc.ncbi.nlm.nih.gov/articles/PMC3548411); [PubMed 35979340 (2022)](https://pubmed.ncbi.nlm.nih.gov/35979340/)
  - A 2011 iPhone accelerometer study matched EMG tremor frequency in 7 cases. — [Oxford NDS](https://www.nds.ox.ac.uk/publications/141130)
  - A 2022 Scientific Reports study sampled the phone accelerometer at 50 Hz. It found that the phone's own mass changes the measured 5–12 Hz spectrum compared with a lightweight wearable. — [PMC9547012](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9547012/)
  - Patents describe an 8–12 Hz band-pass for "neuro-mechanical" physiological tremor sensed while a person holds a device. These are design descriptions, not peer-reviewed validation. — [USPTO 10357210](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10357210); [USPTO 11617546](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11617546)
- Browser sensor access:
  - `DeviceMotionEvent.interval` gives the milliseconds between hardware readings and is Baseline since September 2023.
  - `DeviceMotionEvent.requestPermission()` must be called from a user gesture such as a button tap.
  - Firefox and Chrome handle coordinates differently.
  — [MDN interval](https://developer.mozilla.org/en-US/docs/Web/API/DeviceMotionEvent/interval); [MDN DeviceMotionEvent](https://developer.mozilla.org/docs/Web/API/DeviceMotionEvent); [W3C Device Orientation and Motion](https://www.w3.org/TR/orientation-event/)

**Datasets**
- SapiMouse (Sapientia University, collected 2020): 120 subjects (92 men, 28 women, aged 18–53), one 3-minute and one 1-minute session each. The CSV rows hold timestamp, button, state and x/y. Repo: 25 stars, Apache-2.0, Python. — [SapiMouse page](https://www.ms.sapientia.ro/~manyi/sapimouse/sapimouse.html); [GitHub margitantal68/sapimouse](https://github.com/margitantal68/sapimouse)
- SapiAgent (IEEE Access 2021, same group) is a deep-autoencoder bot that generates human-like mouse trajectories, so it is the attack-side counterpart to SapiMouse. — [catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsdoj,edsdoj.6857df127af459a9d7def2db945fbf3)
- Boğaziçi University (BOUN) mouse dataset: 24 users, about 2,550 hours of use. — [Mendeley Data](https://data.mendeley.com/datasets/w6cxr8yc7p)
- ReMouse: 100 users, behind an IEEE DataPort subscription. — [IEEE DataPort](https://ieee-dataport.org/documents/remouse-mouse-dynamic-dataset)
- Balabit Mouse Dynamics Challenge repo: 103 stars, no license, last pushed 2018. — [GitHub](https://github.com/balabit/Mouse-Dynamics-Challenge)

**Attacks and human-like generators**
- ghost-cursor (Xetera) is a Puppeteer library for human-like mouse paths: overshoot, a random target point inside the element, and variable speed. It has 1,646 stars, MIT license, TypeScript, last pushed 2026-11-04. Ports exist for Playwright and Python (pyppeteer/playwright). It had about 34k weekly npm downloads when Socket.dev indexed it. — [GitHub](https://github.com/Xetera/ghost-cursor); [npm](https://www.npmjs.com/package/ghost-cursor); [Socket.dev](https://socket.dev/npm/package/ghost-cursor); [python_ghost_cursor](https://github.com/mcolella14/python_ghost_cursor)
- Reinforcement-learning attack on reCAPTCHA v3 (Akrout et al., RLDM 2019): an RL agent learned mouse movements that reached a score of 0.9 or higher with 97.4% success on a 100×100 grid and 96.7% at 1000×1000 resolution. — [arXiv 1903.01003](https://arxiv.org/abs/1903.01003)
- DMTG (Liu et al., arXiv 2410.18233, Oct 2024) is an entropy-controlled diffusion model for mouse trajectories. It lowered bot-detection accuracy by 4.75–9.73% compared with other generators. — [arXiv 2410.18233](https://arxiv.org/abs/2410.18233)
- Stealth automation tooling (scale of the attacker ecosystem):
  - undetected-chromedriver: 12,921 stars, GPL-3.0; it self-describes as "Passes ALL bot mitigation systems". — [GitHub](https://github.com/ultrafunkamsterdam/undetected-chromedriver)
  - patchright ("undetected" Playwright): 5,357 stars, Apache-2.0. — [GitHub](https://github.com/Kaliiiiiiiiii-Vinyzu/patchright)
  - browser-use (AI browser agents): 122,784 stars, MIT. — [GitHub](https://github.com/browser-use/browser-use)

**AI browser agents (2025–2026)**
- Akamai (19 Aug 2026) analysed hundreds of Comet and Atlas sessions in agent mode:
  - 63.2% had zero mouse events, 35.8% had too few to evaluate, and only 1.0% could be evaluated.
  - The existing mouse model flagged under 1% of agent requests.
  - New model: a 44k-parameter masked-autoencoder transformer pretrained on about 3.5M unlabeled mouse sequences, plus an MLP trained on 2,190 agent sequences (Comet, Atlas, Claude Chrome extension). It reached ROC-AUC 0.981 and PR-AUC 0.661.
  - Agents "click precisely, type efficiently, and move on", with long irregular pauses.
  - Akamai calls it a proof of concept and says it works best as a signal, not a blocker.
  — [Akamai part 1](https://www.akamai.com/blog/security-research/2026/aug/identifying-agentic-automation-behavioral-telemetry); [Akamai part 2](https://www.akamai.com/blog/security-research/2026/aug/identifying-agentic-automation-behavioral-telemetry-part-2)
- FP-Agent (Wang, Shafiq, Vekaria; arXiv 2605.01247, May 2026) studied 7 AI browsing agents against humans on a honey site (flight booking, shopping, forum). Browser fingerprints had "limited discriminative power". Typing, scrolling and mouse behaviour separated agents from humans and from each other. FP-Agent detected all 7 agents; Cloudflare detected 1. — [arXiv 2605.01247](https://arxiv.org/abs/2605.01247)
- cside (vendor, Jul 2026) claims 98.2% recall on raw Playwright and 100% on stealth browserless sessions, with under 1% false positives on humans. It concedes that some agents drive real browsers and are trained on human interaction traces. — [cside blog](https://cside.com/blog/catching-ai-agents-behavioral-signals)
- HUMAN Security (Aug 2025) says agents use automation libraries, simulated mouse movements and sandboxed browsers, and recommends layered, session-level analysis. — [HUMAN blog](https://www.humansecurity.com/learn/blog/ai-agent-signals-traffic-detection/)
- A 2026 paper notes that agent detectors assume traffic is either human or bot, an assumption that "control browser" setups (a human and an agent sharing one session) break. — [arXiv 2607.26935](https://arxiv.org/pdf/2607.26935)
- Defensive browser library: fingerprintjs/BotD (1,511 stars, MIT, TypeScript, active 2026-12-05) detects automation frameworks client-side. It checks the browser environment, not behaviour. — [GitHub](https://github.com/fingerprintjs/BotD)

### Inferences
- **24h demo ("Cursor polygraph").** Record pointer events (x, y, t) during a small task, such as dragging a "soul" into a box. Compute velocity profile, curvature, jitter, pauses and overshoot, and plot them live. Then run ghost-cursor (or a browser-use / Claude-in-Chrome agent) against the same page on stage and show which features flag it. The Akamai finding gives a ready punchline: today's agents barely move the mouse at all.
- **Phone variant.** Show a "hold the phone still for 3 s" screen. Read DeviceMotion data, band-pass 8–12 Hz and show the tremor spectrum. Emulated sensors with no data, or a phone on a table, show a flat spectrum. This only works if the real sampling rate (1000/interval) is comfortably above 24 Hz, so measure it at runtime.
- **2080 durability: low on its own.** Trajectory generators are open source (GAN, RL and diffusion bots already exist), and sensor values can be injected in emulators. Best used as an arms-race exhibit or as one input to a multi-signal score.

### Gaps
- Exact BeCAPTCHA-on-HuMIdb accuracy/AUC was not in the abstract, and the full text was not retrieved.
- Primary sources on Fitts's law and the minimum-jerk model (Flash & Hogan 1985) were not retrieved in this pass.
- No published, measured DeviceMotion sampling rate per browser/OS was found. Measure it at runtime.
- Balabit dataset size and the number of users were not verified.

---

## 2. Keystroke dynamics and the writing process: identity, bot detection, and detecting LLM-written text from how it was typed

### Takeaway
Keystroke biometrics are mature at scale: EER is about 2–5% for physical keyboards across 100K+ users (TypeNet, KVC). Keystroke logs can also distinguish composing from copying or paraphrasing an LLM's text, with F1 64–96% in lab studies. But a January 2026 paper shows that timing-forgery attacks evade keystroke-based authorship detectors at 99.8% or more. And a human retyping LLM text is indistinguishable by timing alone. Typing proves that a motor system typed, not that a human authored the text.

### Cited Findings

**Science and benchmarks**
- TypeNet (Acien et al., 2020): 4.8% EER at 1K test users, with 5 enrolment and 1 test sequence of 50 keystrokes each. Performance decays by less than 5% (relative) when scaled to 100K users. — [arXiv 2004.03627](https://arxiv.org/abs/2004.03627)
- TypeNet (IEEE TBIOM 2021): 2.2% EER on physical keyboards and 9.2% on touchscreens. Trained on the Aalto data: 136M keystrokes from 168,000 subjects on physical keyboards, and 63M keystrokes from 60,000 subjects on mobile. Repo BiDAlab/TypeNet has 7 stars and no license. — [arXiv 2101.05570](https://arxiv.org/abs/2101.05570); [GitHub](https://github.com/BiDAlab/TypeNet)
- Dhakal, Feit, Kristensson, Oulasvirta (CHI 2018): 168,000 volunteers and 136M keystrokes from typingmaster.com. Fast typists use rollover (pressing the next key before releasing the last) on 40–70% of keystrokes. Most people fall into one of eight typist styles. Code and data are released. — [Aalto project page](https://userinterfaces.aalto.fi/136Mkeystrokes/); [paper PDF](https://www.pokristensson.com/pubs/DhakalEtAlCHI2018.pdf)
- Keystroke Verification Challenge (IEEE BigData 2023): data from more than 185,000 subjects, 5 enrolment and 10 verification sessions each. The best team reached 3.33% EER (desktop) and 3.61% (mobile). The ongoing CodaLab version, KVC-onGoing, reports FNMR of 11.96% at 1% FMR. — [arXiv 2401.16559](https://arxiv.org/abs/2401.16559); [arXiv 2412.20530](https://arxiv.org/abs/2412.20530)
- TypingDNA (vendor, 2017) claimed over 99% accuracy, and up to 99.9% with a large enough profile. No independent FAR/FRR audit was found. Its browser recorder repo has 58 stars, no license, last pushed 2022. — [PCWorld 2017](https://www.pcworld.com/article/3162010/ai-based-typing-biometrics-might-be-authentications-next-big-thing.html); [TypingDNA blog](https://blog.typingdna.com/why-typing-biometrics-authentication-is-highly-accurate/); [GitHub](https://github.com/TypingDNA/TypingDnaRecorder-JavaScript)
- A 2025 hybrid CAPTCHA uses the standard deviation of inter-key intervals as a main bot signal, because human rhythm is less uniform than a script's. — [arXiv 2510.02374](https://arxiv.org/abs/2510.02374)

**Detecting LLM-assisted writing from keystrokes**
- Kundu et al. (2024) built a dataset of students writing with and without ChatGPT help. The authors note poor generalisation across users, devices and cheating scenarios. — [arXiv 2406.15335](https://arxiv.org/abs/2406.15335)
- Korean-language study (2025): 69 participants under three conditions (bona fide writing, paraphrasing ChatGPT, transcribing ChatGPT), with reliable detection reported. — [arXiv 2507.22956](https://arxiv.org/abs/2507.22956)
- Mehta, Kumar et al. (Nov 2025): 40 + 90 participants, including paraphrasing attempts. Models fusing text and keystroke logs reached F1 64–96% on unseen writers and text. — [arXiv 2511.12468](https://arxiv.org/abs/2511.12468)
- Bucknell coverage (Aug 2026) of the same work lists its limits: controlled lab settings, differences between keyboards and habits, and false-positive risk. — [Bucknell news](https://www.bucknell.edu/news/bucknell-research-uses-typing-patterns-detect-ai-assisted-academic-dishonesty)

**Writing-process products**
- Grammarly Authorship replays a document "from the first word to the last punctuation mark" and works in Google Docs, Word and the Grammarly editor. It is opt-in. Without clipboard access it cannot attribute pasted text in detail. During its beta, typed text was simply labelled "typed by a human". — [Grammarly Authorship](https://www.grammarly.com/authorship); [Grammarly support](https://support.grammarly.com/hc/en-us/articles/29548735595405); [TAMIU FAQ](https://www.tamiu.edu/distance/documents/grammarly-authorship-faqs.pdf)
- GPTZero Writing Replay rebuilds a Google Docs revision history and flags pastes. GPTZero acknowledges that "autotyper" tools imitate human typing, and claims an autotyper detector with 98.5% accuracy (99.9% precision, 97% recall). These are vendor claims. — [GPTZero writing report](https://gptzero.me/news/gptzero-writing-report); [GPTZero autotyper detection](https://gptzero.me/news/autotyper-detection-software/)

**Attacks**
- Condrey (arXiv 2601.17280, Jan 2026), 13,000 typing sessions:
  - Timing forgery (histogram sampling, statistical impersonation, a generative LSTM) evaded five classifiers at 99.8% or more. The detectors still scored AUC 1.000 against naive automated injection.
  - In a "copy-type" attack, a human retypes LLM text. The mutual information between timing features and content provenance is zero.
  - Composing and transcribing are statistically different (Cohen's d = 1.28), but both pass the thresholds.
  - Conclusion: such systems confirm that a human operated the keyboard, not who originated the text.
  — [arXiv 2601.17280](https://arxiv.org/abs/2601.17280)
- Conditional GANs generate synthetic keystroke timings that fooled an external keystroke-authentication system (work in progress). — [arXiv 2212.08445](https://arxiv.org/abs/2212.08445)
- BeCAPTCHA-Type (2022) generates synthetic keystroke data, used both as a bot model and to train better detectors. — [arXiv 2207.13394](https://arxiv.org/abs/2207.13394)

**Open-source code (small, demo-grade)**
- vikasdesai/keystroke-dynamics (28 stars, MIT, JavaScript demo). — [GitHub](https://github.com/vikasdesai/keystroke-dynamics)
- s3cur3/KeystrokeDynamics.JS (37 stars, web proof of concept). — [GitHub](https://github.com/s3cur3/KeystrokeDynamics.JS)
- BehaveFormer (26 stars, MIT, Python). — [GitHub](https://github.com/DilshanSenarath/BehaveFormer)
- njanakiev/keystroke-biometrics (41 stars, MIT). — [GitHub](https://github.com/njanakiev/keystroke-biometrics)

### Inferences
- **24h demo ("Proof of Process").** Use a text box with keydown/keyup listeners. Show a live timeline of hold times, flight times, pauses before words and clauses, backspaces and revisions. Pose a question that needs genuine personal thought ("Describe the last time you were embarrassed"). Composing shows pauses before content words, while transcription is steady. Then run an LLM-plus-autotyper live and show that naive bots are caught. Be honest that copy-typing passes; that limit itself shows where the human/AI boundary sits.
- Pairing keystroke timing with semantic binding (questions that only the person in the room can answer, based on what just happened on stage) is the defence Condrey points towards ("bind the writing process to semantic content").
- **2080 durability: low as proof of humanity, moderate as proof of process.** Timing forgery is a software problem, and the 2026 paper shows it is essentially solved.

### Gaps
- No independent audit of TypingDNA accuracy was found.
- No published keystroke statistics for LLM computer-use agents typing (Akamai reports none).
- A frequently cited older HMM-based keystroke spoofing result ("EER up to 0.6") could not be pinned to a verified primary source, so it is omitted.

---

## 3. Camera physiology: rPPG heart rate, blinks, micro-expressions, liveness, and the deepfake/injection arms race

### Takeaway
Webcam rPPG (pulse from skin colour) runs in a browser and is accurate under good conditions. Vendor-reported MAE is about 1–2 bpm. But "deepfakes have no heartbeat" stopped being true in 2025: Fraunhofer HHI showed that driven deepfakes inherit the driver video's pulse. Injection attacks through virtual cameras also bypass the camera entirely; iProov reported virtual-camera attacks up 2,665% in 2024 and iOS injection up 1,151% in H2 2025. Randomised challenge-response tests last longest: coloured screen flashes reflected off the face, head turns, hand occlusion.

### Cited Findings

**rPPG science and tools**
- rPPG-Toolbox (Liu, McDuff et al., NeurIPS 2023 Datasets & Benchmarks) bundles supervised and unsupervised rPPG models, dataset loaders and evaluation. Repo: 1,269 stars, custom license (GitHub reports NOASSERTION), Python, last pushed 2025-09-15. — [NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d7d0d548a6317407e02230f15ce75817-Abstract.html); [arXiv 2210.00716](https://arxiv.org/abs/2210.00716); [GitHub](https://github.com/ubicomplab/rPPG-Toolbox)
- pyVHR (Boccignone et al., PeerJ CS 2022) is a Python pipeline that runs in real time on 30 fps HD video, about 5× faster with acceleration. It supports COHFACE, LGI-PPGI, MAHNOB-HCI, PURE and other datasets. Repo: 600 stars, GPL-3.0. — [PeerJ](https://peerj.com/articles/cs-929.pdf); [GitHub](https://github.com/phuselab/pyVHR)
- Browser and JS rPPG options:
  - prouast/heartbeat-js: opencv.js with the G, POS and CHROM methods; 112 stars, GPL-3.0, last pushed 2026-03-02. — [GitHub](https://github.com/prouast/heartbeat-js)
  - Rouast-Labs/vitallens.js: MIT, 18 stars, active 2026-12-03. — [GitHub](https://github.com/Rouast-Labs/vitallens.js)
  - vitallens-python: MIT, 89 stars. — [GitHub](https://github.com/Rouast-Labs/vitallens-python)
  - Older and smaller demos: serghov/heartRate (16 stars, GPL-3.0, 2016), zalo/LifeLens (8 stars, MIT, MediaPipe facemesh), kylemath/webcamHR (4 stars, MIT). — [heartRate](https://github.com/serghov/heartRate); [LifeLens](https://github.com/zalo/LifeLens); [webcamHR](https://github.com/kylemath/webcamHR)
  - Other repos: remotebiosensing/rppg (344 stars, Apache-2.0, benchmark framework); xliucs/MTTS-CAN (219 stars, MIT, on-device vitals); MMPD mobile rPPG dataset (195 stars, MIT). — [rppg](https://github.com/remotebiosensing/rppg); [MTTS-CAN](https://github.com/xliucs/MTTS-CAN); [MMPD](https://github.com/McJackTang/MMPD_rPPG_dataset)
- VitalLens 2.0 technical report (Rouast, Oct 2025; not peer reviewed, developer-reported): HR MAE 1.57 bpm, RR 1.08 bpm, HRV-SDNN 10.18 ms on 422 individuals. VitalLens v1 (2023) reported 0.71 bpm HR MAE on VV-Medium and runs inference locally. — [arXiv 2510.27028](https://arxiv.org/abs/2510.27028); [arXiv 2312.06892](https://arxiv.org/abs/2312.06892)
- Skin-tone bias: a 2025 npj Digital Medicine audit found that public rPPG datasets underrepresent darker skin tones and that the resulting accuracy gaps are clinically relevant. A 2023 preprint benchmark found no meaningful skin-tone effect, so the evidence is contested but leans towards a real gap for RGB methods. — [PMC12491395](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12491395/); [DOAJ record](https://doaj.org/article/d5ce85512e22454bbb8b485ebd378267); [medRxiv 2023](https://medrxiv.org/content/10.1101/2023.04.02.23288057v1.full.pdf)

**Blinks and face analysis**
- Spontaneous blink rate (Bentivoglio et al. 1997, 150 healthy adults): about 17/min at rest, about 26/min in conversation, about 4.5/min while reading. Women blinked more than men only while reading. — [PubMed 9399231](https://pubmed.ncbi.nlm.nih.gov/9399231/)
- Screen-use study (2003, 51 people): about 15.5/min in conversation versus about 5.3/min at a screen, with marked differences between individuals. — [PubMed 14586592](https://pubmed.ncbi.nlm.nih.gov/14586592/)
- In Ictu Oculi (Li, Chang, Lyu, WIFS 2018) detected early deepfakes by missing blinks, with LRCN accuracy 0.99 versus 0.79 for a simple eye-aspect-ratio threshold. The authors warned that forgers could add realistic blinking with better models and training data. Repo: 55 stars, no license. — [arXiv 1806.02877](https://arxiv.org/abs/1806.02877); [GitHub](https://github.com/yuezunli/WIFS2018_In_Ictu_Oculi)
- MediaPipe Face Landmarker (web, `@mediapipe/tasks-vision`) outputs 478 3D landmarks, including 10 iris landmarks, plus an optional 52 blendshape coefficients (enable with `outputFaceBlendshapes`). `detectForVideo()` is synchronous and blocks the UI thread. Mirrored input swaps left/right blendshapes. MediaPipe repo: 38,033 stars, Apache-2.0. — [MediaPipe web guide](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker/web_js); [GitHub](https://github.com/google-ai-edge/mediapipe)
- vladmandic/human (3,409 stars, MIT) is an in-browser face, body and gesture library. It includes optional anti-spoof ("real", about 834 KB) and liveness ("live", about 580 KB) models; both are under 1 MB and trained on low-resolution input. Its FaceID demo also uses blink detection. The author advises using them alongside other signals. — [GitHub](https://github.com/vladmandic/human); [FaceID README](https://cdn.jsdelivr.net/npm/@vladmandic/human@3.3.6/demo/faceid/README.md); [models wiki mirror](https://forja.metatencion.es/ambiser/human/wiki/Models)
- Other face libraries:
  - face-api.js: 17,996 stars, MIT, last pushed Jan 2024, effectively unmaintained. — [GitHub](https://github.com/justadudewhohacks/face-api.js)
  - OpenFace (facial action units): 7,806 stars, custom license. — [GitHub](https://github.com/TadasBaltrusaitis/OpenFace)
  - Silent-Face-Anti-Spoofing: 1,860 stars, Apache-2.0, Python. — [GitHub](https://github.com/minivision-ai/Silent-Face-Anti-Spoofing)

**Heartbeat-based deepfake detection, and how it broke**
- FakeCatcher (Ciftci, Demir, Yin) builds spatio-temporal PPG maps. The later paper version reports 96% accuracy on FaceForensics and 91.07% on its Deep Fakes Dataset; the 2019 v1 reported 82.55% and 77.33%. — [arXiv 1901.02212](https://arxiv.org/abs/1901.02212); [project page](https://cs.binghamton.edu/~ncilsal2/DeepFakesDataset)
- Intel productised FakeCatcher in Nov 2022 with a 96% claim (vendor). In a reported BBC test it also flagged genuine videos as fake. — [Intel newsroom](https://www.intel.com/content/www/us/en/newsroom/news/intel-introduces-real-time-deepfake-detector.html); [PetaPixel 2023](https://petapixel.com/2023/08/02/deepfake-detection-software-analyzes-a-persons-blood-flow); [TechTarget](https://www.techtarget.com/searchenterpriseai/news/252527266/Intel-deepfake-detector-raises-questions)
- "High-quality deepfakes have a heart!" (Seibold, Wisotzky, Beckmann, Kossack, Hilsmann, Eisert; Fraunhofer HHI; Frontiers in Imaging, 30 Apr 2025): deepfakes made from a driving video inherit that video's rPPG pulse, validated against ECG. The pulse can be carried over by accident or added on purpose. The authors suggest that the spatial distribution of blood flow across the face may still expose fakes. — [Frontiers article](https://www.frontiersin.org/journals/imaging/articles/10.3389/fimag.2025.1504551/full); [Fraunhofer HHI press release](https://www.hhi.fraunhofer.de/en/press/news/2025/deepfakes-now-have-a-heartbeat-challenging-current-detection-methods.html)
- Earlier approaches assumed that spatial coherence of the physiological signal is destroyed in generated video: FakeTransformer (2021) and "DeepFakes have no heart" (Boccignone et al. 2022). — [arXiv 2111.07601](https://arxiv.org/pdf/2111.07601.pdf); [Boccignone 2022](https://air.unimi.it/retrieve/14c60bf4-d725-476c-af3f-8cc4940303c4/Boccignone2022_Chapter_DeepFakesHaveNoHeartASimpleRPP.pdf)
- PulseGuard (2026 preprint): rPPG-based detection accuracy does not track rPPG signal quality as expected under compression. — [arXiv 2607.21776](https://arxiv.org/pdf/2607.21776)

**Challenge-response against real-time deepfakes**
- GOTCHA (Mittal, Hegde, Memon; IEEE Euro S&P 2024) uses 8 challenges, such as hand occlusion and head movement, that stress real-time deepfake pipelines. Scored by humans it reached 88.6% AUC; with automated scoring, 80.1% AUC. — [arXiv 2210.06186](https://arxiv.org/abs/2210.06186)
- A 2026 TU Brno student paper uses at least 30% hand occlusion and head yaw above 30° within 10-second windows. — [Excel@FIT 2026](https://excel.fit.vutbr.cz/submissions/2026/073/73.pdf)
- Practitioner advice: ask the caller to turn fully sideways, because deepfakes built from portrait data distort, and to pass a hand in front of the face, which causes ghosting. Both are expected to fade as generators improve. — [Kaspersky](https://www.kaspersky.com/blog/how-to-recognize-a-deepfake/); [KnowBe4](https://blog.knowbe4.com/tips-for-detecting-real-time-deepfakes-a-guide-to-staying-one-step-ahead)
- iProov Flashmark (vendor description):
  - The server generates a colour sequence that the screen flashes onto the face. It is never repeated for a given user and service.
  - Reflections are analysed in the cloud, and each sequence is single-use, so a replay fails.
  - Flash rate stays under 2.86 per second for photosensitive-epilepsy safety.
  - No independent evaluation was found.
  — [iProov liveness](https://www.iproov.com/liveness); [Computer Weekly](https://computerweekly.com/news/366596052/How-iProov-is-fending-off-deepfake-fraud); [iProov epilepsy safeguards](https://www.iproov.com/blog/iproov-safeguards-for-people-with-photosensitive-epilepsy)

**Injection attacks (virtual cameras)**
- iProov Threat Intelligence Report 2025 (Feb 2025, vendor data):
  - Native virtual camera attacks rose 2,665%, partly because such apps got into mainstream app stores.
  - Face-swap attacks rose 300% compared with 2023.
  - About 24,000 users sell attack tools.
  - Image-to-video conversion is flagged as a new attack vector.
  — [iProov press](https://www.iproov.com/press/annual-identity-verification-threat-intelligence-report); [BusinessWire](https://businesswire.com/news/home/20250226745447/en/iProov-Issues-Annual-Identity-Verification-Threat-Intelligence-Report)
- iProov Threat Intelligence Report 2026 (Apr 2026):
  - iOS injection attacks rose 1,151% in H2 2025, part of a 741% annual increase.
  - A specialised iOS video-injection tool appeared in September 2025 (jailbroken devices only, for now).
  - Southeast Asia saw a 720% rise in Q3 2025.
  - iProov recommends alignment with NIST SP 800-63-4, CEN/TS 18099 and FIDO Face Verification certification.
  — [BusinessWire 2026](https://www.businesswire.com/news/home/20260408812610/en); [BiometricUpdate](https://www.biometricupdate.com/202604/biometric-injection-attack-surge-spreads-to-ios-iproov-report); [IntelligentCIO](https://www.intelligentcio.com/apac/2026/04/08/ios-injection-attacks-increase-741-in-2025-as-new-report-reveals-true-scale-of-genai-threats/); [iProov report page](https://www.iproov.com/reports/threat-intelligence-report-2026)
- CEN/TS 18099:2024 (Nov 2024), "Biometric data injection attack detection", covers defences against the injection method and the injection instrument. Presentation attacks are left to ISO/IEC 30107. The specification is valid for an initial 3 years. — [EVS](https://www.evs.ee/en/cen-ts-18099-2024); [iTeh](https://standards.iteh.ai/catalog/standards/cen/43336798-87a4-49d1-9a0b-4e74c73345a7/cen-ts-18099-2024)
- Attacker tooling is mainstream:
  - Deep-Live-Cam ("real time face swap… with only a single image"): 99,300 stars, AGPL-3.0, active 2026-12-04. — [GitHub](https://github.com/hacksider/Deep-Live-Cam)
  - DeepFaceLive ("Real-time face swap for PC streaming or video calls"): 31,018 stars, GPL-3.0. — [GitHub](https://github.com/iperov/DeepFaceLive)

### Inferences
- **24h demo ("Voight-Kampff booth", camera part).**
  - Pipeline: MediaPipe Face Landmarker gives the forehead and cheek regions; a POS or CHROM pulse estimate (port from heartbeat-js, or use vitallens.js) shows a live pulse waveform and BPM, next to a blink counter from blendshapes or eye aspect ratio.
  - Add a randomised challenge: flash 4–6 random screen colours under 3 Hz and check that the face's chrominance follows the sequence at the right timing (a local Flashmark-style test), followed by a head-turn and hand-occlusion prompt (GOTCHA-style).
  - Show three columns live: real person, Deep-Live-Cam via OBS virtual camera, replayed video.
  - Be honest on stage: the pulse alone no longer proves life (Seibold 2025). Multi-region pulse coherence plus light-reflection timing is the stronger story.
- **2080 durability.** Passive pixel physiology is weak, since generators can render a pulse and blinks. Randomised physical challenges such as light reflection, occlusion and pose last longer, because the generator must simulate light transport in real time with low latency. Injection (iProov numbers) means a browser cannot fully trust its own camera feed. Long-term answers need device or camera attestation, which a hackathon can only mock.

### Gaps
- No independent accuracy evaluation of browser-only rPPG on typical consumer webcams was found. The VitalLens figures are developer-reported.
- Micro-expression science (detection accuracy, reliability) was not researched in this pass.
- No authoritative source was found on reliably detecting virtual cameras from inside a browser.
- iProov Flashmark has no independent technical evaluation.

---

## 4. The eye: iris recognition, pupil dilation and reflexes, gaze tracking, saccades — the real science behind a Voight-Kampff test

### Takeaway
A browser can do coarse gaze tracking (WebGazer, about 4° error) and iris and pupil landmarks (MediaPipe, 10 iris points). With those it can run reflexive-saccade and pupillary-light-reflex challenges, the involuntary, stimulus-locked responses that make a credible "ANALIZA IRIS". True iris recognition (World's Orb, open-iris) needs near-infrared hardware. Microsaccades need eye trackers running at 250 Hz or faster, so neither works with RGB webcams. The empirical core of Voight-Kampff is real: pupil dilation tracks emotional arousal through the sympathetic nervous system (Bradley 2008).

### Cited Findings

**Iris recognition and World**
- open-iris (Worldcoin Foundation / Tools for Humanity) is an iris pipeline covering segmentation, feature extraction and matching. It is MIT licensed, Python, 424 stars, last pushed 2026-12-02. Its segmentation model was trained on the Notre Dame ND-IRIS-0405 research dataset, not World user data. — [GitHub](https://github.com/worldcoin/open-iris); [docs](https://worldcoin.github.io/open-iris); [HF model card](https://huggingface.co/Worldcoin/iris-semantic-segmentation); [BiometricUpdate 2024](https://www.biometricupdate.com/202403/worldcoin-makes-core-components-of-iris-biometric-imaging-software-open-source)
- World reports about 18 million Orb-verified humans across 160 countries (April 2026), with World ID used more than 450 million times. Integrations include a Tinder "verified human" badge and a Zoom participant-verification feature. Earlier counts: 10 million in January 2025. — [Computerworld](https://www.computerworld.com/article/4160511/world-id-expands-its-proof-of-human-vision-for-the-ai-era); [Axios](https://axios.com/2026/04/17/worldcoin-zoom-shopify-retail-partnership); [The Block](https://www.theblock.co/post/397857/world-rolls-out-world-id-proof-of-human-upgrade-with-tinder-integration-zoom-feature-and-ticketing-tools); [BiometricUpdate Jan 2025](https://www.biometricupdate.com/202501/world-network-reaches-10-million-verified-humans-amid-continued-legal-blocks)
- Explainer coverage says the Orb uses multispectral and infrared sensors to image the irises and face, in person. World ID also has lower tiers: a selfie and an ID document. — [Digit explainer](https://www.digit.in/features/general/what-is-world-id-iris-scanned-based-human-verification-protocol-how-does-it-work.html); [Forrester](https://www.forrester.com/blogs/worldcoin-orb-identity-verification-device-faces-headwinds-in-mass-adoption)
- Another open-source iris codebase: CVRL/OpenSourceIrisRecognition (Notre Dame), 40 stars, no license declared. — [GitHub](https://github.com/CVRL/OpenSourceIrisRecognition)

**Pupil: emotion, cognitive load and light reflex**
- Bradley, Miccoli, Escrig, Lang (Psychophysiology 2008): pupil dilation while viewing affective pictures tracks emotional arousal, for both pleasant and unpleasant images. It covaries with skin conductance, which indicates sympathetic activation. This is the empirical basis a Voight-Kampff-style test would rely on. — [PMC3612940](https://pmc.ncbi.nlm.nih.gov/articles/PMC3612940/); [DOI](https://doi.org/10.1111/j.1469-8986.2008.00654.x)
- RGB-camera pupillometry:
  - PupilNet (IMWUT 2017/18), on commodity tablet cameras, came within −2.6% to +2.8% of a gold-standard head-mounted tracker in 11 participants. — [PupilNet PDF](https://s2.smu.edu/~eclarson/pubs/2017.PupilNet.IMWUT.pdf)
  - Webcam pupillometry on Mechanical Turk (N = 133) tracked cognitive load consistently with lab results. — [Kadem & Cusack](https://core.ac.uk/download/129543165.pdf)
  - Upscaling low-resolution webcam eye images improves pupil-diameter prediction. — [arXiv 2408.10397](https://arxiv.org/abs/2408.10397)
  - A 2026 UNH student poster reported R² = 0.64 for webcam-based cognitive prediction, with lower accuracy for darker irises. — [UNH poster](https://posters.unh.edu/private_media/8949/)
- Smartphone pupillary light reflex (Sci Rep 2023): 2.4% MAE against a commercial pupillometer in 11 participants. The authors note that phone RGB cameras filter out near-infrared light, which makes the pupil harder to see. — [Nature Sci Rep](https://www.nature.com/articles/s41598-023-40796-0)
- PupilScreen (UW) measures the reflex using the phone flash and camera. A separate near-infrared smartphone system reached 0.27 mm median error, and its authors note that relative change is easier to measure than absolute size. — [PupilScreen](https://ubicomplab.cs.washington.edu/pdfs/pupilscreen.pdf); [eScholarship](https://escholarship.org/content/qt10g4j7x3/qt10g4j7x3.pdf)
- PLR liveness patents describe randomised screen or flash pulses (more than 0.33 Hz, randomised so the pupil cannot adapt) and a live/not-live classification from eye video. No deployed accuracy figures were found. — [USPTO 10305908](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10305908); [USPTO 9794260](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9794260); [USPTO 10546183](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10546183)

**Gaze, saccades, microsaccades**
- WebGazer.js (Papoutsaki et al., IJCAI 2016) reported a mean error of 4.17° compared with a low-cost commercial tracker (175–210 px). Later studies:
  - about 3.65° (SD 0.77°), with drift over time;
  - about 2° in good calibrated conditions;
  - worse with head movement.
  
  Repo: 3,924 stars; GitHub could not identify the license (NOASSERTION), so check before reuse. — [IJCAI 2016](https://ijcai.org/proceedings/2016/540); [Utrecht thesis](https://studenttheses.uu.nl/handle/20.500.12932/40709); [PMC11289017](https://pmc.ncbi.nlm.nih.gov/articles/PMC11289017); [GitHub](https://github.com/brownhci/WebGazer)
- The MediaPipe/TF.js iris model tracks iris and pupil landmarks in real time from a single RGB camera. It does not infer where the person is looking and does not recognise identity. — [TensorFlow blog 2020](https://blog.tensorflow.org/2020/11/iris-landmark-tracking-in-browser-with-MediaPipe-and-TensorFlowJS.html)
- EyeGestures (gaze tracking): 662 stars, GPL-3.0, Python, active 2026-10-12. — [GitHub](https://github.com/NativeSensors/EyeGestures)
- Reflexive saccades as challenge-response (Sluganovic, Roeschlin, Rasmussen, Martinovic; Oxford, CCS 2016 plus a journal version): a random visual stimulus triggers reflexive eye movements. Because each stimulus is new, recordings cannot be replayed. Results: 6.3% EER and about 5 s per authentication. — [CCS paper](https://www.cs.ox.ac.uk/files/9240/gazechallenge.pdf); [journal version](https://www.cs.ox.ac.uk/files/10363/gazechallenge_journal.pdf)
- Patents describe liveness from the optokinetic response (smooth pursuit followed by a corrective saccade) and from jumping-dot saccades. — [USPTO 10599934](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10599934); [USPTO 9082011](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9082011)
- Microsaccade studies typically use trackers at 250 Hz or faster. Tobii Spectrum data at 1200 Hz matched EyeLink better than data at 600 Hz. Even 60 versus 120 Hz changes saccade detection noticeably. Consumer webcams (30–60 fps) are far below this; no source tested microsaccades on webcams. — [Behav Res Methods 2020](https://link.springer.com/article/10.3758/s13428-020-01430-3); [PMC7880983](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7880983/); [PMC7141092](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7141092/)
- Eye-movement authentication in VR uses vergence, pursuit, saccades and fixations (2025). — [arXiv 2502.20359](https://arxiv.org/abs/2502.20359)
- An existing "Voight-Kampff" empathy-test web game exists, so the name alone is not novel: peekdock/voight-kampff, 73 stars, JavaScript, active 2026-11-27. — [GitHub](https://github.com/peekdock/voight-kampff)

### Inferences
- **24h demo ("ANALIZA IRIS" HUD).**
  - Draw a MediaPipe iris and eye-landmark overlay with a sci-fi reticle.
  - **Reflex test:** a dot jumps to a random location and you measure gaze-shift onset latency and direction from iris displacement. Direction detection survives WebGazer's roughly 4° error; latency at 30 fps is coarse (about 33 ms resolution).
  - **Light reflex:** on a phone held close, flash the screen white at random times and measure relative change in pupil (or iris-to-pupil) size. This works best with light irises and a close-up; frame it as experimental.
  - **"Empathic response":** show emotionally charged versus neutral images and plot blink rate, gaze aversion, response latency and rPPG heart-rate change together. Dilation versus arousal (Bradley 2008) is the scientific hook, but webcam pupil measurement on dark irises is unreliable, so present it as "signal plus uncertainty".
- **2080 durability: moderate.** Involuntary, stimulus-locked reflexes to unpredictable stimuli force a real-time, physiologically correct render with millisecond timing. A deepfake injected through a virtual camera can in principle do this, but it is harder than static liveness. Iris uniqueness (World) answers "is this a unique person", not "is a person present now", which is a liveness problem.

### Gaps
- Iris presentation attacks (printed irises, textured contact lenses, synthetic iris images) and the Orb's specific liveness method were not covered by retrieved sources.
- Normative saccadic latency values (for example, typical prosaccade latency) were not retrieved.
- No published webcam-based PLR liveness accuracy (spoof versus live) was found.

---

## 5. Voice and audio: anti-spoofing results, breathing and involuntary vocal features, and browser-usable detectors

### Takeaway
Voice is the weakest standalone human signal in 2026. Open-source cloning (OpenVoice, F5-TTS) is widespread. Detectors that score under 1% EER in-domain (AASIST on ASVspoof 2019) fall to 12–43% EER out-of-domain. ASVspoof 5's best closed-condition systems still had EER around 15%. Breath-based features and in-browser wav2vec2 detectors (about 8.4% out-of-domain EER) are promising for a demo, but voice humanity checks need live challenge-response.

### Cited Findings
- ASVspoof 5 (2024 challenge; overview Jan 2026): crowdsourced data, adversarial attacks, 53 teams. Track 1 baselines had minDCF above 0.7 and EER above 29%. The top-5 closed-condition systems got minDCF below 0.5 and EER below 15%. Open-condition results were better. — [arXiv 2601.03944](https://arxiv.org/abs/2601.03944); [arXiv 2408.08739](https://arxiv.org/abs/2408.08739)
- AASIST (Jung et al., ICASSP 2022): 0.83% EER and 0.0275 min t-DCF on ASVspoof 2019 LA. AASIST-L has 85,306 parameters and 0.99% EER. Repo clovaai/aasist: 318 stars, MIT. — [arXiv 2110.01200](https://arxiv.org/abs/2110.01200); [GitHub](https://github.com/clovaai/aasist)
- A third-party benchmark of the same AASIST checkpoint: 12.35% EER on ASVspoof 2021 LA, 17.04% on 2021 DF and 43.01% on In-the-Wild. — [HF SpeechAntiSpoofingBenchmarks/AASIST](https://huggingface.co/SpeechAntiSpoofingBenchmarks/AASIST)
- Generalisation failures:
  - "Does Audio Deepfake Detection Generalize?" (2022): performance drops sharply in the wild, and some models degrade to random guessing. — [arXiv 2203.16263](https://arxiv.org/abs/2203.16263)
  - XMAD-Bench (668.8 h, 7 languages, EACL 2026): poor cross-domain generalisation, sometimes near chance. — [arXiv 2506.00462](https://arxiv.org/abs/2506.00462)
  - ML-ITW (Mar 2026; 14 languages, 7 platforms, 180 public figures): consistent, significant degradation. — [arXiv 2603.05852](https://arxiv.org/abs/2603.05852)
  - SONAR: foundation-model detectors generalise better. — [arXiv 2410.04324](https://arxiv.org/html/2410.04324v4)
- Breath as a human marker: "Every Breath You Don't Take" (Layton et al.; ACM DTRAP) used breaths per minute, breath duration and spacing on 33.6 hours of news audio. It reported AUPRC 1.0 and EER 0.0 on its own test data and beat wav2vec 2.0. No independent validation was found. BreathNet (2026) adds breath-guided feature modulation. — [arXiv 2404.15143](https://arxiv.org/abs/2404.15143); [arXiv 2602.13596](https://arxiv.org/abs/2602.13596)
- In-browser detection (2026): a Chrome extension runs a truncated wav2vec2-300m (layer 7) with ONNX Runtime fully in the browser on one CPU core. It reached 8.4% average EER on out-of-domain datasets, using about 3.4–4.2 s per 5-second clip. — [arXiv 2606.30780](https://arxiv.org/abs/2606.30780)
- Other detector code:
  - TakHemlata/SSL_Anti-spoofing (wav2vec2 + AASIST): 187 stars, MIT. — [GitHub](https://github.com/TakHemlata/SSL_Anti-spoofing)
  - piotrkawa/specrnet (lightweight): 40 stars, MIT. — [GitHub](https://github.com/piotrkawa/specrnet)
  - LetterLiGo/SafeEar (CCS 2024): 194 stars. — [GitHub](https://github.com/LetterLiGo/SafeEar)
  - media-sec-lab/Audio-Deepfake-Detection (curated list): 325 stars. — [GitHub](https://github.com/media-sec-lab/Audio-Deepfake-Detection)
  - A transformers.js/ONNX-tagged Hugging Face model (ai8shiro/deepfake-audio-wav2vec2-ONNX) was seen on a third-party index; it was not verified. — [Mixpeek listing](https://mixpeek.com/model/ai8shiro/deepfake-audio-wav2vec2-ONNX)
- Threat scale (vendor data): Pindrop's June 2025 report found deepfake activity up 680% in 2024. Synthetic-voice attacks rose 475% at insurers and 149% at banks. Pindrop projected deepfaked calls to rise 155% in 2025. Its own 2024 forecast had been far too low. — [Pindrop report PDF](https://www.pindrop.com/wp-content/uploads/2025/07/Voice-Intelligence-and-Security-Report-Report-June-2025.pdf); [Infosecurity Magazine](https://www.infosecurity-magazine.com/news/ai-voice-virtual-meeting-fraud/)
- Open-source voice cloning:
  - myshell-ai/OpenVoice ("instant voice cloning"): 38,384 stars, MIT. — [GitHub](https://github.com/myshell-ai/OpenVoice)
  - SWivid/F5-TTS: 15,720 stars, MIT. — [GitHub](https://github.com/SWivid/F5-TTS)
  - coqui-ai/TTS: 46,305 stars, MPL-2.0, last pushed 2024. — [GitHub](https://github.com/coqui-ai/TTS)

### Inferences
- **24h demo ("Breathe for me").**
  - Use getUserMedia audio and the Web Audio API to detect breath events (low-energy broadband segments between phrases).
  - Prompt a random sentence that must be read aloud immediately. Check response latency and that the spoken words match (Web Speech API or Whisper-tiny).
  - Run an ONNX wav2vec2 detector in a Web Worker.
  - Contrast this with an F5-TTS/OpenVoice clone played from a laptop speaker. Breath gaps and timing on random prompts are the visible story.
- **2080 durability: low.** Real-time voice conversion of a live human's speech (human breathing, synthetic voice) defeats breath and liveness signals. Voice fits better as one channel of a multimodal challenge than as a standalone gate.

### Gaps
- Not covered by retrieved sources: perception of real versus posed laughter, disfluency-based human markers, auditory illusions (for example Shepard tones) as CAPTCHAs, and real-time voice-conversion latency numbers.
- The 2025 Pindrop "1,210% AI-enabled fraud" figure appeared only in secondary coverage and is excluded.

---

## 6. Neural signals, EEG and BCI: brain-based authentication, consumer EEG in the browser, and Neuralink-era futures

### Takeaway
EEG "brainprints" can identify people with high accuracy in the lab: 100% for 50 users with a 30-electrode research rig (CEREBRE, 2016). With consumer headsets accuracy is about 72% for a single ERP epoch, rising to about 97% when several epochs are combined. A Muse headband can stream to a browser over Web Bluetooth (Chrome/Edge only). EEG is the most "2080" signal, but it is impractical without the hardware, and synthetic or adversarial EEG attacks are an emerging research topic.

### Cited Findings
- CEREBRE (Ruiz-Blondet, Jin, Laszlo; IEEE TIFS 2016): an event-related-potential protocol that probes multiple brain systems. It reached 100% identification accuracy over 50 users using research-grade EEG with 30 gel electrodes. The group's earlier word-based study reached 82–97%. Results with consumer hardware (Google Glass electrodes) were "not spectacular". — [IEEE Spectrum](https://spectrum.ieee.org/brainprint-biometric-id-hits-100-accuracy); [dblp](https://dblp.org/rec/journals/tifs/Ruiz-BlondetJL16.html); [UB record](https://researchconnect.buffalo.edu/en/publications/cerebre-a-novel-method-for-very-high-accuracy-event-related-poten/)
- MERL (2016): with a 14-channel consumer EEG and 25 subjects, a single 800 ms ERP epoch gave 72% identification. Combining multiple epochs gave more than 96.7%. — [MERL TR2016-105](https://merl.com/publications/docs/TR2016-105.pdf)
- A Sensors paper (Dec 2024) reports 97% accuracy for P300-based identification and authentication (abstract only; hardware and sample size not verified). A 2025 PMC study on a public 38-participant dataset found N400-Faces the strongest of several ERP tasks. A Muse-based ERP study exists, and an NSF record cites 2.53% EER for one such system (exact attribution unclear). — [MDPI Sensors](https://www.mdpi.com/1424-8220/24/24/7919); [PMC12390608](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12390608/); [NSF PAR](https://par.nsf.gov/biblio/10627231)
- Attacks:
  - A 2026 preprint develops black-box adaptive attacks that alter stolen EEG to fool authentication. It finds that vulnerability depends on recording conditions and task. — [arXiv 2609.01856](https://arxiv.org/pdf/2609.01856)
  - A 2026 neurotech security review notes that a synthetic neural signal need only reproduce the features the system extracts, not be biologically real. — [arXiv 2607.10451](https://arxiv.org/pdf/2607.10451)
  - A 2021 review describes black-box hill-climbing to generate synthetic EEG that passes authentication. — [arXiv 2102.02729](https://arxiv.org/pdf/2102.02729)
- Browser and consumer EEG tooling:
  - urish/muse-js (Web Bluetooth; Muse 1, Muse 2 and Muse S): 307 stars, MIT, last pushed 2024-09. — [GitHub](https://github.com/urish/muse-js)
  - itayinbarr/web-muse (23 stars, MIT, active 2026-10) says muse-js is no longer maintained. It is tested on Muse 2 and Muse S and needs Chrome, Edge or Opera; Web Bluetooth is not available in Safari or on iOS. — [GitHub](https://github.com/itayinbarr/web-muse)
  - kylemath/EEGEdu (browser EEG teaching app): 205 stars, MIT. — [GitHub](https://github.com/kylemath/EEGEdu)
  - brainflow-dev/brainflow (multi-device SDK): 1,812 stars. — [GitHub](https://github.com/brainflow-dev/brainflow)
  - OpenBCI_GUI: 990 stars, MIT. — [GitHub](https://github.com/OpenBCI/OpenBCI_GUI)
  - neurosity/eeg-pipes (RxJS DSP for EEG in the browser): 116 stars, MIT. — [GitHub](https://github.com/neurosity/eeg-pipes)
- BCI milestones:
  - Neuralink reported 21 participants enrolled worldwide in late January 2026. — [Benzinga](https://www.benzinga.com/markets/tech/26/01/50214923/elon-musk-announces-timeline-for-next-gen-neuralink-implant-with-3x-capability-21-people-already-enr); [TeslaNorth](https://teslanorth.com/2026/01/28/from-paralysis-to-neuroscience-how-21-people-are-using-neuralink-in-2026)
  - Speech-trial results were shared around late October 2026.
  - Blindsight received FDA Breakthrough Device designation in September 2024; no first human implant had been announced as of these sources. Musk's timelines are unconfirmed.
  — [ShiftDelete](https://shiftdelete.net/en/neuralink-telepathy-blindsight)
- Neural-data law (US):
  - Colorado HB24-1058 (in force 7 Aug 2024) and California SB 1223 (in force 1 Jan 2025) classify neural data as sensitive. Montana followed (in force 1 Oct 2025) and Connecticut SB 1295 (most provisions from 1 Jul 2026). — [KFF Health News](https://kffhealthnews.org/mental-health/colorado-california-montana-states-neural-data-privacy-laws-neurorights/); [FPF](https://fpf.org/blog/the-neural-data-goldilocks-problem-defining-neural-data-in-u-s-state-privacy-laws/); [Arnold & Porter 2025](https://www.arnoldporter.com/en/perspectives/advisories/2025/07/neural-data-privacy-regulation); [Bloomberg Law](https://news.bloomberglaw.com/privacy-and-data-security/colorado-protects-brain-wave-privacy-with-first-neurodata-law)

### Inferences
- **24h demo.** Only with a Muse in hand: a browser P300 "oddball" test. Flash a stream of images in which one personally meaningful item (the user's chosen symbol) appears rarely, then average the epochs and show the ERP bump around 300 ms. Without hardware, a clearly labelled "2080 neural handshake" mock-up is a presentation device, not a prototype.
- **Thematic value is high.** The 2080 twist ("if humans carry AI implants and synthetic EEG only needs to match extracted features, what counts as human?") gives a strong narrative ending for the pitch, and neural-data laws give a concrete impact and ethics slide.
- **2080 durability: unclear.** Hardware is the barrier, not the signal. Whoever controls the sensor pipeline controls the "brain".

### Gaps
- No study was found that specifically tests a GAN-generated EEG spoofing attack against a consumer-EEG authentication system and measures the acceptance rate.
- Neuralink participant counts after January 2026 were not confirmed from a primary source.
- Muse/OpenBCI retail prices were not checked.

---

## 7. Human limitations and imperfection: reaction times, errors, randomness, inconsistency — and the counterargument that AI can simulate noise

### Takeaway
"Too perfect means bot" works against scripts: bots solve CAPTCHAs faster and more accurately than humans, and AI agents act with unnaturally direct movements and long "thinking" pauses. But foundation models now reproduce human behavioural distributions. Centaur (Nature 2025) predicts held-out human choices across 160 experiments, and LLMs reproduce or amplify human randomness biases. So imperfection signals are informative but simulable. Their most durable form is real-time, stimulus-locked latency, where LLM agents are currently too slow.

### Cited Findings
- Centaur (Binz et al., Nature vol. 644, pp. 1002–1009, 2025): Llama 3.1 70B fine-tuned with QLoRA on Psych-101 (160 experiments, 60,092 participants, 10,681,650 choices). It captures held-out participants' behaviour better than existing cognitive models and generalises to new cover stories, task changes and domains. — [Nature](https://www.nature.com/articles/s41586-025-09215-4); [PubMed 40604288](https://pubmed.ncbi.nlm.nih.gov/40604288/); [arXiv 2410.20268](https://arxiv.org/abs/2410.20268)
- Randomness:
  - Van Koevering & Kleinberg (2024): GPT-4 and Llama 3 reproduce nearly every human coin-flip bias tested, sometimes amplified; GPT-3.5 was more random. — [arXiv 2406.00092](https://arxiv.org/abs/2406.00092)
  - Harrison (2024): ChatGPT-3.5 avoided repeats more strongly than humans in random-number tasks. — [arXiv 2408.09656](https://arxiv.org/abs/2408.09656)
  - A 2025 preprint finds LLM "random" numbers often deterministic or repetitive even after adjusting sampling settings. — [arXiv 2502.19965](https://arxiv.org/abs/2502.19965)
- CAPTCHA timing (USENIX Security 2023, roughly 1,400 participants): bots solved CAPTCHAs faster than humans on average. Human solve times varied widely, and experimental context shifted mean times by up to 57.5%. — [USENIX](https://www.usenix.org/node/294675); [TechSpot](https://www.techspot.com/news/99761-study-finds-bots-can-outperform-humans-almost-all.html)
- A 2017 paper proposes "too fast to be human" timing thresholds, which must be tuned per CAPTCHA type. A bot that slows down to human speed loses its speed advantage. — [arXiv 1704.02803](https://arxiv.org/abs/1704.02803)
- A patent describes classifying humans and bots from how their response timing changes when a test is modified. — [USPTO 9723005](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9723005)
- AI agents' "imperfections" are different from human ones. They move sparsely and directly, with no idle cursor movement, no hovering and no exploratory scrolling, and they pause for long, irregular periods (seconds) while the model "thinks". — [Akamai part 1](https://www.akamai.com/blog/security-research/2026/aug/identifying-agentic-automation-behavioral-telemetry)
- Conversation-level imitation: in a three-party Turing test (Jones & Bergen, preprint 2025), GPT-4.5 with a humanlike persona was judged human 73% of the time, more often than the real humans. Without the persona it was about 36%. LLaMa-3.1-405B scored 56%, ELIZA about 23% and GPT-4o about 21%. — [arXiv 2503.23674](https://arxiv.org/abs/2503.23674); [UC San Diego](https://today.ucsd.edu/story/ai-can-seem-more-human-than-real-humans-in-a-classic-turing-test-study-finds)
- Keystroke variability as a signal, and timing forgery as the attack: see section 2 — [arXiv 2510.02374](https://arxiv.org/abs/2510.02374); [arXiv 2601.17280](https://arxiv.org/abs/2601.17280)

### Inferences
- **24h demo ("Humanity Olympics").** A set of 30–60 s browser mini-tasks, each measured for "human-shaped" distributions rather than correctness:
  - reflex reaction time to random-onset stimuli (fit the distribution; variability is the signal);
  - Stroop interference (slower on incongruent colour words);
  - "type a random sequence of 20 digits" (humans avoid repeats and alternate too much);
  - a change-blindness picture.
  
  Then let an LLM computer-use agent attempt it live. It will likely be too slow on reflex tasks (multi-second action loops, per Akamai) and too "textbook" on randomness. Then show that a Centaur-style model could simulate the distributions, which makes the arms race the content of the demo.
- **2080 durability: low for static distributions, moderate for latency-locked reflexes.** Distributions can be learned (Centaur), but a remote agent must perceive and respond physically within about 200–300 ms, consistently. That ties back to the eye and camera reflex challenges.

### Gaps
- Binz & Schulz (PNAS 2023, LLMs showing human cognitive biases) was not retrieved in this pass.
- No source gave a fitted human reaction-time distribution (for example, ex-Gaussian parameters) or a published bot-versus-human RT distribution comparison.
- No psychophysics-based CAPTCHA paper with accuracy numbers was found.
- The "200–300 ms" reflex window above is general knowledge, not sourced here.

---

## 8. Cross-family comparison: what is browser-feasible in 24–36 h, and what would still hold in 2080?

### Takeaway
The most demo-able and theme-aligned build is a multimodal, challenge-response "Voight-Kampff booth": randomised stimuli (light flashes, jumping dots, emotional images, random phrases) with measurement of involuntary, time-locked responses (pupil, saccade, blink, pulse, breath, cursor/touch). It should run fully in the browser on MediaPipe, WebGazer, rPPG JS and Web Audio. Every passive signal has a published attack. The one pattern repeatedly shown to resist replay is random, unpredictable stimuli with timing checks (Flashmark, GOTCHA, Oxford reflexive saccades, PLR patents). Injection attacks mean that in 2080 the final guarantee needs trusted hardware.

### Cited Findings

| Family | Browser/phone API | Best starting repo (stars, license) | Realistic number | Best-documented attack |
|---|---|---|---|---|
| Mouse/touch | Pointer events, DeviceMotion | [BeCAPTCHA-Mouse](https://github.com/BiDAlab/BeCAPTCHA-Mouse) (51, none); [BotD](https://github.com/fingerprintjs/BotD) (1,511, MIT) | about 93% bot detection from 1 trajectory ([arXiv 2005.00890](https://arxiv.org/abs/2005.00890)) | [ghost-cursor](https://github.com/Xetera/ghost-cursor) (1,646, MIT); [DMTG](https://arxiv.org/abs/2410.18233) |
| Keystroke | keydown/keyup | [TypingDNA recorder](https://github.com/TypingDNA/TypingDnaRecorder-JavaScript) (58, none) | 2.2% EER physical keyboard ([TypeNet](https://arxiv.org/abs/2101.05570)); F1 64–96% LLM-assist ([arXiv 2511.12468](https://arxiv.org/abs/2511.12468)) | 99.8% or more timing-forgery evasion ([arXiv 2601.17280](https://arxiv.org/abs/2601.17280)) |
| rPPG / face | getUserMedia + MediaPipe | [heartbeat-js](https://github.com/prouast/heartbeat-js) (112, GPL-3.0); [vitallens.js](https://github.com/Rouast-Labs/vitallens.js) (18, MIT); [human](https://github.com/vladmandic/human) (3,409, MIT) | HR MAE about 1.6 bpm, vendor ([arXiv 2510.27028](https://arxiv.org/abs/2510.27028)) | Deepfakes carry a pulse ([Frontiers 2025](https://www.frontiersin.org/journals/imaging/articles/10.3389/fimag.2025.1504551/full)); [Deep-Live-Cam](https://github.com/hacksider/Deep-Live-Cam) (99,300) |
| Eye | getUserMedia + MediaPipe iris / WebGazer | [WebGazer](https://github.com/brownhci/WebGazer) (3,924); [MediaPipe](https://github.com/google-ai-edge/mediapipe) (38,033, Apache-2.0); [open-iris](https://github.com/worldcoin/open-iris) (424, MIT; needs NIR) | about 4° gaze error ([IJCAI 2016](https://ijcai.org/proceedings/2016/540)); 6.3% EER reflexive-saccade auth ([Oxford](https://www.cs.ox.ac.uk/files/9240/gazechallenge.pdf)) | Injection via virtual camera ([iProov 2026](https://www.businesswire.com/news/home/20260408812610/en)) |
| Voice | getUserMedia + Web Audio + ONNX | [SSL_Anti-spoofing](https://github.com/TakHemlata/SSL_Anti-spoofing) (187, MIT); [AASIST](https://github.com/clovaai/aasist) (318, MIT) | 8.4% out-of-domain EER in-browser ([arXiv 2606.30780](https://arxiv.org/abs/2606.30780)) | [OpenVoice](https://github.com/myshell-ai/OpenVoice) (38,384, MIT); [F5-TTS](https://github.com/SWivid/F5-TTS) (15,720, MIT) |
| EEG | Web Bluetooth (Chrome/Edge) | [muse-js](https://github.com/urish/muse-js) (307, MIT); [web-muse](https://github.com/itayinbarr/web-muse) (23, MIT) | 72% single epoch to about 97% multi-epoch, consumer EEG ([MERL 2016](https://merl.com/publications/docs/TR2016-105.pdf)) | Adversarially altered stolen EEG ([arXiv 2609.01856](https://arxiv.org/pdf/2609.01856)) |
| Limitations | Any | n/a | Bots faster than humans on CAPTCHAs ([USENIX 2023](https://www.usenix.org/node/294675)) | Centaur human-behaviour model ([Nature 2025](https://www.nature.com/articles/s41586-025-09215-4)) |

- The repeatedly validated anti-replay pattern is a randomised, single-use stimulus with response verification:
  - iProov Flashmark: server-generated colour sequence. — [iProov](https://www.iproov.com/liveness)
  - GOTCHA: 8 challenges, 88.6% AUC with human scoring. — [arXiv 2210.06186](https://arxiv.org/abs/2210.06186)
  - Oxford reflexive saccades: a new stimulus each login. — [Oxford](https://www.cs.ox.ac.uk/files/9240/gazechallenge.pdf)
  - PLR liveness: randomised light pulses. — [USPTO 10305908](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10305908)
- Industry standards now treat injection as separate from presentation attacks (CEN/TS 18099 versus ISO/IEC 30107). — [EVS](https://www.evs.ee/en/cen-ts-18099-2024)
- AI agents are detectable today mainly by what they don't do (move the mouse, hover, scroll). — [Akamai](https://www.akamai.com/blog/security-research/2026/aug/identifying-agentic-automation-behavioral-telemetry); [FP-Agent](https://arxiv.org/abs/2605.01247)

### Inferences
- **Recommended hackathon architecture (all client-side, so it is privacy-friendly and works offline on stage):**
  1. MediaPipe Face Landmarker in a Web Worker for iris, blink and face regions.
  2. A POS/CHROM rPPG estimate from forehead and cheeks.
  3. A random colour-flash reflection check.
  4. A jumping-dot reflex-latency task.
  5. Emotional-image segments ("RASPUNS EMPATIC") logging blink, gaze aversion, latency and heart-rate change.
  6. Pointer and keystroke telemetry during a short free-text answer.
  7. Optional voice breath check.
  
  Fuse these into a "humanity confidence" with per-signal explanations. On stage, attack it live with (a) a replayed video, (b) Deep-Live-Cam through a virtual camera, and (c) an LLM browser agent. Show which layer catches which attack and which ones get through.
- **Pitch framing for "2080".** Passive biometrics, which describe what you are, are being cloned. Involuntary, real-time responses to unpredictable stimuli, which describe how your body reacts right now, buy time. The endgame is hardware attestation plus personhood credentials (World-style). An honest scoreboard of what got through is more convincing to judges than a claim of perfection.
- **Ethics and inclusion slide.** rPPG skin-tone bias, pupil measurement on dark irises, and blink-rate variability by task and person mean single-signal thresholds will exclude some humans. Use multi-signal fusion with an accessible fallback path.

### Gaps
- No public, peer-reviewed benchmark was found that runs a fused, browser-only multimodal liveness system against real-time deepfakes injected through a virtual camera.
- No source on detecting virtual cameras or injected streams from JavaScript.
- Accuracy of combining these specific signals is unknown and would have to be measured during the hackathon.
