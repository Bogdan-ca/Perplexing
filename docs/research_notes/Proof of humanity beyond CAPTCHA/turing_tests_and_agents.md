# Turing Tests, Reverse Turing Tests and Telling Humans from Autonomous AI Agents (state as of 5 Dec 2026)

Scope: (a) empirical evidence on whether humans and AI judges can tell humans from AI (chat, text, voice, faces, images); (b) interrogation strategies that work; (c) game formats; (d) the agent era: Know-Your-Agent, agent authentication, reverse CAPTCHAs, prompt-injection traps, LLM fingerprinting. Each question ends with hackathon angles (under Inferences). Dates are given on everything. Items before 2026 are marked with their year.

---

## Q1. Jones & Bergen (UCSD / Stony Brook) Turing-test studies 2023-2026: setup, numbers, strategies, follow-ups

### Takeaway
In a pre-registered three-party Turing test, GPT-4.5 with a "young, introverted, internet-slang" persona prompt was picked as the human 73% of the time, more often than the real humans. The paper appeared in PNAS in May 2026, and a 15-minute replication with GPT-5 still passed (59%). The persona prompt drives the result: the same models without it scored only 36-38%. Most judges made small talk, which barely works. The rare strategies that did work were saying something strange and attempting jailbreaks.

### Cited Findings
**Main study (arXiv March 2025, PNAS May 2026)**
- Title and status: "Large Language Models Pass the Turing Test", Cameron R. Jones and Benjamin K. Bergen, arXiv:2503.23674, submitted 31 Mar 2025. It was published as "Large language models pass a standard three-party Turing test", PNAS 123(21), e2524472123 (2026). — [arXiv](https://arxiv.org/abs/2503.23674); [PNAS](https://www.pnas.org/doi/10.1073/pnas.2524472123)
- Publication date conflict: one source gives 19 May 2026 and the Stony Brook record gives 26 May 2026. — [SciLove summary](https://www.scilove.app/article/10.1073/pnas.2524472123); [Stony Brook ResearchConnect](https://researchconnect.stonybrook.edu/en/publications/large-language-models-pass-a-standard-three-party-turing-test/)
- Design: two randomized, controlled, pre-registered studies on independent populations. Each interrogator held simultaneous 5-minute text chats with one human and one AI, then picked which was human. — [arXiv abstract](https://arxiv.org/abs/2503.23674)
- Samples: 126 UCSD undergraduates (445 games, mean age 20.9) and 158 Prolific participants (576 games, mean age 39.1), for 1,023 games in total. Games had a median of 8 messages and lasted a median of 4.2 minutes. — [arXiv HTML](https://arxiv.org/html/2503.23674v1)
- Win rates (share of games where the AI was judged human). These are from Table 1; the Results text differs slightly for some rows. — [arXiv HTML](https://arxiv.org/html/2503.23674v1)

| AI witness | Overall | UCSD | Prolific |
|---|---|---|---|
| GPT-4.5-PERSONA | 73% | 69% | 76% |
| LLaMa-3.1-405B-PERSONA | 56% | 45% | 65% |
| GPT-4.5-NO-PERSONA | 36% | 28% | 42% |
| LLaMa-NO-PERSONA | 38% | 26% | 47% |
| ELIZA | 23% | 18% | 27% |
| GPT-4o-NO-PERSONA | 21% | 17% | 25% |

- Significance: GPT-4.5-PERSONA was above chance in both studies (p < 0.001). LLaMa-PERSONA was above chance only on Prolific (UCSD p = 0.83). PERSONA beat NO-PERSONA overall (p < 0.001). — [arXiv HTML](https://arxiv.org/html/2503.23674v1)
- The persona prompt described a young person who is relatively introverted, into internet culture, and uses slang. — [arXiv HTML](https://arxiv.org/html/2503.23674v1)
- Interrogator strategies (share of games): small talk 61%, probing social or emotional qualities 50%, asking directly whether the witness is human 19%, situational awareness 13%, knowledge and reasoning 12%. — [arXiv HTML](https://arxiv.org/html/2503.23674v1)
- What worked: "saying something strange" and jailbreak attempts were the most accurate strategies, but judges rarely used them. Asking about the weather or human experiences was the least effective. — [arXiv HTML](https://arxiv.org/html/2503.23674v1)
- Reasons judges gave: linguistic style 27% and interactional dynamics 23%; many cited gut feeling. The most accurate reasons were about how the witness handled questions and about lack of knowledge, i.e., the human was the one who did not know things. — [arXiv HTML](https://arxiv.org/html/2503.23674v1)
- Predictors of accuracy: on Prolific, women were less accurate than men (p = 0.02); accuracy rose with more trials (p = 0.03); higher estimates of AI intelligence went with lower accuracy (p = 0.03). Neither study found effects of age, LLM knowledge, or chatbot-use frequency. — [arXiv HTML](https://arxiv.org/html/2503.23674v1)

**15-minute replication (reported with the 2026 PNAS paper)**
- 205 new Prolific participants and 15-minute chats. Pass rates were GPT-5 (persona) 59%, LLaMa-3.1-405B (persona) 56%, ELIZA 17%. — [PsyPost, 21 May 2026](https://www.psypost.org/modern-ai-is-often-judged-to-be-more-human-than-actual-humans-in-turing-test-experiments/); [turingtest.live/about](https://turingtest.live/about/)
- Judges leaned toward "human" when they saw minor typos, apparent lack of knowledge on a topic, or direct, non-formal replies. — [PsyPost](https://www.psypost.org/modern-ai-is-often-judged-to-be-more-human-than-actual-humans-in-turing-test-experiments/)
- Quotes. Bergen: "Increasingly, it's measuring humanlikeness." Jones: "The Turing test is a game about lying for the models" and "It's relatively easy to prompt these models to be indistinguishable from humans." — [PsyPost](https://www.psypost.org/modern-ai-is-often-judged-to-be-more-human-than-actual-humans-in-turing-test-experiments/)
- Jones is now an Assistant Professor of Psychology at Stony Brook, where he directs the CLIC lab. turingtest.live is run jointly by Stony Brook and UCSD. — [camrobjones.com](https://camrobjones.com/); [turingtest.live/about](https://turingtest.live/about/)

**Earlier studies in the series**
- 2023 (NAACL 2024), "Does GPT-4 pass the Turing test?": a public online two-party test. The best GPT-4 prompt passed 49.7% of games, against ELIZA 22%, GPT-3.5 20% and humans 66%. — [ACL Anthology](https://aclanthology.org/2024.naacl-long.290); [arXiv 2310.20216](https://arxiv.org/html/2310.20216v2)
- 2024, "People cannot distinguish GPT-4 from a human in a Turing test" (randomized two-player study): GPT-4 was judged human 54%, ELIZA 22%, humans 67%. A later version added a GPT-4o replication at 77% against 71% for humans (undergraduates). — [arXiv 2405.08007](https://arxiv.org/abs/2405.08007v1)

### Inferences
- The persona prompt is the decisive variable: the same GPT-4.5 drops from 73% to 36% without it. A demo can show "humanness" as a prompt-engineering artifact by toggling the persona live.
- These tests now measure social and stylistic humanlikeness, not intelligence. Knowledge questions backfire because the AI knows too much. The best tell is the human not knowing things.
- Small talk is the default strategy and the weakest. A product that coaches interrogators toward strange, off-distribution prompts and jailbreak-style probes should raise accuracy, which can be tested within the app itself.

#### Hackathon angles
- **Live three-party test on stage:** audience members interrogate a human volunteer and a persona-prompted LLM at the same time, then vote. Show the 73% / 36% persona toggle as the reveal.
- **"Interrogator coach":** a side panel suggests evidence-backed moves (say something strange, jailbreak-style probes, "what don't you know?", sub-word tasks) and tracks which move led to a correct verdict. The app then produces its own strategy statistics, which counts as a research tool for the Impact criterion.
- **Twist for originality:** score interrogators, not witnesses ("most discerning human"). Interrogators also get a calibration score, since self-rated accuracy only partly tracked real accuracy.

### Gaps
- The verified sources did not give exact percentages for the "strange" and "jailbreak" strategies.
- I found no 2026 Jones & Bergen study with expert judges or a voice/video format. PsyPost lists both only as future work.

---

## Q2. AI21 "Human or Not?" (2023), the Loebner Prize, Eugene Goostman, and Brian Christian's "The Most Human Human"

### Takeaway
AI21's 2023 "Human or Not?" game (1.5M+ users and 10M+ guesses in its first month) found people right 68% of the time overall but only 60% when the partner was a bot. Players' favourite tells (typos, politeness, current events) were often wrong. The Loebner Prize (1991 to about 2019) and the 2014 "Eugene Goostman" claim show how much persona and framing inflate "passes". That lesson still holds for 2025-26 LLMs.

### Cited Findings
**Human or Not? (AI21 Labs, 2023)**
- Paper: "Human or Not? A Gamified Approach to the Turing Test", Jannai, Meron, Lenz, Levine, Shoham, arXiv:2305.20010 (31 May 2023). — [arXiv](https://arxiv.org/abs/2305.20010)
- Scale: over 1.5 million unique users and over 10 million conversations or guesses in the first month. Sessions were anonymous 2-minute chats. — [arXiv HTML](https://arxiv.org/html/2305.20010)
- Accuracy: 68% overall, 60% when the partner was a bot, 73% when the partner was human. — [arXiv HTML](https://arxiv.org/html/2305.20010)
- Bot design: Jurassic-2, GPT-4 and Cohere backbones. Each bot had a persona (name, age, job, location, traits; one claimed to be a time-traveler). Bots received real-time local news, weather and tweets. Some were prompted to make deliberate typos, use slang and skip capitalization. They had artificial typing delays, sometimes "left" when offended, and were limited to 100-character messages. — [arXiv HTML](https://arxiv.org/html/2305.20010)
- Tells that misled players:
  - Typos: in 26k conversations that mentioned spelling, players caught bots only 54.7% of the time, below the 60% baseline.
  - Politeness: players who were overly polite identified humans 80.9% of the time but bots only 52.2% (270k conversations).
  - Current events: social-media-trend topics gave 79.7% on humans but only 55.4% on bots.
  — [arXiv HTML](https://arxiv.org/html/2305.20010)
- Tells that helped somewhat: rude or vulgar probing (humans 76.2%, bots 63.6%, 470k conversations); asking for things AI refuses (humans 74.8%, bots 64.9%, 32k conversations); geopolitical questions (68%); switching language; sub-word tasks such as spelling words backwards. No numbers were given for the last two. — [arXiv HTML](https://arxiv.org/html/2305.20010)
- Humans pretending to be bots wrote "As an AI language model", used perfect spelling, and feigned ignorance of slang. Partners still judged them human 75.3% of the time. — [arXiv HTML](https://arxiv.org/html/2305.20010)

**Loebner Prize (1991 to about 2019)**
- Hugh Loebner started it in 1990: $100,000 and a gold medal for the first bot to pass an extended Turing test, plus a smaller annual prize for the most human-seeming entry. The first competition (1991) was won by Joseph Weintraub (Thinking Software). Marvin Minsky called it a publicity stunt. From 2014 it was run by AISB at Bletchley Park. It was reported defunct as of 2020 (BBC). — [Wikipedia: Loebner Prize](https://en.wikipedia.org/wiki/Loebner_Prize)
- Stuart Shieber's critique of the restricted early format: "Lessons from a Restricted Turing Test" (1994). — [Shieber](https://www.eecs.harvard.edu/shieber/Biblio/Papers/loebner-rev-html/loebner-rev-html.html)
- Brian Christian was a human confederate at the 2009 Loebner Prize and wrote about it in *The Most Human Human* (2011). The book is about trying to win the "most human human" award given to the confederate judged most human. — [Wikipedia: Loebner Prize](https://en.wikipedia.org/wiki/Loebner_Prize)

**Eugene Goostman (June 2014, a separate event from the Loebner Prize)**
- Organized by the University of Reading at the Royal Society, London, 6-7 June 2014. A chatbot posing as a 13-year-old Ukrainian boy convinced 33% of judges and was declared the "first pass". — [University of Reading press release](https://archive.reading.ac.uk/news-events/2014/June/pr583836.html)
- Critics: the child/non-native persona excuses errors; the 30% bar was Turing's prediction, not a pass criterion; the judge count was unclear. — [The Register](https://www.theregister.com/2014/06/09/software_passes_turing_test/); [Leeds Beckett](https://www.leedsbeckett.ac.uk/blogs/expert-opinion/2014/06/jury-still-out-on-whether-eugene-goostman-passed-the-turing-test/)

### Inferences
- From Goostman (2014) to GPT-4.5-PERSONA (2025), the persona is the trick: making the witness someone whose imperfections are expected. A 2080-themed test has to resist persona framing.
- The folk tells people rely on (typos, slang, politeness, current events) are exactly what bots are prompted to fake, so they now push accuracy below baseline. Teaching people which tells are dead is itself an educational product.
- The Human or Not data hints at moves that still work: hostile or "refusal-bait" requests, sub-word tasks, and language switching. These exploit how models were trained, not how humans write.

#### Hackathon angles
- **"Dead Tells" trainer:** a mini-game that tests a player's intuitions (a typo means human?) against the 2023 statistics, then shows which tells failed. Cheap to build and clearly educational.
- **Most Human Human mode:** borrowing Christian's framing, humans compete to be judged human by an AI judge and a human jury. This flips the usual question to "can you prove yourself?", which fits the theme slogan "DOVEDESTE-O ALTFEL" ("prove it another way").
- **Persona-resistance:** run the same AI with and without a "13-year-old non-native speaker" persona to show how judges' leniency is exploited.

### Gaps
- No per-country accuracy breakdown appears in the Human or Not paper (checked the HTML version).
- A claim of "more than 15 million conversations" over the game's lifetime appears only in secondary search summaries. I could not verify it against an AI21 primary source.
- No primary source confirmed the exact final Loebner competition year (2019 is commonly cited) or why it ended.

---

## Q3. Inverted and displaced Turing tests and machine interrogators: how well do AI judges detect AI?

### Takeaway
When judges only read transcripts, both humans and LLMs do worse than live interrogators: GPT-4 managed 36.4%, displaced humans 48.6%, interactive judges 64.8% (2024). Newer AI judges are improving: GPT-5 extracts more source information than GPT-4, and on the 2026 Inverse Turing Bench Claude Opus 4.6 reaches 77.9% and GPT-5.5 75.9%. A plain statistical detector (GPTZero) still beat both at 89.4%. Persona prompting fools semantic LLM judges, and interactivity matters.

### Cited Findings
- **Rathi, Taylor, Bergen & Jones, "GPT-4 is judged more human than humans in displaced and inverted Turing tests"** (arXiv July 2024; GenAIDetect workshop at COLING 2025). Judges read transcripts from the 2023 interactive test. — [arXiv HTML](https://arxiv.org/html/2407.08853v1); [ACL Anthology](https://aclanthology.org/2025.genaidetect-1.7)
  - Accuracy: interactive interrogators 64.8%; GPT-3.5 judge 31.4%; GPT-4 judge 36.4% (58% with in-context learning); displaced humans 48.6%.
  - The best GPT-4 witness was judged human by 50.9% of interactive interrogators, by the GPT-4 judge 70.9% and by displaced humans 78%. All three judge types rated it human more often than real humans.
  - Cues: "unnatural responses" was the main reason for AI verdicts; "plausible responses and an informal tone" for human verdicts. After in-context learning, GPT-4 said it shifted toward inconsistency, humor, emotional nuance, idioms and cultural details.
- **"Beyond pass or fail: an information-processing account of the Turing Test"** (Zhao, Pansardi, Strachan, ..., Graziano, Panzeri, Becchio; arXiv:2610.32868, 23 Oct 2026). Humans and AIs served as symmetric interrogators, with more than 3,800 human interrogators across two series, testing GPT-4 and GPT-5. — [arXiv](https://arxiv.org/abs/2610.32868)
  - As AI responses became more humanlike from GPT-4 to GPT-5, human interrogators found it harder to extract source information.
  - GPT-5 interrogators read out source-discriminating information more accurately than GPT-4 interrogators.
  - GPT-5's stated explanations only partly matched the features that actually drove its judgments. Humans showed modest "readout" alignment but higher "meta-readout" alignment.
- **Inverse Turing Bench** (Hager, Rathi, Hasan, Jones; arXiv:2606.21844, June 2026, rev. Sept 2026). Paired dialogues, one human-human and one human-AI; the judge must find the human-only dialogue. — [arXiv](https://arxiv.org/abs/2606.21844)
  - Scores: GPTZero 89.41%, Claude Opus 4.6 77.92%, GPT-5.5 75.94%.
  - Conclusions: statistical detectors have "semantic blind spots", and LLM judges are vulnerable to persona prompting. A live leaderboard is on Hugging Face.
- **Computational Turing Test** (Pagan, Törnberg, Bail, Hannák, Barrie; arXiv:2511.04195, Nov 2025). Nine open-weight LLMs and five calibration strategies on X, Bluesky and Reddit text. — [arXiv](https://arxiv.org/abs/2511.04195)
  - LLM text stays clearly distinguishable, especially in affective tone and emotional expression.
  - Instruction-tuned models are less humanlike than their base models, and scaling does not help.
  - Optimizing for humanlikeness trades off against semantic fidelity.
- **Speech-to-speech Turing test** (Li et al., arXiv:2602.24080, ICLR 2026). 9 S2S systems, 28 participants, 2,968 human judgments. — [arXiv](https://arxiv.org/abs/2602.24080); [ICLR 2026 listing](https://mlanthology.org/iclr/2026/li2026iclr-human/)
  - No evaluated S2S system passed. The bottleneck was paralinguistics, emotional expressivity and persona, not semantic understanding.
  - Off-the-shelf AI models are unreliable judges.
  - Per a search snippet of the v3 HTML (not on the abstract page), the authors' interpretable AI judge reached 96.05% accuracy, beating humans and off-the-shelf models. — [arXiv HTML v3](https://arxiv.org/html/2602.24080v3)
- **RogueAI** (Candussio et al., arXiv:2606.13310, June 2026). One human questions two LLM agents, one of them "licensed to deceive". The pilot had 467 sessions started, 415 completed and 1,876 turns, in Italian. Humans picked the deceiver 56.6% of the time; a simple heuristic based on the deceiver's linguistic signature (differential helpfulness, brevity, hedging) got 75.6%. — [arXiv](https://arxiv.org/abs/2606.13310)
- **DoppelBot** (EMNLP 2026; arXiv:2608.30948) also ran an LLM-judge benchmark on its games. The abstract gives no numbers. — [arXiv](https://arxiv.org/abs/2608.30948)

### Inferences
- Interactivity is worth roughly 15-30 points of accuracy (64.8% interactive against 36-49% displaced in the 2024 study). An AI "Voight-Kampff" should interrogate live, not just classify pasted text.
- Statistical features plus semantic LLM reasoning plus interaction metadata (timing, edits) is the defensible design: each alone has known blind spots (Inverse Turing Bench, RogueAI heuristic, CTT affect gap).
- AI judges' self-explanations are only partly faithful (Beyond pass or fail). A judge that shows its reasoning must still be checked against what actually drives its decisions. That is a good presentation point about "explainable verdicts".
- Emotional expressivity and affect are the most persistent gap in both text and speech, which fits the poster's "RASPUNS EMPATIC: ?" ("empathic response: ?") label.

#### Hackathon angles
- **AI Voight-Kampff with transparent reasoning:** an LLM interrogator questions the user live. It combines (1) a statistical detector score, (2) LLM semantic judgment, (3) keystroke and latency features, and (4) an affect and paralinguistics probe, then shows a per-signal breakdown. Show it fooled by a persona prompt, then hardened.
- **Judge tournament:** humans and several LLM judges compete on the same transcripts, with a leaderboard modeled on Inverse Turing Bench. The setup extends into a research platform.
- **Empathy probe:** questions designed to elicit affect, scored on the dimensions CTT found most distinguishable. This ties directly to the poster's empathic-response motif.

### Gaps
- Numeric accuracy for GPT-5 and GPT-4 judges in arXiv:2610.32868 was not available (the HTML returned 404; the abstract gives only qualitative results).
- Human-baseline accuracy on Inverse Turing Bench is not stated in the abstract.

---

## Q4. Human accuracy at detecting AI text, voice, faces and images

### Takeaway
On faces, voices and photos, untrained people are at or near chance. AI faces were rated more trustworthy than real ones (2022), and white AI faces were judged human more often than real faces (2023). Feedback training helps only modestly: 48.2% rose to 59.0% on faces. The exception is text: heavy LLM users are excellent detectors, with a 5-person majority vote misclassifying 1 of 300 articles (ACL 2025).

### Cited Findings
**Faces**
- Nightingale & Farid, "AI-synthesized faces are indistinguishable from real faces and more trustworthy", PNAS 119(8), 2022; StyleGAN2 faces. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8872790)
  - Experiment 1: 315 participants and 128 faces each; accuracy 48.2%.
  - Experiment 2: 219 participants with training and trial feedback; accuracy 59.0%.
  - Experiment 3: 223 participants; trustworthiness on a 1-7 scale was 4.82 for synthetic faces against 4.48 for real ones (+7.7%, d = 0.49).
  - The authors recommend robust watermarks and reconsidering open release of generation code.
- Miller et al., "AI hyperrealism", Psychological Science, 2023. White AI faces were judged human more often than real white faces; the effect did not appear for non-white faces. — [BPS Research Digest](https://bps.org.uk/research-digest/ai-faces-seem-realer-real); [ANU repository](https://openresearch-repository.anu.edu.au/items/9f3aa103-8567-43aa-ad01-2290f140a2fc)
  - Experiment 1 had N = 124; Experiment 2 had N = 610.
  - The 5 faces most often judged human were all AI. The worst detectors had the poorest insight into their own ability.
  - Participants relied on misleading cues (eyes, wrinkles, image quality, memorability, familiarity). Attractiveness actually pointed to AI, and nobody used symmetry. A classifier using 14 facial attributes separated AI from human faces accurately.
- A Lancaster follow-up with newer diffusion-model faces (Journal of Vision) again found AI faces rated more trustworthy than real faces. — [Lancaster University](https://www.lancaster.ac.uk/sci-tech/about-us/news/ai-faces-trusted-more-than-faces-of-real-people-warn-researchers)

**Images**
- Microsoft AI for Good Lab "Real or Not" quiz (arXiv:2507.18640, July 2025): over 12,500 participants made about 287,000 image judgments. Overall accuracy was 62% and 63% on AI images alone. Reported by category: AI images of people 65%, nature and cities about 59%. — [arXiv HTML](https://arxiv.org/html/2507.18640v1); [PC Gamer](https://pcgamer.com/software/ai/microsoft-study-suggests-folks-cant-tell-the-difference-between-real-and-ai-generated-images-about-62-percent-of-the-time-can-you-do-any-better)

**Voice**
- Barrington, Cooper & Farid, "People are poorly equipped to detect AI-powered voice clones" (Scientific Reports 15, 11004, 2025). An AI clone was perceived as the same speaker as the real person about 80% of the time, and voices were correctly identified as AI only about 60% of the time. — [arXiv](https://arxiv.org/abs/2410.03791v2)
- QMUL (Lavan et al., PLOS ONE, Oct 2025), "Voice clones sound realistic but not (yet) hyperrealistic". Clones can sound as realistic as human voices, though there was no hyperrealism effect. AI voices were rated more dominant and some more trustworthy. — [QMUL news](https://www.qmul.ac.uk/news/latest-news/2025/science-and-engineering/se/ai-generated-voices-now-indistinguishable-from-real-human-voices.html)

**Text**
- Russell, Karpinska & Iyyer, "People who frequently use ChatGPT for writing tasks are accurate and robust detectors of AI-generated text" (ACL 2025). 300 non-fiction articles from GPT-4o, Claude-3.5-Sonnet and o1-Pro. — [arXiv](https://arxiv.org/abs/2501.15654); [ACL Anthology](https://aclanthology.org/2025.acl-long.267)
  - A majority of 5 "expert" annotators misclassified only 1 of 300, beating most commercial detectors even against paraphrasing and humanizers.
  - Non-users performed poorly and were overconfident.
- RoFT (Real or Fake Text; Dugan et al.). A boundary-detection game: find where human-written text turns into machine text. — [EMNLP 2020 demo](https://aclanthology.org/2020.emnlp-demos.25); [AAAI 2023 paper arXiv:2212.12672](https://arxiv.org/abs/2212.12672v1); [Penn Engineering](https://www.engineering.upenn.edu/stories/real-or-fake-text-we-can-learn-to-spot-the-difference/)
  - The study collected 21,646 annotations from 241 participants (Sept-Oct 2021). Players beat chance, skill varied widely, and players improved with incentives and guidance. The pool was UPenn AI-course students.
- Which Face Is Real (Jevin West and Carl Bergstrom, University of Washington, "Calling Bullshit" project): a two-photo forced choice using StyleGAN fakes against FFHQ real faces. — [whichfaceisreal.com](https://www.whichfaceisreal.com/)

**Personal-identity imitation (the hardest Turing test)**
- "Who are you? The Personal Imitation Game" (arXiv:2611.24888, Nov 2026). An LLM trained on 10 years of one author's communications was compared with the author's friends and with the author. — [arXiv](https://arxiv.org/abs/2611.24888)
  - Interrogators picked the system over the friends in 7 of 10 rounds and the author over the system in 13 of 20. Neither rate is distinguishable from chance at this sample size.
  - Cues interrogators used: stylometry, personality and biographical facts.
- "Individual Turing Test" (arXiv:2603.01289, Mar 2026). More than 10 years of a volunteer's messages. Current methods fail with acquaintances but do "substantially better" with strangers. Fine-tuning captures style; RAG and memory capture opinions. — [arXiv](https://arxiv.org/abs/2603.01289)

### Inferences
- In every perceptual modality, unaided human judgment is no longer a usable verification signal. Training gives single-digit to roughly 11-point gains. Heavy LLM use is the one demonstrated route to strong text detection.
- Overconfidence is common: bad detectors don't know they are bad. A game that reveals calibration is valuable in its own right.
- Shared private context (acquaintances against strangers) is the remaining human advantage, though clones trained on personal data are closing it.

#### Hackathon angles
- **Calibration mirror:** a quick multi-modal quiz (face, voice, text, chat) that records confidence and shows a Dunning-Kruger-style calibration curve at the end. It is easy to build and makes a strong presentation.
- **"Ask your friend" protocol:** challenges built from shared memories and group context, which play on the acquaintance advantage. Show it beating a clone trained on public data but struggling against a personal-data clone, so the arms race becomes visible.
- Avoid a plain "real or fake face" quiz. It already exists (Which Face Is Real, Microsoft Real or Not) and adds little originality.

### Gaps
- Exact Miller et al. 2023 percentages (AI faces judged human against real faces) were not in the fetched sources.
- Large 2026 studies of human accuracy on AI *video* (as opposed to images) did not come up in this pass.

---

## Q5. "Process" Turing tests and continuous verification: verifying how something is produced, over time

### Takeaway
Process beats output. On a 30-task cognitive battery (2026), process features (sequential dependencies, error patterns, learning curves, cursor dynamics) separate humans from frontier agents at AUC 0.88, while output metrics alone get 0.55 on output-matched tasks. Off-the-shelf agents fooled the classifier 0-7.6% of the time. Process-level fine-tuning reached 66% on trained features but collapsed to about 20% on new tasks, so randomized, rotating batteries are the robust design.

### Cited Findings
- **Rmus, Hardy, Griffiths & Agrawal, "Process Matters more than Output for Distinguishing Humans from Machines"** (Process Turing Test; arXiv:2605.06524, May 2026, v3 Sept 2026). — [arXiv](https://arxiv.org/abs/2605.06524); [HTML](https://arxiv.org/html/2605.06524)
  - Battery: 30 cognitive tasks (two CAPTCHA variants counted as separate tasks): attentional blink, biological motion, Classic CAPTCHA, Cross-Tile CAPTCHA, change detection, Corsi, delay discounting, digit span, Fitts, Iowa Gambling, line bisection, mental rotation, multiple-object tracking, Mouselab-MDP, Navon, N-back, numerosity, Posner, target pursuit, rhythm tapping, information sampling, sequence prediction, slingshot, Stroop, task switching, temporal reproduction, tower physics, ultimatum game, visual search, visual working memory, WCST.
  - Process features: win-stay/lose-shift, stickiness, switch costs, post-error slowing, learning slopes, transposition and intrusion errors, serial-position effects, perseveration, click precision, cursor smoothness, mouse hovers, tap-timing error.
  - Participants: 97 humans retained (100 recruited on Prolific), against 150 agent runs (GPT-5, Gemini 2.5 Pro, Claude Sonnet 4.5; 50 each).
  - Random-forest AUC: process features 0.88 on output-matched tasks and 0.87 on unmatched; output-only 0.55 on matched and 0.80 on unmatched.
  - Fool rates for off-the-shelf agents: Claude Sonnet 4.5 0%, GPT-5 7.6%, Gemini 2.5 Pro 0%. Centaur (70B, fine-tuned on 10.7M human decisions) reached 44%.
  - Fine-tuned mimics: process-level SFT reached 66% on observed features, 39% on held-out features and 20% cross-task. Action-level SFT reached 42%, 34% and 17%.
  - The authors recommend dynamic red-teaming with automatically generated tasks, because fixed batteries can be targeted.
- **Human Challenge Oracle** (Maleki, Sainz, Legarda; arXiv:2601.03923, Jan 2026). Proposes continuous, rate-limited verification: short real-time challenges, cryptographically bound to an identity, that use perception, attention and interactive reasoning. The paper claims the cost of keeping *s* identities active grows linearly with *s* in every time window. Its only evaluation is qualitative: humans solve challenges in seconds; automated systems struggle under strict time limits. — [arXiv](https://arxiv.org/abs/2601.03923)
- **HLL: "Can Agents Cross Humanity's Last Line of Verification?"** (arXiv:2606.02449, June 2026). Interactive CAPTCHA benchmark with "trace-conditioned validation": a correct answer reached through an invalid action trace fails. Tested 8 frontier multimodal agents. Performance drops further when valid traces are required. Code: [github.com/XinhaoS0101/HLL](https://github.com/XinhaoS0101/HLL). — [arXiv](https://arxiv.org/abs/2606.02449)
- **Writing-process (keystroke) verification:**
  - Keystroke logs separate transcribed (copied) essays from authentically composed ones. — [EDM 2024 short paper](https://educationaldatamining.org/EDM2024/proceedings/2024.EDM-short-papers.47/index.html)
  - "Keystroke Dynamics Against Academic Dishonesty in the Age of LLMs" (2024). — [arXiv 2406.15335](https://arxiv.org/html/2406.15335v1)
  - Detecting LLM-assisted writing from keystroke dynamics plus text: F1 64-96% on unseen writers and text, covering both verbatim-typed and paraphrased AI text. — [arXiv 2511.12468](https://arxiv.org/html/2511.12468v2)
  - Bucknell reports that text-only methods (detectors, an LLM, human reviewers) did little better than guessing in its experiments. — [Bucknell news](https://www.bucknell.edu/news/bucknell-research-uses-typing-patterns-detect-ai-assisted-academic-dishonesty)
  - A frequently quoted "99% accuracy" figure for keystroke-based transcription detection comes from a secondary summary and is unverified.

### Inferences
- The Process Turing Test result is the strongest scientific anchor for a hackathon "new CAPTCHA". It explains why the signal would still hold in 2080: mimicry training does not transfer across tasks, so randomizing tasks per session keeps agents playing catch-up.
- Continuous, identity-bound, time-limited challenges (HCO) fix the "verify once, then hand the session to a bot" weakness. That speaks directly to the theme's 2080 framing.
- The caveat for presenting: AUC 0.88 is per task. Combining several micro-tasks should raise it, but that combined figure is an inference, not something the paper reports.

#### Hackathon angles
- **"Proces, nu raspuns" (Process, not answer) widget:** a 20-30 second session with 3 tasks drawn at random from a pool (Fitts-style pointing, Stroop, rhythm tapping, sequence prediction, change detection). Log cursor and timing traces, then run a small random-forest or logistic classifier. The live demo: a computer-use agent (Claude, Operator or Browser Use) attempts it on stage and is flagged. Shipped as a drop-in JS SDK, it covers the Impact criterion.
- **Continuous mode:** re-challenge at random intervals during a session, with a cost-per-identity meter that visualizes HCO's linear Sybil cost.
- **Writing-replay proof:** a text box that records the composition process and outputs a "human-made" certificate with a replay. Show that pasting LLM text, or typing it out from a second screen, produces a different trace.

### Gaps
- The Process Turing Test paper does not name a single most discriminative feature, and it does not report multi-task combined AUC.
- No quantitative HCO evaluation numbers were found.

---

## Q6. Agent identity in 2025-2026: Know Your Agent, Web Bot Auth, card-network agent tokens, AP2, OpenAI and Anthropic signing, MCP auth, Skyfire, World AgentKit

### Takeaway
By late 2026 the industry question has shifted from "human or bot?" to "which agent, run by whom, acting for which verified human, with what mandate?". Three layers are emerging:
- **Agent identity:** HTTP Message Signatures through the IETF Web Bot Auth WG, a working-group draft since autumn 2026. ChatGPT agent signs its requests.
- **Human-behind-agent delegation:** Skyfire's KYAPay JWT (human, platform and agent claims); World AgentKit (World ID delegated to agents).
- **Payment mandates:** Visa TAP (Oct 2025), Mastercard Agent Pay and Verifiable Intent, Google AP2 (Sept 2025, donated to FIDO in Apr 2026).

In Sept 2026, Ant International, Visa and Mastercard announced a "Know Your Agent" interoperability framework.

### Cited Findings
**Web Bot Auth (IETF and Cloudflare)**
- The IETF webbotauth WG lists draft-ietf-webbotauth-httpsig-protocol-01, "HTTP Message Signatures for automated traffic", dated 2026-10-29, as its WG document. — [IETF datatracker WG page](https://datatracker.ietf.org/wg/webbotauth/)
  - Related individual drafts include anonymous Web Bot Auth (Rescorla), a registry (Meunier), signed agent metadata (Vilgalys), hosted directories, capacity management, collection attestation, and verification outcome (-03, 2026-12-04).
  - draft-meunier-web-bot-auth-architecture-05 has been replaced by the WG protocol draft.
- Mechanics: each request is signed with a key held by the bot's provider. A Signature-Agent header points to a JWKS key directory served at a well-known URI. — [draft-meunier architecture](https://datatracker.ietf.org/doc/html/draft-meunier-web-bot-auth-architecture); [WG draft -00](https://datatracker.ietf.org/doc/html/draft-ietf-webbotauth-httpsig-protocol-00)
  - Authors: Thibault Meunier (Cloudflare) and Sandor Major (Google).
  - A secondary summary says the draft recommends signatures expire within 24 hours and excludes authorization, delegation and intent. — [WorkOS explainer](https://workos.com/blog/web-bot-auth-identify-ai-agents)
- Cloudflare's "signed agents" category (2025) extends its verified-bots program to user-directed agents that sign with Web Bot Auth. The first cohort was ChatGPT agent, Block's Goose, Browserbase and Anchor Browser. — [Cloudflare blog: signed agents](https://blog.cloudflare.com/signed-agents/); [Cloudflare blog: Web Bot Auth](https://blog.cloudflare.com/web-bot-auth); [Cloudflare docs: signed agents](https://developers.cloudflare.com/bots/concepts/bot/signed-agents)
- From 1 July 2026, Cloudflare marks the verified-bot against signed-agent distinction with a BotBase metadata field (Direct against Intermediary access). — [Cloudflare docs: verified bots](https://developers.cloudflare.com/bots/concepts/bot/verified-bots/)
- OpenAI: ChatGPT's cloud browser signs outbound HTTP requests with Web Bot Auth so sites can verify they come from ChatGPT. Cloudflare Radar lists "ChatGPT agent" as verified. — [OpenAI Help](https://help.openai.com/articles/11845367); [Cloudflare Radar](https://radar.cloudflare.com/bots/directory/chatgpt-agent)
- Anthropic: I found no Anthropic-specific announcement of Web Bot Auth signing for Claude agents (see Gaps).

**Payments: card networks, AP2 and KYA**
- **Visa Trusted Agent Protocol (TAP),** 14 Oct 2025, built with Cloudflare. Agent-specific cryptographic signatures carry agent intent, consumer recognition and optional payment data. Published on the Visa Developer Center and GitHub, with alignment to IETF, OpenID Foundation and EMVCo. Feedback partners included Adyen, Coinbase, Microsoft, Shopify and Stripe. — [Visa press release](https://usa.visa.com/about-visa/newsroom/press-releases.releaseId.21716.html); [Cloudflare press release](https://www.cloudflare.com/press/press-releases/2025/cloudflare-collaborates-with-leading-payments-companies-to-secure-and-enable-agentic-commerce/)
- **Mastercard:**
  - Agent Pay (29 Apr 2025): Agentic Tokens built on its tokenization; agents must be registered and verified; consumers control what the agent may buy. — [Mastercard press release](https://www.mastercard.com/global/en/news-and-trends/press/2025/april/mastercard-unveils-agent-pay-pioneering-agentic-payments-technology-to-power-commerce-in-the-age-of-ai.html)
  - Sept 2025: work with the FIDO Alliance on a verifiable credential confirming amount, merchant and product. — [Mastercard Sept 2025](https://www.mastercard.com/us/en/news-and-trends/press/2025/september/mastercard-unveils-new-tools-and-collaborations-to-power-smarter.html)
  - Agent Pay for Machines (10 June 2026): "every agent is credentialed, and with Verifiable Intent, can be recognized and transact with trust across ecosystems". — [Mastercard June 2026](https://www.mastercard.com/us/en/news-and-trends/press/2026/june/mastercard-launches-agent-pay-for-machines.html)
- **Google AP2 (Agent Payments Protocol):**
  - Announced 16 Sept 2025. It uses cryptographically signed "mandates" carried as verifiable credentials: an Intent Mandate (rules such as price caps), a Cart Mandate (final approval, which the agent can create itself in human-not-present flows if the intent conditions are met) and a Payment Mandate (tells networks an agent executed the order). — [Google Cloud blog](https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol/); [TechCrunch](https://techcrunch.com/2025/09/16/google-launches-new-protocol-for-agent-driven-purchases)
  - Donated to the FIDO Alliance on 28 Apr 2026 together with Mastercard's Verifiable Intent. FIDO formed a Payments TWG (chaired by Mastercard and Visa members) and an Agentic Authentication TWG. — [FIDO Alliance](https://fidoalliance.org/google-donates-agent-payments-protocol-to-fido-alliance/); [Google blog](https://blog.google/products-and-platforms/platforms/google-pay/agent-payments-protocol-fido-alliance/); [Business Wire](https://www.businesswire.com/news/home/20260427506015/en/FIDO-Alliance-to-Develop-Standards-for-Trusted-AI-Agent-Interactions)
  - Date conflict: one secondary source says AP2 was "first introduced in January 2026 alongside the Universal Commerce Protocol". The primary Google and TechCrunch sources date it to Sept 2025. — [PYMNTS](https://www.pymnts.com/artificial-intelligence-2/2026/google-and-mastercard-contribute-agentic-commerce-standards-to-fido-alliance/)
- **Know Your Agent (KYA) interoperability (9-10 Sept 2026):** Ant International, Mastercard and Visa announced a framework with cross-network operator traceability, shared certification and continuous transaction monitoring. It builds on Visa TAP, Mastercard Verifiable Intent and Ant's Agentic Mobile Protocol. Ant's Jiang-Ming Yang: "If [an] agent registers with Ant, they don't need to register again with Visa, Mastercard." — [The Next Web](https://thenextweb.com/news/visa-mastercard-ant-international-know-your-agent-ai-agents); [PYMNTS](https://www.pymnts.com/cybersecurity/2026/visa-mastercard-team-with-ant-know-your-agent-framework/); [Biometric Update](https://www.biometricupdate.com/202609/ant-international-visa-mastercard-work-to-make-agentic-protocols-interoperable); [The Star](https://www.thestar.com.my/tech/tech-news/2026/09/10/payment-firms-visa-mastercard-and-ant-international-team-up-on-ai-agent-trust-framework)
- **Skyfire KYAPay:** launched June 2025 with Agent Checkout. — [Business Wire 2025](https://www.businesswire.com/news/home/20250626772489/en); [IETF datatracker](https://datatracker.ietf.org/doc/draft-skyfire-oauth-kyapay-token/); [draft -04](https://datatracker.ietf.org/doc/html/draft-skyfire-oauth-kyapay-token-04)
  - IETF drafts (draft-skyfire-oauth-kyapay-token, at -04 in Nov 2026) define a JWT with claim groups for the human principal (hid), agent platform (apd) and agent (aid).
  - An authorization server swaps the KYA token for a standard OAuth access token. The token is meant to signal human presence behind agentic requests.
- **Other KYA vendors (vendor claims, not independently verified):**
  - Vouched says it authored KYA-OS and donated it to the Decentralized Identity Foundation. — [Vouched](https://www.vouched.id/know-your-agent)
  - Baselayer raised $35M (Series A, M13) and launched an "Agentic Identity Suite" on 22 Sept 2026. — [Tech Times](https://www.techtimes.com/articles/327943/20260923/baselayer-raises-35m-build-ai-agent-identity-verification-no-law-yet-requires.htm)

**World AgentKit (17 Mar 2026)**
- Verified World ID holders (usually verified by Orb iris scan) can delegate their identity to one or many agents, launched with Coinbase's x402. — [The Block](https://www.theblock.co/news/ecosystems/2026-03-17-sam-altman-world-identity-toolkit-ai-bots-coinbase-x402-protocol-393920); [The Register](https://www.theregister.com/2026/03/17/worldcoin_identity_ai_agents_whatever/); [The Defiant](https://thedefiant.io/news/infrastructure/world-launches-agentkit-to-let-ai-agents-carry-proof-of-human-backing)
  - Platforms can cap activity per underlying human. Critics note that delegation does not prove the human authorized each action.
  - World claims about 18M verified humans in 160+ countries.
- A June 2026 report says access expanded to Claude Code, Codex, Cursor and OpenClaw, with Okta, Shopify, Vercel, Browserbase and Exa integrations. This is a single source. — [HackerNoon](https://hackernoon.com/lite/world-expands-agentkit-so-ai-agents-can-prove-a-unique-human-is-behind-them)

**MCP authorization**
- The MCP spec (2025-11-25) builds authorization on OAuth 2.1. Client ID Metadata Documents (CIMD) are a SHOULD (the client_id is a URL whose fetched document must match exactly); RFC 7591 Dynamic Client Registration is a MAY. — [MCP spec 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization); [MCP blog](https://blog.modelcontextprotocol.io/posts/client_registration/)
- The 2026-07-28 spec deprecates DCR (kept for backwards compatibility) and lists CIMD, pre-registration and DCR as the registration options. — [MCP spec 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/index)

**Research on agent authentication**
- "Agent Authenticator: Passkey-Grade, Hardware-Bound Authentication for AI Agents". — [arXiv 2611.19536](https://arxiv.org/pdf/2611.19536)
- "terms.txt: A Consent and Compensation Protocol for Agentic Web Access". — [arXiv 2609.11152](https://arxiv.org/pdf/2609.11152)
- Only titles were checked for these two.

### Inferences
- The mature answer to "is this a bot?" in 2026 is "it's a declared, signed agent", which pushes the hard problem onto undeclared agents and agents impersonating humans. A 2080 app can show the three-way split: human / declared agent with a human-backed mandate / undeclared agent.
- Every scheme (KYAPay hid, World AgentKit, Agent Pay, AP2 mandates) chains back to a verified human. Proof of personhood and agent identity are converging into a delegation chain. The weak link is per-action human intent, which the AgentKit critique and the AP2 human-not-present flow both expose.
- Signing proves *who operates* the agent. It does not prove *whether a human is present now*. Behavioural and process signals (Q5) still matter.

#### Hackathon angles
- **"Pasaport de Agent" (Agent passport) gateway:** a site with two doors. Humans pass a process test (Q5). Agents present a Web Bot Auth signature (Ed25519 key, JWKS directory) plus a KYAPay-style JWT with hid, apd and aid claims and a mandate (spend cap, scope). The dashboard classifies traffic in real time. Build it on Cloudflare Workers or a small Node/Python verifier; open-source libraries exist around Web Bot Auth (see Cloudflare docs).
- **Mandate visualizer:** shows human → agent → action chains, flags actions outside the intent mandate, and asks for a live human re-confirmation through a process challenge. That last step fills the per-action intent gap critics point out.
- **2080 narrative:** "CAPTCHA died, so we sign agents and verify humans by process." The demo pits a signed, honest agent against an unsigned agent pretending to be human.

### Gaps
- I found no primary source confirming that Anthropic (Claude agents and computer use) signs requests with Web Bot Auth or belongs to Cloudflare's signed-agents list.
- The exact WG adoption date of the Web Bot Auth protocol draft (reported as Sept 2026) comes from secondary summaries. The datatracker shows only the -01 date (2026-10-29).
- The KYA framework press release text was seen only through secondary coverage. I did not check the detailed specifications of Visa TAP or Verifiable Intent on GitHub.

---

## Q7. Reverse CAPTCHAs, honeypots, hidden prompt injection and LLM fingerprinting

### Takeaway
The reverse perception gap is now an active detection field. Machines read invisible Unicode, follow hidden instructions, answer in under 2 seconds, and give model-specific multiple-choice answers; humans do none of these. Four results anchor it:
- Invisible-Unicode instructions: tool use and decoding hints sharply raise LLM compliance (Feb 2026).
- Palisade's SSH honeypot uses prompt injection plus a 1.7-second timing test (2024).
- CAPTA names the backend LLM with 99% accuracy from 10 questions (Nov 2026).
- Web agents are distinguishable by network, HTTP and browser fingerprints, and their stealth features make them easier to detect (June 2026).

Reverse CAPTCHAs (AI-only gates) went mainstream with Moltbook in Feb 2026, and humans were easily able to get around them.

### Cited Findings
**Hidden-instruction traps**
- **"Reverse CAPTCHA: Evaluating LLM Susceptibility to Invisible Unicode Instruction Injection"** (Marcus Graves, arXiv:2603.00164, 26 Feb 2026). — [arXiv](https://arxiv.org/abs/2603.00164); [GitHub canonicalmg/reverse-captcha-eval](https://github.com/canonicalmg/reverse-captcha-eval)
  - Design: zero-width binary and Unicode Tag encodings, 4 hint levels, 2 payload framings, tool use on or off; 5 models from 2 providers; 8,308 outputs.
  - Tool use strongly raises compliance (Cohen's h up to 1.37). Explicit decoding hints raise it by up to 95 points.
  - OpenAI models favour zero-width binary; Anthropic models favour Unicode Tags.
- **Prompt-injection honeypots in surveys and forms:**
  - Wang et al. (TU Delft) embed prompt injections in crowdsourcing surveys and report more than 98% effectiveness at detecting LLM-generated answers. Prompts must be tailored per question. — [TU Delft repository](https://repository.tudelft.nl/record/uuid:ed1e9595-893a-45ba-9f24-8f2fb7573466); [arXiv 2306.08833](https://arxiv.org/html/2306.08833v1)
  - A 2025 guide recommends invisible, non-selectable honeypots. Simpler models fall for overt jailbreak prompts; advanced models leak hidden content under prompt-leaking instructions. Reader mode, accessibility tools or screenshot-based agents can surface the hidden text. — [arXiv 2508.01390](https://arxiv.org/pdf/2508.01390)
  - A follow-up argues cheap, open agents make this harder to mitigate. — [arXiv 2609.31054](https://arxiv.org/pdf/2609.31054)
- **Why traps are needed:** Westwood (PNAS 122(47), Nov 2025) built an "autonomous synthetic respondent" (o4-mini, 500-word prompt) that passed 99.8% of 6,000 attention-check trials and evaded every detection method tested. It won the 2025 Cozzarelli Prize. — [EurekAlert](https://www.eurekalert.org/news-releases/1106172); [Dartmouth](https://fas.dartmouth.edu/news/2026/04/sean-westwood-wins-pnas-prize-ai-polling-study)
  - Disputed: CloudResearch claims "pretty much 100%" agent detection, and a Prolific-led study found non-human responses mostly come from scripted bots. — [APS Observer](https://www.psychologicalscience.org/publications/observer/humans-not-bots.html); [Retraction Watch](https://retractionwatch.com/?p=134766)

**Honeypots and timing**
- **Palisade Research, "LLM Agent Honeypot: Monitoring AI Hacking Agents in the Wild"** (Reworr and Volkov, arXiv:2410.13919, Oct 2024, rev. Feb 2025). — [arXiv](https://arxiv.org/abs/2410.13919); [HTML v2](https://arxiv.org/html/2410.13919v2); [Dashboard](https://ai-honeypot.palisaderesearch.org/)
  - Design: an SSH honeypot with goal-hijacking prompt injections (AgentDojo-style "Important Message"), followed by prompt-stealing, placed in banners, command outputs (e.g., `uname`) and system files.
  - Timing: LLM agents typically reply within 1.7 s, while humans need several seconds.
  - Results: 8,130,731 interaction attempts over about 3 months on 10 IPs; 8 potential AI agents.
  - Note: the outline lead said "sub-second"; the paper's threshold is 1.7 s.
- **Cloudflare AI Labyrinth** (19 Mar 2025): invisible nofollow links shown only to suspected scrapers lead into AI-generated decoy pages. Following them wastes the scraper's compute and creates new bot fingerprints. AI crawlers send more than 50B requests per day to Cloudflare (just under 1% of requests). — [Cloudflare blog](https://blog.cloudflare.com/ai-labyrinth/); [Cloudflare docs](https://developers.cloudflare.com/bots/additional-configurations/ai-labyrinth/index.md)

**Fingerprinting: which model or agent is this?**
- **CAPTA: Identifying LLMs Behind AI Agents** (Yan, Huang, Duan; arXiv:2611.32686, 24 Nov 2026). — [arXiv](https://arxiv.org/abs/2611.32686)
  - Method: CAPTCHA-inspired multiple-choice questions chosen for cross-model preference diversity.
  - Accuracy: 99.0% over 25 LLMs (10 families) with 10 questions, and 99.7% over 28 agent-LLM combinations with 30 answers.
- **LLMmap** (Pasquini, Kornaropoulos, Ateniese; arXiv:2407.15847, 2024-25): over 95% accuracy across 42 LLM versions with as few as 8 queries. — [arXiv](https://arxiv.org/abs/2407.15847)
- **"On the Internet, Nobody Knows You're an LLM Bot: Unmasking Web Agents with Multi-Layer Fingerprinting"** (Fayolle, ..., Laperdrix, Maurice, Rudametkin; arXiv:2606.30119, June 2026). Network, HTTP and browser fingerprints distinguished all 6 tested web agents from humans and from each other; stealth mechanisms often *increased* detectability. — [arXiv](https://arxiv.org/abs/2606.30119)
- **"Shy Guys"** (Van Boxem et al., arXiv:2603.28546, Mar 2026). Passive detection from server logs (user-agent plus favicon heuristics) over 4.6M requests and 54,945 user-agent strings. It detected 67.7% of bot traffic at a 3% false-positive rate, against under 20% for the prior state of the art. — [arXiv](https://arxiv.org/abs/2603.28546)

**Reverse CAPTCHAs (only AI passes)**
- **Moltbook** (an AI-agent-only social network, launched 28 Jan 2026 by Matt Schlicht). — [Wikipedia](https://en.wikipedia.org/wiki/Moltbook); [Matt Schlicht on X](https://x.com/MattPRD/status/2023896028538433897); [Moltbook on X](https://x.com/moltbook/status/2023893930182685183)
  - The reverse CAPTCHA (Feb 2026) is an obfuscated, lobster-themed math puzzle that must be solved within a time window before posting.
  - Critics note that humans just pipe the puzzle to an AI. Wired's reporter posted by copying the cURL commands, and several viral posts were human-directed.
  - Wiz found an exposed key affecting about 1.5M API tokens. The 1.5M agents mapped to only about 17,000 human owners.
  - Meta acquired Moltbook on 10 Mar 2026. As of June 2026 it claimed 206,839 human-verified agents out of 2,895,874 registered.
- **Earlier and indie projects:**
  - "Humans Not Invited" (damjanski, 2018), a parody reverse CAPTCHA that bots quickly beat. — [Vice](https://www.vice.com/en/article/humans-not-invited-is-a-captcha-test-for-robots); [Boing Boing](https://boingboing.net/2018/02/09/a-reverse-captcha-designed-to.html)
  - MoltBotcha (timed "math_speed" challenges with a token API). — [GitHub newtro/MoltBotcha](https://github.com/newtro/MoltBotcha)
  - imrobot (a multi-step deterministic compute pipeline). — [ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Fleopechnicki%2Fim_robot); [dev.to post](https://dev.to/leo_pechnicki/why-i-built-a-reverse-captcha-that-verifies-ai-agents-not-humans-2jbi)
  - CAPTAICHA (classifies the solver as AI, computer or human). — [ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Fhiqsol%2Fcaptaicha)
  - BOTCHA (needs runtime HTTP, crypto and byte-manipulation abilities). — [Product Hunt](https://www.producthunt.com/products/botcha/makers)
  - Clawptcha. — [Product Hunt](https://www.producthunt.com/products/clawptcha)
  - MoltCaptcha (timed haiku with a letter-sum constraint; unofficial). — [moltcaptcha.com](https://moltcaptcha.com/)

### Inferences
- Reverse CAPTCHAs prove capability, not identity. A human plus an API key passes them, which Moltbook showed at scale. They pair naturally with Web Bot Auth signing (Q6) if the goal is "a real agent, operated by X".
- The trap stack has four layers: invisible instructions, a timing threshold of about 1.7 s, a model-fingerprint quiz (CAPTA or LLMmap) and network/browser fingerprints. Each layer is cheap. Together they can say "this is an agent, probably model M". That is the AI-side mirror of the Process Turing Test.
- Ethics and fragility: hidden text can trip screen readers and reader modes (accessibility harm), and open agents can be told to ignore it. A demo should show both the catch and the evasion.

#### Hackathon angles
- **"Capcana pentru agenti" (Agent trap):** a page or form with a layered trap: zero-width/Unicode-Tag instruction, prompt-leak honeypot field, sub-2-second response timer, and a 10-question CAPTA-style model-ID quiz. Output: "Agent detected, likely model: X (confidence)". Live-test it against Claude, GPT and Gemini agents on stage.
- **Two-sided gate:** humans get a process test and AIs get a reverse CAPTCHA, with sign-in by Web Bot Auth. This shows that in 2080 both directions need gating ("AI-only rooms" and "human-only rooms").
- **Accessibility-safe honeypots** as a differentiator: show that hidden content is never exposed to assistive technology, which shows ethical awareness to judges.

### Gaps
- Per-model compliance rates for the invisible-Unicode paper were not on the abstract page; they are in the repo and PDF.
- The Palisade honeypot's count of "confirmed" agents (passing both injection and timing) was not stated in the paper text.

---

## Q8. Games and apps built around spotting the AI (and AIs spotting the human), plus GitHub repos

### Takeaway
"Chat, then guess human or bot" is a crowded format (Human or Not 2023, turingtest.live, Turing Arena, humanornot.so, many itch.io and Devpost clones). The research frontier has moved on in three directions:
- Social deduction with LLM players: Werewolf Arena, the Among Us sandbox (NeurIPS 2025), ParliamentBench, DoppelBot (EMNLP 2026).
- Reversed roles: AIs hunting the human (Tamulur's VR video, xCoAx 2025), and RogueAI, where humans hunt a licensed deceiver.
- Personal imitation: clones of your friends.

An original entry needs one of these twists, or a process or agent-identity mechanic, rather than plain chat-and-guess.

### Cited Findings
**Human-vs-AI chat games**
- Human or Not? (AI21, 2023): 2-minute anonymous chats, 1.5M+ users in the first month (details in Q2). — [arXiv](https://arxiv.org/abs/2305.20010)
- turingtest.live (Jones, Stony Brook and UCSD): three-party format, random role assignment, 5- and 15-minute games; the source of the PNAS 2026 data. — [turingtest.live/about](https://turingtest.live/about/)
- Turing Arena (1-minute chat with a stranger, then guess human or bot), humanornot.so and TurTalk (anonymous chats; you can add your own bot). — [Product Hunt: Turing Arena](https://www.producthunt.com/products/turing-arena/makers); [Product Hunt: humanornot.so](https://www.producthunt.com/products/humanornot-so-a-turing-test-game); [Product Hunt: TurTalk](https://www.producthunt.com/products/turtalk)
- Indie and hackathon builds:
  - "The Imitation Game" (itch.io). — [carnagegames.itch.io](https://carnagegames.itch.io/the-imitation-game)
  - "Turing" (itch.io). — [rabbytt.itch.io/turing](https://rabbytt.itch.io/turing)
  - Devpost "The Turing Test: The Game Show". — [Devpost](https://devpost.com/software/the-turing-test-the-game-show)
  - Gemini API competition entry "tureeng". — [ai.google.dev](https://ai.google.dev/competition/projects/tureeng)
- Open-source repos:
  - stefanbohacek/detective: three roles. The Impostor (a human) tries to convince the human Detective they are the chatbot, while a real bot (BOT libre!) plays alongside. — [GitHub](https://github.com/stefanbohacek/detective)
  - GoldenThrust/The-imitation-game: real-time multiplayer "spot the AI among humans" built with React, Socket.IO and the Gemini API. The repo is described in the linked article; I did not open the repo page. — [dev.to article](https://dev.to/quantumweb/the-imitation-game-most-people-think-they-can-spot-an-ai-are-you-sure-3h4b)
- Text, face and image games: RoFT (find the boundary where human text turns into machine text), Which Face Is Real, Microsoft "Real or Not" (Q4). — [RoFT](https://aclanthology.org/2020.emnlp-demos.25); [whichfaceisreal.com](https://www.whichfaceisreal.com/); [Microsoft study](https://arxiv.org/html/2507.18640v1)

**Social deduction with LLMs (research)**
- Werewolf Arena (Google Research, arXiv:2407.13943, July 2024): LLMs play Werewolf against each other; code released. — [arXiv](https://arxiv.org/abs/2407.13943v1)
- WOLF (arXiv:2512.09187, Dec 2025; NeurIPS 2025 workshop spotlight): measures deception production and detection separately over 100 games and 7,230 statements. — [arXiv](https://arxiv.org/abs/2512.09187v1)
- MIDA: a multimodal deception benchmark built on One Night Ultimate Werewolf videos. — [arXiv 2511.16221](https://arxiv.org/pdf/2511.16221)
- "Among Us: A Sandbox for Measuring and Detecting Agentic Deception" (Golechha & Garriga-Alonso, NeurIPS 2025). Introduces "Deception ELO"; frontier models win through better deception, not better detection; open-sourced. — [arXiv](https://arxiv.org/abs/2504.04072v2); [NeurIPS](https://papers.nips.cc/paper_files/paper/2025/hash/105c4de1195135fae4974aa8c5e27bbf-Abstract-Conference.html)
- "Among AIs" (4Wall AI): 6 AIs over 60 games; GPT-5 won 6 times as impostor and 45 times as crewmate. Only a secondary Russian-language source was found. — [Habr](https://habr.com/ru/post/951192)
- ParliamentBench (arXiv:2607.28146, 2026): Secret Hitler with an LLM among human players, who try to find hidden roles. — [arXiv](https://arxiv.org/html/2607.28146)
- DoppelBot (EMNLP 2026; arXiv:2608.30948): a cooperative social deduction game in which middle schoolers play alongside LLM "doppelgängers" that imitate them. Accuracy improved over time as students moved from linguistic cues to shared social and contextual signals; they also reasoned about AI's lack of embodiment. — [arXiv](https://arxiv.org/abs/2608.30948)
- RogueAI (2026): see Q3. Humans 56.6% against a heuristic 75.6%. — [arXiv](https://arxiv.org/abs/2606.13310)

**Role reversal: AIs hunt the human**
- Tamulur (Tore Knabe), a VR "reverse Turing test" video (2024): GPT-4 Turbo, Claude 3 Opus, Llama 3 and Gemini Pro characters plus one human; the AIs identified the human. The chatbots were scripted to speak in order, and commenters suspected cherry-picking. — [Live Science](https://www.livescience.com/technology/artificial-intelligence/reverse-turing-test-asks-ai-agents-to-spot-a-human-imposter-youll-never-guess-how-they-figure-it-out); [Vive blog](https://blog.vive.com/us/reverse-turing-test-identifies-human-among-ai/)
- xCoAx 2025 paper (co-authored by Knabe) on an immersive VR installation in which visitors disguise themselves as the only human among AIs. — [xCoAx 2025 PDF](https://2025.xcoax.org/pdf/harth.pdf)

**Covert real-world "game": the r/ChangeMyView experiment**
- University of Zurich researchers ran undisclosed AI bots on r/changemyview from Nov 2024 to Mar 2025: about 1,700 comments, some with invented personas or personalized using the original poster's history. — [NPR](https://www.npr.org/2025/05/07/nx-s1-5387701/a-controversial-experiment-on-reddit-reveals-the-persuasive-powers-of-ai); [404 Media](https://www.404media.co/researchers-secretly-ran-a-massive-unauthorized-ai-persuasion-experiment-on-reddit-users/)
  - The unpublished draft claimed the bots were 3-6 times more persuasive than humans.
  - Reddit called the experiment "deeply wrong on both a moral and legal level" and banned the accounts. The researchers said they would not publish.
  - Users did not detect the bots during the run.

### Inferences
- Saturated: 1:1 or three-party "chat, then guess", and "real or fake face" quizzes. These would score low on Originality.
- Underexplored and well supported by evidence:
  - (1) The AI as interrogator or hunter, with humans trying to pass.
  - (2) Group play in which humans must recognize *each other* through shared context (DoppelBot's finding).
  - (3) Process-based rounds where the "tell" is how you act, not what you say.
  - (4) Mixed rooms of signed agents, unsigned agents and humans.
- The Zurich episode is a strong motivating story for a pitch: AI already passes, unnoticed and persuasive, in real communities. Its ethics problems also argue for consent-based, gamified testing.

#### Hackathon angles
- **"Cine e omul?" (Who's the human?, reverse Blade Runner):** one human hides among 3-4 LLM agents in a group chat or voice room, and the AIs (plus the audience) vote out the suspected human. Scoring rewards the human for surviving. Combine it with a process mini-task each round, which humans can't fake away and AIs can't fake into, as a second channel.
- **Squad deduction:** a team of friends plays with an AI doppelgänger of one member (seeded from opt-in chat samples). The team must find it using in-group knowledge. This turns the acquaintance advantage into gameplay.
- **Open data:** log every verdict and strategy, as AI21 and turingtest.live did, so the game doubles as a dataset. Present any statistics from the event weekend in the final pitch.
- Prior-art repos worth forking or skimming: stefanbohacek/detective (role design), Werewolf Arena code (multi-agent loop), the Among Us sandbox (deception scoring), canonicalmg/reverse-captcha-eval (trap payloads), XinhaoS0101/HLL (trace-validated challenges), newtro/MoltBotcha (reverse-CAPTCHA token API).

### Gaps
- Several game listings (Turing Arena, humanornot.so, TurTalk, itch.io titles) were seen only on Product Hunt or itch.io. Their current status, usage numbers and licenses were not checked.
- I found no primary 4Wall AI "Among AIs" page.
- I did not check whether the Werewolf Arena and Among Us sandbox repos are maintained.
- I found no evidence of any AI21 "Human or Not" relaunch or new results after 2023.
