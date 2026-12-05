# Hardware proof of humanity: projects, patterns and build options (as of 5 Dec 2026)

Scope: hardware-based hackathon projects, maker builds, research prototypes and art installations that prove a live human is present, authenticate a body, or detect bots and AI, turned into build options for HackItAll 2026 ("ESTI UMAN?" / Hackathon 2080). Items already covered in `research_notes/Proof of humanity beyond CAPTCHA/hardware_hackathon_sensors.md` (sensor catalogue, prices, spoof research, the VK-2080 booth, designs A-E) and `hackathon_projects_and_games.md` appear here only as one-line pointers.

Method note (read before relying on completeness):
- Devpost was mined with Devpost's own project search (about 100 hardware queries, 1,100+ results filtered by hardware tags), then each relevant project page was opened to confirm the event, prize, sensors and story. Prizes come from each Devpost page's "Submitted to / Winner" block.
- ETHGlobal showcase pages return a Cloudflare JavaScript challenge to automated fetches, so ETHGlobal entries below are described from search-result snippets only and were not opened.
- The session's web-search budget ran out mid-research. After that point only known URLs were fetched and GitHub was searched through the GitHub API. Romanian hackathons, Junction, HackZurich, TreeHacks/HackMIT winner lists, Solana/peaq/MultiversX tracks and Instructables were therefore not searched in depth (see Gaps).

---

## 1. Which projects used heartbeat, ECG, GSR, EMG, EEG, thermal, radar, eye-tracking, breath or touch for authentication or human verification, and which combined them with cryptography or blockchain?

### Takeaway
Hardware "prove you're a live human" builds exist at hackathons but are a small, recent cluster (mostly 2026): ECG step-up auth (HeartKey, Best Hardware at HooHacks 2026), an ECG + fingerprint wrist device whose ATECC608 chip signs AI-agent payments (Pulse, HackUMass XIV 2026), palm-vein scanners (InVein, Hack the North 2018 finalist; HemiSec, NexHacks 2026), a robot that gives one ticket per live face (Gus, Cal Hacks 13.0), PPG + voice permission for agents (Clasp), EEG embeddings (engram, Cosign) and eye tracking as "proof of learning" (Cognit, NexHacks sponsor-track winner). Around them sits a much larger mass of overdone builds: Arduino polygraphs, health monitors, mmWave elderly and rescue sensors, and EEG BCIs. Crypto pairings exist (ATECC608 ECDSA, soulbound tokens, NFC/HaLo chip signatures, ESP32-signed oracles), but the most complete "signed biometric wearable for AI agents" has already been built (Pulse), so a HackItAll entry needs a different twist.

### Cited Findings

#### 1a. Hackathon projects with hardware (new; not in the earlier notes unless marked)

| # | Project | Event / year | Sensors, boards | What it proves | Won? | What to borrow | Source |
|---|---|---|---|---|---|---|---|
| 1 | **Pulse / NoHeartNoCart** | HackUMass XIV, Nov 2026 | ESP32-S3 + "ECG 3 click" (MAX30003) + R503 fingerprint sensor + ATECC608B + OLED, LiPo, PETG wrist enclosure | Live ECG heartbeat (presence/liveness), then on-sensor fingerprint (identity). Only if both pass does the ATECC608 sign SHA-256(request + "\|authorized") with an ECDSA P-256 key that never leaves the chip. The server verifies before telling Capital One's Nessie sandbox to settle. It also gates a website that returns a real HTTP 403 until you unlock with your pulse, and writes hash-chained receipts | No prize listed | The whole signing pipeline (proven feasible in a weekend); the OLED showing payee and amount on the device; the "real 403 until your pulse unlocks it" demo | [Devpost](https://devpost.com/software/noheartnocart) |
| 2 | **HeartKey** | HooHacks 2026 | Raspberry Pi + AD8232 ECG + ADS1115 ADC over I2C | ECG step-up auth after Auth0 login. A Siamese network (triplet loss) makes 188-dim embeddings on the device; z-score anomaly flags stress or duress; raw ECG never leaves the edge. Team reports 97.79% held-out accuracy | **Winner, Best Hardware** | "Simulation mode" for demos without hardware; HTTP with BLE fallback; a Python SDK framing it as drop-in middleware; signal-quality thresholds to reject bad electrode contact | [Devpost](https://devpost.com/software/heartkey) |
| 3 | **flatline** | HackUMass XIV, Nov 2026 (33 h) | 4× MAX30102 on a Raspberry Pi Zero 2 W (one hardware and three software i2c-gpio buses, no multiplexer), OLED, 2.5" 5 W speaker, Onshape enclosure | Not auth: four people's heartbeats become a live four-piece band in the browser (Web Serial), and "when the hearts sync up, so does the music". Pivoted from a fingerprint idea because only one sensor was in the parts list | **Winner, HackUMass Grand Prize** | Multi-person co-presence as the show; Web Serial to the browser; a Simulate mode that replays recorded beats; one USB cable for power and data | [Devpost](https://devpost.com/software/flatline-wryife) |
| 4 | **InVein** | Hack the North 2018 | Raspberry Pi + IR LEDs + IR camera, servo door lock | Palm-vein authentication (haemoglobin absorbs IR); OpenCV skeletonisation, TensorFlow match, servo unlocks a door | **Finalist** | Physical "door opens" payoff; training data crowdsourced from 15 hackathon participants | [Devpost](https://devpost.com/software/invein) |
| 5 | **HemiSec** | NexHacks (project dated Jan 2026) | Raspberry Pi + Arducam in a phone-case housing with external battery (SolidWorks) | Palm-vein enroll/verify with CLAHE contrast and multi-orientation Gabor vessel enhancement; red vessel overlay for live tuning | No prize listed | The debug overlay doubles as a dramatic "x-ray" visual | [Devpost](https://devpost.com/software/palm-vein-mobile-biometric-scanner) |
| 6 | **Gus (anti ticket scalper)** | Cal Hacks 13.0, Oct 2026 | iPad + webcam + robot "penguin" body (Arduino, OpenSCAD), InsightFace, MediaPipe | "One face, one seat": a robot hands each face-value seat to one live face. It asks for a random move (blink or turn head) "so a photo or a recording can't follow along". Face kept only as an AES-GCM sealed 512-number template, deleted at the door. Cites an FTC suit over a broker using 1,300 accounts for 7,624 tickets | No prize listed | Random-move challenge; a robot as the physical gatekeeper; honest "real vs stand-in" section | [Devpost](https://devpost.com/software/gus) |
| 7 | **Clasp** | VexoHacks (AI wearables), Nov 2026 | Polar Verity Sense (PPG + accelerometer over BLE) + Vexo wearable mic | "Permission has a pulse": AI-agent actions need voice (SpeechBrain ECAPA-TDNN) plus heartbeat identity (PaPaGei-P PPG foundation model). The prototype uses a simulated identity session alongside separately built biometric parts | No prize listed | Pretrained PPG embeddings instead of training from scratch; motion-aware signal quality | [Devpost](https://devpost.com/software/clasp-fvza7o) |
| 8 | **Cognit** | NexHacks 2026 | Tobii PC Eye 5 eye tracker | "Proof-of-Learning": skim detection locks the Next button when horizontal reading saccades are missing; mints a soulbound token on Kairo | **Winner, Kairo and Wood Wide AI sponsor tracks** | Eye-movement physiology (saccades) as a human-attention signal; on-chain credential | [Devpost](https://devpost.com/software/stealth-0oqm32) |
| 9 | **engram** | HackWithAditya, Nov 2026 | EEG (eldBETA dataset, no live headset shown) | SSVEP brain responses as a biometric: ArcFace-style 128-dim identity embeddings | No prize listed | SSVEP (flicker-evoked) response as a stimulus-locked challenge | [Devpost](https://devpost.com/software/engram-b42fn3) |
| 10 | **Bowl ID** | Stupid Ideas Hackathon (Ottawa F26), Nov 2026 | Wii Remote with MotionPlus over Bluetooth | Login by bowling form (backswing, speed, timing, wrist, follow-through). Three bowls to enroll; embedded in a CAPTCHA-style UI; "BowlBank" demo | No prize listed | Physical gesture inside a CAPTCHA frame; humour; "it doesn't matter how well you bowl, just how you bowl" | [Devpost](https://devpost.com/software/bowl-id) |
| 11 | **BeaconTrace** | HowdyHack 2026 | Hi-Link LD2450 24 GHz radar + ESP32-S3 + OLED wristband | Through-debris human detection (up to 8 m, up to 3 people), inspired by the Call of Duty: Modern Warfare 2 heartbeat sensor | No prize listed | Pop-culture "heartbeat sensor" HUD; cheap multi-target radar | [Devpost](https://devpost.com/software/heartbeat-sensor-from-call-of-duty-modern-warfare-2) |
| 12 | **Attune** | HackUMass XIV, Nov 2026 | ESP32 + Grove GSR at 500 Hz | Not auth: 45 s baseline, live 0-10 stress score, then "You said 3. Your body said 7." | No prize listed | Self-report vs body gap as a UX hook; GSR sampling rate | [Devpost](https://devpost.com/software/attune-onxup8) |
| 13 | **Destina** | HackTX 2026 | Robot host "Tina" (ESP32, Raspberry Pi, NFC, 3D printing) + Solana | Not auth: a tabletop robot runs an icebreaker game | **Winner, Meta "Bringing People Closer Together with AI" track** | A robot in the middle of the table as the focal point of the demo | [Devpost](https://devpost.com/software/destina) |
| 14 | **Armlet** | UC Berkeley AI Hackathon 2026 | ESP32 wearable + voice | Burnout and stress detection; Random Forest on WESAD (team reports 0.86 F1, leave-one-subject-out) | No prize listed | WESAD as a pretraining set for stress features | [Devpost](https://devpost.com/software/armlet-by-crimson-health) |
| 15 | **Nivritti** | Dev_Dash | ESP32 + GSR + AD8232 + MPU6050 + ENV-III + WS2812 LEDs; local LLM (Ollama) | Room device that senses stress offline | No prize listed | All-local processing as the privacy story | [Devpost](https://devpost.com/software/nivritti) |
| 16 | **NGUNI-WALLET** | DATANOVA 2026 | Raspberry Pi + RFID + fingerprint sensor | Offline tokenised payments with a biometric check | No prize listed | Offline-first design | [Devpost](https://devpost.com/software/nguni-wallet) |
| 17 | **ZK-BHPC** | OpenCV AI Competition 2026 | "Distributed Arduino Nano biometric mesh" | Claims "the world's first 100% mathematically verified distributed cyber-physical neural system" with zero-knowledge proofs | No prize listed | Counter-example: overclaiming crypto language | [Devpost](https://devpost.com/software/zk-bhpc-zero-knowledge-biometric-holographic-proof-core) |
| 18 | **Deckard** | Affectiva Emotion Lab '16 (Mar 2016, Cambridge MA) | Affectiva emotion-sensing software (sensors not stated) | A recreation of the Blade Runner Voight-Kampff test | Not among winners | Prior art for the poster's "RASPUNS EMPATIC" idea | [Smart Eye recap](https://go.smarteye.se/emotion-lab-16-recap) |
| 19 | **FallBack** | (event not stated) | LD2410 radar + ESP32, BLE | Camera-free presence, motion and posture for fall detection; built for a 3-minute demo | Not stated | Radar as camera-free presence | [Devpost](https://devpost.com/software/fallback-93yati) (via search snippet) |
| 20 | **Wyfyre** | (event not stated) | 5 synchronised LD2450 radars | Through-wall detection and occupancy mapping | Not stated | Multi-radar fusion | [Devpost](https://devpost.com/software/wyfyre) (via search snippet) |
| 21 | **HeartGuard** | (event not stated) | ESP32-S3 + AD8232 + LCD + speaker + 18650 cells, 3D-printed | Home ECG anomaly device (health, not auth) | Not stated | A complete battery-powered ECG enclosure reference | [Devpost](https://devpost.com/software/heartguard) |
| 22 | **CONVEY** | (event not stated) | ADS1299 8-channel board around an ESP32-S3, KiCad/JLCPCB, USB power bank | Open, patient-isolated EEG/EMG/ECG acquisition board | Not stated | A battery-isolated biopotential front end (safety) | [Devpost](https://devpost.com/software/convey-uv35eo) (tagline and tags only) |
| 23 | **Hound** | (event not stated) | ESP32-S3 Wi-Fi CSI + HLK-LD2450 radar + body heat, Raspberry Pi | Rescue rover finding people behind walls and under rubble | Not stated | Wi-Fi CSI + radar + heat fusion | [Devpost](https://devpost.com/software/hound-0knbtz) (tagline and tags only) |
| 24 | **Contactless Vital-Signs Monitor** | (event not stated) | mmWave radar + ESP32, Flutter app | Heart and breathing rate "from across the room" | Not stated | Radar vitals with a phone app | [Devpost](https://devpost.com/software/contactless-vital-signs-monitor-for-older-adults-7c6quw) (tagline only) |
| 25 | **Glowy** | (event not stated) | Arduino | "Measure stress and lower it using minigames" | Not stated | Biofeedback as a game | [Devpost](https://devpost.com/software/lanturn-myo2fb) (tagline only) |
| 26 | **Ripple CBDC chip implants** / **Bitcoin bio-chip + BCI** / **MindKey** | (various) | VivoKey / Dangerous Things NFC implants, Emotiv (tags) | Concept pitches for implant-based identity and payment | Bio-chip entry flagged as winner in Devpost search; prize not opened | Shows the "implant" direction exists but is speculative | [Devpost 1](https://devpost.com/software/how-ripple-cbdc-chip-implants-can-transform-your-life), [Devpost 2](https://devpost.com/software/the-future-of-money-is-here-bitcoin-bio-chip-implant-bci), [Devpost 3](https://devpost.com/software/mindkey-unlock-the-decentralized-web-universal-knowledge) |

#### 1b. Web3, ETHGlobal and DePIN entries (described from search snippets; pages not opened)
| # | Project | Event | What it does | Source |
|---|---|---|---|---|
| 27 | **May I** | ETHGlobal | A bracelet becomes a signature device tied to a human interaction; a Celo contract checks the signature and unlocks or mints a perk | [ETHGlobal](https://ethglobal.com/showcase/may-i-me4xw) |
| 28 | **BananaMesh** | ETHGlobal | A DePIN mesh that rewards verified human presence; users pass a liveness check before their device signal is whitelisted | [ETHGlobal](https://ethglobal.com/showcase/bananamesh-bpn7n) |
| 29 | **Minty Proof** | ETHGlobal Brussels | Verify a visit by phone tap or QR; an NFC tag is the physical anchor for the location | [ETHGlobal](https://ethglobal.com/showcase/minty-proof-7ped7) |
| 30 | **IRL-Oracle Protocol** | ETHGlobal | ESP32 with environmental and presence sensors signs data at the hardware level before a backend relay puts it on-chain | [ETHGlobal](https://ethglobal.com/showcase/irl-oracle-protocol-k7z9b) |
| 31 | **Proof-of-Human** | ETHGlobal New York 2026 | Bot-proof drops: "1 verified human = 1 raffle slot" via World ID, for web users and AI agents (software) | [ETHGlobal](https://ethglobal.com/showcase/proof-of-human-1cg2d) |
| 32 | **Proof of Presence (PoP)** | Chainlink hackathon 2026 | World ID ZK attendance registry verified in a Chainlink CRE enclave, keeping wallet addresses off-chain (software) | [Chainlink](https://chain.link/hack-26/projects/proof-of-presence-bot-proof-privacy-preserving-attendance-for-web3-events) |
| 33 | **HaLo NFC chips (Arx Research)** | Tooling used across web3 events | LibHaLo lets a browser, mobile app or desktop interact with HaLo tags (chips that sign); 82 stars; React examples; a CLI by Kong | [arx-research/libhalo](https://github.com/arx-research/libhalo), [libhalo-example-reactjs](https://github.com/arx-research/libhalo-example-reactjs), [kong-org/halo-eth-cli](https://github.com/kong-org/halo-eth-cli) |
| 34 | **Humanmark** (product) | n/a | Uses phone secure hardware: when users verify with fingerprint, face or passcode, the hardware produces a signature the service validates | [Indie Hackers](https://www.indiehackers.com/product/humanmark) (via search snippet) |
- Other ETHGlobal showcase hits returned by a "proof of physical presence hardware" query but not described in snippets: [Proof Pals](https://ethglobal.com/showcase/proof-pals-vmfza), [Identifi](https://ethglobal.com/showcase/identifi-hbpyp), [Verified Human](https://ethglobal.com/showcase/verified-human-bcero), [Proof of Presence 4v2fa](https://ethglobal.com/showcase/proof-of-presence-4v2fa), [Swagly](https://ethglobal.com/showcase/swagly-n99om), [AdMojo](https://ethglobal.com/showcase/admojo-shhh0) (unverified relevance).

#### 1c. Maker builds (Hackster, Hackaday, GitHub)
| # | Build | Year | Hardware | What it proves / does | What to borrow | Source |
|---|---|---|---|---|---|---|
| 35 | **Low Cost Palm Vein Authentication** (Ibrahim Irfan, the InVein team) | Aug 2018 | Raspberry Pi 3 B, 950 nm IR LEDs, Pi NoIR camera, 9 V battery, **a shoe box**; OpenCV + TensorFlow | Palm-vein auth "for under $65" versus $400+ commercial sensors; 15 h build; 17,476 views | Complete parts list and a light-tight shoebox housing | [Hackster](https://www.hackster.io/ibrahimirfan/low-cost-palm-vein-authentication-system-74e917) |
| 36 | **vein-detection** (YEsh-DEV) | 2026 | Raspberry Pi 5, 850 nm NIR, MediaPipe hand landmarks, 2D Gabor "VeinCode" | Palm-vein payment auth with sub-500 ms latency, FastAPI + React | Modern Pi 5 pipeline to fork | [GitHub](https://github.com/YEsh-DEV/vein-detection) |
| 37 | **Leveraging ECG for Personal Identification** | Oct 2024 | Hexabitz single-lead EXG module (STM32), MATLAB | ECG-based identification, work in progress | ECG ID feature pipeline | [Hackster](https://www.hackster.io/521838/leveraging-ecg-for-advanced-personal-identification-11ef9c) |
| 38 | **Card/IO** (Dániel Buga) | n/a | ESP32-WROOM-32 business-card PCB; two exposed copper thumb contacts; ECG daughterboard | Open-source single-lead ECG: press both thumbs on the card to see your heart | "Two thumbs on copper" is the simplest ECG gesture for a booth | [Hackster News](https://www.hackster.io/news/daniel-buga-s-card-io-is-a-single-lead-ecg-business-card-that-really-puts-your-finger-on-the-pulse-7b1bb21c344a) |
| 39 | **DIY ECG chest strap** (Milos Rasic, element14) | n/a | Seeed XIAO ESP32C3 + AD8232, BLE to Strava | Open-source ECG HR monitor; custom PCB failed on noise, so he went modular | Warning that a custom ECG PCB is risky; use modules | [Hackster News](https://www.hackster.io/news/your-heart-your-data-05d328b89bf6) |
| 40 | **Voight-Kampff Machine** (Tom Meehan, "LearnByMaking") | 2017 | Arduino Uno, AD8232 ECG, MAXREFDES117 (MAX30102) pulse-ox, MLX90614 IR thermometer for "blush", NEMA 17 stepper arm, servo "eye" box, bellows, 5" CRT + two 2.4" LCDs, LED bar graphs | Functional replica of the film prop with real biometric sensors | The prop vocabulary (bellows, moving arm, eye box, bar graphs) | [Hackaday.io](https://hackaday.io/project/19643) |
| 41 | **Aven's Voight-Kampff Machine** | 2014 Hackaday Sci-Fi Contest | Raspberry Pi + small webcam on the eye + small LCDs | Prop with "simulated vital signs" (no real sensing) | Cautionary: fake readouts | [Hackaday](https://hackaday.com/2014/04/19/sci-fi-contest-roundup-the-voight-kampff-machine) |
| 42 | **LayerOne 2019 badge** | 2019 | ATtiny2313, 18650 cell, orange LEDs under a clear dome; optional M5Stack ESP32CAM eye-camera add-on with an iOS app that overlays your eye on a film still | Voight-Kampff-themed conference badge | Clear dome + LEDs as a cheap prop; eye overlay | [Hackaday](https://hackaday.com/2019/06/04/hunting-replicants-with-the-2019-layerone-badge) |
| 43 | **MW2 Heartbeat Sensor** | Jun 2026 | Hi-Link LD2450 24 GHz radar | Working replica of the Modern Warfare 2 heartbeat sensor for airsoft; tracks presence and X/Y position (not real heartbeats); 4.1k views | Iconic radar-blip display people recognise | [Hackaday.io](https://hackaday.io/project/205879-heartbeat-sensor-from-modern-warfare-2) |
| 44 | **USB Wizard: "I'm not a robot: Arduino Micro vs reCAPTCHA"** (Scott Clandinin) | Nov 2016 | Arduino Micro using the keyboard/mouse HID library | A USB device that scripts mouse and keyboard; video demo against reCAPTCHA | Cheap HID "robot attacker" | [Hackster](https://www.hackster.io/sclandinin/usb-wizard-keyboard-mouse-control-444697) |
| 45 | **Robot arm ticks "I'm not a robot"** | Jan 2017 | Robot arm moving a stylus on a MacBook Air trackpad | Passed the checkbox; Sophos noted the arm's "quivery, human-like" movement | Physical actuation alone does not prove a human | [EEJournal](https://www.eejournal.com/fresh_bytes/a-robotic-arm-successfully-beats-an-i-am-not-a-robot-captcha-using-a-stylus-on-the-trackpad), [Sophos](https://news.sophos.com/en-us/2017/01/31/im-not-a-robot-verification-test-beaten-by-a-robot/?amp=1) |
| 46 | **4rlenrey/lie_detector** | 2024 | Arduino + MAX30102 + Grove GSR, Python AI | "AI powered" lie detector | Exactly the PPG+GSR pairing in VK-2080 | [GitHub](https://github.com/4rlenrey/lie_detector) |
| 47 | **AI_LIE_DETECTOR** (several forks) | 2025 | Camera (face, pupil), mic (pitch), Arduino pulse sensor + ML | Multi-signal "lie" classifier | Shows how common the idea is | [GitHub](https://github.com/pvsiddhartha21/AI_LIE_DETECTOR) |
| 48 | **Other GitHub Arduino lie detectors** | 2012-2026 | GSR on Arduino; pulse + logistic regression (its README says one sensor makes predictions inaccurate); Geekble Lie Detector library | Polygraph builds | Saturation evidence | [cranklin](https://github.com/cranklin/lie-detector), [WannabeSmith](https://github.com/WannabeSmith/LieDetector), [Lotanna-tech](https://github.com/Lotanna-tech/Lie-Detector), [Geekble](https://github.com/Lud-Dynamics/Geekble_LieDetector), [manab-kb](https://github.com/manab-kb/Polygraph-Machine-MPCA-Project) |
| 49 | **timeflux** | maintained 2026 | Python framework for ECG, EDA, EEG, EMG, PPG streams | "The programming interface for your body and mind" (192 stars) | Real-time biosignal pipeline instead of hand-rolled code | [GitHub](https://github.com/timeflux/timeflux) |
| 50 | **ECG authentication repos** | 2014-2026 | Mostly datasets, some hardware | e.g. biometricECG (44 stars), ECG-Authentication CNN (19 stars), heartlock (2014) | Pretrained models and code for ECG ID | [axelmukwena/biometricECG](https://github.com/axelmukwena/biometricECG), [amanbasu/ECG-Authentication](https://github.com/amanbasu/ECG-Authentication), [davinwong/heartlock](https://github.com/davinwong/heartlock) |
| 51 | **HATCHA** (monday.com) | n/a | Software | "CAPTCHA proves you're human. HATCHA proves you're not." (106 stars) | Reverse-CAPTCHA framing for the AI side of a demo | [GitHub](https://github.com/mondaycom/HATCHA) |

#### 1d. Research prototypes and patents
| # | Item | Year | Hardware | Key result | Source |
|---|---|---|---|---|---|
| 52 | **ThermoCAPTCHA** (Paul, Hossen, Hei) | Mar 2026 | Thermal camera (model not in the abstract), YOLOv4-tiny | Human verification from a single thermal capture, no puzzle: **96.70% detection accuracy, 73.60 ms verification latency** on a low-powered server; cryptographically bound traceable tokens to stop CAPTCHA farms forwarding verifications; 50-participant user study vs reCAPTCHA v2 incl. visually challenged users | [arXiv 2603.05915](https://arxiv.org/abs/2603.05915) |
| 53 | **CAHICHA** (Mitra, Sethuraman, Devi Priya) | Nov 2025 | "Trusted hardware" User Presence (UP) flag (the abstract does not say whether FIDO, TPM or an enclave) | Combines human interaction with a cryptographically attested presence flag as a CAPTCHA replacement; only throughput claims reported | [arXiv 2511.07841](https://arxiv.org/abs/2511.07841) |
| 54 | **RaspiReader** (Engelsma, Cao, Jain, Michigan State) | 2017 | Raspberry Pi 3, two cameras through an Arducam multi-camera adapter, LEDs + acrylic prism, 3D-printed housing, ~$160 | Open-source fingerprint reader that detects spoof fingers from colour and 3D ridge images (colour local binary patterns) | [Raspberry Pi News](https://www.raspberrypi.com/news/raspireader-fingerprint-scanner/), [Hackster blog](https://blog.hackster.io/detecting-falsified-fingerprints-with-a-raspberry-pi-486d7837f5ee) |
| 55 | **Open-source Raspberry Pi iris recognition with presentation-attack detection** (Notre Dame CVRL) | 2020 | Raspberry Pi, NIR camera, NIR LEDs, filter; about $75 | Iris recognition plus anti-spoofing, code and hardware published | [arXiv 2008.08220](https://ar5iv.labs.arxiv.org/html/2008.08220), [GitHub CVRL](https://github.com/CVRL/RaspberryPiOpenSourceIris) |
| 56 | **Other DIY iris prototypes** | 2019+ | Raspberry Pi 3 (~€110, Ljubljana); Raspberry Pi 4 + NIR camera (Twente thesis, 0.8% false positives on live images, struggled with iris edges) | DIY iris recognisers | [Ljubljana PDF](https://lmi.fe.uni-lj.si/wp-content/uploads/2019/08/lavricdo_it.pdf), [Twente essay](https://essay.utwente.nl/essays/108407) |
| 57 | **vrCAPTCHA** | CHI '21 EA | VR headset | CAPTCHAs built on full-body physical interaction in VR | [arXiv 2102.12313](https://arxiv.org/pdf/2102.12313) |
| 58 | **FakeGuard** | NDSS 2022 | Haptic (vibration) response at the fingerprint sensor | "Exploring haptic response to mitigate" fingerprint anti-spoofing vulnerability (title from search; paper not opened) | [NDSS PDF](https://www.ndss-symposium.org/wp-content/uploads/2022-82-paper.pdf) |
| 59 | **Physical CAPTCHA token patent** | n/a | Hardware token | A token tests human presence through a physical action; tampering with the interface can make it lose its authentication key | [US 7721107](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7721107) |
| 60 | **Haptic CAPTCHA patent** | n/a | Vibration output | A haptic task (e.g. perceiving vibration pulses) as a test of whether a website user is human | [US 9990040](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9990040) |
| 61 | **Passthoughts** (UC Berkeley) | 2013, later earpieces | NeuroSky MindSet single-channel EEG; later custom earpieces reading EEG in the ear canal | Thought-as-password; error below 1% with per-person thresholds | [Tom's Hardware](https://www.tomshardware.com/news/EEG-Biometric-Password-Security,21921.html), [Berkeley I School 2018](https://www.ischool.berkeley.edu/news/2018/fact-or-science-fiction-using-your-thoughts-enter-password) |
| 62 | **Brainwave password guessing** (UAB) | 2017 | Consumer EEG | Attack: hackers could guess a user's brainwave-linked password input; proposes inserting noise | [UAB](https://www.uab.edu/news/research/item/8454-study-finds-hackers-could-use-brainwaves-to-steal-passwords), [MIT Tech Review](https://www.technologyreview.com/s/604293/using-brainwaves-to-guess-passwords/amp/) |
| 63 | **"A Key to Your Heart"** (Samarin, Sannella) | 2019 | Consumer ECG monitors | Consumer-grade ECG can support user authentication | [arXiv 1906.09181](https://arxiv.org/pdf/1906.09181) |
| 64 | **Thwarting hackers with biosignals** (ASU, Jae-sun Seo) | 2017 | ECG authentication chip | Custom silicon for ECG auth | [ASU Now](https://asunow.asu.edu/20171120-solutions-real-mission-impossible-thwarting-hackers-individuals-biosignals) |

#### 1e. Art installations (presentation inspiration)
| # | Work | Year | Sensor | Visitor experience | Source |
|---|---|---|---|---|---|
| 65 | Lozano-Hemmer, **Pulse Topology** | 2021 | Remote PPG (touchless) | Heartbeats light 3,000-10,000 bulbs | [lozano-hemmer.com](https://lozano-hemmer.com/projects.php) |
| 66 | Lozano-Hemmer, **Pulse Voronoi** | 2024 | Five pulse sensors | Several people's heartbeats seen and heard at once; newest replaces oldest | [lozano-hemmer.com](https://lozano-hemmer.com/projects.php) |
| 67 | Lozano-Hemmer, **Pulse Agglomerate** | 2024 (60th Venice Biennale) | Pulse sensor on a performer's wearable rig | A performer collects 100 heartbeats on Venice streets; 101 bulbs glow | [lozano-hemmer.com](https://lozano-hemmer.com/projects.php) |
| 68 | Lozano-Hemmer, **Pulse Island / Pulse Chandelier / Pulse Garden** | 2023 / 2023 / 2026 | PPG | Edison bulbs, a chandelier, or 4,000 bulbs pulse with visitors' recorded heartbeats | [lozano-hemmer.com](https://lozano-hemmer.com/projects.php) |
| 69 | Lozano-Hemmer, **Pulse Index / Pulse Corniche / Pulse Drip / Pulse Phone** | 2010 / 2015 / 2012 / 2009 | Fingerprint microscope + HR; handheld ECG; hose sensor; iPhone camera + flash | Pulsing fingerprints, searchlights, watering hose, phone PPG | [lozano-hemmer.com](https://lozano-hemmer.com/projects.php), [Science Gallery](https://sciencegallery.org/pulse-index) |
| 70 | Lozano-Hemmer, **Volute / Vicious Circular Breathing** | 2016 & 2023 / 2013 | Laser tomograph of exhaled breath / CO2 and O2 sensors | Speech breath as a 3D cloud; breathing air others exhaled, shown by inflating paper bags | [lozano-hemmer.com](https://lozano-hemmer.com/projects.php) |
| 71 | Lozano-Hemmer, **Spectral Subjects / Recorded Assembly** | 2024 / 2017 | Thermographic cameras / face detection | Body-heat portrait; faces detected and recorded (with a critique of police and corporate face recognition) | [lozano-hemmer.com](https://lozano-hemmer.com/projects.php), [Recorded Assembly](https://www.lozano-hemmer.com/recorded_assembly.php) |
| 72 | **Sensing the Invisible: Breathing Life into the Universe** (Cheng, Seaman) | 2025 (Eurographics workshop) | Microphone + humidity + air-pressure sensors | Breath turned into visuals, exploring how machine sensors meet people | [EG Digital Library](https://diglib.eg.org/handle/10.2312/exw20251064) (via search snippet) |
| 73 | ZKM **TRACES** | n/a | LiDAR | Tracks visitor movement; "no biometric or personal data is recorded" | [ZKM](https://zkm.de/en/node/62683) (via search snippet) |

#### 1f. Already in the earlier notes (pointers only)
- HeartKey, Proof of Pulse, PulsePay, CardioNet, Cosign (EEG co-sign), V-Ident (rPPG + ZK), the Pulse slug, Juan-Gg USB Polygraph, vmjoseph polygraph, Instructables/Hackster polygraphs, Lancaster Voight-Kampff, Cornell Biometric Guesser, World Orb open hardware, Humanity Protocol palm scanners, EmotiBit, Pulse Room: see `hardware_hackathon_sensors.md` §5 and `hackathon_projects_and_games.md`.
- New details confirmed this round: HeartKey's prize is **Best Hardware at HooHacks 2026** ([Devpost](https://devpost.com/software/heartkey)); "Proof of Pulse" was at The Midwest Blockathon, uses wearable heart-rate data plus XRPL/IPFS, and has **no custom hardware** ([Devpost](https://devpost.com/software/proof-of-pulse)); the "Pulse" (noheartnocart) heartbeat reading that the earlier notes inferred from the slug is **confirmed**: MAX30003 ECG + R503 fingerprint + ATECC608B ([Devpost](https://devpost.com/software/noheartnocart)).

### Inferences
- Count: entries 1-73 above (several rows group multiple works), plus about 15 pointers, comfortably exceed the 40-project target. True "prove a live human" hardware entries at hackathons are about 10 (Pulse, HeartKey, InVein, HemiSec, Gus, Clasp, Cognit, Bowl ID, engram, Cosign, PulsePay). The rest are health, stress, rescue or art builds that reuse the same sensors.
- Crypto pairing patterns seen: (a) a secure element signs an approval (Pulse: ATECC608B, ECDSA P-256); (b) an on-chain credential after a sensor check (Cognit: soulbound token; Proof of Pulse: XRPL); (c) NFC chips that sign (May I, HaLo); (d) a device that signs sensor data (IRL-Oracle). None of the hackathon entries found ties the signature to a *random physical stimulus*. That gap is the opening for HackItAll.
- Pulse is the closest prior art to the VK-2080 plan and was not a prize winner at HackUMass XIV, while flatline (fun, four-person, musical) took the Grand Prize at the same event. This is one data point, not a rule, but it suggests judges reward participation and spectacle over security depth.

### Gaps
- ETHGlobal showcase pages could not be opened (Cloudflare challenge), so prizes and hardware details for May I, BananaMesh, Minty Proof, IRL-Oracle and the unlabelled hits are unverified.
- Devpost search is recency-weighted and loosely ranked; older (2015-2022) hardware entries are probably under-represented. PulsePay's Devpost page was not found.
- No DIY Nymi clone, DIY World Orb clone or hackathon iris scanner was found; the closest are the research Pi iris systems.
- Hackster/Instructables were only reached through known URLs after the search budget ran out; Instructables builds beyond those in the earlier notes were not added.

---

## 2. What physical-world challenge ideas exist (random physical action, multi-person co-presence, haptic challenge-response, breath, NFC/passport tap, physical tokens)?

### Takeaway
The working physical challenges in the record are: a random body move in front of a gatekeeper robot (Gus), a personal motion gesture (Bowl ID), multi-person heartbeat co-presence (flatline; Lozano-Hemmer's Pulse Voronoi), a breath-driven sensor (art only), NFC chips that sign at a location or bracelet (Minty Proof, May I, HaLo), and patented haptic or physical-token CAPTCHAs. The record also shows physical actuation alone can be automated: a robot arm and an Arduino HID device have both beaten "I'm not a robot". A challenge therefore has to bind a body signal to an unpredictable stimulus, not just require a physical touch.

### Cited Findings
- **Random move challenge:** Gus "asks for a random move (blink, or turn your head), so a photo or a recording can't follow along" — [Devpost Gus](https://devpost.com/software/gus)
- **Gesture as identity:** Bowl ID measures "backswing, speed, timing, wrist movement, and follow-through"; skill does not matter, "just how you bowl" — [Devpost Bowl ID](https://devpost.com/software/bowl-id)
- **Multi-person co-presence:** flatline turns four people's heartbeats into one track; "when the hearts sync up, so does the music" — [Devpost flatline](https://devpost.com/software/flatline-wryife); Pulse Voronoi (2024) uses five pulse sensors at once — [lozano-hemmer.com](https://lozano-hemmer.com/projects.php)
- **Continuous presence:** Pulse cites Nymi's constant ECG checking to keep a session alive for pharma workers in PPE, and itself runs a "continuous biometric check" — [Devpost Pulse](https://devpost.com/software/noheartnocart)
- **On-device human approval:** Pulse shows payee and amount on the wearable's OLED, and the user accepts or denies on the device before signing — [Devpost Pulse](https://devpost.com/software/noheartnocart)
- **Haptic challenge-response:** a patent proposes "a haptic task as a test to determine whether a user of a website or online service is human", such as perceiving vibration pulses — [US 9990040](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9990040); FakeGuard (NDSS 2022) uses haptic response against fingerprint spoofing — [NDSS PDF](https://www.ndss-symposium.org/wp-content/uploads/2022-82-paper.pdf)
- **Physical token:** a "Physical CAPTCHA" token proves human presence by a physical action and can lose its key if tampered with — [US 7721107](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7721107)
- **Hardware-attested presence flag:** CAHICHA proposes a cryptographically attested User Presence flag from trusted hardware — [arXiv 2511.07841](https://arxiv.org/abs/2511.07841)
- **Full-body interaction:** vrCAPTCHA (CHI '21 EA) uses full-body physical interaction in VR as the challenge — [arXiv 2102.12313](https://arxiv.org/pdf/2102.12313)
- **Body heat:** ThermoCAPTCHA detects a live human in one thermal capture (96.70%, 73.60 ms) and binds the result to traceable tokens against farms — [arXiv 2603.05915](https://arxiv.org/abs/2603.05915)
- **Breath:** a 2025 artwork turns breath into visuals with a microphone, humidity and air-pressure sensor — [EG Digital Library](https://diglib.eg.org/handle/10.2312/exw20251064); Lozano-Hemmer's Vicious Circular Breathing used CO2 and O2 sensors — [lozano-hemmer.com](https://lozano-hemmer.com/projects.php)
- **NFC tap / physical anchor:** Minty Proof uses an NFC tag as the physical anchor for a location; May I turns a bracelet into a signature device checked by a Celo contract — [ETHGlobal Minty Proof](https://ethglobal.com/showcase/minty-proof-7ped7), [ETHGlobal May I](https://ethglobal.com/showcase/may-i-me4xw); LibHaLo reads signing HaLo chips from the browser — [GitHub libhalo](https://github.com/arx-research/libhalo)
- **Phone secure hardware as presence signal:** Humanmark validates signatures produced when a user verifies with fingerprint, face or passcode — [Indie Hackers](https://www.indiehackers.com/product/humanmark)
- **Physical actuation is automatable:** a robot arm with a stylus ticked "I'm not a robot" (2017) — [EEJournal](https://www.eejournal.com/fresh_bytes/a-robotic-arm-successfully-beats-an-i-am-not-a-robot-captcha-using-a-stylus-on-the-trackpad); an Arduino Micro HID device was demoed against reCAPTCHA (2016) — [Hackster](https://www.hackster.io/sclandinin/usb-wizard-keyboard-mouse-control-444697)
- (Pointer) ePassport NFC reading, World ID and Anon Aadhaar integrations are in `hackathon_projects_and_games.md` and `personhood_identity_deepfakes.md`.

### Inferences
- A taxonomy for the pitch: (1) *something you are* (ECG, vein, iris: identity), (2) *something your body does involuntarily* (pupil reflex, skin conductance, pulse, breath: liveness), (3) *something you do physically* (gesture, object task, tap: agency), (4) *somewhere you are with others* (NFC/co-presence: location and plurality). Hackathon entries cluster in (1). (2) with random stimuli and (4) are the least built.
- Rule from the robot-arm and HID evidence: never let a pure physical action count as proof. Pair it with an involuntary body signal time-locked to a random cue.
- Co-presence is a strong answer to "human farms" and to "one human approving for many bots": requiring K distinct live pulses for a high-risk action is cheap with 4× MAX30102 (flatline showed the wiring) and visually strong.

### Gaps
- No hackathon entry using a haptic challenge-response, a pupil-reflex hardware rig, or a breath sensor for human verification was found (only patents, research and art).
- No published spoof results for palm-vein DIY scanners, LD2450 presence, or HaLo-chip "presence" were collected.
- Reaction-time distributions for haptic cues (human vs actuator) were not researched.

---

## 3. What made hardware projects win, which ideas are overdone versus rare, and what presentation tricks impressed juries?

### Takeaway
The winners found share four traits: a physical payoff people can see (a door servo, music, a robot), a way for judges or many people to take part (four players, 15 data donors, people around a table), a fallback that works without the hardware (simulation or replay modes in both flatline and HeartKey), and a clear one-sentence framing ("Duo authentication, but with your heart"). Overdone: Arduino polygraphs and lie detectors, heart-rate and SpO2 health monitors, EEG BCIs, mmWave elderly and rescue sensors, fingerprint/RFID locks, and World ID gating. Rare: random-stimulus liveness, multi-person co-presence as proof, thermal human checks, haptic challenges, pupil-reflex rigs and a live robotic attacker on stage.

### Cited Findings

#### Winners and what they did
- flatline (HackUMass XIV **Grand Prize**): four players at once, an Onshape enclosure with a 5 W speaker and OLED animations, genre kits, and a "Simulate mode" that replays recorded beats without hardware; the team said they picked an idea "interesting to demo and fun to play with" — [Devpost](https://devpost.com/software/flatline-wryife)
- HeartKey (HooHacks 2026 **Best Hardware**): a "drop-in step-up authentication middleware" with a dashboard, demo app, Python SDK, and "a simulation mode [that] allows development and demos without hardware" — [Devpost](https://devpost.com/software/heartkey)
- InVein (Hack the North 2018 **Finalist**): a servo unlocks a door on a match; training data came from 15 HTN participants — [Devpost](https://devpost.com/software/invein)
- Cognit (NexHacks, **two sponsor-track wins**): built on the sponsors' tech (Kairo chain, Wood Wide AI) with a Tobii tracker — [Devpost](https://devpost.com/software/stealth-0oqm32)
- Destina (HackTX 2026, **Meta track winner**): a small robot drives around the table, makes faces and hands out challenges, so "the thing everyone is watching is a small robot" — [Devpost](https://devpost.com/software/destina)
- (Pointer) PulsePay won a HackPSU challenge with HR-based payment auth — see `hardware_hackathon_sensors.md` §5.

#### Non-winners with strong engineering (same events)
- Pulse (HackUMass XIV): ATECC608B signing, MAX30003 ECG, R503 fingerprint, hash-chained receipts, Cloudflare Tunnel — no prize listed, at the event where flatline won — [Devpost Pulse](https://devpost.com/software/noheartnocart), [Devpost flatline](https://devpost.com/software/flatline-wryife)
- Attune (HackUMass XIV): ESP32 + GSR, no prize listed — [Devpost](https://devpost.com/software/attune-onxup8)

#### Saturation evidence (overdone)
- GitHub has 39 repositories matching "lie detector" + Arduino, from 2012 to 2026 — [GitHub search results, e.g. cranklin](https://github.com/cranklin/lie-detector), [4rlenrey](https://github.com/4rlenrey/lie_detector), [AI_LIE_DETECTOR](https://github.com/pvsiddhartha21/AI_LIE_DETECTOR); a search summary of Hackaday's coverage said one post argues the GSR lie-detection approach has never shown success in actual tests (exact post not pinned down) — [Hackaday 2016](https://hackaday.com/2016/09/21/arduino-detects-pants-on-fire), [Hackaday polygraph tag](https://hackaday.com/tag/polygraph)
- 2026 Devpost results contain many mmWave care and rescue builds (FallBack, Wyfyre, Hound, Stillwave, Presense, Contactless Vital-Signs Monitor, BeaconTrace) — [Devpost FallBack](https://devpost.com/software/fallback-93yati), [Wyfyre](https://devpost.com/software/wyfyre), [Hound](https://devpost.com/software/hound-0knbtz), [BeaconTrace](https://devpost.com/software/heartbeat-sensor-from-call-of-duty-modern-warfare-2)
- EEG builds are frequent in 2026 Devpost results (Cosign, engram ×4 variants, NOOR, Project Xavier, BrainSync, Brain Battle, Brainclip, NeurASSURE, Neuro North) — e.g. [engram](https://devpost.com/software/engram-b42fn3)
- World ID gating is the default web3 move and demo proofs are often mocked (pointer: `hackathon_projects_and_games.md`, AETHRA)

#### Presentation tricks seen
- Prop vocabulary from a working Voight-Kampff replica: a motorized arm, bellows, a servo eye box, a 5" CRT plus two LCDs, and LED bar graphs — [Hackaday.io](https://hackaday.io/project/19643)
- A clear dome over orange LEDs and an eye-camera overlay on a film still (LayerOne 2019 badge) — [Hackaday](https://hackaday.com/2019/06/04/hunting-replicants-with-the-2019-layerone-badge)
- Light-bulb fields where each new heartbeat replaces the oldest (Pulse Island, Pulse Voronoi, Pulse Garden with 4,000 bulbs) — [lozano-hemmer.com](https://lozano-hemmer.com/projects.php)
- A pop-culture HUD (the MW2 heartbeat sensor) — [Hackaday.io](https://hackaday.io/project/205879-heartbeat-sensor-from-modern-warfare-2), [Devpost BeaconTrace](https://devpost.com/software/heartbeat-sensor-from-call-of-duty-modern-warfare-2)
- The device shows what you are approving (payee and amount) and a real HTTP 403 flips to 200 when your pulse unlocks it — [Devpost Pulse](https://devpost.com/software/noheartnocart)
- A robot speaks your name and asks for a random move — [Devpost Gus](https://devpost.com/software/gus)
- A shoe box as the light-tight scanner housing (a cheap, honest enclosure) — [Hackster](https://www.hackster.io/ibrahimirfan/low-cost-palm-vein-authentication-system-74e917)
- Honesty as a design feature: Candor reports "an honest 'I can't tell' when the signal can't be trusted" — [Devpost Candor](https://devpost.com/software/candor-ajiyk6) (tagline); Gus and Clasp separate "real" from "stand-in" parts in their write-ups — [Gus](https://devpost.com/software/gus), [Clasp](https://devpost.com/software/clasp-fvza7o)

#### Hardware-availability risk
- flatline pivoted because the event parts list had only one fingerprint sensor, and moved from a Pi 5 to a Pi Zero because of a compute-board shortage — [Devpost](https://devpost.com/software/flatline-wryife)
- HeartKey: "Getting clean ECG signals from a low-cost sensor was harder than expected"; movement and electrode contact forced signal-quality thresholds — [Devpost](https://devpost.com/software/heartkey)
- Pulse: firmware and cable compatibility between microcontrollers and sensors, and avoiding false lockouts in continuous presence, were the main hurdles — [Devpost](https://devpost.com/software/noheartnocart)
- A custom ECG PCB failed on noise; the maker switched to modules — [Hackster News](https://www.hackster.io/news/your-heart-your-data-05d328b89bf6)

### Inferences
- **Overdone (avoid as the core):** an Arduino GSR/pulse "lie detector"; "heart rate unlocks my app"; EEG as a password; mmWave "is someone in the room"; fingerprint + RFID lock; World ID gating; and now "signed biometric wearable approves AI-agent payment" (Pulse) and "EEG co-sign for agent purchases" (Cosign).
- **Rare (build here):** a stimulus-locked involuntary response (pupil, skin conductance, breath) where the device picks the random times; K-of-N live heartbeats as a quorum; a thermal "cold deepfake" reveal; haptic challenge-response; a live attack ladder with a physical robot or HID attacker on stage; hardware that publishes a reusable "human-presence token" to any website.
- **Winning recipe for HackItAll's criteria:** (1) put judges' own bodies in the loop in the first 30 seconds (prototype + UX); (2) show an AI or robot *failing* live (theme); (3) one dramatic visual: bulbs, thermal image, vein x-ray or a pupil close-up (presentation); (4) a simulation/replay mode and a recorded backup video (risk); (5) a one-line API ("verify-human" token) to score impact.
- Enclosure: a cheap, honest housing (shoe box, acrylic, 3D-printed shell) plus LEDs and a big screen HUD beats bare breadboards. A Voight-Kampff-style prop (eye camera on an arm, bellows, bar graphs) matches the poster's "ANALIZA IRIS" HUD.

### Gaps
- Judging rubrics and scores behind these prizes are not public; links between "won" and specific presentation choices are inferred.
- TreeHacks, HackMIT, Junction, HackZurich and Romanian hackathon hardware winners were not checked (search budget). The earlier notes list HackItAll past themes (an IoT Manager theme in Mar 2022), suggesting hardware has precedent at HackItAll — `hackathon_projects_and_games.md` Q2.

---

## 4. Are there 2025-2026 hardware or DePIN hackathon tracks about "proof of human" or "proof of physical presence" (ETHGlobal, Solana, peaq, IoTeX, MultiversX)?

### Takeaway
No dedicated "proof of human" or "proof of physical presence" track was found at a 2025-2026 DePIN hackathon (peaq, IoTeX, Solana). The concept appears instead as individual ETHGlobal and Chainlink projects (BananaMesh, May I, Minty Proof, IRL-Oracle, Proof-of-Human NY 2026, Chainlink Proof of Presence) and in DePIN infrastructure language such as "Proof of Physical Work" and GEODNET's device-level "Proof of Liveness/Location/Movement".

### Cited Findings
- A search for a 2025 DePIN "proof of presence" track from peaq, IoTeX or Solana returned none; the nearest events were the NodeOps "Proof of Build" DePIN hackathon (online, Oct 2025, 177 registered developers, 30 approved proposals) and the PinGo Indonesia DePIN Hackathon with a "DePIN Build Track" — [HackQuest PinGo](https://hackquest.io/hackathons/PinGo-Indonesia-DePIN-Hackathon); the NodeOps figures came from a search summary whose source page is uncertain (possibly [ChainCatcher](https://uat2049.chaincatcher.com/en/article/2117600)), so treat them as unverified
- IoTeX's DePIN grant ideas page lists only DeFi, NFT, Gaming and Infrastructure/Developer Tooling verticals; "ioID On-chain Identities" appears only as a menu link — [IoTeX docs](https://docs.iotex.io/participate/developer-grants/depin-submission-ideas)
- IoTeX x GEODNET describe "Proof of Liveness", "Proof of Location" and "Proof of Movement" checks — for devices, not humans — [IoTeX blog](https://blog.iotex.io/blog/iotex-and-geodnet-announce-pioneering-collaboration-for-depin-verifiability)
- "Proof of Physical Work (PoPW)" is the DePIN term for proving a physical-world service was delivered (from a search summary; source page uncertain, possibly [TechFlow](https://www.techflowpost.com/en-US/article/16856) or [Odaily](https://www.odaily.news/en/post/5207948))
- peaq is described as a layer-1 for DePIN and machine RWAs; MapMetrics moved from Solana to peaq — [Blockworks](https://blockworks.co/news/mapmetrics-leaves-solana-for-peaq)
- Project-level examples: BananaMesh (liveness before device whitelisting), IRL-Oracle (ESP32 signs sensor data), May I (bracelet signature on Celo), Minty Proof (NFC anchor, ETHGlobal Brussels), Proof-of-Human (World ID, ETHGlobal New York 2026), Proof of Presence (Chainlink hackathon 2026) — see table 1b for links

### Inferences
- For a non-crypto Bucharest jury, DePIN framing is optional. The transferable idea is "a device signs what it sensed", which a plain web app can verify with a public key. An on-chain mint adds little except for crypto-sponsor prizes.
- If HackItAll has a web3 sponsor, the lowest-effort hook is to issue the human-presence attestation as a verifiable credential or soulbound token (Cognit's pattern) rather than building DePIN rewards.

### Gaps
- Solana (Colosseum), peaq, MultiversX, Polkadot and IoTeX 2026 hackathon track lists were not checked after the search budget ran out; a "proof of human" bounty in late 2026 cannot be ruled out.
- ETHGlobal prize data for the listed projects is unverified.

---

## 5. Which 10-15 hardware builds fit a 24-36 h hackathon, ranked by wow-factor versus risk?

### Takeaway
Best ratio: **(1) Pulse Choir**, a K-of-N live-heartbeat quorum with a bulb/LED field (high wow, low risk); **(2) the Robot Attacker add-on**, an LLM driving a USB-HID device or servo "finger" that passes the web CAPTCHA and then fails the body sensors on stage; **(3) Radar Turing Booth**; **(4) Thermal Gate**; then the full **VK-2080 time-locked stimulus booth** as the high-wow, high-risk flagship. A strong combined plan is Pulse Choir + Fog-the-Mirror + Robot Attacker, with the pupil flash as a stretch goal.

### Cited Findings (facts the build options rely on)
- MAX30102 modules: Sigmanortec (RO) sells the analog pulse sensor at 15 RON and a MAX30100 at 1.73 EUR; SparkFun MAX3010x library; MicroPython driver exists — `hardware_hackathon_sensors.md` §1 citing [Sigmanortec](https://sigmanortec.ro/en/pulse-sensor-heart-rate), [SparkFun guide](https://learn.sparkfun.com/tutorials/max30105-particle-and-pulse-ox-sensor-hookup-guide/all), [n-elia driver](https://github.com/n-elia/MAX30102-MicroPython-driver)
- Four MAX30102 on one Pi Zero 2 W were run at 50 Hz on separate I2C buses (no multiplexer), streamed over USB serial and read in the browser with Web Serial — [Devpost flatline](https://devpost.com/software/flatline-wryife)
- AD8232 ~34 RON at Electronic Market (RO); Grove GSR ~9-12 EUR (EU shops, not found in RO); SHT31 reacts fast to breath; MLX90640 369-1,049 RON on Fruugo.ro; MR60BHA2 kit ~$25, breathing/HR to ~1.5 m, accurate mainly in sleep scenarios — `hardware_hackathon_sensors.md` §1 citing [electronicmarket.ro](https://www.electronicmarket.ro/en/product/ad8232-heart-rate-and-ecg-sensor-module/electronic-boards), [Botland](https://botland.store/grove-medical-sensors/11314-grove-gsr-sensor-electrical-resistance-of-the-skin-5903351246545.html), [Adafruit SHT31](https://learn.adafruit.com/adafruit-sht31-d-temperature-and-humidity-sensor-breakout?view=all), [Fruugo.ro](https://www.fruugo.ro/pentru-mlx90640-ir-array-thermal-imaging-camera-32x24-pixeli-110-fov-pentru-esp32/p-316074819-703931639), [Seeed wiki](https://wiki.seeedstudio.com/getting_started_with_mr60bha2_mmwave_kit/)
- LD2450 + ESP32-S3 + OLED detects up to three people within 8 m — [Devpost BeaconTrace](https://devpost.com/software/heartbeat-sensor-from-call-of-duty-modern-warfare-2)
- ATECC608 signing on ESP32: Espressif `atecc608_ecdsa` example — [Espressif](https://components.espressif.com/components/espressif/esp-cryptoauthlib/examples/atecc608_ecdsa); Pulse signed SHA-256(request + "|authorized") with ECDSA P-256 on an ATECC608B — [Devpost Pulse](https://devpost.com/software/noheartnocart)
- Palm vein under $65 with a Pi 3, 950 nm LEDs and a NoIR camera — [Hackster](https://www.hackster.io/ibrahimirfan/low-cost-palm-vein-authentication-system-74e917); Pi 5 + 850 nm pipeline under 500 ms — [GitHub](https://github.com/YEsh-DEV/vein-detection)
- Pupil constriction begins ~200-300 ms after a light stimulus; contraction latency is unreliable on phone cameras — `hardware_hackathon_sensors.md` §2 citing [PMC11503361](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11503361/)
- Skin-conductance responses fall 1-3 s (up to 1-5 s) after a stimulus — `hardware_hackathon_sensors.md` §2 citing [PubMed 30461024](https://www.pubmed.gov/30461024/)
- Thermal human verification: 96.70% at 73.60 ms (ThermoCAPTCHA) — [arXiv 2603.05915](https://arxiv.org/abs/2603.05915)
- Spoofs: vibration actuator fools radar vitals >80%; ECG injection 81% vs Nymi; PPG from face video 0.62 — `hardware_hackathon_sensors.md` §3 citing [YU News](https://www.yu.edu/node/28263), [NDSS 2017](https://www.ndss-symposium.org/ndss2017/ndss-2017-programme/broken-hearted-how-attack-ecg-biometrics/), [arXiv 2203.00928](https://arxiv.org/pdf/2203.00928)
- HID/robot automation of the checkbox — [Hackster USB Wizard](https://www.hackster.io/sclandinin/usb-wizard-keyboard-mouse-control-444697), [EEJournal](https://www.eejournal.com/fresh_bytes/a-robotic-arm-successfully-beats-an-i-am-not-a-robot-captcha-using-a-stylus-on-the-trackpad)
- Physiological tremor shows 5-12 Hz energy in phone accelerometry — `hardware_hackathon_sensors.md` §4 citing [Scientific Reports 2022](https://www.nature.com/articles/s41598-022-21310-4.pdf)
- LibHaLo for browser NFC chip signatures — [GitHub](https://github.com/arx-research/libhalo)
- Safety: battery-powered laptop for electrode contact, no strobes, consent and pass/fail-only storage — `hardware_hackathon_sensors.md` §7

### Inferences

All ratings below are my judgement (Wow 1-5, Risk 1-5 where 5 = riskiest). "Wiring" = Low (≤6 wires, one bus), Med (2-3 buses or analog front ends), High (optics, mains-isolated analog, multiple boards). Prices are only given where sourced above; others are marked "price not verified". Libraries not cited above are marked "(not verified here)".

| Rank | Build | Wow | Risk | Hours (3-4 people) | Core novelty vs prior art |
|---|---|---|---|---|---|
| 1 | Pulse Choir: K-of-N heartbeat quorum | 5 | 2 | 10-16 | Co-presence as proof (flatline did music, not proof) |
| 2 | Robot Attacker add-on (LLM + HID/servo) | 5 | 2 | 4-8 | Live AI attacker in the physical world; nobody found doing it |
| 3 | Radar Turing Booth ("AI can talk, can't breathe") | 4 | 2 | 8-12 | Radar beside a chat Turing test |
| 4 | Thermal Gate ("deepfakes are cold") | 4 | 3 | 8-14 | ThermoCAPTCHA is research only (2026) |
| 5 | Fog the Mirror breath port | 3 | 1 | 3-6 | Breath for verification exists only in art |
| 6 | VK-2080 time-locked stimulus booth | 5 | 4 | 16-24 | Random-schedule stimulus + signature (Pulse signs, but without stimuli) |
| 7 | Pupil Reflex Eye ("ANALIZA IRIS") | 5 | 5 | 12-20 | No hackathon pupil-reflex rig found |
| 8 | Haptic Challenge Ring | 3 | 2 | 6-10 | Patents/NDSS only |
| 9 | Object Oracle physical task | 3 | 2 | 8-12 | Random physical-world task with NFC + scale |
| 10 | Palm Vein Gate | 4 | 3 | 10-16 | Two hackathon builds exist (InVein, HemiSec) |
| 11 | Gesture + tremor wand | 3 | 1 | 4-8 | Bowl ID did gesture identity; add tremor liveness |
| 12 | Signed Agent Leash wearable | 3 | 3 | 10-16 | Already done by Pulse; only with a twist |
| 13 | GSR Empathy Meter (Voight-Kampff questions) | 3 | 2 | 4-8 | Overdone as lie detection; fine as theatre |
| 14 | NFC co-presence handshake (HaLo) | 2 | 2 | 4-8 | Common in web3 |

#### B1. Pulse Choir: K-of-N live-heartbeat quorum
- **Concept:** A high-risk action (e.g. "release the AI agent's €500 transfer", or "open the 2080 vault") needs K of N distinct live heartbeats at the same time. Each finger lights a bulb or LED segment pulsing at its own rate (Pulse Room / Pulse Voronoi look); the AI's "seat" stays flat.
- **BOM:** 4× MAX30102 (Sigmanortec / Optimus; analog pulse sensor at 15 RON is a fallback); ESP32-S3 DevKit or Raspberry Pi Zero 2 W (as flatline); TCA9548A I2C multiplexer (price not verified) or separate buses as flatline did; WS2812 strip or 4 small bulbs on a relay/MOSFET board; optional speaker. Rough cost: tens of RON for sensors plus the board (exact total not verified).
- **Wiring:** Low-Med (all I2C plus one LED data pin).
- **Firmware/libs:** SparkFun MAX3010x (Arduino) or n-elia MicroPython driver; FastLED/Adafruit NeoPixel for LEDs (not verified here); stream `ir0..ir3` over USB serial like flatline.
- **Web app:** Browser reads Web Serial (as flatline) or the ESP32 posts features over Wi-Fi/WebSocket. Server checks: beats present on ≥K channels, each channel's inter-beat intervals show non-identical, physiologically plausible variability, and channels are not cross-correlated (one person using two fingers, or one replay source on all four). It then issues a signed "K humans present" token.
- **Stage demo:** Invite 3-4 judges to place fingers; bulbs come alive; the AI agent requests the transfer and is blocked "1/3 humans"; a judge pulls a finger out and the quorum drops; finish with all hearts lit.
- **Attacker needs:** K optical phantoms (LED + photodiode driven with independent synthetic PPG with realistic HRV), or K real humans (human farm). Two fingers from one person is detectable by correlated rhythms (inference; test it).

#### B2. Robot Attacker add-on (works with any build)
- **Concept:** The AI is a real adversary on stage. An LLM agent controls a USB-HID "hand" (Arduino Micro/Leonardo or ESP32-S3 as HID) and optionally a servo finger or 2-axis pen plotter. It solves the website CAPTCHA, then tries the body sensor and fails.
- **BOM:** Arduino Micro/Leonardo (HID-capable, as in USB Wizard) or ESP32-S3; 1-2 SG90 servos with a stylus or capacitive tip (prices not verified); optional LED "photodiode spoof" finger for the PPG.
- **Wiring:** Low.
- **Firmware/libs:** Arduino Keyboard/Mouse (HID) library as in USB Wizard; Servo library (not verified here). The agent side uses any LLM with screenshots → serial commands.
- **Web app:** A "CAPTCHA 2026" page the agent beats, then the hardware-gated page it cannot.
- **Stage demo:** The audience watches the robot tick "I'm not a robot" (as the 2017 arm did), then press its servo finger on the pulse sensor: flatline, rejected. A teammate tries the LED phantom: rejected because it is not time-locked to the random cue.
- **Attacker needs:** This is the attacker. Its realistic upgrade path (actuators, phantoms, a paid human) is the 2080 discussion slide.

#### B3. Radar Turing Booth
- **Concept:** A Turing-test chat where a responder is either a human behind a curtain or an LLM. A radar beside the responder's seat shows whether a breathing chest is there. Theme line: "AI can talk; it cannot breathe."
- **BOM:** Seeed MR60BHA2 kit (~$25, includes XIAO ESP32C6) for breathing/heart; or LD2450 + ESP32-S3 + round/OLED display for multi-person positions (price not verified); curtain/booth.
- **Wiring:** Low (UART module or prebuilt kit).
- **Firmware/libs:** Seeed mmWave library / ESPHome component for MR60BHA2; LD2450 library not verified here.
- **Web app:** WebSocket feed into the chat UI: a breathing waveform next to each reply, plus "chest present, 14 breaths/min" vs "no body".
- **Stage demo:** A judge chats blind and guesses, then the radar reveals which side breathes. An MW2-style radar blip screen adds pop culture.
- **Attacker needs:** A vibration actuator under clothing (>80% success in research) or a metasurface; or simply a human sitting there for the bot. Seeed warns that desk readings are inaccurate, so claim "breathing body present", not exact heart rate.

#### B4. Thermal Gate ("deepfakes are cold")
- **Concept:** A live thermal view beside the webcam. A phone or monitor playing a deepfake face is a cold rectangle; a real face is warm with a breathing-cooled nostril area. Issue the token only if the thermal face, webcam face and a random head-turn cue line up.
- **BOM:** MLX90640 32×24 (369-1,049 RON on Fruugo.ro; Optimus lists it, stock varies) on ESP32-S3 or Raspberry Pi 5; USB webcam.
- **Wiring:** Low (I2C), but the 32×24 resolution is coarse.
- **Firmware/libs:** Adafruit MLX90640 library (not verified here); OpenCV/MediaPipe on the laptop for face box and head turn.
- **Web app:** Canvas heat map overlaid on the webcam; server combines a "warm face in box" check with time-locked head motion.
- **Stage demo:** Hold up a phone with a deepfake of a judge: cold. A hand warmer in a printed face: warm but no breathing cycle and no head turn on cue. A human passes. Cite ThermoCAPTCHA (2026: 96.70%, 73.60 ms) as research backing.
- **Attacker needs:** A heated face-shaped phantom with a breathing-like cooling pattern and motion on cue, or a human.

#### B5. Fog the Mirror (add-on)
- **Concept:** The old "mirror under the nose" proof of life. At a random cue the user breathes on a small acrylic "mirror"; humidity must jump inside a short window.
- **BOM:** SHT31 breakout (price not verified); optional CO2 sensor (not verified) since breath art used CO2/O2 sensing; acrylic disc + LED ring.
- **Wiring:** Very low (I2C).
- **Firmware/libs:** RobTillaart/SHT31 or Adafruit SHT31.
- **Web app:** Humidity trace with the random cue marker; pass if the rise starts within the window.
- **Stage demo:** The robot attacker "breathes" (nothing); a teammate uses a kettle late or early: fails the time lock.
- **Attacker needs:** A humidifier or steam pulse triggered within the cue window, or a second human.

#### B6. VK-2080 time-locked stimulus booth (flagship)
- See `hardware_hackathon_sensors.md` §6 Design A for the full BOM (ESP32-S3, MAX30102, Grove GSR, AD8232, SHT31, LED ring, NoIR camera, buzzer, vibration motor, ATECC608).
- **What is new from this round:** Pulse proved the ATECC608 + ESP32-S3 + ECG signing path in a weekend, so signing alone is not novel. The differentiator must be the **secret random stimulus schedule** (flash, sound, haptic, breath cue) chosen by the device, with responses checked inside their windows and the schedule hash included in the signature.
- **Wiring:** High (several analog front ends + camera + stimuli). Use modules only; keep ECG optional.
- **Stage demo:** The attack ladder: forged JSON fails the signature; robot finger fails the pulse; a replayed pulse fails the time lock; a human passes. Add a Voight-Kampff prop (eye camera on a servo arm, LED bar graphs, bellows) as in Tom Meehan's replica.
- **Attacker needs:** To fake ECG, PPG, GSR, pupil and breath consistently, in time with an unknown schedule, through the signed device; or a human.

#### B7. Pupil Reflex Eye ("ANALIZA IRIS")
- **Concept:** A close-up IR camera on the eye; a white LED fires at a random time; the pupil must start constricting ~200-300 ms later. Matches the poster's iris HUD.
- **BOM:** Raspberry Pi 5 + Pi NoIR camera (or a USB camera with IR filter removed), IR LEDs (850 nm) for dark-pupil imaging, one white LED, chin rest/hood (3D print or a shoe box like the palm-vein build). Prices not verified.
- **Wiring:** Med; optics and focus are the hard part.
- **Firmware/libs:** OpenCV threshold/ellipse fit for the pupil; Pupil Labs DIY approach for camera prep (earlier notes).
- **Web app:** Plot pupil diameter vs time with the flash marker; pass if constriction begins in the window.
- **Stage demo:** A judge looks into the "eye"; the HUD shows "ANALIZA IRIS ✓" with the constriction curve; a phone showing an eye video does nothing at the flash.
- **Attacker needs:** A screen-rendered eye that detects the flash and animates a constriction within ~200 ms, and also survives IR imaging (a flat screen looks different in IR); or a human. Risk: latency measurement is unreliable on cheap cameras, so score "constriction present in window", not exact latency.

#### B8. Haptic Challenge Ring
- **Concept:** A handheld or ring-like device vibrates a random pattern (e.g. 2-5 pulses). The user squeezes back the count or rhythm. Response timing and a live pulse on the same finger together count as proof.
- **BOM:** ESP32-S3 or Arduino Nano 33 BLE Sense; coin vibration motor (driver such as DRV2605L, not verified); FSR or MyoWare 2.0 EMG ($43.50 SparkFun); MAX30102 on the same finger.
- **Wiring:** Low-Med.
- **Firmware/libs:** SparkFun MAX3010x; MyoWare analog read; BLE to browser (Web Bluetooth, not verified here).
- **Web app:** Server sends a nonce; the device derives the pattern and signs the response.
- **Stage demo:** A judge feels the buzz and answers; the robot finger answers instantly and perfectly (too fast and too regular) with no pulse.
- **Attacker needs:** An accelerometer to sense the vibration plus a solenoid with human-like delay jitter and a PPG phantom.

#### B9. Object Oracle (random physical-world task)
- **Concept:** The server issues a random physical task: "Place the blue cube on pad 2, then tap card B twice within 6 s." NFC readers and a load cell confirm. An AI agent cannot move matter; a humanoid robot could, which leads into the 2080 debate.
- **BOM:** ESP32-S3 + 2× PN532 NFC readers (not verified) + NFC stickers on objects + HX711 + load cell (not verified) + LED pads.
- **Wiring:** Med.
- **Web app:** Challenge-response over WebSocket; the device signs the observed event sequence.
- **Stage demo:** The judge follows a prompt; the LLM agent can only describe the action.
- **Attacker needs:** A robot arm with object recognition, or a paid human.

#### B10. Palm Vein Gate
- **Concept:** An "x-ray"-looking palm scan where veins only show because blood absorbs IR. Pair it with a random "lift two fingers" cue to beat a static printout.
- **BOM:** Raspberry Pi 5 (or Pi 3 as in the <$65 build), Pi NoIR camera, 850-950 nm IR LED ring, light-tight hood (shoe box works), optional servo lock.
- **Wiring:** Low-Med (LED driver + camera).
- **Firmware/libs:** OpenCV (CLAHE, Gabor) as in HemiSec and vein-detection; MediaPipe hand landmarks.
- **Web app:** Enrol/verify with a live vessel overlay (HemiSec's red overlay).
- **Stage demo:** Judges see their own veins on the big screen.
- **Attacker needs:** An IR-printed vein pattern on a hand-shaped object that also performs the random finger cue. Note: this proves identity more than liveness and two hackathon builds already exist.

#### B11. Gesture + tremor wand
- **Concept:** Bowl ID-style "draw the random shape shown on screen" with an IMU wand; pass only if the trace has human physiological tremor (5-12 Hz) and human-like timing.
- **BOM:** Arduino Nano 33 BLE Sense or M5StickC Plus (IMU on board; prices not verified).
- **Wiring:** None.
- **Web app:** Web Bluetooth stream (not verified here); spectral check in the browser.
- **Stage demo:** The robot arm draws a perfect shape: too smooth, no tremor band; a judge passes.
- **Attacker needs:** A robot with injected 5-12 Hz noise (the 2017 arm already looked "quivery"), so treat it as a low-tier signal or a fun add-on.

#### B12. Signed Agent Leash wearable
- **Concept:** An AI agent's high-risk action is shown on a wrist OLED; the human approves with a live pulse and a press; the ATECC608 signs. Pulse (HackUMass XIV) built this, so only pursue it with B8's random haptic challenge or B1's quorum.
- **BOM:** ESP32-S3, MAX30102 (or MAX30003 ECG as Pulse used), ATECC608 (Pulse used ATECC608B), OLED, button, LiPo, 3D-printed strap.
- **Firmware/libs:** esp-cryptoauthlib `atecc608_ecdsa`; SparkFun MAX3010x.
- **Web app:** Pulse's pattern: the server holds the request, the device polls over Wi-Fi, verifies the signature, then settles; a gated page returns 403 until unlocked.
- **Attacker needs:** Physical theft of the wearable plus a PPG/ECG phantom, or coercion.

#### B13. GSR Empathy Meter
- **Concept:** Theatrical Voight-Kampff questions plus a random loud tone; the skin-conductance response must appear 1-5 s later. Use it as theatre, never as lie detection.
- **BOM:** Grove GSR (~9-12 EUR, order from EU), ESP32, speaker.
- **Firmware/libs:** Analog read at a few hundred Hz (Attune used 500 Hz).
- **Stage demo:** "Your body said 7" style readout (Attune's hook) next to the question.
- **Attacker needs:** A resistor/potentiometer switched on time, or a saline sponge (earlier notes).

#### B14. NFC co-presence handshake
- **Concept:** Two people tap HaLo-chip wristbands within a 10 s window at the booth to co-sign "we met here"; combine with B1 to bind the tap to live pulses.
- **BOM:** HaLo chips (price not verified), phones with NFC.
- **Firmware/libs:** LibHaLo (browser).
- **Attacker needs:** The chips prove the chip was there, not a body. Stealing or relaying chips defeats it, so it is weak alone.

#### Recommended combinations
- **Safe and spectacular (24 h):** B1 Pulse Choir + B5 Fog the Mirror + B2 Robot Attacker, all feeding one web "Human Presence Token" API that any site can call (impact). Hardware total: an ESP32-S3, 4 pulse sensors, an SHT31, LEDs and an Arduino Micro.
- **Flagship (36 h, strong hardware member):** B6 VK-2080 with B4 thermal and B7 pupil as stretch modules, staged as a Voight-Kampff prop with the B2 attacker running the attack ladder.
- **Always:** a simulation/replay mode (flatline, HeartKey), a recorded backup video, a battery-powered laptop for any electrode contact, a consent screen, and pass/fail-only storage (earlier notes §7).

### Gaps
- Prices for LD2450, MAX30003, R503, ATECC608 breakouts, PN532, HX711, TCA9548A, DRV2605L, HaLo chips and IR LED rings in Romanian shops were not verified.
- Libraries for LD2450, DRV2605L, PN532, HX711 and MLX90640 were not opened in this research; check them before committing.
- None of these builds was prototyped; hours are estimates. The claim that multiple fingers from one person produce detectably correlated PPG is an untested hypothesis.
- No study was found on spoofing DIY palm-vein scanners, breath-humidity checks, or a radar booth at a desk distance.
