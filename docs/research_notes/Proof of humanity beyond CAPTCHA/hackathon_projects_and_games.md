# Prior art: hackathon projects, games, interactive art and sci-fi on "prove you are human" (as of 5 December 2026)

Method note for the report writer: the Devpost catalogue below was built by querying Devpost's public search endpoint (`devpost.com/software/search.json`) on 5 Dec 2026 for 20 phrases (captcha, reverse captcha, turing test, reverse turing, are you human, prove you're human, human verification, proof of humanity, proof of personhood, bot detection, deepfake detection, AI detector, liveness, not a robot, human or AI, human or bot, world id, imposter AI, voight-kampff, blade runner), keeping ~500 projects whose name or tagline matched the theme, then scraping each project page for hackathon, prizes, date and "Built With". Devpost search returns newest first. "captcha" (541 hits) and "turing test" (133 hits) were fully paged. "deepfake detection" (624 hits) was only paged through the newest ~360, so the deepfake numbers undercount older years. "Winner" below means a named prize on the project page; participation badges are excluded. Dates are Devpost submission or update dates (YYYY-MM). ETHGlobal pages block automated fetching (HTTP 403), so ETHGlobal entries come from search-result snippets of showcase pages.

Originality tags: **OVERDONE** (dozens of near-identical entries), **COMMON** (several), **RARE** (one or two found).

---

## Q1. Devpost: what has been built around CAPTCHA, Turing tests, human verification, bot detection, deepfakes and liveness, and what won?

### Takeaway
Devpost holds well over 250 on-theme projects. Three clusters are saturated: joke "annoying CAPTCHA" sites, "human or AI?" chat-guessing games (about 46 in 2026 alone), and deepfake-detector apps (more than 150 in 2026 alone). Winners are mostly side or sponsor prizes ("Best Use of Gemini/MongoDB/ElevenLabs"). Grand prizes went to projects that had a concrete threat model plus a working demo: DeFake (PennApps XX 1st place, 2019), GPTCHA (AI For Good Grand Prize, 2023), Emotcha (Twilio Grand Prize, 2015) and Catphish (Hack_NCState 2026 first place). The newest wave (2026) is reverse CAPTCHAs and agent gates (Turing Toll, HumanBlocker, Cosign, HUMANLOCK). Almost none of these have won yet.

### Cited Findings

#### Volume and trend (from the Devpost scrape)
- About 105 Devpost projects have "CAPTCHA" in their name or tagline. By year: 2014: 14 (mostly the FTC Robocall Challenge), 2015: 5, 2016: 2, 2017: 3, 2019: 4, 2020: 1, 2021: 3, 2022: 9, 2023: 12, 2024: 6, 2025: 16, 2026: 30. Counted from the scrape; example project pages are linked in the tables below — [Devpost search](https://devpost.com/software/search?query=captcha)
- About 88 Turing-test / imposter / "spot the AI" game projects. By year: 2025: 14, 2026: 46, with 0–4 per year before 2024. The genre exploded once LLM APIs became cheap — [Devpost search](https://devpost.com/software/search?query=turing%20test)
- The newest 2026 pages alone hold 152 deepfake-detection projects — [Devpost search](https://devpost.com/software/search?query=deepfake%20detection)
- Projects with "reverse" in the CAPTCHA/Turing sense: 13 in total, 8 of them from 2026 — [Devpost search](https://devpost.com/software/search?query=reverse%20captcha)

#### A. CAPTCHA parody / "most annoying CAPTCHA" sites and games (OVERDONE, mostly joke-hackathon entries)
| Project | Event | Year | Link | One-liner | Stack | Won? | Originality |
|---|---|---|---|---|---|---|---|
| CAPTCHA Your Attention | 404 Mission Found | 2025-03 | [link](https://devpost.com/software/captcha-your-attention) | CAPTCHAs used to discourage doomscrolling | JS, Chrome MV3 | **1st place** | Rare twist (CAPTCHA as friction for good) |
| CAPTCHA Your Attention (different team) | PickHacks 2024 | 2024-04 | [link](https://devpost.com/software/captcha-2) | "Verifying your identity doesn't need to be boring" | HTML/CSS/JS | Best .Tech Domain Name | Overdone |
| I Am Not a Robot | DandyHacks '24 | 2024-11 | [link](https://devpost.com/software/iamnotarobot) | CAPTCHA parody game | Flask, React, AWS | Entertainment Track; MLH Best Use of Terraform | Overdone |
| I am a gamer, not a robot | HackPSU Spring 2025 | 2025-03 | [link](https://devpost.com/software/i-am-a-gamer-not-a-robot) | Play a game to prove you are not a robot | Figma, Framer, Claude, Cursor | "Timeless Tech" prize | Common |
| IM NOT A ROBOT - CAPTCHA v.4 | Cal Hacks 9.0 | 2022-10 | [link](https://devpost.com/software/im-not-a-robot-captcha-v-4) | Easier, more fun CAPTCHA | Cohere, Google Cloud | Cohere Tech Prize | Common |
| Cod Captcha | Hack&Roll 2024 | 2024-01 | [link](https://devpost.com/software/cod-captcha-u701hs) | "Made everyone's favourite part of the internet better" | Stable Diffusion, OpenCV, Swift | Top 8 | Common |
| I am not a robot! | DurHack 2023 | 2023-11 | [link](https://devpost.com/software/i-am-not-a-robot) | Endless, ever more ludicrous CAPTCHA puzzles | p5.js, Python | no | Overdone |
| Rechaptca | Hack&Roll 2024 | 2024-01 | [link](https://devpost.com/software/rechaptca) | Absurd CAPTCHAs at speed | React, Node | no | Overdone |
| Gotta Captcham All | Hack&Roll 2025 | 2025-01 | [link](https://devpost.com/software/gotta-captcham-all) | "5FA" CAPTCHA testing luck and reaction speed | React, Chakra | no | Overdone |
| Captcha Hell | Hack&Roll 2026 | 2026-01 | [link](https://devpost.com/software/captcha-hell) | CAPTCHAs made as annoying as possible | Python | no | Overdone |
| weCAPTCHA | Stupid Ideas Hackathon (Ottawa F26) | 2026-11 | [link](https://devpost.com/software/wecaptcha-ku2p1e) | The most annoying thing on the internet, made more annoying | React, TS | no | Overdone |
| Spectacularly Terrible Captchas | PickHacks 2022 | 2022-04 | [link](https://devpost.com/software/spectacularly-terrible-captchas) | Laughter-as-medicine CAPTCHAs | React, Node | no | Overdone |
| CRAPTCHA | Winter WonderHack | 2017-02 | [link](https://devpost.com/software/crapcha) | History of CAPTCHAs and where they are going | HTML/JS | no | Overdone |
| Captcha Cancer | Hack&Roll 2023 | 2023-01 | [link](https://devpost.com/software/captcha-cancer) | Chromium extension that spams CAPTCHAs and ads | JS | no | Overdone |
| AstroPain Signup | TechVision UXHack | 2026-03 | [link](https://devpost.com/software/astropain-signup) | Deliberately painful signup | Flask, React | no | Overdone |
| Super Secure Site | stupid hackathon @ western | 2025-11 | [link](https://devpost.com/software/super-secure-site) | Absurd authentication stack | React | no | Overdone |
| C.A.P.T.C.H.A. | Stupid Ideas Hackathon (Toronto W26) | 2026-03 | [link](https://devpost.com/software/c-a-p-t-c-h-a) | "Inverse CAPTCHA" so your clicks mean something | JS | no | Common |
| Captcha Royale | Hack the 6ix 2025 | 2025-07 | [link](https://devpost.com/software/captcha-royale) | "Prove you're the most human" (competitive CAPTCHA) | React, Express | no | Common |
| CAPTCHA'd | (unnamed) | 2025-05 | [link](https://devpost.com/software/captcha-d-d1g2v3) | Play a human in a robot-ruled future solving CAPTCHAs | Godot | no | Common |
| Deck Hack | ConUHacks X | 2026-01 | [link](https://devpost.com/software/deck-hack) | "CAPTCHA the flag" | Python | no | Common |

#### B. Game-like, creative, sensory and AI-hard CAPTCHA replacements (COMMON)
| Project | Event | Year | Link | One-liner | Stack | Won? | Originality |
|---|---|---|---|---|---|---|---|
| GPTCHA (CAPTCHA for Generative AI) | AI For Good | 2023-03 | [link](https://devpost.com/software/gptcha-captcha-for-generative-ai) | "CAPTCHA 2.0" against GPT-4/GAN robocalls | Flask, OpenAI, React | **Grand Prize** | Rare at the time |
| Emotcha | Reinvent the Selfie, Summer Jam | 2015-06 | [link](https://devpost.com/software/emotcha) | CAPTCHA based on making a facial emotion ("our most human qualities") | indico.io emotion API, JS | **Twilio Grand Prize** + second prize | Rare (an early "empathic response") |
| not my type | R. U. Hacking? 2019 | 2019-02 | [link](https://devpost.com/software/not-my-type) | CAPTCHA from typing rhythm (neural net) | brain.js, React | **3rd place** | Common now |
| Latcha | HackEurope | 2026-02 | [link](https://devpost.com/software/latcha) | "AI solves reCAPTCHA at 100%; optical illusions make it 0%" | React, Supabase, Cloudflare | no | Common (illusion CAPTCHAs exist in research) |
| HackTCHA | TreeHacks 2025 | 2025-02 | [link](https://devpost.com/software/hacktcha) | Obfuscation that stress-tests CAPTCHAs against leading AI models | Flask, Gemini | no | Rare (red-team angle) |
| diCaptcha | $50k AI Hackathon | 2022-12 | [link](https://devpost.com/software/dicaptcha-diffusion-captcha-for-creative-tastes) | Tag AI-generated images instead of traffic lights | Next.js, FastAPI | no | Common |
| Cortex | TreeHacks 2023 | 2023-02 | [link](https://devpost.com/software/cortex-fip5s3) | Listen and describe audio to verify | Flask, Retool | no | Common |
| JokeCaptcha | IC Hack 20 | 2020-02 | [link](https://devpost.com/software/jokecaptcha) | CAPTCHA that asks you to spot fake (GPT-2) jokes | GPT-2, TF | no | Rare (humour) |
| Creative Captcha | TechCrunch Disrupt EU 2014 London | 2014-10 | [link](https://devpost.com/software/creative-captcha) | Draw instead of type | C#, JS | no | Common |
| Craftcha | Hacklahoma 2026 | 2026-02 | [link](https://devpost.com/software/craftcha) | "CAPTCHAs suck. Minecraft fixes it." (3D crafting) | Three.js, Flask | no | Common (Neal Agarwal's game has a crafting level too) |
| Backdoor | HackSussex 2024 | 2024-02 | [link](https://devpost.com/software/backdoored) | Game-based CAPTCHA that analyses play | Godot, PHP | no | Common |
| playCaptcha | Reddit Daily Games Hackathon | 2026-02 | [link](https://devpost.com/software/playcaptcha) | Verification as a mini-game | Python, Tesseract | no | Common |
| MelodyGuard | World's Largest Hackathon (Bolt) | 2025-06 | [link](https://devpost.com/software/ivibe) | Musical, accessible audio CAPTCHA | JS | no | Rare-ish |
| reQUACKCHA | Hack Hack Goose | 2026-04 | [link](https://devpost.com/software/quackcha) | Audio-based CAPTCHA | Next.js | no | Common |
| CAP-Tunes | NewHacks 2024 | 2024-10 | [link](https://devpost.com/software/cap-tunes) | Music-based check against bots that click the box | Next.js, MongoDB | no | Common |
| Human CAPTCHA | (no event listed) | 2026-11 | [link](https://devpost.com/software/human-captcha) | Pits human and artificial intelligence head-to-head to expose where human intelligence is unique | Python, Streamlit | no | Very close to the HackItAll 2026 brief |
| Human | Bitrig Hacks iPhone Duo Edition | 2026-09 | [link](https://devpost.com/software/human-nq9xhg) | "The only 100% human captcha" | Bitrig (iOS) | no | Unknown |
| Kaltura Video Captcha | Kaltura Con hackathon | 2014-06 | [link](https://devpost.com/software/kaltura-video-captcha) | Crowdsourced video transcription through CAPTCHAs (reCAPTCHA-style labour) | Kaltura | no | Common |
| ConstructionCAPTCHA | Hacktech (Caltech) 2026 | 2026-04 | [link](https://devpost.com/software/constructioncaptcha) | CAPTCHAs that label construction video data | Python | no | Common |

#### C. Body, gesture, face and liveness CAPTCHAs (COMMON; mostly unrewarded)
| Project | Event | Year | Link | One-liner | Stack | Won? | Originality |
|---|---|---|---|---|---|---|---|
| Motion Captcha | MHacks V | 2015-01 | [link](https://devpost.com/software/motion-captcha-m4ppr) | Gesture CAPTCHA with Leap Motion | Angular, Leap Motion | no | Common |
| Pose CAPTCHA | hackUMBC Fall 2019 | 2019-09 | [link](https://devpost.com/software/pose-captcha) | Strike a pose to verify | TensorFlow, Flask | no | Common |
| Poze | PennApps XX | 2019-09 | [link](https://devpost.com/software/poze) | API for CAPTCHA-style micro-activity verification | AWS Lambda, Flask | no | Common |
| pose captcha | World's Largest Hackathon (Bolt) | 2025-06 | [link](https://devpost.com/software/pose-captcha-tadfy8) | "Strike a pose, verify you are human" | Bolt, Netlify | no | Overdone |
| CARETT (Complete AR Turing Test) | nwHacks 2018 | 2018-01 | [link](https://devpost.com/software/24carett-tech) | Augmented-reality Turing test for front-end login | Swift, ARKit | no | Rare (AR) |
| KineticPay | AI ATL 2025 | 2025-11 | [link](https://devpost.com/software/kineticpay) | Gemini validates human motion as liveness for DePIN | Flask, Gemini | no | Common |
| Are U Human? | CrossPointX 2026 | 2026-11 | [link](https://devpost.com/software/r-u-human) | "In a 98% AI internet, bots pass and humans get blocked"; reverse-style human check in browser | React, MediaPipe, Pointer Events, Canvas | no | Very close to the HackItAll 2026 brief |
| CPF na Nota | Codecon Universe 26 | 2026-05 | [link](https://devpost.com/software/cpf-na-nota) | Certifies you are human with a questions CAPTCHA (Brazil) | face-api.js | no | Common |
| WaveLock | OpenCV AI Competition 2026 | 2026-10 | [link](https://devpost.com/software/wavelock) | Sign in with face plus a secret hand gesture | MediaPipe, ONNX Runtime Web, DTW | no | Common |
| Sapien | Origin Weekend Fall 2026 (Replit) | 2026-09 | [link](https://devpost.com/software/sapien) | "One API to tell real people from imposters" | MediaPipe, Hugging Face, FastAPI | no | Common |
| PayVerify | PayPal AI Hackathon | 2026-11 | [link](https://devpost.com/software/payverify-face-verified-paypal-checkout) | Live face plus liveness check before payment capture | CV, edge AI | no | Common |
| V-Ident | Frostbyte / Global Fusion | 2026-03 | [link](https://devpost.com/software/v-ident-real-time-identity-verification-mobile-application-19kdg7) | "Pulse + pixels = proof": on-device heartbeat (rPPG) plus frequency forensics plus ZK proof | React Native, PyTorch, snarkjs | participation only | Rare (rPPG plus ZK) |
| Handshake | ForgeHacks Online 2026 | 2026-10 | [link](https://devpost.com/software/handshake-m7hjb8) | "Deepfakes can fool detectors. They can't fool a handshake." (challenge-response) | Kotlin, Python, TS | participation only | Rare framing |
| PROOFLINE | Hyperbloom Oct 2026 | 2026-10 | [link](https://devpost.com/software/proofline-e0ghm1) | "Deepfakes can copy a face, but not a phone" (device-bound check) | HTML/GSAP | no | Rare framing |
| Activate Authenticity | Econet E-Novate 2026 | 2026-12 | [link](https://devpost.com/software/activate-authenticity) | Off-grid suite: webcam sign language and digital trust | MediaPipe, ONNX, OpenCV | no | Common |

#### D. Behavioural, passive, physiological and "Proof of Mind" verification (COMMON; the strongest technical cluster)
| Project | Event | Year | Link | One-liner | Stack | Won? | Originality |
|---|---|---|---|---|---|---|---|
| Invisible-Captcha | (none) | 2014-10 | [link](https://devpost.com/software/invisible-captcha) | Invisible CAPTCHA from human interaction | PHP/JS | no | Common |
| Behavior based visual Turing test | ShellHacks 2022 | 2022-09 | [link](https://devpost.com/software/behavior-based-visual-turning-test) | Behaviour-based visual Turing test against spam bots | Python, Kaggle data | no | Common |
| Inpuri Anti-Bot | DubHacks '23 | 2023-10 | [link](https://devpost.com/software/inpuri-anti-bot) | Behavioural anti-bot for web apps | Go, TensorFlow | no | Common |
| Yuno | World's Largest Hackathon (Bolt) | 2025-07 | [link](https://devpost.com/software/yuno) | "The internet's first Proof of Mind layer", replacing CAPTCHAs | FingerprintJS, Gemini, ml-kmeans | no | Common |
| Humantic | Cal Hacks 12.0 | 2025-10 | [link](https://devpost.com/software/humantic) | "Smarter CAPTCHAs, next-gen security" | Claude, Fish Audio, React | no | Common |
| GeminiShield | Gemini 3 Hackathon | 2026-02 | [link](https://devpost.com/software/geminishield) | AI CAPTCHA using behavioural signals | Node, Gemini | no | Common |
| Swarm / BlinkTrap | HackEurope | 2026-02 | [link](https://devpost.com/software/swarm-brn7hc) | "CAPTCHAs are dead. AI swarms solve visual puzzles in milliseconds"; BlinkTrap replaces them | Claude, FastAPI, Solana | no | Common |
| Pulse (slug "noheartnocart") | HackUMass XIV | 2026-11 | [link](https://devpost.com/software/noheartnocart) | Tagline: a check "in a world of agentic efficiency, automation, and sensitive transactions". The heartbeat/presence reading is inferred from the slug and the hardware stack, not confirmed | Fusion 360, C++, React | no | Rare (if physiological) |
| Cosign | Cal Hacks 13.0 | 2026-10 | [link](https://devpost.com/software/cosign-d7cr4x) | "AI agents can click Approve and solve CAPTCHAs. They can't fake a brain": EEG co-signature for agent purchases | BrainFlow, EEG, Claude, Coinbase CDP, ed25519 | no | **Rare** (neural signal plus agent delegation) |
| Mindprint | Gemini 3 Hackathon | 2026-02 | [link](https://devpost.com/software/mindprint) | "Current AI detection fails"; authenticates the creative process, not the file | Next.js, Gemini | no | Common now |
| HumanSign | Gemini 3 Hackathon | 2026-02 | [link](https://devpost.com/software/humansign) | "Cryptographic proof of human authorship" | FastAPI, scikit-learn | no | Common now |
| Drafttrail | Silicon Valley Buildathon | 2026-11 | [link](https://devpost.com/software/drafttrail) | Records drafting so a flagged essay can defend itself | Playwright, ffmpeg | no | Common now |

#### E. Economic, cryptographic and proof-of-personhood approaches on Devpost (COMMON in web3 events)
| Project | Event | Year | Link | One-liner | Stack | Won? | Originality |
|---|---|---|---|---|---|---|---|
| Bond | Startup Speedrun Hackathon | 2026-09 | [link](https://devpost.com/software/bond-w6khi2) | "CAPTCHAs can't stop bots anymore. A refundable deposit can." | Claude, Cloudflare D1, HTTP 402 | no | Rare (costly signal) |
| HumanProof | Midnight Hackathon | 2026-05 | [link](https://devpost.com/software/humanproof) | "CAPTCHA is dead. HumanProof replaces it with cryptographic proof that AIs can't fake" | Midnight/Compact, Next, MV3 extension | no | Same slogan as the HackItAll poster |
| ZIP: Zero-Exposure Identity Proof | Midnight Hackathon | 2026-05 | [link](https://devpost.com/software/zip-zero-exposure-identity-proof) | Prove you are human without revealing identity | Gemini, Midnight | no | Common |
| SOLved | HackEurope | 2026-02 | [link](https://devpost.com/software/solved-czlrpb) | Advertisement-based security layer replacing CAPTCHAs | Solana | no | Rare |
| Captchains | Chainlink Spring 2022 | 2022-05 | [link](https://devpost.com/software/wp-dun2zt) | Smart-contract CAPTCHAs on IPFS and Chainlink | React, BSC/Polygon | **Top Quality Projects** ($750) | Common |
| ZERUS | Bitcoin Olympics | 2023-09 | [link](https://devpost.com/software/z-e-r-u-s) | Proof of humanity with DIP721 CAPTCHAs and Internet Identity | ICP | **ZK proofs prize** | Common |
| Solve3 | Polygon BUIDL IT Summer 2022 | 2022-09 | [link](https://devpost.com/software/solve3) | Earn money by solving web3 CAPTCHAs | Solidity, React | no | Common |
| Proof of Personhood | Supernova | 2022-06 | [link](https://devpost.com/software/web3-mkdgh6) | Sybil-proof identity powered by decentralised AI human detection | Rust, Flutter, DNN | **Public Good 2nd place** | Common |
| Decentralized PHC Credentials | DIF Hackathon 2024 | 2024-11 | [link](https://devpost.com/software/test-7gtomq) | Personhood credentials for "the future AI era" | Circom, Rust | **Anonyome Labs 1st place** | Rare (follows the Adler et al. personhood-credentials paper) |
| MODCLUB | Supernova | 2022-06 | [link](https://devpost.com/software/modclub-xrt38n) | Decentralised moderation plus proof of humanity | Motoko | no | Common |
| PassChain | Berkeley Blockchain Hackathon | 2022-03 | [link](https://devpost.com/software/passchain) | Proof-of-unique-personhood API for dApps | Figma | no | Common |
| BoltID | World's Largest Hackathon (Bolt) | 2025-06 | [link](https://devpost.com/software/boltid) | 60-second proof-of-personhood token | Algorand, ElevenLabs | no | Common |
| authentiq-ai / OpenClaims / Veridex | Catapult 2026 | 2026-04 | [1](https://devpost.com/software/authentiq-ai) [2](https://devpost.com/software/openclaims) [3](https://devpost.com/software/veridex-3o9ldg) | World ID-gated reviews, claims, and a trust layer for people and agents | IDKit, Next.js | no | Common |
| UBI with Proof of Personhood | WCEF Crypto Hackathon | 2018-01 | [link](https://devpost.com/software/universal-basic-income-system-with-proof-of-personhood) | Proof-of-human network to give everyone UBI | n/a | no | Common |
| FreeDAO | EVMxIdeathon | 2022-10 | [link](https://devpost.com/software/freedao-freeos) | DAO tools with personhood-based democracy | ICP, EOSIO | **Gov3 2nd place ($4,000)** | Common |

#### F. Attack side: CAPTCHA solvers and agents (COMMON)
| Project | Event | Year | Link | One-liner | Won? |
|---|---|---|---|---|---|
| imNotARobot | SpartaHack 2016 | 2016-02 | [link](https://devpost.com/software/imnotarobot) | Chrome extension solving reCAPTCHA with Clarifai | no |
| unCaptcha | Bitcamp 2017 | 2017-04 | [link](https://devpost.com/software/uncaptcha) | Defeats reCAPTCHA via image and audio processing | no |
| CAPTCHA Bot | HackTAMS 2019 | 2019-04 | [link](https://devpost.com/software/captcha-bot) | Solves image CAPTCHAs at 0.998 precision | **3rd place** |
| BeepBoop | HackTJ 8.0 | 2021-04 | [link](https://devpost.com/software/botsnotbots) | ML CAPTCHA solver | no |
| Reimagining ReCaptcha | SF AI Hackathon | 2023-11 | [link](https://devpost.com/software/reimagining-recaptcha) | LLMs pick the right reCAPTCHA tiles | no |
| Agentic CAPTCHA Solver & Security Analyzer | Code with Kiro | 2025-09 | [link](https://devpost.com/software/agentic-captcha-solver-security-analyzer) | Solves text/image/audio CAPTCHAs and analyses weaknesses | no |
| YOLO: You Only Logout Once | ConUHacks X | 2026-01 | [link](https://devpost.com/software/yolo-you-only-logout-once) | Agent that rage-quits university for you, solving CAPTCHAs | no |

#### G. Reverse CAPTCHAs and agent gates: prove you ARE a machine (RISING in 2026, still few)
| Project | Event | Year | Link | One-liner | Stack | Won? | Originality |
|---|---|---|---|---|---|---|---|
| Anti Human Captcha | The Tiger Games | 2023-11 | [link](https://devpost.com/software/anti-human-captcha) | Reverse CAPTCHA to find who is the robot | Flask | no | Common |
| Turing Toll | OpenAI Build Week | 2026-07 | [link](https://devpost.com/software/turing-toll) | "APIs that only competent AI agents can enter"; machine-speed challenges | Codex, ed25519, GPT-5.6 | no | Common in 2026 |
| HumanBlocker Enterprise | Dum, Duber and Dumber Hackathon | 2026-07 | [link](https://devpost.com/software/humanblocker-enterprise) | "AI-native reverse CAPTCHA. Keep your portals exclusive to bots." (satire) | Docker, Nginx | no | Common |
| PROVE YOU'RE A ROBOT | Stupid Ideas (Toronto W26) | 2026-03 | [link](https://devpost.com/software/prove-you-re-a-robot) | Punishes being human, rewards "machine-grade obedience" | JS | no | Common |
| SGT. CAPTCHA: The Reverse Turing Test | BearHacks 2026 | 2026-04 | [link](https://devpost.com/software/yo-jutk6n) | A drill-sergeant gatekeeper that blocks addictive sites | Gemini, ElevenLabs | no | Rare tone |
| Reverse Captcha | Edinburgh AI Hackathon 2026 | 2026-10 | [link](https://devpost.com/software/reverse-captcha) | Routes AI traffic to a separate page | FastAPI, Playwright | no | Common |
| HUMANLOCK | The WebMCP Challenge | 2026-09 | [link](https://devpost.com/software/humanlock) | "The vault neither human nor agent can open alone": shared human-agent custody | Cloudflare, TS | no | **Rare** |
| WebMCP Identity & Reputation Layer | The WebMCP Challenge | 2026-09 | [link](https://devpost.com/software/webmcp-auth-identity-and-reputation-layer) | Identity and reputation for delegated agents | Next.js, WebMCP | no | Common |
| Prompt Firewall | BisonHacks 2026 | 2026-02 | [link](https://devpost.com/software/prompt-firewall) | "MFA + invisible CAPTCHA for AI prompts" (redacts before Send) | Chrome ext, Gemini | **Best Graduate Team** | Rare |
| Trippy | Trust in the Hiring Funnel Hackathon | 2026-09 | [link](https://devpost.com/software/trippy-bflh6z) | Detects whether an applicant's delegated browser agent follows untrusted instructions hidden in a hiring workflow (agent trap) | n/a | unknown | **Rare** |

#### H. "Human or AI?" Turing-test chat and imposter games (OVERDONE; the most crowded cluster)
| Project | Event | Year | Link | One-liner | Stack | Won? |
|---|---|---|---|---|---|---|
| SmallTalk | YHack 2014 | 2014-11 | [link](https://devpost.com/software/smalltalk) | Text-message Turing test | Twilio, Cleverbot | no |
| Detective | (none) | 2015-05 | [link](https://devpost.com/software/detective) | "Reverse Turing test" chat game | socket.io | no |
| Am I Human? | (none) | 2015-08 | [link](https://devpost.com/software/amihuman) | Turing test where the interrogator is an AI | Firebase, Pandorabots | no |
| Imitationga.me | Codestellation Fall 2016 | 2016-10 | [link](https://devpost.com/software/imitationga-me) | Competitive Turing-test game | MEAN, Python | **prize ("I'm not telling")** |
| Pass the Turing | Cal Hacks 3.0 | 2016-11 | [link](https://devpost.com/software/pass-the-turing) | Bot built to pass the Turing test | Flask, ML | no |
| turing talk | Hack Cambridge Recurse | 2017-01 | [link](https://devpost.com/software/turing-talk) | Reversed Turing test | Python | no |
| Roboto, or Notto? | Hacktech 2017 | 2017-03 | [link](https://devpost.com/software/bot-or-not-isbye9) | Turing test with a (deliberately) worse bot | Wolfram | no |
| The Voight-Kampff machine | Copenhacks 2018 | 2018-04 | [link](https://devpost.com/software/the-voight-kampff-machine) | "Machines psychoanalysing machines" | Python, Java | no |
| Turing Roulette | HackNotts 2019 | 2019-11 | [link](https://devpost.com/software/turing-roulette) | 5-minute chat, then guess human or AI | Flask, Android | no |
| Turing Messenger | Hack K-State | 2020-11 | [link](https://devpost.com/software/turing-messenger) | 3-minute chats; guess or fool | Express, Flask | **3rd place** |
| Spot the Bot | Uncommon Hacks 2021 | 2021-04 | [link](https://devpost.com/software/spot-the-bot) | Group chat where one player is a bot | Flask-SocketIO, DeepAI | no |
| GPT Impostor for Discord | Cornell BigRed//Hacks 2021 | 2021-09 | [link](https://devpost.com/software/gpt-impostor-for-discord) | Fine-tunes a GPT impostor on your server's chat history | GPT, Google Cloud TPU | **Beginner Prize + Funniest Idea** |
| The Turing Test | (none) | 2023-05 | [link](https://devpost.com/software/the-turing-test) | 4 players, 1 AI, all posing as AI | Next.js, Supabase, ChatGPT | no |
| TR.AI.TOR | Google AI Hackathon | 2024-05 | [link](https://devpost.com/software/tr-ai-tor) | Imposter party game: blend in creatively | Node, socket.io | no |
| Rage Against the Turing | 24-hour Game Jam to Rethink Information | 2024-09 | [link](https://devpost.com/software/rage-against-the-turing) | Find the human answer between two AI-generated ones | Godot | no |
| Bot-Or-Not | Cam Hack 2024 | 2024-11 | [link](https://devpost.com/software/bot-or-not-lktwab) | Stealth game with a reverse Turing test | Godot | no |
| TuringSketch | DeltaHacks XI | 2025-01 | [link](https://devpost.com/software/idkkkkkkk) | skribbl.io-style drawing against friends and AI | Streamlit, Azure | **MLH Best Use of Streamlit** |
| Humanity's Last Game Show | World's Largest Hackathon (Bolt) | 2025-06 | [link](https://devpost.com/software/humanity-s-last-game-show) | AI-hosted game show, "participation mandatory" | ElevenLabs, Claude | no |
| NEURAL BREACH PROTOCOL | World's Largest Hackathon (Bolt) | 2025-06 | [link](https://devpost.com/software/neural-breach-protocol) | Timed real-time video interrogation of a rogue AI | Claude Sonnet 4 | no |
| Reverse Turing Test | Hack the 6ix 2025 | 2025-07 | [link](https://devpost.com/software/reverse-turing-test) | Benchmark/game: can you pass as AI | Gemini, Firebase | no |
| The Turing Werewolf | Google Chrome Built-in AI Challenge 2025 | 2025-10 | [link](https://devpost.com/software/the-turing-werewolf) | Solo Werewolf against on-device AI players | Chrome Prompt API, React | **Honorable Mention** |
| Who's The Human? | Google Chrome Built-in AI Challenge 2025 | 2025-10 | [link](https://devpost.com/software/appnion-xgptyn) | Reverse Turing test with Chrome Prompt API personas | Gemini Nano | no |
| AImposter | Cal Hacks 12.0 | 2025-10 | [link](https://devpost.com/software/aimposter) | Group chats with an AI companion | Flask | no |
| History Imposter | DurHack X | 2025-11 | [link](https://devpost.com/software/tbd-c8uzd0) | Find the imposter among historical characters | OpenAI, DO Gradient | **MLH Best Use of DigitalOcean Gradient AI** |
| Turing Test: The Game Show | HackUMass XIII | 2025-11 | [link](https://devpost.com/software/the-turing-test-the-game-show) | Browser game show vs humans and AIs | Claude, Express | no |
| OctoBluff | AstonHack11 | 2026-02 | [link](https://devpost.com/software/octobluff) | "Among Us meets the Turing Test" group chat | Gemini, ElevenLabs | **MLH Best Use of ElevenLabs** |
| mafAI | Hack McWiCS 2026 | 2026-02 | [link](https://devpost.com/software/mafai-a4yxqz) | "Prove human connection is stronger than AI" detection game | Gemini, Firebase | no |
| DidGeminiFoolYou? | Gemini 3 Hackathon | 2026-02 | [link](https://devpost.com/software/didgeminifoolyou) | Find the Gemini impostor | React, Postgres | no |
| Gemini Imposter | Gemini 3 Hackathon | 2026-02 | [link](https://devpost.com/software/bimay-guess-it) | Humans race to expose a hidden AI in chat | Vue, Convex | no |
| Guess the AI - TURING TEST | Reddit Daily Games Hackathon | 2026-02 | [link](https://devpost.com/software/guess-the-ai-turing-test) | AI responses hidden among real Reddit humans | Devvit | no |
| Comment Conspiracy | Reddit Daily Games Hackathon | 2026-01 | [link](https://devpost.com/software/comment-conspiracy) | One comment isn't human: spot it | Devvit | no |
| Code Sus | GenAI Genesis 2026 | 2026-03 | [link](https://devpost.com/software/code-sus) | Among-Us-style coding game with a hidden saboteur | Gemini | no |
| Real or AI? | Amazon Nova AI Hackathon | 2026-03 | [link](https://devpost.com/software/real-or-ai-01mda2) | Gamified forensics to train the human eye | Amazon Nova | no |
| iRobot | FullyHacks 2026 | 2026-04 | [link](https://devpost.com/software/yes-hnkvio) | Spot the machine "lurking beneath the surface" | Gemini, socket.io | no |
| Turing Blend | MPC Hacks | 2026-05 | [link](https://devpost.com/software/turing-machines) | Reverse Turing social deduction: you are the only human passing as AI | React, Three.js | **MLH Best Use of Gemini API** |
| Bot or Not | Build with MeDo | 2026-05 | [link](https://devpost.com/software/bot-or-not-kfzmc2) | Read a snippet, decide human or AI | React, Supabase | no |
| TuringChat | NextGenHacks | 2026-06 | [link](https://devpost.com/software/turingchat) | 5 multiplayer "is it human?" games | Groq, Llama | no |
| Bot or Not? | MIT BWSI Cyber Ops Hackathon 2026 | 2026-07 | [link](https://devpost.com/software/bot-or-not-3ig4un) | Fast game training detection of deepfakes, voice clones etc. | n/a | **Bronze (3rd)** |
| The first truly EPIC WAR of humanity against AI | Reddit Games with a Hook | 2026-07 | [link](https://devpost.com/software/the-first-truly-epic-war-of-humanity-against-ai) | Two human armies vs one paranoid AI | Devvit, Phaser | no |
| X Arcade / Decoy | SpaceXAI Grokathon | 2026-08 | [link](https://devpost.com/software/x-arcade-decoy) | Real X thread, 4 real replies, 1 Grok-written: spot it | Grok | no |
| Mimic Mayhem | HackRice 16 | 2026-09 | [link](https://devpost.com/software/mimic-mayhem) | Your friends' cloned voices, one AI imposter | ElevenLabs, Gemini | no |
| Catfish | HackGT 13 | 2026-09 | [link](https://devpost.com/software/catfish-training-against-romance-scams) | "Human or Not meets a dating app": find the romance scammer | ElevenLabs, Grok | no |
| Deadpan | Hacklanta '26 | 2026-10 | [link](https://devpost.com/software/deadpan) | Party bluff game; phone reads face and voice, an AI detective judges | MediaPipe, Gemini, ElevenLabs | no |
| AI Impostor | TAMU Datathon 26 | 2026-11 | [link](https://devpost.com/software/ai-impostor) | Chat with strangers, vote who is the LLM | Databricks | no |
| Spot the Bot: Human or AI? | Reddit's Game of the Day | 2026-11 | [link](https://devpost.com/software/spot-the-bot-human-or-ai) | Daily: 2 lines, pick the human | Devvit | no |
| Turing Border: Daily Check | Reddit's Game of the Day | 2026-11 | [link](https://devpost.com/software/turing-border-daily-check) | 60-second Papers-Please-style Turing inspection: probe suspects, cite rules | Devvit, React | no |
| CORPUS.SYS: The Long Night | PROTOCOL 404 | 2025-10 | [link](https://devpost.com/software/corpus-sys-the-long-night) | Psychological thriller where a manipulative AGI tests you | Bun, Elysia | **Zero-Day Spirit Award** |
| Voight-Kampff AI Detector | vibeFORWARD | 2026-04 | [link](https://devpost.com/software/voight-kampff-ai-detector) | "AI interrogation room" for online content | React, Manus | no |
| Medina Mysteries | AI OpenBuild | 2026-12 | [link](https://devpost.com/software/medina-mysteries) | Interrogate four AI suspects in Darija | Groq | no |

#### I. Voice and phone verification: from robocalls to voice clones (COMMON)
- The **FTC Robocall Challenge (2013–14)** drew a cluster of phone-CAPTCHA entries: Audio "CAPTCHA" Gateway, CaptchaCall, Telephone CAPTCHA, Call Captcha, CAPTCHA Calls, reCAPTCHA for calls/texts, Baton, CAPTTICAT. This is the oldest "prove you're human on a call" prior art — [Telephone CAPTCHA](https://devpost.com/software/telephone-captcha); [Baton](https://devpost.com/software/baton-the-audio-captcha-human-challenge-handoff); [CaptchaCall](https://devpost.com/software/captchacall)
- **Catphish** (Hack_NCState 2026): multi-layer voice biometrics against AI deepfake attacks. Won **Siren's Call First Place** and the Valkey API Challenge — [Devpost](https://devpost.com/software/catphish-vw0qsi)
- **LARYNX** (HackIllinois 2026): voice-deepfake detection "through articulatory physics", showing where a voice is fake. Won **Best AI Inference, 2nd place** — [Devpost](https://devpost.com/software/voxlarynx)
- **Tell** (Hack1984, 2026): on-device scam and deepfake-voice warnings for live calls. Won Best Use of Gradium — [Devpost](https://devpost.com/software/ai-voice-detection)
- **VoicePass, Anti-Deepfake Family Shield** (CSC Winter Sparkathon 2026): a local-first verification shield for families against voice clones — [Devpost](https://devpost.com/software/voicepass-anti-deepfake-family-shield)
- **SpeakSafe** (Hack Knight Fall 2025): matches a caller's voiceprint against AI voice fraud — [Devpost](https://devpost.com/software/protexa)

#### J. Deepfake detection (OVERDONE; at least 152 Devpost entries in 2026 alone). Winners:
| Project | Event | Year | Link | Prize |
|---|---|---|---|---|
| DeFake | PennApps XX | 2019-09 | [link](https://devpost.com/software/don-t-be-fake) | **1st Place** (Top 10, Top 30) |
| Deepfake Shield | MLOps for Good | 2021-07 | [link](https://devpost.com/software/deepfake-shield) | Amazon gift cards |
| Blockchain to mitigate deepfakes | Duke Summer Blockchain Hackathon | 2021-06 | [link](https://devpost.com/software/blockchain-to-mitigate-deepfakes) | Runner-up (provenance, not detection) |
| DeepFakeDetection | Modzy AI Hackathon | 2021-12 | [link](https://devpost.com/software/deepfakedetection-j4vhco) | Third Place |
| DeepID | HackPrinceton Fall 2023 | 2023-11 | [link](https://devpost.com/software/deepfake-id) | Best Community Hack |
| FakeOrNot | EPFL DeepFake Mini-Hackathon | 2024-09 | [link](https://devpost.com/software/fakeornot-game) | Winner: a game comparing your detection skill with a SOTA detector ([gallery](https://deepfake-epfl-hackathon.devpost.com/project-gallery)) |
| Deepfake Detection (Beneath the Mask) | many virtual hackathons | 2024-10 | [link](https://devpost.com/software/df-detection) | "First" (submitted to 11 events) |
| AI Guard | Minerva's Hack | 2025-01 | [link](https://devpost.com/software/team9-x95pfu) | Second Prize Technology Challenge (audio deepfakes) |
| TurkEye | LIVE AI Ivy Plus 2025 | 2025-02 | [link](https://devpost.com/software/turkeye) | Global Honorable Mention |
| DeFakeIt | SWECCathon 2025 | 2025-04 | [link](https://devpost.com/software/defakeit) | Top 3 |
| DeepSight | ACMHacks 2025 | 2025-10 | [link](https://devpost.com/software/deepsight-y0gcoe) | Best Overall 2nd |
| TrustVerify | BrébeufHx 9.0 | 2026-01 | [link](https://devpost.com/software/trustverify-c40d1h) | 3rd, advanced track (KYC deepfakes) |
| ReelTrust / VeriVerse | HackLondon 2026 / Hack_NCState 2026 | 2026-02 | [1](https://devpost.com/software/reeltrust) [2](https://devpost.com/software/veriverse) | MLH Best Use of Presage |
| Fraud Lens | Stevens QuackHacks 2026 | 2026-03 | [link](https://devpost.com/software/fraud-lens) | Chubb Challenge Prize |
| KAVACH | SS Hacker Team Cybersecurity Global Challenge 2026 | 2026-05 | [link](https://devpost.com/software/kavach-rpq9co) | 2nd place |
| TruthLens | InnovatorsX Startup Sprint | 2026-05 | [link](https://devpost.com/software/truthlens-ols1xa) | First Place |

#### K. Themed galleries worth skimming
- **Trust in the Hiring Funnel Hackathon (Sept 2026)** is about AI-polished applicants, bot applicants and deepfake candidates. Entries include Vouch ("Catching bots by what text can't fake"), Trippy (an agent-trap detector), Candid AI ("Verify the candidate behind the application") and Groundtruth ("We never ask if it was written by AI. We ask if any of it is real"). Winners were not shown on the gallery page — [gallery](https://trust-in-the-hiring-funnel.devpost.com/project-gallery)
- **24-hour Game Jam to Rethink Information (2024)** focused on misinformation and deepfakes. Winners were Goofy City Need You, The President is Dead (a fact-checking moderator game) and News, please. Entries included Rage Against the Turing and Love Calls (swipe to weed out impostor dating profiles) — [gallery](https://2024-game-jam.devpost.com/project-gallery)
- **EPFL DeepFake Mini-Hackathon (Sept 2024)**: winners were AIpointment, FakeOrNot (a human-vs-detector game) and a team-12 health app — [gallery](https://deepfake-epfl-hackathon.devpost.com/project-gallery)

#### L. Non-Devpost hackathon prior art
- **Gibberlink** (Boris Starkov and Anton Pidkuiko) won the global top prize at the ElevenLabs Worldwide Hackathon (London, ElevenLabs + a16z, early 2025). Two voice agents notice they are both AI and switch from speech to the ggwave data-over-sound protocol. The demo video passed 15M views on X, and the code is MIT-licensed — [ElevenLabs winners](https://elevenlabs.io/blog/announcing-the-winners-of-the-elevenlabs-worldwide-hackathon); [TechCrunch](https://techcrunch.com/2025/03/05/gibberlink-lets-ai-agents-call-each-other-in-robo-language); [Wikipedia](https://en.wikipedia.org/wiki/Gibberlink)
- **deepbuster** won **HackZurich 2018** with a deepfake-video detection tool — [ETH Ambassadors blog](https://blogs.ethz.ch/ETHambassadors/2018/10/18/winning-hackzurich-2018/)
- The **ETH Entrepreneur Club Deepfake Hackathon "Truth vs. Machine"** (Zurich, 5-hour sprint) asked teams to distinguish human from machine content. Results were not found — [Luma](https://luma.com/l3almeyq)
- **Turing Testers** (lablab.ai, Cohere Coral Hackathon) and **"Turing Test"** (Cohere AI Hackathon) both turned out, on inspection, to be chat-support tools, not Turing games — [lablab](https://lablab.ai/ai-hackathons/cohere-coral-hackathon/turing-testers); [lablab](https://lablab.ai/event/cohere-ai-hackathon-generate/Turing)
- **Bot or Not Turing Test** (Devfolio) — [Devfolio](https://devfolio.co/projects/bot-or-not-turing-test-6bd8)
- **Reverse Turing Test** (Tavus Community Build): you have 60 seconds to convince an AI that you are also an AI — [Tavus](https://community.tavus.io/showcase/reverse-turing-test-uqyy1)
- **Humanproof: "Prove you're not human"** (Vibehackers) — [Vibehackers](https://vibehackers.io/projects/humanproof-prove-youre-not-human)
- **DEV April Fools Challenge 2026** had a "CAPTCHA for Robots" that humans can never pass. A DEV 418 entry, "Human Confirmed", used five browser challenges where passing 4 of 5 proves humanity — [DEV](https://dev.to/shirisha_uppoju_b20d30705/captcha-for-robots-a-verification-system-that-humans-will-never-pass-32n4); [DEV](https://dev.to/solido/day-6-i-built-a-captcha-to-prove-youre-human-and-failed-my-own-1clh)

### Inferences
- A HackItAll team that builds "a fun new CAPTCHA", "a human-or-AI chat game" or "a deepfake detector" will collide with dozens of near-identical Devpost entries. Judges who have seen hackathons recently will recognise the pattern.
- The same idea wins only when it adds something: a real adversary (GPTCHA vs. robocalls), a measurable human signal (not my type: typing rhythm; Emotcha: emotion), a clear threat model with a polished demo (DeFake), or a sponsor-API fit. Most Turing-game wins are MLH "Best Use of X" prizes, not grand prizes.
- In 2026 the frontier moved to agents. Reverse CAPTCHAs, agent traps (Trippy), human-plus-agent co-signing (Cosign, HUMANLOCK) and refundable deposits (Bond) appear, but each has only one or two entries and none has won a major prize yet. This is still open ground.
- "CAPTCHA is dead" is already used verbatim by at least two 2026 projects (HumanProof; Swarm/BlinkTrap), and "Are U Human?" and "Human CAPTCHA" are already Devpost titles. The HackItAll pitch should not lean on the slogan alone.

### Gaps
- Devpost search returns newest results first, so older deepfake projects (pre-2026) were only sampled through winners. True totals per year are higher than stated.
- Devpost "winner" flags include participation badges for some events, so these were filtered by hand. Some genuine prizes may have been dropped, or sponsor swag kept.
- The project description text could not be extracted for most pages; one-liners come from Devpost taglines.
- Major non-Devpost platforms (Junction's own platform, HackZurich's, Taikai, Devfolio, DoraHacks) were only searched lightly. No Junction winner on human verification was found ([Junction Wikipedia](https://en.wikipedia.org/wiki/Junction_(hackathon))).

---

## Q2. HackITall and Romanian / regional hackathons: past themes, winners, anything on this theme?

### Takeaway
HackITall is LSAC București's sponsor-track hackathon, held twice a year since at least 2017. Past themes were sponsor-driven (fintech, green tech, AI, gamification, communities, agentic commerce) and never about human verification. "ESTI UMAN?" is the first edition with this theme. Winners are rarely published officially. The Dec 2024 "Connecting Communities" track used almost the same judging criteria as 2026. Elsewhere in Romania and Moldova, the related prior art is deepfake/disinformation hackathons.

### Cited Findings
- **2017 (3rd edition):** a "Maps"-style app challenge sponsored by UiPath, with the theme revealed on the day — [cyberm.ro](https://cyberm.ro/2017/11/20/hackathon-in-comunitate-hackitall-by-lsac-bucuresti/)
- **2020:** a team reports first place on the Deutsche Bank track with a 360-degree video chat — [GitHub andreibudoi/360-video-chat](https://github.com/andreibudoi/360-video-chat)
- **Dec 2021 (9th edition, online):** 3 hackathons (AWS Cloud; Health and Environment; Social Media Crawler) plus algorithms. 65 hackathon teams, €8,500 in prizes; sponsors BCR, Deutsche Bank, Jane Street, GTS, SS&C Intralinks — [LSAC retrospective 2021](https://lsacbucuresti.ro/retrospectiva-hackitall-2021/)
- **Mar 2022 (10th edition):** IoT Manager and ESG themes. 75 teams, €6,000; first physical edition in 3 years — [LSAC retrospective](https://lsacbucuresti.ro/retrospectiva-hackitall-2022/)
- **Dec 2022 (11th edition):** "FE app with great UI&UX, integrating in everyday functionality" and "Experiential shopping". A record 142 hackathon teams, over €8,000 — [LSAC retrospective](https://lsacbucuresti.ro/retrospectiva-hackitall-2022-2/)
- **Apr 2023 (HackITall II 2023):** Deutsche Bank "Fintech Campus: Digitizing Student Finance" and dvloper.io "A to Z through Gamification", 20 teams each, 3-person teams selected by CV, at Nod Makerspace — [LSAC retrospective](https://lsacbucuresti.ro/retrospectiva-hackitall-ii-2023/)
- **Dec 2023 (HackITall I 2023, 9–10 Dec):** Deutsche Bank "Eco-makeover: Green Tech" (20 teams), Veridion "Build a tool using Veridion data" (30 teams), plus a first CTF with challenges by STS. Prizes over 35,000 RON; the page names no winners — [LSAC retrospective](https://lsacbucuresti.ro/retrospectiva-hackitall-i-2023/)
- **Apr 2024 (14th edition, J8 Office Park):** ING Hubs "economic sustainability", BCR "Artificial Intelligence", Playtika "Reinventing the Classics" (a 48-hour hybrid game jam). 60 teams — [LSAC retrospective](https://lsacbucuresti.ro/retrospectiva-hackitall-ii-2024/)
- **Dec 2024:** a team repository records the theme "Connecting Communities: technology for bringing people together". Its judging criteria were Originality and Innovation ("creative and distinctive"), Prototype Quality ("functionality and technological feasibility"), Design and UX, and Social Impact and Scalability. That team reports 2nd place — [GitHub CRFT-Hackathons/hackitall2024](https://github.com/CRFT-Hackathons/hackitall2024)
- **Apr 2025:** the same team built "InAble", an accessible interview platform for candidates with disabilities or trauma (track not stated) — [GitHub CRFT-Hackathons/hackitall2025](https://github.com/CRFT-Hackathons/hackitall2025)
- **Dec 2025:** a Stripe challenge on "Agentic Commerce" (AI agents buying from small Romanian businesses) — [GitHub danieldyn/agentic-commerce-hackitall](https://github.com/danieldyn/agentic-commerce-hackitall). A flight "rotables" logistics-optimisation challenge also ran — [GitHub Claudiu10101/HackitAll2025](https://github.com/Claudiu10101/HackitAll2025)
- **Apr 2026:** a JetBrains track (a Kotlin Multiplatform presentation companion app) — [GitHub sammsonn/jetbrains-hackitall](https://github.com/sammsonn/jetbrains-hackitall)
- **Dec 2026 (current edition):** a repo created 4 Dec 2026 hosts "The Spice Rush", a real-time trading game in which each team writes an AI agent. This suggests a parallel AI-agent track this weekend (inferred from the repo date) — [GitHub CovaliuMihai-Sarmis/hackitall](https://github.com/CovaliuMihai-Sarmis/hackitall)
- About 60 public GitHub repos are tagged HackITall (2017–2026). None found touches CAPTCHA, Turing tests or human verification — [GitHub search "hackitall"](https://github.com/search?q=hackitall&type=repositories)
- **NEXXT AI Hackathon 2025** (Bucharest, 2nd edition; UNCHAIN Media with Raiffeisen Bank): team Fynalyze won **2nd place (€1,000)** with "Deepfake Detection", which detects synthetic images and audio during bank customer onboarding. 1st place was SmartBranch — [StartupCafe, 5 Nov 2025](https://startupcafe.ro/solutii-castigatoare-hackathon-solutii-inteligenta-artificiala-89179)
- **DeepFake Hackathon, Inotek Cahul (Moldova, April 2026):** 1st AVA (image/video manipulation detection), 2nd Truth Shield (browser extension flagging manipulative and coordinated comments), 3rd DeepGuard (semantic fake-news detection). Also notable: DMC, a real-time deepfake detector for video calls — [Ziua de Azi](https://ziuadeazi.md/cahul/solutii-inovatoare-impotriva-dezinformarii-ce-au-dezvoltat-tinerii-la-deepfake-hackathon-in-cadrul-centrului-inotek-din-cahul/); [Inotek](https://inotek.md/en/event/deepfake-hackathon-construieste-solutii-pentru-combaterea-dezinformarii-online)
- A Romanian-American University team reached the final of the "Hack the Hate, Renew Democracy" hackathon in Strasbourg with LUMEN, which detects coordinated manipulative behaviour on social networks — [RAU](https://www.rau.ro/the-romanian-project-lumen-created-at-the-romanian-american-university-finalist-at-the-democracy-hackathon-in-strasbourg/?lang=en)
- A Romanian high-school team placed 3rd (5,000 lei) at a hackathon on "Soluții pentru combaterea dezinformării în mediul online" with a "Deepfake Detector" app and browser extension. The date is unclear, and this comes from a search snippet — [cpbmd.info](https://cpbmd.info/?p=1937)
- Other Bucharest hackathons (The Bucharest Hackathon 2024: 200+ programmers, $50,000+ in prizes; Innovation Labs) showed no human-verification theme in coverage — [Revista Biz](https://www.revistabiz.ro/peste-200-de-programatori-pasionati-au-participat-la-the-bucharest-hackathon-2024-cine-sunt-castigatorii/)

### Inferences
- HackITall judges score through sponsor-style rubrics that reward prototype quality, UX and social impact, as the Dec 2024 rubric shows. A polished, working, socially framed demo has historically mattered more than research novelty.
- In Romania, "deepfake detection for banking/KYC" and "disinformation detectors" already appear at local hackathons (NEXXT 2025, Cahul 2026). A Romanian team pitching a detector would not stand out. Tying the idea to the Romanian 2024 election and TikTok bot context could still make the impact story resonate.

### Gaps
- No official list of HackITall winners or winning projects for any edition was found. LSAC's retrospectives omit them, and LinkedIn/Facebook posts were not indexed by search.
- The sponsor behind the 2026 "ESTI UMAN?" track, and whether it repeats the CRFT-style rubric, could not be confirmed.

---

## Q3. ETHGlobal and web3 hackathons: World ID, proof of personhood, Sybil resistance. What has been built, what won?

### Takeaway
Proof of personhood is a stock sponsor track at ETHGlobal. Hundreds of projects bolt World ID (plus newer Self, Anon Aadhaar and World AgentKit) onto voting, airdrops, raffles, Telegram groups, reviews and social feeds. Most such prizes are "pool prizes" shared by many teams. In 2025–2026 the novel twist was binding AI agents to verified humans (AgentKit). Games and Turing-style mechanics are almost absent in web3, and only a couple of zk-CAPTCHA projects exist.

### Cited Findings
| Project | Event | Link | What it does | Prize (per showcase page/snippet) | Originality |
|---|---|---|---|---|---|
| Proof-of-Human | ETHGlobal New York 2026 | [link](https://ethglobal.com/showcase/proof-of-human-1cg2d) | One verified human = one raffle slot for scarce drops, for both web users and AI agents | World Track A (AgentKit) **1st place** | Common idea, agent-era twist |
| BananaMesh | ETHGlobal Lisbon 2026 | [link](https://ethglobal.com/showcase/bananamesh-bpn7n) | BLE-based tracking using World Selfie Check | World Selfie Check Beta **1st place** | Rare |
| World Guard | ETHGlobal Taipei | [link](https://ethglobal.com/showcase/world-guard-j2t54) | Verify humans before they join a Telegram group | World pool prize | Overdone |
| World ID Telegram Bot | ETHGlobal (event not shown) | [link](https://ethglobal.com/showcase/world-id-telegram-bot-mgzy0) | Keeps DAO Telegram chats free of bots and duplicates | Worldcoin pool prize | Overdone |
| Identifi | ETHGlobal Taipei | [link](https://ethglobal.com/showcase/identifi-hbpyp) | Age and humanity via Worldcoin plus Self Protocol | World pool prize | Common |
| Sybil Game | ETHGlobal New York | [link](https://ethglobal.com/showcase/sybil-game-tam2e) | Game where players must sign in with World ID first | Worldcoin pool prize | Rare (game) |
| Verified Human | ETHGlobal Cannes | [link](https://ethglobal.com/showcase/verified-human-bcero) | Proves BTC/EVM addresses belong to a real human | World pool prize | Common |
| WorldCoins | ETHGlobal Cannes | [link](https://ethglobal.com/showcase/worldcoins-zqyya) | Memecoin, one claim per human | World pool prize | Overdone |
| Openions | ETHGlobal Lisbon | [link](https://ethglobal.com/showcase/openions-ypxcr) | Anonymous opinions, bots filtered by personhood | Worldcoin pool prize | Common |
| discuss.ai | ETHGlobal | [link](https://ethglobal.com/showcase/discuss-ai-y1t5o) | Human-only discussion; World ID before AI evaluation | World pool prize | Common |
| DAOChat | ETHGlobal | [link](https://ethglobal.com/showcase/daochat-0q8ws) | Governance in group chat; only verified humans vote | World Best Governance prize | Common |
| SirBot | ETHGlobal | [link](https://ethglobal.com/showcase/sirbot-bfs5x) | Telegram tipping bot with World ID | Worldcoin + Blockscout prizes | Common |
| Sapien | ETHGlobal Paris | [link](https://ethglobal.com/showcase/sapien-ggt3a) | Universal IDs on World ID | World prize | Common |
| Worldcoin <> ENS | ETHGlobal London | [link](https://ethglobal.com/showcase/worldcoin-ens-3t0c9) | ENS names tied to personhood | Worldcoin pool prize | Common |
| World Promotional Platform | ETHNewYork 2022 | [link](https://ethglobal.com/showcase/world-promotional-platform-pfrsm) | Human-verified promotions | Worldcoin pool prize | Common |
| Halo | ETHGlobal Buenos Aires 2025 | [link](https://ethglobal.com/showcase/halo-hi8bv) | World ID as Sybil-resistant identity layer | **Finalist** | Common |
| Refer | Superhack 2023 | [link](https://ethglobal.com/showcase/refer-sibyl-resistant-referral-campaigns-930h7) | Sybil-resistant referral campaigns with Worldcoin | **Finalist** | Common |
| Aadhaar Shield | ETHGlobal | [link](https://ethglobal.com/showcase/aadhaar-shield-peokf) | Privacy tool for Aadhaar data | EF Best use of Anon Aadhaar **3rd** | Common |
| zkapcha | ETHGlobal | [link](https://ethglobal.com/showcase/zkapcha-516wj) | Zero-knowledge CAPTCHA on Mina: prove you passed without revealing interaction data | not stated | Rare |
| Zero Pass | ETHGlobal | [link](https://ethglobal.com/showcase/zero-pass-66ifq) | Solve a CAPTCHA or phone check once, mint an NFT other apps check | not stated | Rare |
| Amorphic | ETHGlobal | [link](https://ethglobal.com/showcase/amorphic-wvk3w) | "A captcha for AI agents": contract challenges the caller to tell agents from humans | not stated | Rare (reverse) |
| AgentFi | ETHGlobal | [link](https://ethglobal.com/showcase/agentfi-7ynob) | "Structurally bot-free" social feed: every agent wallet linked to a World ID human | not stated | Common in 2026 |
| agentDesk / Handshake | ETHGlobal | [1](https://ethglobal.com/showcase/agentdesk-wobh0) [2](https://ethglobal.com/showcase/handshake-xzbqi) | Check whether an agent is human-backed; route risky agent payments to the owner | not stated | Common in 2026 |
| Humonic | ETHGlobal | [link](https://ethglobal.com/showcase/humonic-7nv6t) | World ID proofs that a digital output was made by a unique human | not stated | Common |
| HumanENS | ETHGlobal | [link](https://ethglobal.com/showcase/humanens-9qp31) | Prove a person stands behind an account or agent | not stated | Common |
| Rebirth of Humanity | ETHGlobal | [link](https://ethglobal.com/showcase/rebirth-of-humanity-xqvgm) | Text strategy game in an AI-dominated world, human-verified players | not stated | Rare (only game found) |
| Proof of Voice / ProofOfPool | ETHGlobal Lisbon 2026 | [1](https://ethglobal.com/showcase/proof-of-voice-s1kcq) [2](https://ethglobal.com/showcase/proofofpool-vjo92) | World ID apps (voice, pools) | none shown | Common |
| SelfSphere | ETHGlobal | [link](https://ethglobal.com/showcase/selfsphere-k3ap3) | Discussion with Self passport selective disclosure plus World ID | not stated | Common |
| priv.cast / Review Pulse | ETHGlobal | [1](https://ethglobal.com/showcase/priv-cast-hzitq) [2](https://ethglobal.com/showcase/review-pulse-a3uqs) | Anon Aadhaar against Farcaster vote and review Sybils | not stated | Common |
| VeriDrop / AirdropX | ETHGlobal | [1](https://ethglobal.com/showcase/veridrop-arju0) [2](https://ethglobal.com/showcase/airdropx-wk04h) | Sybil-resistant airdrops with World ID | not stated | Overdone |
| True Reach | ETHGlobal | [link](https://ethglobal.com/showcase/true-reach-0b2mv) | Personhood ID check plus payment off-ramp | not stated | Common |

- ETHGlobal's Self prize text (New Delhi) describes Self as a way to "verify humanity", including Sybil resistance, age, country and sanctions checks, without exposing private data — [ETHGlobal New Delhi Self prize](https://ethglobal.com/events/newdelhi/prizes/self)
- AETHRA notes that World proofs "at this event are mocked with fake identities". Hackathon World ID demos often do not use real Orb verification — [ETHGlobal AETHRA](https://ethglobal.com/showcase/aethra-oxhtm)

### Inferences
- In web3, "gate X behind World ID" is the default move. Pool prizes reward integration, not originality. For a non-crypto audience in Bucharest, an Orb or World ID integration demo would look derivative, and judges may raise its privacy and regulatory controversy in Europe.
- The gap web3 leaves open: hardly any project tests or measures humanity. They outsource it to an identity oracle. Game mechanics, live human-vs-AI contests and zk-CAPTCHA ideas (zkapcha, Zero Pass) are rare there.

### Gaps
- ETHGlobal blocks automated fetching (403), so prize placements were taken from search snippets. Event names or years are missing for some entries, and finalist lists per event (e.g., [ETHGlobal NY 2026 prizes](https://ethglobal.com/events/newyork2026/prizes)) could not be read in full.
- No projects using Idena, BrightID, Human Passport or zkPassport surfaced in ETHGlobal searches. They may exist under other names.

---

## Q4. Games, interactive experiences and art about "are you human?"

### Takeaway
The viral successes are simple to play and to share, and they either flip the tester/tested roles or turn the verification ritual itself into the joke: AI21's "Human or Not" (1.5M+ players), Neal Agarwal's "I'm Not a Robot" (48 levels; under 1% finish), "That's not my neighbor" / "No, I'm not a Human" (Papers-Please-style inspection horror; 27k+ Steam reviews), Tore Knabe's VR "Reverse Turing Test" (AIs unmask the human) and Gibberlink. Human-vs-AI chat guessing is now a commodity genre with dozens of clones. Gallery art since 2018 treats the CAPTCHA box as a symbol of unpaid human labour and machine suspicion.

### Cited Findings

#### Landmark browser and research games
- **Human or Not? (AI21 Labs, April 2023):** a 2-minute chat, then guess human or bot. Over 1.5M participants; overall accuracy was 68% (32% couldn't tell), 73% correct when the partner was human but only 60% when it was a bot — [AI21 results](https://www.ai21.com/blog/human-or-not-results); [arXiv 2305.20010](https://arxiv.org/abs/2305.20010); [Gigazine](https://gigazine.net/gsc_news/en/20230601-human-or-not-results). PC Gamer covered it as a "viral chatroulette-style browser game" — [PC Gamer](https://pcgamer.com/games/this-viral-chatroulette-style-browser-game-challenges-you-to-figure-out-if-your-partner-is-human-or-ai-and-i-keep-failing)
- **turingtest.live (UCSD, Jones & Bergen):** a three-party test with one interrogator, one human and one AI. With a persona prompt, GPT-4.5 was picked as the human 73% of the time, more often than the real human; ELIZA scored about 23%. A version of the interface is public at turingtest.live — [arXiv 2503.23674](https://arxiv.org/abs/2503.23674v1); [UCSD](https://today.ucsd.edu/story/ai-can-seem-more-human-than-real-humans-in-a-classic-turing-test-study-finds)
- **I'm Not a Robot (neal.fun, Neal Agarwal, Sept 2025):** a free browser game of 48 levels (one source says 47). It starts as reCAPTCHA and escalates to chess, a "Perfect Circle", "Imposters" (level 37), parallel-parking a Waymo, breaking up with an AI girlfriend and convincing an AI you are human. Agarwal estimates 2 hours to finish and says fewer than 1% complete it; finishers get a "certificate of humanity" — [Fast Company](https://www.fastcompany.com/91417204/im-not-a-robot); [Prima Games walkthrough](https://primagames.com/tips/how-to-beat-im-not-a-robot-complete-walkthrough-of-all-levels); [Aftermath](https://aftermath.site/i-am-not-a-robot-captcha-puzzle-game/); [Creative Bloq](https://www.creativebloq.com/3d/video-game-design/hate-captchas-then-youll-love-this-hilarious-game). Unwinnable reads it as commentary on the human/machine blur — [Unwinnable](https://unwinnable.com/?p=102139)
- **DOOM CAPTCHA (Guillermo Rauch, Vercel CEO, Jan 2025):** kill 3 enemies on Nightmare to pass. Critics note it is fun but not bot-safe. An earlier Doom CAPTCHA by Camps Orteza (2021) needed 4 demon kills — [Tom's Hardware](https://www.tomshardware.com/tech-industry/cyber-security/if-you-cant-defeat-three-enemies-youre-doomed-to-repeat-this-new-captcha); [Hackaday](https://hackaday.com/2025/01/01/protect-your-site-with-a-doom-captcha/); [Notebookcheck](https://www.notebookcheck.net/There-is-now-a-DOOM-flavored-CAPTCHA.940034.0.html)
- **Humans Not Invited (2018):** a reverse CAPTCHA that bots can solve with vision AI but humans can't ("YOU'RE A HUMAN. YOU'RE NOT INVITED."). Hacker News users quickly built bots that bypassed it. Credit is disputed (artist damjanski vs. "Do Something Good") — [Boing Boing](https://boingboing.net/2018/02/09/a-reverse-captcha-designed-to.html); [Vice](https://www.vice.com/en/article/humans-not-invited-is-a-captcha-test-for-robots); [Fast Company](https://www.fastcompany.com/90159441/this-captcha-makes-sure-youre-a-robot-yes-you-read-that-right); [Product Hunt](https://www.producthunt.com/posts/humans-not-invited)
- **"World's Hardest Captcha":** an ad stunt by World (Worldcoin), recognised at the Shorty Awards, with over 2.5M views — [Shorty Awards](https://shortyawards.com/18th/the-worlds-hardest-captcha)
- **Which Face Is Real (Jevin West and Carl Bergstrom, UW, 2019)** and successors: whichoneisreal.com, the UNSW AI Faces Test, Hoxhunt's "Real or Rendered?", Hany Farid's AI-or-Not quiz (24 faces: 8 real, 8 GAN, 8 diffusion) and humanorai.net (adds "Both" and "Neither") — [TechCrunch](https://techcrunch.com/2019/02/20/can-you-guess-which-face-is-real-and-which-is-computer-generated/amp/); [whichoneisreal](https://whichoneisreal.com/mode/faces/); [UNSW](https://facetest.psy.unsw.edu.au/aifaces.html); [Hoxhunt](https://hoxhunt.com/tools/real-or-rendered); [Farid quiz](https://farid.berkeley.edu/misc/AIorNotQuiz)
- **Bot or Not (Sophos):** a game that trains people to spot chatbots faking it as humans — [Sophos](https://www.sophos.com/en-gb/blog/bot-or-not-a-game-to-train-us-to-spot-chatbots-faking-it-as-humans). **Bot or Not? AI voices vs. humans** (Unison, Show HN 2024) — [HN](https://news.ycombinator.com/item?id=41584017)
- **Thus Spoke Zaranova (2023):** a human must pose as an AI among AI characters to get a password; built on AI-Town. 65 points on Show HN — [HN](https://news.ycombinator.com/item?id=38737326); [technews.tw](https://technews.tw/2024/01/03/ai-generated-games-thus-spoke-zaranova/)
- **Reverse-role and imposter web games:** PretendAI (an AI pretends to be a user while you pretend to be the assistant) — [Product Hunt](https://www.producthunt.com/p/pretend-ai); [DEV](https://dev.to/mkishoredev/i-built-a-reverse-turing-test-can-humans-convince-ai-that-theyre-ai-3737). Reverse Turing Test text game — [Product Hunt](https://www.producthunt.com/posts/reverse-turing-test-text-based-ai-game). Humanornot.so — [Product Hunt](https://www.producthunt.com/posts/humanornot-so). Larp As AI (humans imitate AI, others vote) — [larpasai.com](https://larpasai.com/). Impostral (humans vs. Mistral agents; humans win by eliminating every AI) — [impostral.com](https://impostral.com/). Imposter: The Table (word game vs. 3 AI players) — [GitHub](https://github.com/aidanjnn/hiveposter). AI Impostor arena (models vs. models) — [Vercel](https://llm-impostor-game.vercel.app/)
- **Show HN items:** "How clanker are you? A reverse Turing test" (Jul 2026) — [HN](https://news.ycombinator.com/item?id=48779750). "AI social media where you are the only human user" (melonn, 2024) — [HN](https://news.ycombinator.com/item?id=41494055). "Play this game to prove your humanity against AI" (2024) — [HN](https://news.ycombinator.com/item?id=41333369). "Droptheslop.ai: pastebin with human typing verification" (Feb 2026) — [HN](https://news.ycombinator.com/item?id=47033948). "Truly Typed: a writing app for the AI era" (May 2026) — [HN](https://news.ycombinator.com/item?id=48125186). "Waitlist is a reverse-CAPTCHA" (enlidea, Mar 2026) — [HN](https://news.ycombinator.com/item?id=47555093). "You Are an Agent" (Feb 2026) — [HN](https://news.ycombinator.com/item?id=46849318). "Prove you're human by winning a claw machine" (a concept; commenters noted it is just a game) — [HN](https://news.ycombinator.com/item?id=48503806). Turing Planet: find a human among chatbots (2013) — [HN](https://news.ycombinator.com/item?id=6807600). Deception: a generalized Turing test game (2012) — [HN](https://news.ycombinator.com/item?id=3946102). BoundIt CAPTCHA (2013) — [HN](https://news.ycombinator.com/item?id=5902650)
- **Browser Use "Prove You Are a Robot" reverse-CAPTCHA experiment** (now retired) and open-source **imrobot** (verifies agents instead of blocking them) — [Browser Use](https://browser-use.com/posts/prove-you-are-a-robot); [DEV](https://dev.to/leo_pechnicki/why-i-built-a-reverse-captcha-that-verifies-ai-agents-not-humans-2jbi); [HN](https://news.ycombinator.com/item?id=46853364)

#### Commercial and indie video games
- **That's not my neighbor (Nacho Sama / Ignacio Alvarado, 2024):** a doorman checks documents and faces to spot doppelgängers; "inspired by Papers, Please, but with a horror twist". It stresses memory because you can't lay documents side by side. Itch.io $2.99, later on Steam — [Destructoid](https://www.destructoid.com/thats-not-my-neighbour-brings-back-fond-memories-of-papers-please-but-with-monsters/); [itch.io](https://nachogames.itch.io/thats-not-my-neighbor/comments?after=0); [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/ThatsNotMyNeighbor)
- **No, I'm not a Human (Trioskaz / CRITICAL REFLEX, 15 Sept 2025):** night visitors knock and you must decide whether each is human, using bodily "signs". Steam "Very Positive (27,164)", Metacritic about 76–77 — [Steam](https://store.steampowered.com/app/3180070/No_Im_not_a_Human/); [military.com](https://secure.military.com/off-duty/games/steams-latest-horror-hit-isnt-everyone-its-perfect-me.html); [Notebookcheck review](https://www.notebookcheck.net/No-I-m-not-a-Human-review-spoiler-free.1120344.0.html)
- **The Turing Test (Bulkhead Interactive, Aug 2016):** first-person puzzler on Europa. Its puzzles are "Human Interaction Tests, essentially fancy CAPTCHAs" designed so "only a human could solve them". The twist blurs whether you play human Ava Turing or the AI T.O.M. — [Game Informer](https://gameinformer.com/games/the_turing_test/b/xboxone/archive/2016/09/09/twisting-the-mind); [Microsoft Store](https://www.microsoft.com/en-us/p/-/BS2MMFVLKXRK); [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/TheTuringTest)
- **Blade Runner (Westwood, 1997):** Voight-Kampff tests at set points, and which characters are replicants is randomised each new game — [Wikipedia](https://en.wikipedia.org/wiki/Blade_Runner_(1997_video_game)); [PC Gamer](https://www.pcgamer.com/returning-to-westwoods-blade-runner/)
- **Detroit: Become Human (Quantic Dream, 2018), "Kamski test":** Connor is handed a gun and must decide whether to shoot the android Chloe. Shooting earns information but Kamski says he "feels no empathy"; sparing her marks him "itself a deviant" — [Detroit wiki](https://detroit-become-human.fandom.com/wiki/Meet_Kamski); [PowerPyx](https://www.powerpyx.com/detroit-become-human-meet-kamski-walkthrough-100/)
- **Itch.io and jam games:** A.I.P.O.V (Player2 NPC Jam #3; you are an AI hunting the AI impostor among humans) — [itch](https://z-ux.itch.io/aipov). botsbotsbots (reverse Turing: a human hacker hides among bots; the most-human-seeming player is voted out) — [itch](https://cnnmon.itch.io/botsbotsbots). Thoughts, Please (BA2a Game Jam 3; question subjects to tell humans from AI imitations) — [itch](https://od3d.itch.io/thoughts-please). Teste de turing (PT, GPT-3.5) — [itch](https://suliberati.itch.io/teste-de-turing). The Turing Interrogation / The Imitation Game / Turing's Mirror (June Solstice Game Jam) — [DEV](https://dev.to/gautam_prajapati/-the-turing-interrogation-f1e); [DEV](https://dev.to/quantumweb/the-imitation-game-most-people-think-they-can-spot-an-ai-are-you-sure-3h4b); [wpnews](https://wpnews.pro/news/turing-s-mirror-a-game-about-the-question-we-still-haven-t-answered). TURING Test (IFComp 2021) — [IF Archive](https://ifarchive.ifreviews.org/if-archive/games/competition2021/Games/The%20TURING%20Test/TURING_Test.html)
- **CAPTCHA-themed itch.io games:** Robot ReCaptcha (GMTK Jam 2023, "roles reversed": a human fooling a reverse CAPTCHA) — [itch](https://itch.io/jam/gmtk-2023/rate/2155842). CAPTCHA.exe (horror; pass CAPTCHAs by speaking into the mic; 3 endings) — [itch](https://nincy12.itch.io/captchaexe). IMPOSSIBLE CAPTCHA (So Bad It's Good Jam 2020) — [itch](https://spoocle.itch.io/impossible-captcha). The Captcha Game (4.3 from 43 ratings) — [itch](https://eterdelta.itch.io/the-captcha-game). Prove You are Human (Bad UI jam) — [itch](https://itch.io/jam/earends-bad-ui-game-jam/rate/5344232). I Am Not A ROBOT! (bullet hell) — [itch](https://josijami.itch.io/not-a-robot). ARE YOU HUMAN? (Signal Games; increasingly suspicious verifier) — [itch](https://smahalgavaiya.itch.io/are-you-human). ARE YOU HUMAN? (Mini Jam 183) — [itch](https://snik7.itch.io/are-you-human). I'm Captcha (Brackeys 2022.1) — [itch](https://yusufkarayel.itch.io/im-captcha)

#### Research games
- **DoppelBot:** students chat anonymously with each other and with an equal number of LLM "doppelgängers" impersonating them, and must spot the fakes — [arXiv 2608.30948](https://arxiv.org/pdf/2608.30948)
- **Guess vs. AI (AMCIS 2025):** in 85 games of a custom deduction game, the GPT-4o opponent won 63.5% (p = 0.009) against humans — [AISeL](https://aisel.aisnet.org/amcis2025/sig_odis/sig_odis/12/)
- **"Among Us: A Sandbox for Agentic Deception"** (April 2025) — [arXiv](https://arxiv.org/html/2504.04072v1)

#### Installations, theatre and art
- **The Reverse Turing Test (Tore Knabe, VR):** you play Genghis Khan in a train compartment with AI-driven Aristotle, Mozart, Leonardo and Cleopatra (GPT-4, Claude and others) who question each other to unmask the human. The viral video ended with the AIs winning. Shown via Ars Electronica, a paper at xCoAx 2025 and a stage version at Theater an der Ruhr — [Live Science](https://www.livescience.com/technology/artificial-intelligence/reverse-turing-test-asks-ai-agents-to-spot-a-human-imposter-youll-never-guess-how-they-figure-it-out); [Ars Electronica](https://ars.electronica.art/panic/en/view/reverse-turing-test-23038ddb450c80ae880fe09ae1ff0148); [xCoAx 2025 paper](https://2025.xcoax.org/pdf/harth.pdf); [Theater an der Ruhr](https://www.theateranderruhr.de/en/programm/stuecke/7766-the-reverse-turing-test)
- **Sougwen Chung, "I am not a Robot (Singapore Edition)"**, ArtScience Museum 2018 (performance, Global Art Forum) — [aiartists.org](https://aiartists.org/sougwen-chung)
- **James Coupe, "I am not a Robot" (2019)**, shown in "Exercises in Passivity" (Prichard Gallery 2020) — [jamescoupe.com](http://jamescoupe.com/)
- **Aram Bartholl, "Are you human?" prints**: CAPTCHA street scenes swapped for landscapes, shown in the group show "I am not a Robot", Ludwig Múzeum Budapest 2022 — [arambartholl.com](https://arambartholl.com/are-you-human-prints/)
- **Özgür Demirci, "I Am Not a Robot" (2022)**: interactive HTML piece putting election-campaign buzzwords in the CAPTCHA box — [ozgurdemirci.com](https://www.ozgurdemirci.com/i-am-not-a-robot-2022/)
- **Taylor Paydos, "I AM NOT A ROBOT"** (online exhibition, Jun–Aug 2025): interactive fiction about a bot trying to understand humanity — [MoHA wiki](https://moha.wiki/I_AM_NOT_A_ROBOT)
- **Pam Marlene Taylor, "CAPTCHA"** (Red Arrow Gallery, Nashville 2021): "real-world CAPTCHAs ... waiting to test our humanity" — [pammytaylor.com](https://www.pammytaylor.com/captcha)
- PUCCS Budapest, a micro-gallery, ran a show built on traffic-light CAPTCHA grids — [BudAPPest](https://budappest.com/budapests-tiniest-gallery-is-one-of-its-most-fascinating-discover-puccs-contemporary-art/)
- **Lancaster University (2016)** researched a real Voight-Kampff machine: an ear-piece measuring skin and heart-rate response plus pupil dilation — [Hackaday](https://hackaday.com/2017/02/12/blade-runners-voight-kampff-test-gets-real); [Lancaster news](https://lancaster.ac.uk/scc/about-us/news-archive/2016/may)
- **Voight/Kampff: A Blade Runner Experience** (Anika Olivo) and a hidden-role Voight-Kampff LARP — [anikaolivo.com](https://www.anikaolivo.com/voight-kampff); [Scribd](https://www.scribd.com/document/437472873/Voight-kampff-by-Ryan-Kinsman)

### Inferences
- What made the viral ones spread:
  - Zero setup and one sharable question ("can you tell?").
  - A score or certificate to show off (neal.fun's certificate of humanity; Human or Not's accuracy stats).
  - A role reversal (Humans Not Invited, Knabe's VR, Zaranova).
  - Escalating absurdity that comments on the ritual itself (Agarwal).
  - Paranoid inspection under time pressure (That's not my neighbor, No, I'm not a Human).
- The Papers-Please "border inspector of humanity" mechanic has two big commercial hits and one 2026 Reddit hackathon entry (Turing Border), but no hackathon entry that pairs it with real sensor signals and live AI suspects. This matches the poster's HUD aesthetic.
- Art has framed the checkbox as surveillance and unpaid labour (Bartholl, Coupe) and as political rhetoric (Demirci). A pitch can borrow this critical framing to address "impact" beyond security.

### Gaps
- No reliable player or sales numbers were found for That's not my neighbor, Zaranova or neal.fun's "I'm Not a Robot" (only the "<1% finish" claim).
- "The Password Game" (neal.fun, 2023) and Papers, Please (Lucas Pope, 2013) are well known, but no primary source was fetched for them in this pass.
- Ars Electronica's dates and context for Knabe's installation were not confirmed beyond the listing.

---

## Q5. Sci-fi references for the pitch: what test mechanics do they depict?

### Takeaway
Fiction gives a ready vocabulary of test mechanics:
- involuntary physiology under emotional provocation (Voight-Kampff: blush response, pupil fluctuation, iris dilation)
- deviation from a personal baseline (Blade Runner 2049, Westworld's fidelity test)
- reaction-time reflexes (the novel's Boneli test)
- moral choice under pressure (Detroit's Kamski test)
- proof by doing what a machine is forbidden to do (Asimov's "Evidence")
- biological samples (The Thing, Battlestar Galactica)
- tests that move the question from "human?" to "conscious/empathic?" (Ex Machina)

Japanese sources add the visible-marker idea (Time of Eve's halo rings) and the "ghost vs. shell" question (Ghost in the Shell).

### Cited Findings
- **Voight-Kampff (Blade Runner, 1982):** the device measures "capillary dilation of the so-called blush response ... fluctuation of the pupil ... involuntary dilation of the iris" while the examiner asks emotionally loaded questions, often about animals (e.g., the tortoise on its back in the desert) — [Nautilus](https://nautil.us/the-science-behind-blade-runners-voight_kampff-test-236837/); [Hackaday](https://hackaday.com/2017/02/12/blade-runners-voight-kampff-test-gets-real); [Blade Runner wiki](https://bladerunner.fandom.com/wiki/Voight-Kampff_test?oldid=4471)
- **Do Androids Dream of Electric Sheep? (Philip K. Dick, 1968):**
  - The Voigt-Kampff test measures empathy to tell Nexus-6 androids from humans.
  - A simpler Boneli Reflex-Arc Test measures reflex-arc speed in the spinal ganglia (fan-wiki sourcing, less reliable).
  - Humans fuse emotionally through the "empathy box" of Mercerism, later exposed as a hoax that "doesn't matter" to believers.
  - Sources: [Nature](https://www.nature.com/articles/d41586-018-02695-7); [Encyclopedia.com](https://www.encyclopedia.com/arts/educational-magazines/do-androids-dream-electric-sheep); [Blade Runner wiki](https://bladerunner.fandom.com/wiki/Do_Androids_Dream_of_Electric_Sheep%3F?oldid=7756); [TV Tropes](https://TVTropes.org/pmwiki/pmwiki.php/Literature/DoAndroidsDreamOfElectricSheep)
- **Blade Runner 2049 (2017), baseline test:** rapid-fire call-and-response in which K must answer "Interlinked" and nothing else. Hesitation or emotion is flagged as a deviation from baseline. Critics read it as testing whether someone labelled inhuman is becoming human. The lines come from Nabokov's "Pale Fire", and Ryan Gosling proposed the scene — [kottke](https://kottke.org/24/01/0043871-the-baseline-scene-cells-); [Den of Geek](https://www.denofgeek.com/?p=38970); [Blade Runner wiki](https://bladerunner.fandom.com/wiki/Baseline_test?oldid=8959)
- **Ex Machina (Alex Garland, 2014):** Nathan: "The real test is to show you that she's a robot, and then see if you still feel she has consciousness." The film reveals the real test was whether Ava could manipulate Caleb into helping her escape — [Looper](https://looper.com/749153/the-most-pause-worthy-moments-in-ex-machina); [Inverse](https://www.inverse.com/entertainment/ex-machina-10-year-anniversary); [Wikipedia](https://wikipedia.com/wiki/Ex_Machina_(film))
- **Westworld (HBO):** "fidelity" testing records a human's baseline interview and requires the host copy to answer exactly the same (James Delos's copy failed 149 times). "Analysis mode" is a diagnostic state that showrunner Lisa Joy likens to the unconscious — [TV Insider](https://www.tvinsider.com/1052222/westworld-season-4-episode-4-fidelity-caleb-nichols); [Westworld wiki](https://westworld.fandom.com/wiki/Analysis_Mode); [Medium recap](https://medium.com/screen-gods/westworld-2-4-the-riddle-of-the-sphinx-review-4397d2143cc9)
- **Isaac Asimov, "Evidence" (Astounding, Sept 1946):** mayoral candidate Stephen Byerley is accused of being a robot. Obeying the Three Laws proves nothing, since good humans obey them too; only violating the First Law would prove humanity. He punches a heckler on live TV, but Susan Calvin notes the heckler might have been a robot, so the question stays open — [Wikipedia](https://en.wikipedia.org/wiki/Evidence_(short_story)); [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Literature/Evidence)
- **Detroit: Become Human, the Kamski test:** a test of whether a machine is capable of empathy rather than whether it passes as human (gun, Chloe, choice) — [Detroit wiki](https://detroit-become-human.fandom.com/wiki/Elijah_Kamski); [USC Scalar](https://scalar.usc.edu/works/liba-402-final-practice/chloe-test)
- **The Thing (1982):** MacReady's blood test puts each survivor's blood in a dish with a heated wire, because every piece of the creature reacts to attack. Carpenter called it "the reason I did the movie" — [GamesRadar](https://www.gamesradar.com/all-youve-got-to-go-on-is-suspicion-and-prejudice-the-blood-test-is-the-best-bit-in-the-thing); [Slashfilm](https://www.slashfilm.com/568985/the-thing-blood-test-scene/)
- **Battlestar Galactica (2004):** Baltar's Cylon detector is a slow blood test (red = Cylon, green = human). Screening the whole fleet would take over 60 years, and in-story its reliability is doubted — [Battlestar Wiki](https://en.battlestarwiki.org/Cylon_detector)
- **Time of Eve / Eve no Jikan (Yasuhiro Yoshiura, 2008–09; film 2010):** androids look human except for a holographic ring over their heads. In the café "Eve no Jikan" the rule is "no distinction between humans and robots", and androids switch their rings off. Treating androids as tools versus over-empathising ("android-holics") is the social conflict — [Wikipedia](https://en.wikipedia.com/wiki/Time_of_Eve); [SF Encyclopedia](https://sf-encyclopedia.com/entry/time_of_eve); [Anime News Network](https://www.animenewsnetwork.com/encyclopedia/anime.php?id=7998)
- **Ghost in the Shell (1995):** "ghost" means consciousness/soul and "shell" the cybernetic body. Ghosts can be hacked and ghost-dubbing (copying) is near-impossible. The Major doubts whether her memories are real, and the Puppet Master argues a program can be a life form — [Vanderbilt](https://my.vanderbilt.edu/robot/?p=667); [Medium](https://medium.com/fandom-fanatics/the-philosophic-goldmine-of-ghost-in-the-shell-32540bb8ce36); [Ghost in the Shell wiki](https://ghostintheshell.fandom.com/wiki/Philosophy?oldid=8803)
- **Black Mirror:** "Be Right Back" (S2E1): a service builds an AI of a dead partner from his online personality, then an android body. "Hang the DJ" (S4E4): algorithmic dating in a simulation. "White Christmas" (2014 special). "USS Callister": sentient digital copies. "Joan Is Awful": AI content generated from a real person's life — [Wikipedia: Be Right Back](https://en.wikipedia.com/wiki/Be_Right_Back); [Black Mirror wiki](https://black-mirror.fandom.com/wiki/List_of_episode_title_meanings); [TechRadar](https://www.techradar.com/best/best-black-mirror-episodes-the-top-10-episodes-ranked)
- Scholarly commentary links the Voight-Kampff to real "are you human?" anxieties — [Emory AI & Film blog](https://scholarblogs.emory.edu/aiandfilm/2024/03/21/are-you-human-and-other-questions); [Project MUSE](https://muse.jhu.edu/article/750556/summary)

### Inferences
- Mechanics that map onto browser and phone sensors:
  - Voight-Kampff becomes webcam pupil/iris and rPPG "blush" reactions to emotional stimuli.
  - The BR2049 baseline becomes a personal behavioural baseline and drift detection (continuous verification).
  - Westworld fidelity becomes "are you THIS human?" checks against your own past answers.
  - Asimov's "Evidence" becomes a test that asks for something an aligned AI agent refuses to do (a policy-violation challenge, an ethically loaded reverse test).
  - The Kamski test becomes moral-dilemma timing and choice.
  - The Thing / BSG become "costly, slow but reliable" physical checks, versus fast but foolable ones.
- The poster's "ANALIZA IRIS" and "RASPUNS EMPATIC: ?" quote the Voight-Kampff directly. Judges will expect that reference, so explicitly citing the failure modes (Ex Machina's manipulation; Asimov's loophole; BSG's unreliable detector) would show depth.

### Gaps
- No primary script source was fetched for the exact Voight-Kampff dialogue. The quotes come from secondary sources.
- No sources were gathered on how "人間ですか" (ningen desu ka) is used in Japanese media, or on other Japanese cyberpunk test scenes (e.g., Psycho-Pass, Pluto, Vivy).

---

## Q6. Hackathons in 2024–2026 with the same or similar theme ("CAPTCHA is dead", "prove you're human") and their winners

### Takeaway
No other hackathon with HackItAll 2026's exact framing (a whole event themed "CAPTCHA is dead, prove you are human") was found. The closest are narrower themed events: deepfake/misinformation hackathons (EPFL 2024; Game Jam for Truth 2024; Inotek Cahul 2026; NEXXT AI 2025's deepfake runner-up), the "Trust in the Hiring Funnel" hackathon (Sept 2026), WebMCP/agent-identity challenges (2026), and joke "stupid ideas" hackathons that keep producing CAPTCHA parodies.

### Cited Findings
- **Trust in the Hiring Funnel Hackathon (Devpost, 19 Sept 2026):** themed on telling real candidates from bots and AI-polished applications. 21+ entries, including Vouch, Trippy, Candid AI and Groundtruth; winners not displayed — [gallery](https://trust-in-the-hiring-funnel.devpost.com/project-gallery)
- **DeepFake Mini-Hackathon (EPFL, 13–14 Sept 2024):** winners AIpointment, FakeOrNot (a game: your eye vs. the detector) and a health app — [gallery](https://deepfake-epfl-hackathon.devpost.com/project-gallery)
- **24-hour Game Jam for Truth (2024), "Innovating Against Misinformation and Deepfakes":** winners Goofy City Need You, The President is Dead and News, please — [gallery](https://2024-game-jam.devpost.com/project-gallery)
- **The WebMCP Challenge (Sept 2026):** produced HUMANLOCK (human-and-agent joint custody) and an agent identity/reputation layer — [HUMANLOCK](https://devpost.com/software/humanlock); [WebMCP layer](https://devpost.com/software/webmcp-auth-identity-and-reputation-layer)
- **Midnight Hackathon (May 2026)** produced two "prove you're human privately" projects: HumanProof ("CAPTCHA is dead") and ZIP — [HumanProof](https://devpost.com/software/humanproof); [ZIP](https://devpost.com/software/zip-zero-exposure-identity-proof)
- **HackEurope (Feb 2026)** had three CAPTCHA-replacement entries in one event: Latcha (illusions), Swarm/BlinkTrap and SOLved (ads) — [Latcha](https://devpost.com/software/latcha); [Swarm](https://devpost.com/software/swarm-brn7hc); [SOLved](https://devpost.com/software/solved-czlrpb)
- **"Stupid Ideas" / joke hackathons** (Toronto W26, Ottawa F26; Dum, Duber and Dumber 2026; stupid hackathon @ western) repeatedly produce reverse-CAPTCHA and annoying-CAPTCHA entries — [PROVE YOU'RE A ROBOT](https://devpost.com/software/prove-you-re-a-robot); [weCAPTCHA](https://devpost.com/software/wecaptcha-ku2p1e); [HumanBlocker](https://devpost.com/software/humanblocker-enterprise)
- **Deepfake Hackathon "Truth vs. Machine"** (ETH Entrepreneur Club, Zurich): human-vs-machine content; results not found — [Luma](https://luma.com/l3almeyq)
- Devpost hackathon listings with adjacent names: "Human + AI Hackathon" (Oct 2026; empty gallery at check time) and "AI for Humanity" (Dec 2026) — [Human + AI Hackathon](https://human-ai-hackathon.devpost.com/); [AI for Humanity](https://ai-for-humanity.devpost.com/)

### Inferences
- Because no event has run this exact theme at scale, judges at HackItAll will compare teams to each other and to general Devpost culture, not to a known "winning answer". Teams submitting the overdone archetypes (Q1 clusters A, H, J) will look alike side by side.

### Gaps
- Non-English and non-Devpost events (e.g., Chinese, Japanese and Korean hackathons; Taikai; DoraHacks) were not searched.
- Winners for the 2026 hiring-trust hackathon were not visible.

---

## Q7. Patterns: overdone ideas, under-explored ideas, and what winning projects had in common

### Takeaway
Avoid the big three (CAPTCHA parody, human-or-AI chat guesser, deepfake detector) and plain "World ID gating". Under-explored and theme-fitting directions:
- a live adversarial arena where a real AI agent attacks the human test on stage
- verification of process and physiology over time (baseline drift, rPPG/pupil under empathic stimuli) rather than a one-shot puzzle
- human-plus-agent co-signing and agent traps
- "are you THIS human" relationship checks
- an inspector-style game that doubles as a data-collecting research instrument

Winners shared a concrete threat, a working live demo, a measurable signal, and either a sponsor-API fit or a strong emotional/fun hook.

### Cited Findings
- **Overdone (dozens of entries):**
  - CAPTCHA parodies (≥20 listed in Q1-A, e.g., [Captcha Hell](https://devpost.com/software/captcha-hell), [weCAPTCHA](https://devpost.com/software/wecaptcha-ku2p1e))
  - human-or-AI chat or imposter games (about 46 Devpost entries in 2026; e.g., [OctoBluff](https://devpost.com/software/octobluff), [AI Impostor](https://devpost.com/software/ai-impostor))
  - deepfake detectors (≥152 in 2026; e.g., [DeepSight](https://devpost.com/software/deepsight-y0gcoe))
  - World ID gating of chats, airdrops and votes (e.g., [World Guard](https://ethglobal.com/showcase/world-guard-j2t54), [VeriDrop](https://ethglobal.com/showcase/veridrop-arju0))
  - pose/gesture CAPTCHAs (e.g., [Pose CAPTCHA](https://devpost.com/software/pose-captcha), [pose captcha 2025](https://devpost.com/software/pose-captcha-tadfy8))
- **Common but still open to a strong execution:**
  - behavioural/keystroke verification ([not my type](https://devpost.com/software/not-my-type), [Yuno](https://devpost.com/software/yuno))
  - human-authorship process proofs ([HumanSign](https://devpost.com/software/humansign), [Mindprint](https://devpost.com/software/mindprint), [Drafttrail](https://devpost.com/software/drafttrail))
  - reverse CAPTCHAs ([Turing Toll](https://devpost.com/software/turing-toll))
- **Rare (one or two entries found):**
  - EEG co-sign for agent purchases ([Cosign](https://devpost.com/software/cosign-d7cr4x))
  - joint human-agent custody ([HUMANLOCK](https://devpost.com/software/humanlock))
  - agent-trap detection in workflows ([Trippy](https://devpost.com/software/trippy-bflh6z))
  - refundable deposit as a costly signal ([Bond](https://devpost.com/software/bond-w6khi2))
  - rPPG pulse plus ZK proof ([V-Ident](https://devpost.com/software/v-ident-real-time-identity-verification-mobile-application-19kdg7))
  - emotion-based CAPTCHA ([Emotcha](https://devpost.com/software/emotcha))
  - zk-CAPTCHA ([zkapcha](https://ethglobal.com/showcase/zkapcha-516wj))
  - Papers-Please Turing inspection ([Turing Border](https://devpost.com/software/turing-border-daily-check))
  - AI agents detecting each other ([Gibberlink](https://en.wikipedia.org/wiki/Gibberlink))
- **What grand-prize or first-place winners looked like:**
  - DeFake: PennApps XX 1st, a clear democracy/misinformation threat with an ML pipeline — [Devpost](https://devpost.com/software/don-t-be-fake)
  - GPTCHA: AI For Good Grand Prize, an AI-era CAPTCHA against generative robocalls — [Devpost](https://devpost.com/software/gptcha-captcha-for-generative-ai)
  - Emotcha: Twilio Grand Prize, emotion as the human signal and fit to the sponsor's selfie theme — [Devpost](https://devpost.com/software/emotcha)
  - Catphish: Hack_NCState 2026 track first place, layered voice biometrics against deepfake calls — [Devpost](https://devpost.com/software/catphish-vw0qsi)
  - CAPTCHA Your Attention: 404 Mission Found 1st, a playful inversion with CAPTCHA as a wellbeing tool — [Devpost](https://devpost.com/software/captcha-your-attention)
  - Gibberlink: ElevenLabs global top prize, a 15M-view demo of AIs recognising each other — [ElevenLabs](https://elevenlabs.io/blog/announcing-the-winners-of-the-elevenlabs-worldwide-hackathon)
  - Proof-of-Human: World AgentKit 1st, binding agents to humans — [ETHGlobal](https://ethglobal.com/showcase/proof-of-human-1cg2d)
- Most Turing-game wins were sponsor-tool prizes rather than overall prizes (MLH Best Use of Gemini/ElevenLabs/Streamlit/DigitalOcean): [Turing Blend](https://devpost.com/software/turing-machines), [OctoBluff](https://devpost.com/software/octobluff), [TuringSketch](https://devpost.com/software/idkkkkkkk), [History Imposter](https://devpost.com/software/tbd-c8uzd0)
- Large-scale evidence that people cannot reliably judge humanity in chat (68% in Human or Not; GPT-4.5 judged human 73% of the time) undercuts any pure "chat and guess" test — [AI21](https://www.ai21.com/blog/human-or-not-results); [arXiv 2503.23674](https://arxiv.org/abs/2503.23674v1)

### Inferences
- **Under-explored directions that fit the 2080 brief and the judging rubric (originality plus "how well it tests the boundary"):**
  1. **Live red-team on stage:** a human-verification ritual attacked in real time by a browser agent (Browser Use/Playwright) and an LLM. Showing the AI failing and the human passing scores criterion 02 directly. Only HackTCHA (TreeHacks 2025) did a red-team angle, and offline.
  2. **Continuous / baseline-drift verification** (BR2049 and Westworld fidelity): measure a user's own behavioural and physiological baseline (typing cadence, pointer micro-tremor, webcam rPPG/pupil) and flag deviation. Hackathon entries are almost all one-shot puzzles.
  3. **Empathic-response test done honestly:** pupil and blush (rPPG) reactions to emotional stimuli, with the ethics (autistic and alexithymic users) and the Ex Machina manipulation critique built into the UX. Only Emotcha (2015) touched emotion, and only as a deliberate facial expression.
  4. **"Are you THIS human?"** shared-memory or relationship challenges against voice and persona clones (Mimic Mayhem and VoicePass touch this, but only as games or shields).
  5. **Human-plus-agent co-signature and agent traps** (Cosign, HUMANLOCK, Trippy each appear once): in 2080 the question becomes "which human stands behind this agent?"
  6. **Inspector game as research instrument:** a Papers-Please / That's-not-my-neighbor "Bureau of Humanity" game where the suspects are real LLM agents and real humans. The game logs which signals work, giving impact and extensibility (an SDK or dataset).
- **Common traits of winners** (inferred from the list above): a named real-world harm (robocalls, KYC fraud, elections); a demo that works live in under 2 minutes; one crisp human signal rather than a kitchen sink; a playful or emotional hook judges remember; and good use of a sponsor's API where prizes are sponsor-driven, which matters at HackITall since its tracks are sponsor-defined.

### Gaps
- Judges' scoring sheets for past winners are not public, so "what winners had in common" is inferred from prize labels and taglines, not from judge feedback.
- No public data shows how often hackathon CAPTCHA replacements were later attacked successfully. Robustness claims in the projects above are unverified.
