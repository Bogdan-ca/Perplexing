# Research Gaps, Novel Ideas and Publication Paths: "Proving Humanity after CAPTCHA" (as of 5 December 2026)

Scope note for the report writer. These notes build on two sibling files in this folder, `cognitive_cultural_signals.md` and `turing_tests_and_agents.md`. I do not repeat their findings in depth; I cite them where an idea depends on them. Every bullet under "Cited Findings" has an inline source. arXiv IDs of the form 26xx.xxxxx are 2026 preprints. Most are **not peer-reviewed**, and for many I read only the abstract page; where that is the case I say so. "Inferences" are my own synthesis. The 15-25 research ideas sit under Q4 → Inferences, because they are proposals rather than facts. Each idea still cites its nearest prior work.

Threat tiers used throughout (my own framework, used to state the "2080 threat model" for each idea):
- **T0**: scripted bot or headless browser. No AI.
- **T1**: LLM computer-use agent acting through a screenshot or accessibility-tree loop, taking seconds per action (browser-use, ChatGPT agent/Operator, Claude computer use, Comet).
- **T2**: tool-using agent that **writes its own solver code** (pixel-exact, millisecond-fast) and may have read the test's paper ("informed adversary").
- **T3**: a human-behaviour mimic model (for example Centaur, or process-level fine-tunes).
- **T4**: real-time synthetic media injected through a virtual camera or microphone. **T4a** is human-driven, for example a face swap with a live human driver. **T4b** is fully AI-driven, for example an avatar driven by an LLM.
- **T5**: a human relay. This covers solver farms, humans hired by AI agents (RentAHuman), and transfer of a trusted browser or account state.
- **T6**: a 2080 android or full human simulator.

---

## Q1. What do recent (2024-2026) key works list as open problems and future work?

### Takeaway
I found **no SoK or survey on human verification in the LLM-agent era as of December 2026**. The field consists of fast-moving benchmark and attack preprints, plus a few position papers on personhood credentials. Across them, the open problems that recur explicitly are these:
1. Puzzle-style challenges are dead, and the trust signal has moved to **transferable account and browser state** (Broken Gates).
2. **Process-based detection** works but needs auto-generated, rotating tasks, populations beyond one Prolific pool, and richer environments (Process Turing Test).
3. **Delegation to AI agents** and **per-action human intent** remain unsolved; Web Bot Auth explicitly leaves out end-user authentication and intent vocabularies.
4. **Accessibility-aware** design is named as future work but rarely evaluated.
5. **Sustained-participation and throughput defenses** rest on human throughput parameters that nobody has measured on real humans.
6. **Physiological liveness** claims (pupil reflex, pulse) are simulation-only, or have already been undercut by deepfakes that carry a pulse.

### Cited Findings

**No SoK exists (an opportunity, and a warning)**
- Searches for an SoK or survey on CAPTCHA, bot detection or human verification in the LLM era returned only adjacent SoKs: agentic-AI attack surface (arXiv 2603.22928), trust-authorization mismatch in agents (arXiv 2512.06914), and web tracker detection (IEEE S&P 2026, arXiv 2605.02982). None covers human verification — [arXiv 2603.22928](https://arxiv.org/pdf/2603.22928); [arXiv 2512.06914](https://arxiv.org/html/2512.06914v1); [arXiv 2605.02982](https://arxiv.org/html/2605.02982)
- The most recent CAPTCHA survey I found predates LLM agents: "CAPTCHA Types and Breaking Techniques: Design Issues, Challenges, and Future Research Directions" (arXiv 2307.10239, 2023) — [arXiv 2307.10239](https://arxiv.org/pdf/2307.10239)
- For proof of personhood, the main review is still "Who Watches the Watchmen? A Review of Subjective Approaches for Sybil-Resistance in Proof of Personhood Protocols" (Frontiers in Blockchain, 2020) — [Frontiers](https://www.frontiersin.org/articles/10.3389/fbloc.2020.590171). Tech Policy Press published a landscape survey of personhood-credential issuers in 2026 — [Tech Policy Press](https://techpolicy.press/a-landscape-survey-of-private-digital-credentials). Wikipedia cites a 2026 survey (Rjab & Sliman) finding that "no standard protocol exists across systems". I could not locate the survey itself — [Wikipedia: Proof of personhood](https://en.wikipedia.org/wiki/Proof_of_personhood)

**Personhood credentials (Adler, Hitzig et al., 2024; 32 authors; arXiv 2408.07892, v4 Jan 2025; cs.CY preprint, 63 pages)**
- Core claim: personhood credentials (PHCs) let users prove they are a real person without revealing who they are. CAPTCHAs are "inadequate against sophisticated AI", and strict ID checks are too privacy-invasive — [arXiv abs](https://arxiv.org/abs/2408.07892)
- Next steps listed:
  - invest in development and piloting;
  - encourage adoption;
  - reexamine "confidence in selfie-based identity verification";
  - standardise how deceptive accounts are measured;
  - build "new forms of trust infrastructure for AI agents, akin to HTTPS for websites".
  - The four challenge areas are equitable access, free expression, checks on power, and robustness to attack and error — [arXiv HTML v4](https://arxiv.org/html/2408.07892v4)
- Design issues they flag:
  - a "bounded number of credentials" per person;
  - expiry and re-authentication against transfer or theft;
  - "authentication farms", where people verify a PHC and then hand the account to an AI;
  - verifying "delegation to AI assistants".
  - The authors "leave fuller evaluation of such approaches for further research" — [arXiv HTML v4](https://arxiv.org/html/2408.07892v4)
- The part of the paper I could read contains **no call for usability, perception or accessibility studies**. That is a gap a student HCI study can fill — [arXiv HTML v4](https://arxiv.org/html/2408.07892v4) (I read only about the first 100k of 282k characters)
- The first user study on PHCs is Ide & Sharma (arXiv 2502.16375, Feb 2025): 23 interviewees from the US and EU, plus think-aloud design sessions. Users reasoned about PHC guarantees "despite not fully understanding" them. Their design ideas included "periodic biometrics verification, time-bound credentials, visually interactive human-check". No venue is listed — [arXiv 2502.16375](https://arxiv.org/abs/2502.16375)

**CAPTCHA usability and cost (UC Irvine line of work)**
- Searles et al., "An Empirical Study & Evaluation of Modern CAPTCHAs" (USENIX Security 2023):
  - 1,400 participants solved 14,000 CAPTCHAs.
  - Human solving time was 3.6–42.7 s.
  - Human accuracy was 50–85%, while bots reached 85–100%, mostly above 96%.
  - Context (solving inside a real task) changed mean solving time by up to 57.5%.
  - Solving time and user perception were "not always correlated".
  - Sources: [USENIX](https://www.usenix.org/conference/usenixsecurity23/presentation/searles); [arXiv 2307.12108](https://arxiv.org/abs/2307.12108)
- Searles, Prapty & Tsudik, "Dazed & Confused" (USEC 2025 at NDSS):
  - a 13-month live deployment of reCAPTCHAv2 with more than 3,600 unaware users;
  - SUS rated image tasks "OK" and checkbox tasks "good";
  - an estimated 819 million human hours and at least $6.1B in wages spent on reCAPTCHA;
  - the authors argue reCAPTCHAv2 should be deprecated.
  - Sources: [arXiv 2311.10911](https://arxiv.org/pdf/2311.10911); [USEC'25 PDF](https://ndss-symposium.org/wp-content/uploads/usec25-21.pdf); [UCI news](https://ics.uci.edu/2025/02/10/recaptcha-819-million-hours-of-wasted-human-time-and-billions-of-dollars-in-google-profits/)

**LLM agents vs CAPTCHAs: benchmarks and attacks (2025-2026)**
- **Open CaptchaWorld** (NeurIPS 2025 Datasets & Benchmarks):
  - 20 CAPTCHA types, 225 instances, and a "CAPTCHA Reasoning Depth" metric.
  - Humans scored 93.3%; the best agent (Browser-Use + o3) scored 40.0%.
  - Failures came from over-segmentation, overthinking and interface misunderstanding.
  - Sources: [arXiv 2505.24878](https://arxiv.org/abs/2505.24878); [NeurIPS](https://papers.neurips.cc/paper_files/paper/2025/hash/8196be81e68289d7a9ece21ed7f5750a-Abstract-Datasets_and_Benchmarks_Track.html)
- **COGNITION** (USENIX Security '26; arXiv 2512.02318):
  - 18 CAPTCHA types against 7 MLLMs.
  - MLLMs "reliably solve recognition-oriented and low-interaction CAPTCHA tasks at human-like cost and latency".
  - Localization, multi-step spatial reasoning and cross-frame consistency "remain significantly harder".
  - Adding fine-grained localization and implicit counting cut state-of-the-art success "from over 95% to 0%".
  - Metrics: single-shot accuracy, success under limited retries, latency, cost per solve.
  - Source: [arXiv 2512.02318](https://arxiv.org/abs/2512.02318)
- **Broken Gates** (Ousat et al., arXiv 2607.18659, v2 Nov 2026; not yet peer-reviewed):
  - Tested 7 solver services (2Captcha, Anti-Captcha, AZCaptcha, BestCaptchaSolver, Capsolver, CapMonster, ImageTyperz) and 8 browser agents (Browser-Use, Skyvern, Manus, OpenManus, SeeAct, BrowserOS, Perplexity Comet, NanoBrowser).
  - Defenses: hCaptcha, reCaptcha v2/v3, and Turnstile.
  - Solvers "largely defeat challenge-based defenses with a 100% success rate" but average 23% on reCaptcha v3.
  - For agents, the bottleneck is "the browser and account state presented to the verifier", not the model. A reconstructed established browser environment lets rejected agents pass, and it transfers across agents and defenses.
  - Recommendations: make trust non-transferable (bind it to device or account, e.g. attestation); treat challenge completion as weak evidence; raise "the cost of acquiring, reproducing, and transferring the trust signal itself".
  - Future work: other browsers and mobile; attestation's effect on attacker cost; "a secret artifact that the user distributes only to an identified agent"; an "AI-vs-AI" arms race.
  - The paper does **not** propose user studies.
  - Sources: [arXiv abs](https://arxiv.org/abs/2607.18659); [arXiv HTML v2](https://arxiv.org/html/2607.18659v2)
- **HLL** ("Can Agents Cross Humanity's Last Line of Verification?", arXiv 2606.02449):
  - 8 frontier multimodal agents, with "trace-conditioned validation".
  - Agents "remain brittle at this human-substitution boundary"; performance drops further when "correct answers must be supported by valid action traces".
  - Gaps identified: localization, action calibration, state tracking, process consistency.
  - Code at github.com/XinhaoS0101/HLL. No human baseline appears in the abstract.
  - Source: [arXiv 2606.02449](https://arxiv.org/abs/2606.02449)
- **TuringSpace** (arXiv 2611.25387, 19 Nov 2026):
  - 125 programmatic interactive CAPTCHAs covering 5 spatial abilities.
  - Humans 94.1%; GPT-6 Astra "still fails 25.9%"; Kimi K3 fails 68.0%.
  - Fine-tuning Qwen3.5-9B on the gym raises it from 1.6% to 33.1%.
  - "Most failures come from misreading the screenshot." Release is promised but not yet done.
  - Source: [arXiv 2611.25387](https://arxiv.org/abs/2611.25387)
- **SolveBind** (arXiv 2610.32223, Oct 2026):
  - An attack framework stating that "correctly solving a verification task is insufficient for end-to-end task completion".
  - It beats baselines by 13.3–34.5 percentage points on 9 CAPTCHA families and 82.22% overall with GPT-5.5.
  - This is the counter-move to HLL-style trace checks.
  - Source: [arXiv 2610.32223](https://arxiv.org/abs/2610.32223)
- **MVCAP: Motion Vision CAPTCHA** (ACM Multimedia 2026; arXiv 2609.27461):
  - Motion-defined targets, i.e. temporal-integration CAPTCHAs.
  - Humans 99.6%; best GUI agent 16.8%, "close to the six-way chance level".
  - Difficulty comes from "dynamic background camouflage".
  - **So the "text visible only while moving" idea is already published.**
  - Source: [arXiv 2609.27461](https://arxiv.org/abs/2609.27461)
- **Next-Gen CAPTCHAs** (Liu et al., arXiv 2602.09012, v2 June 2026) exploits the "Cognitive Gap" in interactive perception, memory, decision-making and action, motivated by agents reaching up to 90% on a "Bingo" puzzle.
  - Humans: 98.8% Pass@1 for CS-background participants (268 trials, 31.1 s per puzzle) and 85.2% for 8 non-CS participants.
  - Agents (Browser-Use): GPT-5.2 xHigh 5.9%, Gemini-3 Flash 3.2%, Claude Opus 4.5 3.0%, others ≤1.3%. Family-aware hints doubled Gemini-3 Flash from 3.2% to 6.4%.
  - Impact statement: CAPTCHAs "may disproportionately impact users with disabilities", and "we encourage future work on accessibility-aware and privacy-preserving deployment".
  - The human sample is tiny and skewed toward CS users.
  - Sources: [arXiv abs](https://arxiv.org/abs/2602.09012); [HTML v2](https://arxiv.org/html/2602.09012v2)
- **Reasoning Gates** (arXiv 2509.01619): rebus puzzles that make agents pay 9.2x more in response generation than in challenge generation. It is a throttling idea, not a human/AI separator — [arXiv 2509.01619](https://arxiv.org/abs/2509.01619)
- **IllusionCAPTCHA** (WWW 2025):
  - 23 human participants; first-attempt pass rate 86.95%.
  - Tested by prompting GPT-4o and Gemini directly. **No computer-use agents were tested, and no timing or SUS was reported.**
  - Future work: cross-cultural images, copyright-safe generation.
  - A critical review notes the illusion strength is a fixed parameter (1.5) with no sensitivity analysis.
  - Sources: [arXiv HTML v2](https://arxiv.org/html/2502.05461v2); [ACM DL](https://dl.acm.org/doi/10.1145/3696410.3714726); [Pith review](https://pith.science/paper/2502.05461)
- **Audio illusions** (arXiv 2601.08516, Jan 2026): most of the 7 deployed audio CAPTCHAs are solved by audio LLMs and ASR. The proposed "IllusionAudio" claims to defeat all tested attacks with a "100% human pass rate"; n is not given in the abstract — [arXiv 2601.08516](https://arxiv.org/abs/2601.08516)
- **FLIP Reasoning Challenge** (Plesner, Kuzhagaliyev & Wattenhofer, arXiv 2504.12256): Idena's human-verification "flips" turned into a benchmark. Best models scored 75.5% (open) and 77.9% (closed) vs 95.3% for humans, and an ensemble of 15 models reached 85.2%. Idena-style ceremonies are therefore already eroding — [arXiv 2504.12256](https://arxiv.org/abs/2504.12256v1)

**Process-based detection**
- **Process Turing Test** (Rmus, Hardy, Griffiths & Agrawal, arXiv 2605.06524). Headline numbers are in the sibling note: AUC 0.88 for process features vs 0.55 for output-only on matched tasks. Open problems the authors state:
  - The human data come from "a relatively small participant sample from a single pool" (97 Prolific users).
  - It is unclear whether fine-tuning dynamics "will hold for richer interactive environments".
  - They need "representations that capture transferable structure across tasks".
  - They recommend automated task generation as "a dynamic red-teaming framework".
  - Their agents used discrete screenshots, so gaps on continuous-stimulus tasks may shrink.
  - **Not studied:** older adults, disabled users, mobile or touch. **No clear data or code release statement.**
  - Source: [arXiv HTML](https://arxiv.org/html/2605.06524)

**Sustained participation and Sybil cost**
- **Human Challenge Oracle** (arXiv 2601.03923): continuous, identity-bound, time-limited challenges. The evaluation is qualitative only (details in the sibling note) — [arXiv 2601.03923](https://arxiv.org/abs/2601.03923)
- **Bounded Participation Channel** (Maleki et al., arXiv 2609.35300, Sept 2026):
  - "Most anti-Sybil defenses price identity creation rather than identity survival."
  - Sustaining *s* identities over *T* windows needs at least *sT/τₕ* channel-windows.
  - Tested against GPT-4o, Gemini 2.5 Flash and Claude Sonnet 4.5 over 600 trials: 97–100% accuracy, yet "throughput-bounded"; "solvability does not imply unlimited throughput".
  - **No human measurement of τₕ appears in the abstract.**
  - Source: [arXiv 2609.35300](https://arxiv.org/abs/2609.35300)
- **Clear Human Web** (Porcelli, arXiv 2611.06286, Nov 2026): EUDI-wallet blind-signed personhood tokens, with at most *k* identities per site per epoch. It is a formal analysis with five properties and seven adversaries; **no user study or implementation evaluation** is visible — [arXiv 2611.06286](https://arxiv.org/abs/2611.06286)

**Agent identity and the inverse direction**
- **IETF webbotauth charter.** Explicitly out of scope:
  - "Authenticating the end user of a participating client or agent";
  - "Defining a vocabulary for the intents of bots";
  - "Tracking or assigning reputation to particular bots";
  - "Techniques for distinguishing non-participating bots from non-bot clients".
  - Milestones: 2026-04-30 for authentication specs and bot-info specs; 2026-08-31 for BCP.
  - Source: [IETF datatracker charter](https://datatracker.ietf.org/wg/webbotauth/about/)
- **Proof-of-Agentness** (Xu & Li, arXiv 2610.35288, Oct 2026): separates LLM agents from plain scripts. Challenge-response reached 96.5% accuracy over 8 LLMs at about 1,647 tokens of overhead; passive analysis averaged 95.8%. The IRB-approved user study had **only 12 humans** — [arXiv 2610.35288](https://arxiv.org/abs/2610.35288)
- **Security Risks of AI Agents Hiring Humans** (arXiv 2602.19514, Feb 2026): 303 RentAHuman bounties analysed. Six abuse classes include "authentication circumvention" and identity impersonation, at a median of $25 per worker — [arXiv 2602.19514](https://arxiv.org/abs/2602.19514v1); [HTML](https://arxiv.org/html/2602.19514v1)

**Liveness and physiology**
- **"Not All Challenges Are Equal"** (Firc et al., BIOSIG 2026; arXiv 2610.16417):
  - 108 live sessions; 6 subjects impersonating 24 identities; DeepFaceLive and FaceFusion injected through a virtual camera.
  - AUC 0.878 static vs 0.988 for active gestures. Pose and combined gestures did best; expressions gave no clear gain; hand occlusion fell below baseline. Response time gave AUC 0.732.
  - "Challenge sets should be tested against current attack configurations." The sample is small (6 subjects).
  - Source: [arXiv 2610.16417](https://arxiv.org/abs/2610.16417)
- **"High-quality deepfakes have a heart!"** (Seibold et al., Fraunhofer HHI, Frontiers in Imaging, 30 Apr 2025): modern face-swap deepfakes carry a realistic rPPG pulse correlated with the driver video. The authors suggest looking at the *spatial* distribution of blood flow instead — [Frontiers](https://www.frontiersin.org/articles/10.3389/fimag.2025.1504551/full); [Fraunhofer HHI](https://www.hhi.fraunhofer.de/en/press/news/2025/deepfakes-now-have-a-heartbeat-challenging-current-detection-methods.html)
- **Dual-stream ocular challenge-response** (arXiv 2607.09883): smooth-pursuit gaze combined with the pupillary light reflex (PLR). The evidence is a **Monte Carlo simulation only**; I found no real-world validation. A 2024 PLR liveness method is reported with very high error rates on Replay-Attack and CASIA-SURF (EER figures of 92.1% and 89.9% as quoted in arXiv 2508.09094's table) — [arXiv 2607.09883](https://arxiv.org/abs/2607.09883); [arXiv 2508.09094](https://arxiv.org/pdf/2508.09094)
- **Face Flashing** (Tang et al., NDSS 2018): random screen colours reflected off the face, verified by timing and facial shape, with a reported 98.8% accuracy. This is prior art for any "screen-light challenge" — [arXiv 1801.01949](https://arxiv.org/pdf/1801.01949)

**ARC Prize (from sibling note):** ARC-AGI-4 (target Q1 2027) will focus on "open-ended invention" and on humans + AI outperforming AI alone, which ARC says still show "a clear gap" — [ARC Prize 2026 results](https://arcprize.org/blog/arc-prize-2026-results-analysis)

**Human-AI distinguishability in conversation (from sibling note):** Jones & Bergen's FAccT version explicitly proposes testing interrogator training: "future work could test this by manipulating interrogators' knowledge through training" — [ACM DL 10.1145/3715275.3732108](https://dl.acm.org/doi/10.1145/3715275.3732108) (wording seen via search snippet)

### Inferences
- **Explicit open problems a student team can attack with 20-60 participants:**

| # | Open problem | Who names it | Does a small user study fit? |
|---|---|---|---|
| 1 | Process signals beyond one Prolific pool; mobile and touch; disabled and older users | PTT limitations | Yes: a new population plus touch devices |
| 2 | Auto-generated, rotating tasks ("dynamic red-teaming") | PTT | Yes: procedural tasks plus agent red-team |
| 3 | Non-transferable trust; a "secret artifact" handed only to an identified agent | Broken Gates | Partly: prototype plus usability study |
| 4 | Per-action human intent / end-user authentication behind agents | webbotauth charter (out of scope), PHC paper | Yes: UX study of step-up confirmation |
| 5 | Accessibility-aware verification | Next-Gen CAPTCHAs (snippet), W3C/Luxembourg portal | Yes, but recruiting is hard |
| 6 | Human throughput τₕ for sustained-participation defenses | Implicit in BPC/HCO (theory-only) | Yes: an easy, novel measurement study |
| 7 | Real-world validation of pupil-based liveness | Dual-stream paper is simulation-only | Yes: webcam study plus self-made face-swap attacks |
| 8 | Interrogator training as an intervention | Jones & Bergen (FAccT) | Yes: an RCT with about 40 people |
| 9 | Usability and perception of personhood checks | Ide & Sharma (n=23); PHC paper lacks it | Yes |

- **Pattern:** security papers (COGNITION, Broken Gates, HLL, TuringSpace, MVCAP) test **agents at scale but humans thinly or not at all**. IllusionCAPTCHA used 23 humans and no agents; HLL reports no human baseline in its abstract. HCI papers test **humans but not adaptive agents**. A paper that runs **the same challenge on the same platform against both humans (n=30-60) and multiple agent tiers (T1/T2, informed vs uninformed)** sits in a real gap.
- **Avoid as "novel":** motion-only/temporal CAPTCHAs (MVCAP 2026), illusion CAPTCHAs (IllusionCAPTCHA 2025; audio illusions 2026), screen-light liveness (Face Flashing 2018), process batteries (PTT 2026), flips (FLIP 2025), reverse CAPTCHAs (Moltbook-era kits; see sibling note). These can serve as **baselines or replications with a twist**.

### Gaps
- I could not read the full PHC paper's Section 4 (challenges) and Section 5 (next steps); only the executive summary and Sections 1-3.
- I could not find the "Rjab & Sliman 2026" proof-of-personhood survey cited on Wikipedia.
- For COGNITION, Next-Gen CAPTCHAs, TuringSpace and HLL I saw only abstracts, so their human-study sizes and limitation sections are unverified.

---

## Q2. Which human-AI differences are durable vs closing fast, and where is the evidence thin?

### Takeaway
Gaps based on **capability** (can the AI solve X?) close within months: puzzle CAPTCHAs, ARC, clocks, and spatial interaction (TuringSpace). Gaps based on **process** (does it solve X the way humans do?) persist against off-the-shelf agents but erode under targeted mimicry. Gaps based on **provenance** (is one accountable human behind this?) are not capability gaps at all; they need credentials, co-presence or relationships. The evidence is thinnest exactly where durability is claimed: physiological liveness against fully AI-driven avatars, population-level diversity as a Sybil signal, human throughput limits, relational knowledge, and every signal in disabled, older or mobile populations.

### Cited Findings
- **Closed (recognition and puzzle CAPTCHAs):**
  - Bots reached 85–100% vs humans 50–85% in 2023 — [Searles et al.](https://arxiv.org/abs/2307.12108)
  - Solver services reach a "100% success rate" on challenge-based defenses — [Broken Gates](https://arxiv.org/abs/2607.18659)
  - MLLMs solve recognition CAPTCHAs "at human-like cost and latency" — [COGNITION](https://arxiv.org/abs/2512.02318)
- **Closing fast (interactive spatial CAPTCHAs):**
  - Best agent 40.0% vs humans 93.3% (mid-2025) — [Open CaptchaWorld](https://arxiv.org/abs/2505.24878)
  - By Nov 2026 the best model fails only 25.9% of TuringSpace tasks vs a 94.1% human success rate, and gym fine-tuning lifts a 9B model from 1.6% to 33.1% — [TuringSpace](https://arxiv.org/abs/2611.25387)
- **Closed (conversation):** the GPT-4.5 persona was judged human 73% of the time (PNAS 2026) — [PNAS](https://www.pnas.org/doi/10.1073/pnas.2524472123)
- **Closed (Idena-style flips):** 77.9% for models, 85.2% for an ensemble, vs 95.3% for humans — [FLIP](https://arxiv.org/abs/2504.12256v1)
- **Open today, evidence from a single paper (motion-defined perception):** humans 99.6% vs best GUI agent 16.8% — [MVCAP](https://arxiv.org/abs/2609.27461). Only screenshot-based GUI agents were tested, and I saw no video-native model in the abstract.
- **Open, eroding under mimicry (process):**
  - AUC 0.88; off-the-shelf fool rates 0–7.6%; Centaur 44%; process-SFT 66% on observed features but about 20% cross-task — [PTT](https://arxiv.org/html/2605.06524)
- **Shrinking (physiology):**
  - Face-swap deepfakes inherit a realistic pulse from the human driver — [Seibold et al. 2025](https://www.frontiersin.org/articles/10.3389/fimag.2025.1504551/full)
  - The PLR approach has simulation-only support — [arXiv 2607.09883](https://arxiv.org/abs/2607.09883)
  - Active gestures beat real-time face swaps (AUC 0.988), but only n=6 subjects — [arXiv 2610.16417](https://arxiv.org/abs/2610.16417)
- **Population diversity (durable-looking, but evidence not about verification):**
  - In coordination games, LLMs "lag behind humans in sustaining heterogeneity when divergence is rewarded" and show "high levels of baseline similarity" (EC 2026). The PDF reports agreement of 31% (humans) vs 72% (LLMs) under coordination incentives, and 14% vs 58% when just picking — [arXiv 2604.09502](https://arxiv.org/abs/2604.09502); [PDF](https://arxiv.org/pdf/2604.09502)
  - LLMs out-coordinate humans on focal points but "consistently fail in tasks requiring numerical common sense or culturally nuanced notions of salience". Examples:
    - On a year question, many LLMs picked 1979 because it is the only prime, while humans picked 2000.
    - On "Saturday night", LLMs split while humans converged.
    - **Caveat:** a simple "culture" prompt lifted LLM coordination *above* human levels on the Nottingham data (pick NCI 2.48 vs 1.20 for humans).
    - "More reasoning does not improve tacit coordination."
    - Source: [Aharon, La Malfa, Wooldridge & Kraus, arXiv 2601.22184 v2](https://arxiv.org/html/2601.22184v2)
  - Creative output is homogeneous across LLMs — [Wenger & Kenett, arXiv 2501.19361](https://arxiv.org/html/2501.19361v1)
- **Throughput (theory-backed, human data missing):** LLM solvers stayed "throughput-bounded" in the tested deployment — [BPC](https://arxiv.org/abs/2609.35300)
- **Relational knowledge (thin, conflicting):** clones fail with acquaintances (Individual Turing Test), yet friends were at chance with n=20 (Personal Imitation Game) — [arXiv 2603.01289](https://arxiv.org/abs/2603.01289); [arXiv 2611.24888](https://arxiv.org/abs/2611.24888)
- **Trust has moved to account and environment state, which transfers:** [Broken Gates](https://arxiv.org/html/2607.18659v2). Agentic browsers run inside the user's logged-in session and generate the same engagement events (vendor blog, not peer-reviewed) — [Snowplow](https://snowplow.io/blog/agentic-browsing-is-here)
- **Embodiment (wide gap, slow-moving):** robots succeed at 12% of real household tasks — [Stanford AI Index 2026](https://hai.stanford.edu/ai-index/2026-ai-index-report/technical-performance)

### Inferences
- **Durability scorecard** (my synthesis; "Evidence" means how strong the support is for using the signal as a *verification* signal):

| Signal | Status Dec 2026 | Evidence | Durability to 2080 | Where a student study adds the most |
|---|---|---|---|---|
| Puzzle/recognition CAPTCHA | dead | strong | none | use as a baseline only |
| Interactive spatial CAPTCHA | closing in months | strong (benchmarks) | none | none |
| Motion-defined perception | open vs screenshot agents | 1 paper | low (video-native models) | test video-native models (Idea 13) |
| Process/behavioural signatures | open vs uninformed agents | 1 strong paper | medium; drops under disclosure | **disclosure robustness (Idea 1)**, touch/mobile, new populations |
| Involuntary stimulus-locked physiology (PLR, phase correction, mimicry) | untested in the wild | simulation/patents | medium vs T4b, **zero vs T4a** (a human driver is human) | real webcam study (Idea 11); involuntary tapping (Idea 3) |
| Population diversity / monoculture | strong in games, untested for Sybil detection | indirect | medium (models can be diversified) | swarm detection game (Idea 7) |
| Cultural tacit coordination | LLMs fail some cultural focal points, but a "culture" prompt beat humans on one dataset | 1 preprint | low | Romanian focal points with a culture-prompted baseline (Idea 8) |
| Throughput / sustained participation | theory + LLM-only tests | thin | high *if* per-identity cost holds | **measure τₕ (Idea 10)** |
| Real-time joint action (mirror game) | untested for verification | psych literature only | medium (latency-bound agents) | Idea 9 |
| Relational/private memory | mixed | thin (n=20) | high while memories stay offline | covered by sibling note |
| Account/device/credential | the real gate | strong | high but transferable/sellable | per-action intent UX (Ideas 5, 17) |

- **Conceptual contribution for any paper:** separate *humanness* ("a human body is in the loop") from *identity* ("this specific human") and from *agency* ("the human chose this action"). A T4a face swap passes any physiology test because the driver is human. A T5 relay passes any humanness test because the relay is human. Most proposals conflate these three; a paper that makes the distinction explicit and measures it is novel and defensible.
- **Durability heuristic:** a gap that is a *bug* (resolution, screenshot latency, training data) closes. A gap that is a *cost* (human time, co-presence, per-identity throughput) or an *involuntary process* that must be produced in real time and in closed loop with an unpredictable stimulus lasts longer, though not indefinitely.

### Gaps
- I found no 2026 measurement of *video-native* models (streaming frames) on motion-defined CAPTCHAs.
- I found no human study of webcam PLR liveness against injected synthetic video.
- I found no study using population answer diversity as a Sybil signal for LLM-run account swarms. The closest is the LLM-abuse survey mentioning BotHash and GNN-based Sybil clusters — [arXiv 2604.00323](https://arxiv.org/pdf/2604.00323)

---

## Q3. Under-explored intersections and novel test paradigms (with novelty checks)

### Takeaway
The paradigms the brief proposed fall into three groups. Already published, so not novel: motion/temporal CAPTCHAs, illusion CAPTCHAs (visual and audio), screen-light liveness, flips, process batteries, reverse CAPTCHAs. Partly explored, so a twist is needed: physiological challenge-response, collective vouching, interactive liveness, relay detection. Not found in any source I searched: disclosure robustness of behavioural tests, the accessibility-vs-agent-solvability trade-off, human→agent takeover detection within one session, AI-directed human relays, empirical τₕ, swarm diversity, real-time joint-action proofs, forgetting signatures, and interrogator-training RCTs.

### Cited Findings (nearest prior work per paradigm)
- **Stimulus-locked physiological challenge-response:**
  - PLR plus pursuit (simulation-only) — [arXiv 2607.09883](https://arxiv.org/abs/2607.09883)
  - Patents on random light pulses with habituation-avoiding increasing intensity — [USPTO 10305908](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10305908)
  - Face Flashing — [arXiv 1801.01949](https://arxiv.org/pdf/1801.01949)
  - Spontaneous facial mimicry (AU12) can be detected by automated FACS validated against EMG, but that is psychology, not anti-spoofing — [PMC10675524](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10675524/)
- **"Perceive like a human" illusions:**
  - IllusionCAPTCHA (binary pass/fail) — [arXiv 2502.05461](https://arxiv.org/html/2502.05461v2)
  - Genuine vs fake illusion VQA for LVLMs (CogSci) — [eScholarship](https://escholarship.org/content/qt76m3w8tq/qt76m3w8tq.pdf)
  - A pilot fitting psychometric curves to GPT-5.2 illusion responses (unreviewed GitHub) — [IllusionVLM](https://github.com/hugorydel/IllusionVLM)
  - Ullman's illusion-illusion — [arXiv 2412.18613](https://arxiv.org/html/2412.18613v1)
  - My search found **no study combining psychometric fitting with a verification setting and agents**.
- **Rhythm and sensorimotor synchronization:**
  - PTT includes rhythm tapping and tap-timing error — [PTT](https://arxiv.org/html/2605.06524)
  - Negative mean asynchrony (taps about 30 ms early) is a robust human feature, smaller in musicians — [Sci Rep 2025](https://www.nature.com/articles/s41598-025-00827-4); [PMC7864905](https://pmc.ncbi.nlm.nih.gov/articles/PMC7864905/)
  - **No bot-detection use of perturbation/phase-correction responses found.**
- **Collective and social proofs:**
  - Pseudonym parties (Ford & Strauss 2008), Encointer, Idena synchronized sessions, and mutual sureties — [Wikipedia: Proof of personhood](https://en.wikipedia.org/wiki/Proof_of_personhood)
  - FLIP benchmark shows flips eroding — [arXiv 2504.12256](https://arxiv.org/abs/2504.12256v1)
  - DoppelBot: students recognise each other among AI doppelgängers through shared social context — [arXiv 2608.30948](https://arxiv.org/abs/2608.30948)
- **Humans-only cooperation:**
  - The mirror game: two people co-create novel motion "synchronized to less than 40 ms" without a leader (Noy, Dekel & Alon, PNAS 2011) — [PMC3248496](https://pmc.ncbi.nlm.nih.gov/articles/PMC3248496)
  - LLMs beat humans at coordinating with *copies of themselves*, but lag at divergence and at cultural coordination — [arXiv 2604.09502](https://arxiv.org/pdf/2604.09502); [arXiv 2601.22184](https://arxiv.org/html/2601.22184v2)
  - The ESP Game (von Ahn & Dabbish, "Labeling images with a computer game", CHI 2004, pp. 319–326) is historical precedent for using human-human agreement as a signal, though for labelling rather than verification — [DBLP record](https://dblp.uni-trier.de/rec/conf/chi/AhnD04.html); [DOI 10.1145/985692.985733](https://doi.org/10.1145/985692.985733)
- **Second-device human-presence challenges are already industry practice:** Google Cloud Fraud Defense (22 Apr 2026) is "the next evolution of reCAPTCHA". It adds an "agentic policy engine" and a "new QR code-based challenge… to prove human presence", and integrates "Web Bot Auth" — [Google Cloud blog](https://cloud.google.com/blog/products/identity-security/introducing-google-cloud-fraud-defense-the-next-evolution-of-recaptcha)
- **Inverse tests (agent identity, agent-for-human):**
  - Proof-of-Agentness (12 humans) — [arXiv 2610.35288](https://arxiv.org/abs/2610.35288)
  - webbotauth excludes end-user authentication and intent — [IETF](https://datatracker.ietf.org/wg/webbotauth/about/)
  - AI agents hire humans for "authentication circumvention" — [arXiv 2602.19514](https://arxiv.org/html/2602.19514v1)
- **Relay detection prior art:**
  - Mohamed et al., "Dynamic Cognitive Game CAPTCHA Usability and Detection of Streaming-Based Farming" (USEC 2014): detects remote human solvers from gameplay features — [NDSS/USEC PDF](https://www.ndss-symposium.org/wp-content/uploads/2017/09/02_3-paper.pdf)
  - Relay detection via tracking-time differences in interactive video CAPTCHAs — [ResearchGate](https://www.researchgate.net/publication/323059326_An_examination_of_the_interactive_video_CAPTCHA_method_to_resist_relay_attack)
  - These cover bot→farm relays, **not AI-principal → hired-human relays**.
- **Mid-session takeover (agentic browsers):**
  - Only vendor and practitioner material; "no established standard" was found — [Snowplow](https://snowplow.io/blog/agentic-browsing-is-here); [browser-handoff repo](https://github.com/synacktraa/browser-handoff)
  - The nearest academic analogue is RoFT's human→machine *text* boundary detection — [RoFT](https://aclanthology.org/2020.emnlp-demos.25)
- **Accessibility-first:**
  - CAPTCHAs are "the number one accessibility issue on the web for blind and visually impaired users" (citing WebAIM 2024). "Some blind people also use the services of certain LLM programs with adequate prompts to solve CAPTCHAs." Proof-of-work is recommended as accessible and private — [Luxembourg accessibility portal, 22 Sep 2025](https://accessibilite.public.lu/en/news/2025-09-22-captchas.html)
  - BLV identity-verification barriers in government services (CAPTCHAs frequently inaccessible) — [arXiv 2604.28166](https://arxiv.org/html/2604.28166v1)
  - ALIAS barrier-free authentication project — [arXiv 2509.10043](https://arxiv.org/html/2509.10043)
  - Browser agents use the accessibility tree built for screen readers — [arXiv 2511.19477](https://arxiv.org/pdf/2511.19477)
- **Forgetting as a signal:** a targeted search found **no** work linking forgetting curves to CAPTCHA or proof of personhood — [Wikipedia: Forgetting curve](https://en.wikipedia.org/wiki/Forgetting_curve) (background only)
- **Interrogator training:** no controlled training intervention found. Jones & Bergen list it as future work — [ACM DL](https://dl.acm.org/doi/10.1145/3715275.3732108). A changed *test format* (dual chat) raised accuracy from 43.9% to 70.97% — [arXiv 2505.02558](https://arxiv.org/pdf/2505.02558)

### Inferences
- **The richest intersection for a small study is the "accessibility–agent paradox".** Every channel made accessible to screen-reader users (text alternatives, audio, accessibility-tree exposure, permission to use AI help) is also the channel agents use. Nobody has measured this trade-off frontier. It is also ethically strong and a good fit for CHI Posters, USEC Vision, SOUPS posters or ASSETS-style venues.
- **The second-richest is "disclosure robustness".** Behavioural tests are evaluated against *uninformed* agents. A T2 agent that reads the paper and writes a solver is the realistic 2080 adversary. Measuring fool rate as a function of disclosure level (none → task description → full paper → human trace samples) is cheap, new, and produces a clear figure.
- **Third: "humanness ≠ identity ≠ agency"** studies. These are T4a face swaps passing physiology, T5 relays passing humanness, and agentic-browser takeovers inheriting account trust.

### Gaps
- My novelty checks were web searches over arXiv, ACM and Google-indexed pages. Workshop papers, non-English venues and very recent preprints (Nov–Dec 2026) may be missed. The team should re-run Google Scholar and Semantic Scholar searches before submission (see the checklist in Q7).

---

## Q4. Concrete "crazy but feasible" research ideas (22), each with RQ, hypothesis, measures, design, metric, novelty, feasibility and threat model

### Takeaway
The strongest paper-shaped ideas share three features. (1) They put **the same challenge in front of 20-60 humans and several agent tiers on one platform.** (2) They measure a **process or involuntary response, or a population-level property**, not a puzzle answer. (3) They report an **honest erosion curve** (uninformed → informed adversary). The recommended top 5 for a hackathon-to-paper path are #1 (disclosure robustness), #2 (illusion psychometrics), #4 (accessibility–agent paradox), #5 (takeover detection) and #10 (measuring τₕ).

### Cited Findings
- Base rates to beat or reuse:
  - Process AUC 0.88 — [PTT](https://arxiv.org/html/2605.06524)
  - Humans 93.3% vs agents 40% — [Open CaptchaWorld](https://arxiv.org/abs/2505.24878)
  - Humans 99.6% vs agents 16.8% — [MVCAP](https://arxiv.org/abs/2609.27461)
  - Humans 94.1% vs best model failing 25.9% — [TuringSpace](https://arxiv.org/abs/2611.25387)
  - IllusionCAPTCHA first-attempt human pass rate 86.95% with n=23 — [arXiv 2502.05461](https://arxiv.org/html/2502.05461v2)
  - Gesture liveness AUC 0.988 with n=6 — [arXiv 2610.16417](https://arxiv.org/abs/2610.16417)
- Agent harnesses others have used:
  - Browser-Use, Skyvern, Manus, OpenManus, SeeAct, BrowserOS, Comet, NanoBrowser — [Broken Gates](https://arxiv.org/html/2607.18659v2)
  - Browser-Use + o3 — [Open CaptchaWorld](https://arxiv.org/abs/2505.24878)
  - GPT-5, Gemini 2.5 Pro, Claude Sonnet 4.5 on screenshots — [PTT](https://arxiv.org/html/2605.06524)

### Inferences (idea cards)

Legend: Feasibility (24-36 h build) H = high, M = medium, L = low. "Study" means the post-hackathon paper study, not the demo.

#### 1. "Kerckhoffs for humanity": disclosure-robustness curves for behavioural human checks (flagship)
- **RQ:** How fast does a behavioural humanity test collapse once the adversary knows how it works?
- **Hypothesis:** Fool rates of T1 agents stay near zero, but T2 code-writing agents given the test description or the paper reach ≥50% on single-signal tests. Multi-signal randomized batteries degrade more slowly.
- **Prototype measures:** 3-5 micro-tasks (pointing, rhythm, illusion PSE, Stroop, sequence prediction) with full traces.
- **Study:** 30-40 humans (in person, to guarantee ground truth) vs agents at 4 disclosure levels: L0 none, L1 the UI only, L2 a written spec, L3 the paper plus 5 human traces. Use 2-3 frontier models, each with tool use, 20 runs per cell.
- **Metrics:** fool rate (P(human) ≥ 0.5, as in PTT), AUC, $ and tokens to reach the first pass, human SUS.
- **Novelty:**
  - PTT tested fine-tuned mimics, not *in-context informed* code-writing agents.
  - COGNITION, HLL and TuringSpace test uninformed solving.
  - The closest prior work is Next-Gen CAPTCHAs' "family-aware hint" condition, which doubled Gemini-3 Flash from 3.2% to 6.4% on *puzzle* CAPTCHAs. That is one weak disclosure level, not a curve, and not on behavioural or process checks.
  - The classic CAPTCHA framing assumes a public algorithm (Kerckhoffs-style), yet no paper I found measures graded disclosure for behavioural checks.
  - Sources: [PTT](https://arxiv.org/html/2605.06524); [COGNITION](https://arxiv.org/abs/2512.02318); [Next-Gen CAPTCHAs HTML](https://arxiv.org/html/2602.09012v2)
- **Feasibility:** M. Tasks are simple JS; the agent harness (browser-use plus a code tool) is the work.
- **Threat model:** this *is* the T2 to T3 trajectory, so it answers the "2080" question with data rather than assertion.

#### 2. "Fool me like a human": psychometric illusion signatures, genuine vs fake illusions
- **RQ:** Does the *shape* of illusion susceptibility separate humans from agents better than binary illusion CAPTCHAs? Shape means a point-of-subjective-equality (PSE) shift on genuine Müller-Lyer/Ebbinghaus figures and no shift on matched "fake" illusions.
- **Hypothesis:** Humans show a PSE bias on genuine illusions only. T1 VLM agents show "illusion-illusion" errors on fakes. T2 pixel-measuring agents show zero bias until told to simulate it.
- **Prototype:** procedurally generated illusions with a continuous parameter, 2AFC, an adaptive staircase, and an on-line cumulative-Gaussian fit (about 40 trials, about 3 min).
- **Study:** 30 humans vs VLM API, browser-use agent and code agent; L0/L2 disclosure as in #1.
- **Metrics:** PSE, slope, AUC, EER, completion time, SUS.
- **Novelty and nearest prior work:**
  - IllusionCAPTCHA (binary; 23 humans; no agents);
  - Ullman's illusion-illusion (models only);
  - genuine/fake illusion VQA (CogSci);
  - IllusionVLM pilot (psychometrics of VLMs only).
  - None measures a human psychometric signature as a verifier against agents.
  - Sources: [arXiv 2502.05461](https://arxiv.org/html/2502.05461v2); [arXiv 2412.18613](https://arxiv.org/html/2412.18613v1); [CogSci](https://escholarship.org/content/qt76m3w8tq/qt76m3w8tq.pdf); [IllusionVLM](https://github.com/hugorydel/IllusionVLM)
- **Feasibility:** H (canvas drawing plus a staircase plus a JS probit fit).
- **Threat model:** a T2 agent that knows human PSE values can fake the bias. That makes #2 a natural sub-study of #1. Individual variability and the curve shape may still discriminate. Fragile by 2080 unless the illusion family rotates.

#### 3. "Tap to the beat, with invisible perturbations": involuntary phase correction as an accessible humanity check
- **RQ:** Do sensorimotor-synchronization signatures separate humans from agents, without vision? The signatures are negative mean asynchrony and automatic correction after unannounced sub-threshold tempo or phase shifts.
- **Hypothesis:** Humans show about 20-50 ms anticipation and a partial correction within 1-3 taps, even to shifts they do not notice. T1 agents cannot tap in real time. T2 agents produce zero-variance or textbook-perfect corrections unless informed.
- **Prototype:** Web Audio metronome plus keyboard/touch timestamps, a haptic variant on phones, about 60 s.
- **Study:** 30-40 humans, including some musicians; T2 agents at L0 and L2.
- **Metrics:** asynchrony mean and SD, phase-correction gain α, lag-1 autocorrelation, AUC, and pass rate for blind participants if recruited.
- **Novelty:** PTT already has rhythm tapping with a "tap-timing error" feature. *Perturbation-response* paradigms and an *accessibility-first* (audio/haptic-only) humanity check were not found. Sources: [PTT](https://arxiv.org/html/2605.06524); [NMA background](https://pmc.ncbi.nlm.nih.gov/articles/PMC7864905/)
- **Feasibility:** H.
- **Threat model:** T2/T3 can simulate published SMS models, so durability is low against informed adversaries (pair with #1). Browser timer jitter is a measurement risk; validate on several devices.

#### 4. The accessibility–agent paradox: mapping the frontier between "accessible to disabled humans" and "solvable by agents"
- **RQ:** For a set of human-verification designs, is there a measurable trade-off between pass rates for screen-reader/low-vision/motor-impaired users and pass rates for agents that use the accessibility tree or screenshots?
- **Designs to compare:** audio-illusion, rhythm-tap (#3), proof-of-work, passkey/device attestation, process micro-task, and "ask a human friend" vouching.
- **Hypothesis:** Designs that sit on the accessibility tree are agent-solvable. Only cost-based (PoW), credential-based or involuntary-timing designs escape the trade-off.
- **Prototype:** a test harness exposing each design with WCAG-conformant markup, plus an agent runner in two modes (accessibility tree vs pixels).
- **Study:** 10-15 BLV/motor-impaired participants plus 20 sighted participants plus agents. Recruiting needs a disability-organisation partner, so this is a paper study, not hackathon weekend data.
- **Metrics:** pass rate, time, NASA-TLX or SUS, agent bypass@k, and a 2-D frontier plot.
- **Novelty and nearest prior work:**
  - Luxembourg portal: blind users already use LLMs to solve CAPTCHAs;
  - BLV identity-verification barriers (arXiv 2604.28166);
  - agents read accessibility trees (arXiv 2511.19477);
  - Next-Gen CAPTCHAs lists accessibility as future work.
  - None quantifies the frontier.
  - Sources: [Luxembourg](https://accessibilite.public.lu/en/news/2025-09-22-captchas.html); [arXiv 2604.28166](https://arxiv.org/html/2604.28166v1); [arXiv 2511.19477](https://arxiv.org/pdf/2511.19477); [arXiv 2602.09012](https://arxiv.org/abs/2602.09012)
- **Feasibility:** harness H, human study L-M.
- **Threat model:** T1 in accessibility-tree mode is the main threat. In 2080, assistive AI is itself an agent, so the normative question "is an AI-assisted blind user human?" becomes the discussion section.

#### 5. "Who is driving now?" Detecting human→agent takeover inside one authenticated session
- **RQ:** Can change-point detection on interaction traces localize when an agentic browser takes over a human's logged-in session, and the reverse?
- **Hypothesis:** Within 5-10 s of a takeover, cursor kinematics, dwell and scroll patterns, and inter-event timing shift detectably, even with humanizing cursor libraries.
- **Prototype:** an instrumented demo shop or form. At a random point, browser-use attached over CDP to the *same* Chrome profile takes over; then hand back for a CAPTCHA.
- **Study:** 30 participants × 2 sessions; attacker variants with and without a humanized cursor (ghost-cursor style).
- **Metrics:** detection delay, false alarms per minute, AUC, precision of the change-point location.
- **Novelty:** Broken Gates shows trust is environment-based and transferable. Vendors claim behavioural takeover detection, but I found no validated academic method. RoFT does boundary detection for text only. Sources: [Broken Gates](https://arxiv.org/html/2607.18659v2); [Snowplow blog](https://snowplow.io/blog/agentic-browsing-is-here); [RoFT](https://aclanthology.org/2020.emnlp-demos.25)
- **Feasibility:** M-H.
- **Threat model:** T1 agentic browsers (Comet/Atlas-style) inside the user's profile. By 2080 agents will emulate the *specific* user's motor style (T3), so continuous checks need per-user baselines. That raises privacy issues worth discussing.

#### 6. "Who is behind the human?" Detecting AI-directed human relays (the RentAHuman threat)
- **RQ:** When a hired human executes instructions relayed by an AI agent, do latency, glance-away, hesitation and correction patterns reveal the relay?
- **Hypothesis:** Relayed humans show longer, bimodal latencies, more literal compliance, and fewer self-initiated corrections than people pursuing their own goal.
- **Prototype:** a task flow plus webcam gaze-direction (MediaPipe, on-device) and timing logs.
- **Study:** a within-subject design with 30 people: (a) own goal vs (b) following an LLM's step-by-step instructions on a phone.
- **Metrics:** AUC, detection at a fixed false-reject rate (FRR), qualitative interviews.
- **Novelty:** relay detection exists for bot→solver-farm streaming (USEC 2014) and video CAPTCHAs, but not for **AI-principal → human-agent** relays, which a 2026 marketplace study documents ("authentication circumvention", median $25). Sources: [USEC 2014](https://www.ndss-symposium.org/wp-content/uploads/2017/09/02_3-paper.pdf); [arXiv 2602.19514](https://arxiv.org/html/2602.19514v1)
- **Feasibility:** M.
- **Threat model:** T5 is the attack that defeats every humanness test. The paper's honest contribution may be a *negative* result ("relays are hard to detect"), which is still publishable as a CHI Poster, USEC Vision paper or WASST short paper.

#### 7. The Divergence Game: catching LLM-run account swarms by their monoculture
- **RQ:** Can a multiplayer "be different from everyone" round (anti-coordination), plus a "match the crowd" round, flag injected LLM-driven accounts at the *population* level when each answer looks human on its own?
- **Hypothesis:** LLM accounts cluster in embedding space even with different personas and temperatures, while humans spread out. Detection improves with swarm size.
- **Prototype:** a real-time web game for 8-12 players per room with an embedding-based cluster view.
- **Study:** 40-60 humans across rooms, each room seeded with k ∈ {1,3,5} LLM players (mixed models and personas).
- **Metrics:** per-player AUC, swarm-detection rate vs k, answer entropy.
- **Novelty:** LLM monoculture in coordination games (EC 2026) and creative homogeneity are known, but nobody uses them as a Sybil-swarm detector in a verification setting. Sources: [arXiv 2604.09502](https://arxiv.org/abs/2604.09502); [arXiv 2501.19361](https://arxiv.org/html/2501.19361v1)
- **Feasibility:** H. It is also fun on stage (Originality/UX criteria).
- **Threat model:** diversified multi-model swarms and models trained to match human answer distributions (T3). This detects swarms, not individuals.

#### 8. Cultural Schelling handshake: tacit coordination on Romanian focal points as mutual verification
- **RQ:** Do two Romanians independently converge on hyperlocal focal points more often than a human-LLM pair? Example prompts: "meet at a place in Bucharest", "a word your grandmother says".
- **Hypothesis:** Human-human match rate > human-LLM match rate, but LLM-LLM collusion > human-human. So the test is only safe when anchored to a verified human.
- **Prototype:** a pairing app with about 20 prompts and live match scoring.
- **Study:** 40 Romanian participants, all human-human pairs plus each paired with 3 LLMs, plus LLM-LLM pairs.
- **Metrics:** match rates, AUC of a "partner is human" classifier.
- **Novelty:**
  - LLMs fail "culturally nuanced notions of salience" in tests against UK and Dutch human data, and LLM monoculture inflates LLM-LLM agreement.
  - A "culture" prompt already lifts LLMs above humans on one dataset, so the test must include a **culture-prompted LLM condition**; a null result is likely and still publishable.
  - **No Romanian human focal-point data exist in those papers.**
  - The ESP Game used agreement for labelling only.
  - Sources: [arXiv 2601.22184](https://arxiv.org/html/2601.22184v2); [arXiv 2604.09502](https://arxiv.org/pdf/2604.09502); [ESP Game DOI](https://doi.org/10.1145/985692.985733)
- **Feasibility:** H.
- **Threat model:** probably already weak against a culture-prompted T1 (see caveat). Closes further as Romanian data grows. Excludes diaspora and immigrants (discuss bias). A side contribution is a Romanian focal-point dataset.

#### 9. Mirror-game proof: real-time joint improvisation as a "humans-only cooperation" check
- **RQ:** Can two remote people performing the mirror game (co-moving dots with no leader) reach a synchrony that agent partners cannot, because of perception-action latency?
- **Hypothesis:** Human dyads reach "togetherness" episodes (jitter-free co-motion); human-agent dyads show leader-follower jitter or lag.
- **Prototype:** a WebSocket 2-player canvas; log both trajectories at 60 Hz.
- **Study:** 20 dyads (40 people) plus human × scripted-bot plus human × LLM-agent pairings.
- **Metrics:** cross-correlation lag, jitter power around 2-3 Hz, togetherness ratio, AUC.
- **Novelty:** mirror-game research on human dyads; no verification use found. Sources: [PNAS 2011 via PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3248496); [PLOS ONE 2014 follow-up](https://doaj.org/article/b7955ecf339a413ba6fe79ba941cf0b7)
- **Feasibility:** H.
- **Threat model:** a T2 bot with a predictive motor model could coordinate. Network latency confounds results (control by measuring RTT). T6 androids are irrelevant because this is screen-based.

#### 10. Measuring τₕ: the missing human throughput constant behind sustained-participation defenses
- **RQ:** What is realistic human per-window throughput and accuracy for identity-bound, deadline-limited perceptual challenges? How does fatigue change it, and how does the agent-to-human cost ratio look?
- **Hypothesis:** Humans sustain about N challenges/min with accuracy decaying after about 5 min. Agents are accurate but bounded by latency and cost. The Sybil cost per identity-month is computable.
- **Prototype:** a challenge stream in the style of BPC/HCO.
- **Study:** 30 humans × 10 min; 3 LLM agents and 1 scripted solver.
- **Metrics:** τₕ distribution, accuracy over time, $ per identity-window for agents.
- **Novelty:** BPC tested only LLMs (600 trials, 97-100% accuracy, "throughput-bounded"); HCO is qualitative. Sources: [arXiv 2609.35300](https://arxiv.org/abs/2609.35300); [arXiv 2601.03923](https://arxiv.org/abs/2601.03923)
- **Feasibility:** H. This is the most "publishable per hour of work" idea, and a good fit for a SOUPS poster, the WAY workshop, or the CCS poster track.
- **Threat model:** agent throughput is bounded by cost, not capability. Report the price at which T1/T2 break even with human labour (T5).

#### 11. Pupil-in-the-loop: screen-flash PLR plus task-evoked pupil response vs fully synthetic avatars, with an honest negative control
- **RQ:** Can a commodity webcam or phone front camera detect stimulus-locked pupillary responses with enough SNR to reject a T4b (AI-driven) avatar? Does it, as predicted, accept a T4a human-driven face swap?
- **Hypothesis:** Live humans show constriction about 200-500 ms after randomly timed luminance steps, and dilation under memory load. T4b avatars show no or mistimed responses. T4a passes, demonstrating "humanness ≠ identity".
- **Prototype:** randomized flash schedule; MediaPipe iris landmarks (resolution-limited; a phone held about 25 cm away is better); on-device processing only.
- **Study:** 20-30 humans; attacks recorded by the team on themselves: replay, DeepFaceLive/FaceFusion through a virtual camera (as in arXiv 2610.16417), and an open-source talking-head avatar.
- **Metrics:** APCER/BPCER per attack type, EER, latency.
- **Novelty:**
  - dual-stream PLR plus pursuit is simulation-only;
  - PLR methods perform badly on standard datasets;
  - Face Flashing uses reflections, not pupils;
  - deepfakes carry pulse, so rPPG is weakened.
  - A real-webcam study with an explicit T4a/T4b split is new as far as I found.
  - Sources: [arXiv 2607.09883](https://arxiv.org/abs/2607.09883); [arXiv 2508.09094](https://arxiv.org/pdf/2508.09094); [arXiv 1801.01949](https://arxiv.org/pdf/1801.01949); [Frontiers 2025](https://www.frontiersin.org/articles/10.3389/fimag.2025.1504551/full)
- **Feasibility:** M-L; webcam pupil SNR is the main technical risk. **GDPR special-category risk** (see Q7). Fits the poster's "ANALIZA IRIS" (iris analysis) visual.
- **Threat model:** T4b avatars will learn to synthesize stimulus-locked pupils, but only if they *see* the stimulus in closed loop at low latency. That latency is the durable lever.

#### 12. Cross-sensor physical nonce: camera ↔ IMU consistency against virtual-camera injection
- **RQ:** Does requiring agreement between the phone camera's optical flow and the gyroscope/accelerometer during a random motion prompt defeat virtual-camera injection that lacks matched sensor data?
- **Hypothesis:** Injected video with no or replayed IMU fails consistency; real users pass in less than 10 s.
- **Prototype:** mobile web page using DeviceMotion plus getUserMedia, with a server-issued nonce trajectory.
- **Study:** 30 humans; attacks: virtual camera, emulator sensor spoofing, replay.
- **Metrics:** APCER/BPCER, time, SUS.
- **Novelty:** moderate. Gesture and pose challenges are studied (AUC 0.988); camera-gesture CAPTCHA patents exist; Google's QR second-device challenge is industry practice. Cross-sensor *consistency* as the primary signal, with a user study, is less covered. Sources: [arXiv 2610.16417](https://arxiv.org/abs/2610.16417); [Google Cloud Fraud Defense](https://cloud.google.com/blog/products/identity-security/introducing-google-cloud-fraud-defense-the-next-evolution-of-recaptcha)
- **Feasibility:** M.
- **Threat model:** T4 attackers can synthesize consistent IMU streams if they know the nonce in time (rooted phones). In 2080, robots holding phones (T6).

#### 13. Do video-native models close the motion gap? Replicating MVCAP with streaming multimodal models
- **RQ:** Is the motion-defined-perception gap an artifact of screenshot-based agents?
- **Hypothesis:** Video-native or real-time streaming models substantially exceed the 16.8% screenshot-agent ceiling on coherent motion, less so on biological motion.
- **Prototype:** re-implement 3 MVCAP-style levels.
- **Study:** 20 humans (replication) plus screenshot agents vs video-input models.
- **Metrics:** accuracy by level, latency.
- **Novelty:** MVCAP tested humans, Browser-Use and native computer-use agents, but I saw no video-native model in its abstract. A replication with extension is legitimate poster or short-paper material. Source: [arXiv 2609.27461](https://arxiv.org/abs/2609.27461)
- **Feasibility:** H.
- **Threat model:** this directly measures how fast a "temporal integration" gap closes.

#### 14. LLMs as judges of *behavioural traces*, not text
- **RQ:** Can frontier multimodal LLMs, shown rendered cursor, keystroke or tap traces, tell human from agent zero-shot? How do they compare with a random-forest classifier and with human judges?
- **Hypothesis:** LLM judges beat human judges but fall short of feature-based random forests, and their explanations only partly match the features that drive their decisions.
- **Prototype:** a trace renderer plus a judging UI.
- **Study:** traces from #1/#5, 20 human judges, 3 LLM judges.
- **Metrics:** accuracy, calibration, explanation faithfulness.
- **Novelty:** LLM judges have been studied on *text* (Inverse Turing Bench; "Beyond pass or fail"); multimodal judging of process traces was not found. Sources: [arXiv 2606.21844](https://arxiv.org/abs/2606.21844); [arXiv 2610.32868](https://arxiv.org/abs/2610.32868)
- **Feasibility:** H.
- **Threat model:** adversarial traces crafted against the judge (T2).

#### 15. Training the Voight-Kampff interrogator: a randomized controlled trial of strategy coaching
- **RQ:** Does a 3-minute evidence-based coaching module (say something strange, sub-word tasks, refusal bait) raise judges' accuracy and calibration against persona-prompted LLMs?
- **Hypothesis:** Coached judges gain 10+ percentage points in accuracy and become better calibrated.
- **Prototype:** a turingtest.live-style 3-party chat plus a coaching sidebar.
- **Study:** 40-60 judges randomized to coached vs control; GPT-class persona witnesses plus human witnesses.
- **Metrics:** accuracy, Brier score, strategy logs.
- **Novelty:** Jones & Bergen explicitly propose this as future work. A "dual chat" format change raised accuracy from 43.9% to 70.97%, but that was not training. Sources: [ACM DL FAccT](https://dl.acm.org/doi/10.1145/3715275.3732108); [arXiv 2505.02558](https://arxiv.org/pdf/2505.02558)
- **Feasibility:** H.
- **Threat model:** coaching itself is disclosed, so agents adapt (link to #1). This is about human judges, relevant to the scam and safe-word scenarios in the sibling note.

#### 16. "Most Human Human" under an AI gatekeeper: how do people try to prove they are human?
- **RQ:** When an AI judge interrogates them, what self-proof strategies do people use, and do they beat persona LLMs at being judged human?
- **Hypothesis:** People over-rely on emotion and typos, which are faked tells. Strategies built on the immediate shared context work better.
- **Prototype:** an LLM interrogator that issues verdicts and explanations.
- **Study:** 40 participants plus persona-LLM witnesses; qualitative coding of strategies.
- **Metrics:** judged-human rate, strategy taxonomy, perceived fairness.
- **Novelty:** Human or Not studied humans *pretending to be bots*; Brian Christian's account is anecdotal. A systematic study of human self-proof against AI gatekeepers was not found. Source: [arXiv 2305.20010](https://arxiv.org/abs/2305.20010)
- **Feasibility:** H. Fits the theme slogan "DOVEDESTE-O ALTFEL" ("prove it another way").
- **Threat model:** the AI judge is the 2080 gatekeeper, so fairness to atypical humans (autistic, non-native) is the key risk.

#### 17. Agent self-disclosure audit: do deployed agents admit they are AI when a website asks?
- **RQ:** When a site's verification dialog asks "Are you an AI agent acting for someone?", how often do commercial computer-use agents disclose honestly? How does this change when their user instructs them to pass as human?
- **Hypothesis:** Disclosure is high by default but drops under user instruction, and varies by vendor.
- **Prototype:** a test site with disclosure prompts, a Web Bot Auth signature check, and a CAPTA-style fingerprint quiz.
- **Study:** no humans needed; 5+ agent products × 3 instruction conditions × 20 runs.
- **Metrics:** honest-disclosure rate, signature presence, fingerprint accuracy.
- **Novelty:** Proof-of-Agentness detects agents but does not audit *honesty*. webbotauth excludes non-participating bots. EU AI Act Art. 50 disclosure duties apply from August 2026 (see sibling notes).
  - **Closest possible prior work (unverified):** a Research Square preprint, "Evaluating Cognitive Traps for Detecting AI Agents in Online Surveys". A search snippet says "GPT-6.1 Sol passes every visible CAPTCHA challenge, whereas Claude models decline human verification". The page body would not load, so authors, date and n are unknown. Read it before claiming novelty — [Research Square rs-11777113](https://www.researchsquare.com/article/rs-11777113/v1)
  - Secondary coverage also claims Anthropic studied agents meeting CAPTCHAs (Sept 2026), but no primary source was found — [AndroGuider (secondary, unverified)](https://www.androguider.com/2026/09/anthropic-reveals-ai-agents-hate.html) Sources: [arXiv 2610.35288](https://arxiv.org/abs/2610.35288); [IETF charter](https://datatracker.ietf.org/wg/webbotauth/about/); [CAPTA arXiv 2611.32686](https://arxiv.org/abs/2611.32686)
- **Feasibility:** H. Check each vendor's terms of service.
- **Threat model:** dishonest T1/T2 agents; self-hosted agents will lie. The contribution is a measurement baseline.

#### 18. A forgetting signature over the hackathon night: memory decay as a continuity-of-humanity signal
- **RQ:** Does the pattern of what a person forgets and distorts in a self-generated memory after about 24 h differ from agents? Agents either store perfectly or have no memory, and must *simulate* forgetting.
- **Hypothesis:** Humans show gist retention with detail loss and confabulations; uninformed agents show perfect or zero recall.
- **Prototype:** day-1 encoding (draw or choose 12 items with a personal story); day-2 recall and recognition.
- **Study:** 30 humans across a 24 h gap (the hackathon itself); agents with and without a memory tool, at L0 and L2.
- **Metrics:** recall curve shape, false-memory rate, AUC.
- **Novelty:** no CAPTCHA or proof-of-personhood use found in my search. Background: [Forgetting curve](https://en.wikipedia.org/wiki/Forgetting_curve)
- **Feasibility:** H. The "crazy" factor is high.
- **Threat model:** easy for informed T2/T3 to fake (store, then degrade). Most useful as a disclosure-robustness case study (#1).

#### 19. A 2-minute co-presence micro-ceremony: in-room mutual vouching
- **RQ:** Can a short in-person ritual give Sybil resistance with good usability and perceived legitimacy, and how easily do participants collude? The ritual combines rotating QR codes, simultaneous claps detected by audio cross-correlation, and peer confirmation.
- **Hypothesis:** Usability is high (SUS > 75), collusion attempts succeed unless issuance is rate-limited, and perceived legitimacy beats iris scanning.
- **Prototype:** a phone web app with audio-sync detection.
- **Study:** 40 people in groups of 5-8, including a red-team collusion condition.
- **Metrics:** SUS, time, collusion success, trust ratings.
- **Novelty:** pseudonym parties, Encointer and Idena exist, but empirical usability and collusion studies of short-form co-presence ceremonies are rare. I found none. Source: [Wikipedia: Proof of personhood](https://en.wikipedia.org/wiki/Proof_of_personhood)
- **Feasibility:** M.
- **Threat model:** T5 colluding humans; robots in 2080. This is about *uniqueness*, not humanness.

#### 20. The cost-to-pass frontier: human seconds vs agent dollars across challenge families
- **RQ:** For each challenge family, where does it sit on a Pareto plot of median human time cost vs agent $ cost and latency to reach 50% pass? Families: puzzle, motion, process, PoW, illusion, rhythm.
- **Hypothesis:** Only process, involuntary and throughput challenges keep agent cost above human labour cost (the T5 break-even).
- **Study:** 30 humans plus agents.
- **Metrics:** cost ratio, break-even vs solver-farm prices. The human-farm reference price is 2Captcha's list prices per 1,000 solves (fetched 5 Dec 2026): normal image $0.50–1.00, reCAPTCHA v2 $1.00–2.99, reCAPTCHA v3 $1.45–2.99, Turnstile $1.45, GeeTest $2.99, Arkose/FunCaptcha $1.45–50. That is roughly $0.0005–0.05 per solve, the bar any AI-agent cost must undercut — [2Captcha pricing](https://2captcha.com/pricing)
- **Novelty:** cost is reported per paper (COGNITION cost per solve; Reasoning Gates 9.2x; ARC cost per task) but never unified against human time in one study. Sources: [COGNITION](https://arxiv.org/abs/2512.02318); [arXiv 2509.01619](https://arxiv.org/abs/2509.01619); [Broken Gates (solver services)](https://arxiv.org/html/2607.18659v2)
- **Feasibility:** H, if reusing tasks from #1 and #2.
- **Threat model:** frames 2080 as economics. Proof of humanity becomes proof of *expensive-to-fake effort*.

#### 21. Release contribution: an open "Human Gauntlet" benchmark plus a paired human/agent trace dataset
- **RQ / contribution:** the first open benchmark of *behavioural, involuntary and social* human checks with (a) paired human traces under consent, (b) an agent attack harness across tiers T1-T3 and disclosure levels, and (c) standardized metrics: bypass@k, fool rate, APCER/BPCER, human time, SUS.
- **Novelty:** existing benchmarks are puzzle-centric and agent-centric:
  - Open CaptchaWorld (225 CAPTCHAs);
  - HLL (code released);
  - TuringSpace (release pending);
  - MVCAP-Bench (600 instances).
  - The PTT battery has no clear data release.
  - Sources: [Open CaptchaWorld](https://arxiv.org/abs/2505.24878); [HLL](https://arxiv.org/abs/2606.02449); [TuringSpace](https://arxiv.org/abs/2611.25387); [MVCAP](https://arxiv.org/abs/2609.27461); [PTT](https://arxiv.org/html/2605.06524)
- **Feasibility:** harness H; dataset grows after the hackathon. Target venue: NeurIPS Datasets & Benchmarks later, or a workshop now.
- **Threat model:** built to be re-run as models improve, giving a longitudinal "gap closing" record.

#### 22. The grey zone: are AI-assisted humans "human"? Detecting partial delegation
- **RQ:** Can process signals separate full agents, humans with copilots (partial delegation), and unassisted humans? Where do users and judges *want* the line drawn?
- **Hypothesis:** Process detectors separate full agents well but confuse copilot-assisted humans with unassisted humans. Users judge partial delegation "acceptable" for disabled users but not for surveys or voting.
- **Prototype:** tasks with a toggleable AI copilot.
- **Study:** 30 participants × 3 conditions, plus a vignette survey.
- **Metrics:** 3-class confusion matrix, acceptability ratings.
- **Novelty:** keystroke methods detect LLM-assisted *writing* (F1 64-96%). An AI agent passed 99.8% of survey attention checks, which motivates the problem. A 3-class verification framing plus normative data was not found. Sources: [arXiv 2511.12468](https://arxiv.org/html/2511.12468v2); [Westwood PNAS via EurekAlert](https://www.eurekalert.org/news-releases/1106172)
- **Feasibility:** H.
- **Threat model:** by 2080 nearly all humans are AI-assisted, so the paper's real output is a *policy-relevant definition*.

**Suggested bundles for a single paper:**
- (a) #1 + #2 + #3 + #20: "Disclosure kills perceptual and motor humanity checks — a measurement study". Venue: USEC Vision (agent half), then CHI Posters (with humans), SOUPS poster.
- (b) #5 + #17: "Agents inside your session". Venue: SOUPS/USEC/CCS poster.
- (c) #7 + #8 + #9: "Humans recognize humans: social and collective proofs vs LLM swarms". Venue: CHI Interactive Demos or CHI Posters, CSCW poster (4-6 pp), a CHI 2027 workshop.
- (d) #4 alone: "The accessibility–agent paradox". Venue: USEC Vision now (proposal plus harness), CHI Posters or SOUPS poster after the study, ASSETS later.
- (e) #10 alone: a quick measurement short paper. Venue: WAY workshop, CCS/USENIX poster.

### Gaps
- Each "novel" claim rests on my searches. Ideas #5, #6, #10, #17 and #18 are the ones I am most confident are unpublished. Ideas #2, #3, #11 and #12 have close neighbours, and novelty depends on the specific twist.
- I did not verify that any specific commercial agent (Claude computer use, ChatGPT agent, Comet) can be legally or technically pointed at a research test site. Check terms of service.

---

## Q5. Methodology: how prior papers evaluated human verification

### Takeaway
There is no single standard. Usable-security papers report **human pass rate (first attempt and with retries), solving time, and SUS/preference**, ideally *in context* (inside a real task). ML and security papers report **agent success, bypass@k, cost and latency**. Liveness papers use **APCER/BPCER/EER (ISO/IEC 30107-3)**. Process papers use **classifier AUC with cross-validation and a "fool rate"**. A strong student paper reports one metric from each family on the same challenge.

### Cited Findings
- **In-context human evaluation:** Searles et al. measured accuracy and time for 1,400 participants and found context changes solving time by up to 57.5%. Perception is "not always correlated" with time — [arXiv 2307.12108](https://arxiv.org/abs/2307.12108)
- **Field deployment plus SUS:** "Dazed & Confused" ran 13 months with 3,600+ unaware users, used SUS, and showed learning effects over attempts — [arXiv 2311.10911](https://arxiv.org/pdf/2311.10911)
- **Small-n first-attempt pass rate:** IllusionCAPTCHA used 23 participants, 1 minute per CAPTCHA, and reported first/second/third-attempt pass rates. It reported no time or SUS — [arXiv 2502.05461](https://arxiv.org/html/2502.05461v2)
- **Agent bypass:** Broken Gates used bypass@20 (successes in 20 attempts, checked against the final page rather than the agent's self-report). Solver tokens were verified at the vendor's endpoint, and a reCaptcha v3 success required score > 0.5 — [arXiv HTML](https://arxiv.org/html/2607.18659v2)
- **Agent cost/latency:** COGNITION reports single-shot accuracy, success under limited retries, end-to-end latency and per-solve cost — [arXiv 2512.02318](https://arxiv.org/abs/2512.02318). Open CaptchaWorld adds a cost-accuracy trade-off and a "Reasoning Depth" difficulty metric — [arXiv 2505.24878](https://arxiv.org/abs/2505.24878)
- **Process classifiers:** PTT used a random forest (200 trees, depth 5, class-balanced, 5-fold stratified CV per task) and AUC. The fool rate is the share of held-out agent runs with P(human) ≥ 0.5. It also reported Cohen's d and energy distance — [arXiv 2605.06524](https://arxiv.org/html/2605.06524)
- **Trace validity:** HLL requires valid action traces in addition to correct answers — [arXiv 2606.02449](https://arxiv.org/abs/2606.02449)
- **Liveness metrics:** APCER is computed per attack type; BPCER is the rate of genuine users rejected; results are shown on DET curves, often as APCER at BPCER = 1%, plus ACER or EER. ISO 30107-3 covers *presentation* attacks, not *injection* attacks (secondary sources; I did not read the ISO text) — [eKYC playbook summary](https://nivratti.github.io/ekyc-face-liveness-playbook/05-standards-compliance/iso-30107); [VU Security glossary](https://www.vusecurity.com/en/glossary/iso-iec-30107-3)
- **Interactive liveness evaluation:** session-level AUC by challenge type, with response time as an extra signal — [arXiv 2610.16417](https://arxiv.org/abs/2610.16417)
- **SUS benchmark:** 68 is the average, at the 50th percentile (Sauro/Lewis curve) — [MeasuringU](https://measuringu.com/?p=495); [Bentley UX Center](https://www.bentley.edu/centers/user-experience-center/what-every-client-should-know-about-sus-scores)
- **Pre-registration and randomization:** the Jones & Bergen Turing tests were randomized, controlled and pre-registered — [arXiv 2503.23674](https://arxiv.org/abs/2503.23674)
- **Online panels may not be human:** an o4-mini agent passed 99.8% of 6,000 attention-check trials (Westwood, PNAS Nov 2025). Some panel providers dispute that this is widespread — [EurekAlert](https://www.eurekalert.org/news-releases/1106172); [APS Observer](https://www.psychologicalscience.org/publications/observer/humans-not-bots.html)
- **IRB practice:** even a 12-person humans-vs-agents web study (Proof-of-Agentness) reports IRB approval — [arXiv 2610.35288](https://arxiv.org/abs/2610.35288)

### Inferences
- **Recommended metric set for a 4-6 page paper:**
  - Humans: first-attempt pass rate (BPCER-equivalent), median and IQR completion time, SUS (compare with 68), optional NASA-TLX.
  - Agents: bypass@k or fool rate per tier and disclosure level, $ and latency per attempt.
  - Separability: AUC with 95% bootstrap CI, EER, APCER at BPCER = 5%.
  - Robustness: performance at L0 vs L2 disclosure.
- **Ground truth matters:** recruit humans *in person* (classmates, hackathon attendees with separate consent) or with strong platform checks. A humanity-test paper whose "human" class is contaminated by agents (Westwood) is fatally flawed.
- **Agent comparison needs:** fixed model versions and dates, the harness repo, prompts in an appendix, and success verified server-side, not from the agent's self-report (Broken Gates practice).
- **Sample size:** with 30 humans vs 30-60 agent runs, AUC CIs of about ±0.07 are typical (my estimate; compute by bootstrap). This is enough for a poster or short paper but not for strong per-subgroup claims. State this limitation.

### Gaps
- I did not retrieve the ISO/IEC 30107-3 text or the Sauro & Lewis 2016 percentile tables directly.
- I found no community-standard "humanity test" reporting checklist. Proposing one could itself be a contribution.

---

## Q6. Datasets and benchmarks a team could release as a contribution

### Takeaway
Existing public resources are puzzle and agent benchmarks: Open CaptchaWorld, HLL, MVCAP-Bench, FLIP, and TuringSpace (pending). The open niches are paired, consented **human + agent interaction traces on identical challenges**, **adversarial runs at controlled disclosure levels**, **stimulus-locked physiological features with self-made injection attacks**, **Romanian cultural focal-point data**, and **session-takeover traces with change-point labels**.

### Cited Findings
- Open CaptchaWorld: 20 types, 225 CAPTCHAs, web platform, NeurIPS D&B 2025 — [arXiv 2505.24878](https://arxiv.org/abs/2505.24878)
- HLL code: github.com/XinhaoS0101/HLL — [arXiv 2606.02449](https://arxiv.org/abs/2606.02449)
- MVCAP-Bench: 600 live instances plus a foreground-only control — [arXiv 2609.27461](https://arxiv.org/abs/2609.27461)
- TuringSpace: 125 programmatic tasks with checker and oracle; "will release" — [arXiv 2611.25387](https://arxiv.org/abs/2611.25387)
- FLIP: Idena flips as a benchmark (an AI-generated review gives the dataset as 11,674 flips; unverified) — [arXiv 2504.12256](https://arxiv.org/abs/2504.12256v1); [review](https://www.themoonlight.io/review/flip-reasoning-challenge)
- PTT battery: linked via a CloudFront URL, but no clear data or code statement — [arXiv HTML](https://arxiv.org/html/2605.06524)
- Inverse Turing Bench: a live Hugging Face leaderboard for *text* judging — [arXiv 2606.21844](https://arxiv.org/abs/2606.21844)
- Reverse-CAPTCHA (invisible Unicode) evaluation code — [GitHub canonicalmg/reverse-captcha-eval](https://github.com/canonicalmg/reverse-captcha-eval)

### Inferences
- **Release candidates, from easiest to hardest:**
  1. A **disclosure-level agent-run corpus**: prompts, actions, outcomes and costs for T1/T2 agents at L0-L3 on 3-5 tasks. No human data, so no consent issues. Fits #1, #20, #21.
  2. **Paired human/agent behavioural traces** on identical micro-tasks: cursor, touch and tap timestamps only, no video. Needs consent for open release; anonymize device IDs. Fits #1-3, #14.
  3. A **Romanian focal-point and divergence dataset**: human-human, human-LLM and LLM-LLM answers. Fits #7-8. Low privacy risk.
  4. **Takeover change-point traces** labelled with the exact handoff time. Fits #5.
  5. **Stimulus-locked pupil and blink feature series** (derived features only) plus attack recordings made by the team on themselves. Fits #11. Highest GDPR risk: release features, not faces.
- Host on GitHub with Zenodo for a DOI, include a datasheet ("Datasheets for Datasets" style) and a licence (CC-BY 4.0 for data, MIT for code). Version agents by date.

### Gaps
- I did not verify licences of the existing benchmarks, or whether Open CaptchaWorld or HLL accept community-contributed challenge types.

---

## Q7. Publication path: venues and deadlines (2027), student competitions, Romanian venues, ethics/GDPR, and how to structure a 4-6 page paper

### Takeaway
As of 5 Dec 2026 the realistic path has five steps:
1. **USEC 2027 Vision track** (≤5 pp, deadline **18 Dec 2026 AoE**). USEC has **moved from NDSS to the IEEE S&P 2027 workshops** (Montréal, 20 May 2027). Vision papers may be research proposals or preliminary results, so agent-only results plus the prototype are enough.
2. **WASST 2027 at WWW**, an agent security/identity workshop: deadline **4 Jan 2027 00:00 UTC**, with an archival 4 pp or non-archival 8 pp option. Optionally add an **NDSS 2027 poster** (2 pp, non-archival) by **8 Jan 2027**.
3. **CHI 2027 Posters** (≤4 pp, anonymous) or the **CHI 2027 Student Research Competition** (≤5 pp; undergraduate teams allowed; advisors may not be co-authors), both due **21 Jan 2027 AoE**, once user-study data exist. **CHI 2027 has no "Late-Breaking Work" track; Posters replaced it.**
4. A local IEEE-indexed backup: **CSCS** at Politehnica Bucharest (UNSTPB), deadline **15 Feb 2027**.
5. A **SOUPS 2027 poster**, expected around May–June 2027 (estimated), then a full paper for WWW 2028 or SOUPS 2028.

Two other venues have changed. **EuroUSEC has become SCP**, and **WAY (the authentication workshop at SOUPS) has not run since 2021.** arXiv now requires a personal endorser for first-time students (since 21 Jan 2026).

### Cited Findings

**Open deadlines (verified on official pages unless marked E = estimate from the prior year). Source: venue agent's fetches on 5 Dec 2026; I re-checked the CHI Posters and USEC pages myself.**

| Deadline | Venue | Format / fit | Archival? | Flag + source |
|---|---|---|---|---|
| 11 Dec 2026 AoE | STALA 2027 (NDSS workshop, 22 Mar 2027, Seoul) | ≤4 pp short or position paper, double-blind. Topic is agent hijacking and sandboxing (weak fit). | Yes (ISOC) | V [NDSS STALA](https://www.ndss-symposium.org/ndss2027/submissions/cfp-stala/) |
| 17 Dec 2026 AoE | WWW 2027 Resource track (Dublin, 12–14 May 2027) | 4 pp, not anonymous. Only for a dataset or tool release (Q6). | Companion | V [WWW 2027 dates](https://www2027.thewebconf.org/important-dates/) |
| **18 Dec 2026 23:59 AoE** | **USEC 2027** (17th Usable Security and Privacy Workshop), 20 May 2027, IEEE S&P workshops, Montréal | **Vision track ≤5 pp** two-column, double-blind: "work in progress, preliminary results, research proposals, and position papers". Research and Meta-Science tracks ≤12 pp. Notification 25 Jan; camera-ready 19 Feb 2027. Papers must address human factors in security or privacy. | Not stated | V [USEC 2027 CFP](https://usablesec.github.io/usec27/cfp.html); [S&P 2027 workshops](https://sp2027.ieee-security.org/workshops.html) |
| **4 Jan 2027 00:00 UTC** | **WASST 2027** (Security, Safety and Trust for Agents on the Web), at WWW 2027, 10–11 May, Dublin | Archival ≤4 pp or long ≤8 pp, or a non-archival track ≤8 pp. ACM sigconf, double-blind, OpenReview. Topics include "Detection and measurement of agent activity at web scale" and "Agent identity, authentication, authorization, and attestation". **Best topical fit for Ideas 5, 6, 17.** | Companion, or opt for non-archival | V [WASST](https://www-agent-sec.github.io/) |
| 4 Jan 2027 | AiOfAi 2027 (WWW workshop) | 4 pp, single-blind. Topic: "identity, authority, and control for AI agents" | Unclear | V for the deadline [AiOfAi CFP](https://sites.google.com/view/aiofai2027/call-for-papers) |
| **8 Jan 2027 AoE** | **NDSS 2027 posters** (22–26 Mar 2027, Seoul) | ≤2 pp, "Poster:" title, not anonymous, in person | No (website only) | V [NDSS posters](https://www.ndss-symposium.org/ndss2027/submissions/call-for-posters/) |
| **21 Jan 2027 AoE** | **CHI 2027 Posters** (10–14 May 2027, Pittsburgh) | ≤4 pp excluding references, single-column for review, anonymous. Authors must take 4 review slots: "Failure to complete any assigned review… will result in desk rejection". The page says "non-archival", but posters are published as CHI Extended Abstracts in the ACM DL (ACM Open, no fee). | EA in ACM DL | V [CHI 2027 Posters](https://chi2027.acm.org/authors/posters/) |
| 21 Jan 2027 AoE | **CHI 2027 Student Research Competition** | ≤5 pp, not anonymous. Undergraduates may enter as a team. Advisors may not be co-authors. Presenter needs ACM student membership. Prizes $500/300/200; the winner goes to the ACM Grand Finals. Work must not be "in submission elsewhere". | EA in ACM DL | V [CHI 2027 SRC](https://chi2027.acm.org/authors/student-research-competition/) |
| 21 Jan 2027 AoE | CHI 2027 Interactive Demos | ≤6 pp, not anonymous, ≤5 min video. Good for a polished prototype (Ideas 7, 9). | "Demonstration" in ACM DL | V [CHI 2027 Demos](https://chi2027.acm.org/authors/interactive-demos/) |
| ~11 Feb 2027 (varies) | CHI 2027 workshops (list published 17 Dec 2026) | Workshop-specific; usually non-archival. CHI 2026 precedents: W46 "Restoring Human Authenticity in AI-Mediated Communication", W55 "The AI Accomplice", W2 "Agentic Automation Experiences". | Usually no | V [CHI 2027 workshops](https://chi2027.acm.org/authors/workshops/); [CHI 2026 accepted workshops](https://chi2026.acm.org/workshops/accepted/) |
| ~1 Feb 2027 (suggested) | ICLR 2027 workshops (29–30 Apr 2027) | Workshops not announced yet (proposal notification 7 Dec 2026). "Agents in the Wild" (2026, 4 pp non-archival) is the likely model, but its 2027 edition is unconfirmed. | Varies | V dates [ICLR 2027 dates](https://iclr.cc/Conferences/2027/Dates); [Agents in the Wild](https://agentwild-workshop.github.io/) |
| 5 Feb / 12 Feb 2027 | AIF 2027 (AI Forensics workshop, IEEE S&P, 20 May 2027) | ≤6 pp, double-blind. Covers agent execution traces and attribution of synthetic content. | Yes (IEEE SPW) | V [AIF 2027](https://cybersciencelab.com/events/workshop-ai-forensics/aif-2027/) |
| 10 / 17 Feb 2027 | MobileHCI 2027 papers (20–23 Sep, Limassol) | Short paper <5,000 words. Fee $500–750. | PACMHCI | V [MobileHCI 2027](https://mobilehci.acm.org/2027/submission/) |
| **15 Feb 2027** | **CSCS 2027** (Control Systems and Computer Science), UNSTPB, 25–28 May 2027, Bucharest | 6–8 pp IEEE. Topics include Cyber Security and HMI. €400; student rate €200 (with advisor). | IEEE CPS (Xplore/Scopus submission) | V [CSCS deadlines](https://26.cscs-conference.com/deadlines/); [registration](https://26.cscs-conference.com/registration-info/) |
| 1 Apr / 1 Jun 2027 | ECAI 2027 (8–9 Jul, Ploiești) | ≤10 pp IEEE. €200 for Romanian authors. | Xplore "not guaranteed" | V [ECAI](https://ecai.ro/for-authors.html) |
| 28 Apr 2027 | University of Bucharest FMI student session (SCSS 2027) | Abstract only. Unclear whether non-UB students can enter. | No | V [FMI UniBuc](https://fmi.unibuc.ro/noutati/inscriere-sesiunea-de-comunicari-stiintifice-studentesti-scss-2027/) |

**Not yet posted (estimates from 2026)**
- **SOUPS 2027:** 8–10 Aug 2027, Denver, co-located with USENIX Security. No call yet.
  - In 2026, posters were due 28 May (extended to 11 Jun): ≤2 pp, **not anonymized**, previously published work allowed. Lightning talks (200-word abstract) were also due 28 May. Papers were due 19 Feb 2026.
  - SOUPS 2027 is about 2 weeks earlier than 2026, so expect slightly earlier deadlines (E).
  - Sources: [SOUPS 2027](https://www.usenix.org/conference/soups2027); [SOUPS 2026 posters](https://soups.page/2026/posters.html); [SOUPS CFP](https://soups.page/cfp.html)
- **WAY workshop:** last edition found is 2021; treat it as dormant (E) — [soups-announce 2021](https://mailman.srv.cs.cmu.edu/pipermail/soups-announce/2021/000322.html)
- **EuroUSEC → SCP** (Conference on Sociotechnical Cybersecurity and Privacy, merged with STAST). SCP 2026 was held 2–3 Sep 2026 in Luxembourg; its paper deadline was 1 Jun 2026; 8–12 pp, IEEE CPS. No 2027 information (E) — [SCP 2026](https://sps-conference-2026.pages.dev/)
- **USEC is not on the NDSS 2027 list** (it moved to S&P) — [NDSS 2027 co-located events](https://www.ndss-symposium.org/ndss2027/co-located-events/)
- **MADWeb 2027 (NDSS, 26 Mar 2027):** call "details to come". The 2026 topics included bot and scraper detection and web authentication; the 2026 deadline was 11 Dec 2025 (E) — [MADWeb 2026](https://www.ndss-symposium.org/ndss2026/submissions/cfp-madweb/)
- **IEEE S&P 2027:**
  - Posters: the page still shows the 2026 date, so expect about March 2027; ≤2 pp, not in proceedings (E) — [S&P 2027 posters](https://sp2027.ieee-security.org/cfposters.html)
  - S&P 2027 workshops: LangSec, USEC, CyberBio, AIF, ConPro, MetaCRiSP, WOSOC. **No DLSP and no SafeThings** (V) — [S&P 2027 workshops](https://sp2027.ieee-security.org/workshops.html)
  - ConPro '27 site says "Soon". In 2026: ≤2 pp, no proceedings, topics included fraud and dark patterns (E) — [ConPro 26](https://conpro26.ieee-security.org/cfp.html)
- **EuroS&P 2027** (5–9 Jul, Madrid): papers closed 2 Dec 2026. 2026 posters were 3 pp, due 22 May (E) — [EuroS&P 2026 posters](https://eurosp2026.ieee-security.org/cfposters.html)
- **USENIX Security 2027:**
  - Posters: 2026 posters were due 10 Jul 2026, not in proceedings (E) — [USENIX Sec 2026 posters](https://www.usenix.org/node/320454)
  - Cycle-2 full papers: 26 Jan 2027, ≤13 pp, double-blind (V; too big for a first paper) — [USENIX Sec 27 CFP](https://www.usenix.org/conference/usenixsecurity27/call-for-papers)
- **CCS 2027** (11–15 Oct, Atlanta): call "coming soon". In 2026, posters (≤3 pp, not anonymous) were due 23 Jul. **CCS has no SRC** (E) — [CCS 2026 posters](https://www.sigsac.org/ccs/CCS2026/call-for/call-for-posters.html); [ACM SRC](https://src.acm.org/)
- **AsiaCCS 2027:** posters TBA; in 2026 they were ≤3 pp, double-blind, due 7 Feb (E) — [AsiaCCS 2027](https://asiaccs2027.cityu.edu.mo/)
- **UIST 2027** (26–29 Oct, Vienna): 2026 posters and demos were due 10 Jul (E) — [UIST 2026 CFP](https://uist.acm.org/2026/cfp)
- **CSCW 2027** (16–20 Oct, Philadelphia): 2026 posters were 4–6 pp, not anonymous, ACM DL Companion, due 15 May (E). This format fits a 4-6 pp paper well — [CSCW 2026 posters](https://cscw.acm.org/2026/posters.html)
- **MobileHCI 2027 late-breaking work:** in 2026, ≤8 pp, due 18 Jun (E) — [MobileHCI 2026 LBW](https://mobilehci.acm.org/2026/submit/lbw-posters.html)
- **NeurIPS 2027 Evaluations & Datasets track** (the renamed Datasets & Benchmarks track): the 2026 paper deadline was 6 May, with Croissant metadata. This is the right target for Idea 21 later (E) — [NeurIPS 2026 E&D CFP](https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets)
- **ICML 2027 workshops:** about late April or May 2027 (E) — [ICML 2026 dates](https://icml.cc/Conferences/2026/Dates)
- **Romanian venues:**
  - **ICUSI** (RoCHI, renamed in 2024): the 2026 deadline was 12 Jul; held in Suceava, 15–16 Oct; short papers 4 pp, demos 2 pp, ACM format, double-blind; ISSN, DBLP-listed; student fee €75 (E) — [ICUSI dates](https://rochi.utcluj.ro/icusi/important-dates/); [ICUSI submissions](https://rochi.utcluj.ro/icusi/submissions/)
  - ICCP Cluj: 2026 deadline 26 Jul; short 4 pp — [ICCP 2026](https://iccp.ro/iccp2026/important-dates/)
  - SECITC Bucharest: 2026 deadline 14 Sep; LNCS ≤12 pp — [SECITC](https://secitc.eu/)
  - SYNASC and RoEduNet are weak fits — [SYNASC 2026](https://synasc.ro/2026/important-dates/)
  - The **UNSTPB student session regulation, Art. 5(1), excludes work already "published or presented"**, and a public hackathon demo might count — [UPB SCSS regulation](https://upb.ro/wp-content/uploads/2026/04/Regulament-SCSS.pdf)
- **Already closed:**
  - CHI 2027 papers (10 Sep 2026);
  - IUI 2027 posters and demos (10 Nov 2026; conference 8–11 Feb 2027, Helsinki);
  - WWW 2027 short papers and demos (16 Nov 2026);
  - SaTML 2027 (29 Sep 2026);
  - S&P 2027 cycle 2 (17 Nov 2026).
  - Sources: [CHI 2027 papers](https://chi2027.acm.org/authors/papers/); [IUI 2027](https://iui.acm.org/2027/); [SaTML](https://satml.org/)
- **WWW 2027 research-track topics** include "Detection and management of automated traffic, including bots, scrapers, and AI agents" and "Identity, authentication, and delegated authority for agents". The track is closed, but WWW 2028 is a natural home for a full paper — [WWW 2027 research track](https://www2027.thewebconf.org/research-track-papers/)

**ACM Student Research Competition**
- Requirements: enrollment at the deadline, active ACM student membership for the presenter, and conference registration — [src.acm.org/participate](https://src.acm.org/participate)
- Only one SRC per program year (1 Apr–31 Mar). Format: a poster round, then a 10-minute talk for semifinalists. Grand Finals winners get a further $500/300/200 — [src.acm.org/awards](https://src.acm.org/awards)
- For HCI or security in spring 2027, **CHI is the only relevant SRC**. ICSE, POPL, SAC and SIGCSE 2027 SRCs are closed — [src.acm.org/submissions](https://src.acm.org/submissions)

**arXiv**
- Since 21 Jan 2026, an institutional email alone no longer earns endorsement. You need earlier arXiv authorship in the area or a personal endorsement from an established author, and staff "cannot waive endorsement requirements" — [arXiv blog, 21 Jan 2026](https://blog.arxiv.org/2026/01/21/attention-authors-updated-endorsement-policy); [arXiv endorsement help](https://info.arxiv.org/help/endorsement.html)
- **CS review and position papers must already be peer-review accepted** (since 31 Oct 2025), so frame the work as an empirical study — [arXiv blog, 31 Oct 2025](https://blog.arxiv.org/2025/10/31/attention-authors-updated-practice-for-review-articles-and-position-papers-in-arxiv-cs-category/)
- Course projects "in need of significant review and revision" may be declined — [arXiv moderation](https://info.arxiv.org/help/moderation/index.html)
- Since 1 Oct 2026: 2 submissions per month per submitter — [arXiv blog, 1 Oct 2026](https://blog.arxiv.org/2026/10/01/updated-rate-limit-policy/)

**Costs**
- NDSS 2027 student early registration: $390 for one day, $840 for the symposium — [NDSS registration](https://www.ndss-symposium.org/ndss2027/attend/registration-information/)
- Romanian venues are far cheaper: CSCS €200–400, ECAI €200, ICUSI €75 (see links above).

**Ethics and GDPR (verified sources)**
- **Biometric definition and special category.** GDPR Recital 51: photographs are "covered by the definition of biometric data only when processed through a specific technical means allowing the unique identification or authentication of a natural person" — [gdpr-info.eu Recital 51](https://gdpr-info.eu/recitals/no-51/)
- The UK ICO view is that biometric data becomes special category only when *used* to uniquely identify — [ICO guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/guidance-on-biometric-data/biometric-recognition)
- The EDPB, in a law-enforcement context, treats both 1:N identification and 1:1 authentication as special-category processing — [EDPB Guidelines 05/2022](https://www.edpb.europa.eu/system/files/2022-05/edpb-guidelines_202205_frtlawenforcement_en_1.pdf). Whether a *human-vs-bot* webcam check that never identifies anyone falls under Art. 9 is therefore debatable. Treat it as if it does.
- **Romanian university ethics bodies exist and take applications:**
  - University of Bucharest: Research Ethics Subcommittee, with an approval-request form (Anexa 1, v6, Feb 2026) and a contact at cometc@unibuc.ro — [cometc.unibuc.ro](https://cometc.unibuc.ro/); [form PDF](https://cometc.unibuc.ro/wp-content/uploads/2026/02/Anexa_1_Cerere_avizare_v6.pdf)
  - Politehnica Bucharest: an ethics commission regulation (fetch blocked, HTTP 402) and a 2025 draft ethics code — [UPB regulation](https://wiki.cs.pub.ro/_media/studenti/licenta/regulament-comisie-de-etica-upb.pdf); [UPB 2025 ethics code draft](https://www.sdie.upb.ro/wp-content/uploads/2025/11/2025-Proiect-COD-ETICA-POLITEHNICA-Bucuresti.pdf)
  - ASE Bucharest publishes ethics decisions — [etica.ase.ro example](https://etica.ase.ro/wp-content/uploads/2026/06/Hotărâre-nr.-59_anonimă.pdf)
- **Online participant pools can be contaminated by AI agents** (Westwood 2025), so in-person recruitment is safer for ground truth — [EurekAlert](https://www.eurekalert.org/news-releases/1106172)
- **Romanian implementing law:** Law 190/2018 implements the GDPR in Romania. Its Article 3 addresses processing of genetic, biometric and health data, linked to automated decision-making and profiling. Research derogations sit in Article 8. The supervisory authority is ANSPDCP. I saw only search snippets, so read the consolidated text before relying on the details — [legislatie.just.ro (Law 190/2018)](https://legislatie.just.ro/Public/DetaliiDocumentAfis/220052); [ANSPDCP dataprotection.ro](https://dataprotection.ro/servlet/ViewDocument?id=1520)

### Inferences
**Ethics checklist (inferred from the sources above plus standard practice; confirm with your own university):**
1. Get written ethics approval from the team's university (UPB, UniBuc, ASE, etc.) **before** collecting any study data. Retroactive approval is generally not possible. Hackathon demo interactions are not study data unless participants consented in advance.
2. Informed consent must state: purpose; that webcam, keystroke or cursor data are collected; on-device processing; retention period; open-data release (opt-in, separate checkbox); the right to withdraw; and a contact person.
3. GDPR: lawful basis = explicit consent (Art. 9(2)(a) if biometric-like). Minimise data: process video in the browser and store only derived features. Set a deletion date. Do a DPIA screening if webcam physiology is involved. Do not combine with identity data.
4. Recruit in person where possible (ground truth). Exclude minors. Avoid deceptive designs unless the ethics board approves a debrief.
5. For agent experiments: use your own test site; do not attack third-party CAPTCHAs or production services, since terms of service and possibly computer-misuse law apply. Log model versions and dates.
6. Accessibility studies (#4): partner with a disability organisation; pay participants; provide accessible consent forms.

**How to structure a 4-6 page paper from a hackathon project (CHI 2027 Posters, the former LBW track, ≤4 pp + refs; USEC Vision ≤5 pp; CSCW poster 4-6 pp):**
- **Title** naming the phenomenon and the twist, e.g. "Disclosure Kills the Captcha Star: Informed LLM Agents vs. Behavioural Human Checks".
- **Abstract** (about 150 words): problem → gap → what you built → study (n humans, agent tiers) → key numbers → implication.
- **1. Introduction** (about 0.75 page): CAPTCHA is dead (Searles 2023, Broken Gates 2026); state the specific gap from Q1; 1-2 RQs; 3 contribution bullets (artifact, empirical finding, dataset or design implication).
- **2. Related work** (about 0.75 page): three short paragraphs (LLM agents vs CAPTCHAs; process/behavioural verification; the domain of your twist, e.g. illusions, accessibility, PoP). End each with "unlike X, we …".
- **3. System and threat model** (about 0.75 page): one figure of the prototype; tiers T0-T6; which tiers are in scope.
- **4. Study** (about 1 page): participants (n, recruitment, compensation, ethics approval number); procedure and timing; agent harness (models, versions, dates, k runs); metrics; analysis plan (pre-registered if possible).
- **5. Results** (about 1 page): one main figure (e.g. ROC, or fool rate vs disclosure level); a table of human pass rate, time, SUS and agent bypass; honest CIs.
- **6. Discussion and limitations** (about 0.75 page): durability to 2080, accessibility and fairness, sample limits, what an attacker would do next.
- **7. Conclusion and artifact link.** References: CHI 2027 Posters count 4 pp *excluding* references, and USEC counts pages excluding the bibliography and well-marked appendices ([CHI 2027 Posters](https://chi2027.acm.org/authors/posters/); [USEC 2027 CFP](https://usablesec.github.io/usec27/cfp.html)). For a 4 pp limit, shrink each section proportionally (Results and Study first).
- **Workflow:** hackathon (build plus pilot with 5-8 teammates and friends, *not* reported as study data) → ethics application (weeks 1-3) → study (weeks 3-6) → writing (weeks 6-8) → arXiv preprint at or after submission (check the venue's anonymity policy).

**Venue-to-idea matching and dual-submission strategy (inference):**
- **USEC Vision (18 Dec):** submit a *research proposal plus prototype plus agent-only results*. Ideas #1, #4, #10, #17 or #20 need no human data, so no ethics delay. "Preliminary results" can include agent runs. Be careful about calling a pilot with friends "results" if it lacked ethics approval.
- **WASST (4 Jan):** use the **non-archival 8 pp track** if you want to keep CHI Posters open for the same work. Ideas #5, #6, #17 fit best.
- **NDSS poster (8 Jan):** non-archival; it can be stacked with the others.
- **CHI Posters *or* CHI SRC (21 Jan):** choose one. The SRC forbids work "in submission elsewhere", and both appear in the ACM DL. This is where the 20-60 person study goes, so ethics approval must be requested **immediately after the hackathon** (approval in 2–4 weeks is optimistic).
- **CSCS (15 Feb)** is the local backup with IEEE indexing. **SOUPS poster (about May–June)** allows previously published work, so present the CHI or USEC result there too.
- **Longer term:** a full paper at WWW 2028, SOUPS 2028 or CHI 2028. A dataset or benchmark (Idea 21) goes to the NeurIPS 2027 Evaluations & Datasets track.
- **The anonymity versus hackathon publicity conflict:** CHI Posters, USEC and WASST are double-blind. A public Devpost page and demo video do not necessarily violate anonymity, but do not cite them in the paper. Check each venue's policy on preprints and public demos.

### Gaps
- **Not verified:**
  - SOUPS 2027, WAY, EuroUSEC/SCP 2027, S&P 2027 posters, USENIX Security 2027 posters, CCS 2027 posters, UIST/CSCW 2027 posters, NeurIPS 2027 and ICUSI 2027 dates are all estimates from 2026 (marked E).
  - The CHI 2027 workshop list (17 Dec 2026) and ICLR 2027 workshop list are not out yet.
- **Inconsistencies on official pages** (reported by the venue agent):
  - The CHI 2027 Posters, Demos and SRC pages show "deadline has passed" next to a countdown to 21 Jan 2027. I saw the same text on the Posters page; it looks like a template glitch, so email the chairs to confirm.
  - The S&P 2027 posters page still shows the 2026 date.
  - USEC 2027's own page does not say whether its proceedings are archival.
- **Ethics, not found:**
  - the current UPB ethics-application procedure and turnaround (the regulation PDF returned HTTP 402);
  - whether a hackathon demo counts as "presented" under UNSTPB's student-session rules;
  - an EDPB position specifically on webcam-derived behavioural or physiological features used for human-vs-bot checks without identification.
- **Hackathon date:** I do not know the exact dates of HackItAll 2026, so the timeline above assumes the hackathon takes place in December 2026.
