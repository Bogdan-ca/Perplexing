# Why Telling Humans from AI Matters for Society: Content Detection and Provenance, Social Bots and the "Dead Internet", Inverted Spaces, Synthetic Respondents, Human-Made Markets, and the Romania/EU Threat Landscape (status: 5 December 2026)

Scope: the societal and impact side of the human-vs-AI boundary, meant as the "why it matters" fact base for a HackItAll 2026 pitch and paper. Each section ends with hackathon angles and open-source tools, APIs and datasets. To avoid duplication, CAPTCHA-solving, the bot-detection industry (Imperva and others), Turing tests, Moltbook internals, biometrics and keystroke signals are only cross-referenced. They are covered in `captcha_death_and_bot_industry.md`, `turing_tests_and_agents.md`, `biometric_human_signals.md` and `cognitive_cultural_signals.md`.

**Headline numbers for a pitch (each is sourced in the sections below):**
- About 50% of new English web articles have been mainly AI-written since late 2024 (Graphite).
- NewsGuard tracks 3,006 AI content-farm "news" sites, up from 49 in May 2023.
- 59% of TikTok videos shown to a brand-new account were AI slop in May 2026 (Kapwing).
- Fully AI tracks exceeded 50% of Deezer's daily uploads at peak in June 2026, about 90,000 tracks a day, yet 97% of listeners could not tell AI music from human music.
- An AI survey agent passed attention checks in 99.8% of 6,000 trials, and 10–52 fake responses would have flipped the leader in seven 2024 US national polls (Westwood, PNAS).
- Covert AI bots on Reddit were 3–6× more persuasive than humans, and nobody noticed (University of Zurich).
- One in four EU-tracked foreign information manipulation (FIMI) incidents in 2025 used AI, up 259% on 2024, and Romania was among the elections Russia targeted (EEAS, March 2026).
- Romania's Constitutional Court annulled a presidential election in December 2024 after a TikTok campaign involving about 25,000 coordinated accounts.
- In the 2026 MKOR survey, 52% of Romanians attributed an AI-written text to a human.
- The EU AI Act's machine-readable marking duty applied from 2 August 2026 for new systems. The grace period for systems already on the market ended on **2 December 2026, three days before this note**.

---

## 1. AI content detection, watermarking and provenance: how accurate are detectors, who is falsely accused, which watermarks and Content Credentials exist in 2026, and what does EU AI Act Article 50 require?

### Takeaway
Detection after the fact has improved a lot for unedited, long, English text. The best commercial detectors (Pangram, GPTZero) now have near-zero false positives on clean benchmarks. They still miss 10–25% of style-imitating AI text, fail on short text, and have a documented history of falsely accusing non-native writers. Watermarks (SynthID) and signed provenance (C2PA) are scaling fast: 180B+ SynthID-marked items, and Pixel 10 signs every photo. Both are opt-in by the generator or camera, can be stripped or attacked, and only prove a positive. The EU made marking mandatory: the AI Act Article 50 transparency duties have applied since 2 August 2026, and the grace period for systems already on the market ended on 2 December 2026.

### Cited Findings

**Text detectors: accuracy and failures**
- **Liang et al. 2023 (Stanford; published in *Patterns*):** seven GPT detectors labelled 61.22% of 91 human-written TOEFL essays (non-native writers) as AI on average. 18 of 91 (19%) were unanimously flagged by all seven, and 89 of 91 (97%) by at least one. US 8th-grade essays were classified near-perfectly. The cause was low perplexity of constrained non-native prose. Prompting GPT to make the essays "more linguistically diverse" removed the bias. — [arXiv 2304.02819](https://arxiv.org/abs/2304.02819); [Stanford HAI](https://hai.stanford.edu/news/ai-detectors-biased-against-non-native-english-writers)
- **2026 counterpoint:** a Czech-language replication found "no systematic bias against non-native speakers" in three detector families. It also found that contemporary detectors "operate effectively without relying on perplexity", so the 2023 bias may be partly obsolete for modern detectors, though only Czech was tested. — [arXiv 2602.05769](https://arxiv.org/abs/2602.05769)
- **RAID benchmark (Dugan et al., ACL 2024):** 6M+ generations from 11 models, 8 domains, 11 adversarial attacks and 4 decoding strategies, used to test 12 detectors. Detectors were "easily fooled by adversarial attacks, variations in sampling strategies, repetition penalties, and unseen generative models." — [arXiv 2405.07940](https://arxiv.org/abs/2405.07940); [ACL Anthology](https://aclanthology.org/2024.acl-long.674.pdf)
- **COLING 2025 shared task on RAID:** the best teams (Pangram, Leidos) reached about 99.3% TPR at 5% FPR without attacks, and averaged 97.7% under adversarial attacks. — [arXiv 2501.08913](https://arxiv.org/html/2501.08913v1)
- **Vendor-authored comparison (Pangram's DAMAGE paper):** GPTZero's true-positive rate at 5% FPR on academic text fell to 64.0% under paraphrase attacks and 61.0% under synonym swaps. Pangram wrote the paper, so treat it with caution. — [arXiv 2501.03437](https://arxiv.org/html/2501.03437v1)
- **Independent academic test (Jabarian & Imas, U. Chicago BFI / NBER w34223, 2025):** Pangram had near-zero false positive and false negative rates on medium and long passages, and was "the only AI detector maintaining policy-grade levels" across four LLMs. Three of the four detectors kept false positives at about ≤2%. All lost accuracy on passages under 50 words. With "humanizer" tools, GPTZero's false negative rate rose to about 50% or more. — [NBER w34223](https://www.nber.org/system/files/working_papers/w34223/w34223.pdf); [Chicago Booth Review](https://www.chicagobooth.edu/review/2025/december/do-ai-detectors-work-well-enough-trust)
- **Epoch AI test (15 July 2026), with Claude Opus 4.8, GPT-5.5 and Gemini 3.1 Pro output:**
  - False positives on 495 human passages: Pangram 0%, GPTZero 0%, Originality.ai 3.8% (19/495, of which 16 were fiction).
  - Basic AI text was caught almost perfectly: misses of 0–0.67%.
  - When the model imitated a specific author from five samples, misses rose to 10.1% (Pangram), 10.8% (GPTZero) and 17.8% (Originality).
  - Scientific writing was hardest: about 25% missed, and up to 48% for Gemini scientific text with Pangram.
  — [Epoch AI](https://epoch.ai/data-insights/ai-text-detection-challenges)
- **Binoculars (Hans et al., ICML 2024), open source and zero-shot:** detects over 90% of ChatGPT samples at a 0.01% false positive rate with no training on ChatGPT data, using two pre-trained LLMs. The authors note it works best on English and warn against use "without human supervision." — [PMLR](https://proceedings.mlr.press/v235/hans24a.html); [GitHub](https://github.com/ahans30/Binoculars)
- **Turnitin:**
  - Claimed under 1% document-level false positives, but about 4% at sentence level.
  - Vanderbilt, Michigan State, Northwestern, UT Austin and Oregon State disabled its AI detector in 2023.
  - The University of Waterloo discontinued it in September 2025, citing "unreliability, and bias" and the cost.
  — [Vanderbilt](https://www.vanderbilt.edu/brightspace/2023/08/16/guidance-on-ai-detection-and-why-were-disabling-turnitins-ai-detector/); [Oregon State](https://uit-at.oregonstate.edu/turnitin-ai-detection-disabled); [U Waterloo](https://uwaterloo.ca/associate-vice-president-academic/discontinuing-use-ai-detection-functionality-turnitin); [Bloomberg via UT](https://www.cs.utexas.edu/~pstone/Courses/309fall24/preclass/readings/week13__Do_AI_Detectors_Work__Students_Face_False_Cheating_Accusations___Bloomberg.pdf)
- **AI slop in science:**
  - Pangram scanned all 19,490 ICLR 2026 submissions and 75,800 reviews. It reported 21% of reviews as fully AI-generated, 1% of manuscripts as fully AI-generated and 9% of manuscripts as more than 50% AI-generated.
  - GPTZero found hundreds of hallucinated citations in more than 4,000 accepted NeurIPS 2025 papers, and 50+ in only 300 scanned ICLR submissions. ICLR then hired GPTZero to check citations.
  - An independent arXiv study warns that both detectors misclassify human-written but AI-polished reviews as "AI" 3.1% (Pangram) and 3.4% (GPTZero) of the time, which may overstate violations.
  — [GPTZero](https://gptzero.me/news/iclr-2026/); [Fortune](https://fortune.com/2026/01/21/neurips-ai-conferences-research-papers-hallucinations/); [Plagiarism Today](https://www.plagiarismtoday.com/2025/12/04/ai-conference-overrun-with-ai-peer-review/); [arXiv 2603.20450](https://arxiv.org/html/2603.20450v1)

**Watermarking**
- **OpenAI's shelved text watermark (WSJ, August 2024):**
  - Internal documents said it was 99.9% effective on enough unedited ChatGPT text.
  - An April 2023 internal survey found about 30% of users would use ChatGPT less, or switch to a rival, if it were deployed.
  - OpenAI said it is "trivial to circumvent" (translation, rewording) and could stigmatise non-native English speakers, and called it "paused", not dead.
  - No newer deployment was found as of December 2026. The Aug 2026 lab survey below lists "no production text watermark" for OpenAI.
  — [Search Engine Journal](https://www.searchenginejournal.com/openai-scraps-chatgpt-watermarking-plans/523780/); [Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/openai-has-built-a-text-watermarking-method-to-detect-chatgpt-written-content-company-has-mulled-its-release-over-the-past-year)
- **Google SynthID:**
  - Launched in 2023. More than 10 billion items had been watermarked by May 2025, and the SynthID Detector portal was announced at I/O 2025 with NVIDIA Cosmos and GetReal Security as partners.
  - SynthID Text was open-sourced in October 2024, in Hugging Face Transformers and as a GitHub reference implementation. It is the only open-source part. The open library only detects text marked with your own keys.
  — [Google blog, 20 May 2025](https://blog.google/innovation-and-ai/products/google-synthid-ai-content-detector/); [Google AI for Developers](https://ai.google.dev/responsible/docs/safeguards/synthid?hl=en); [GitHub synthid-text](https://github.com/google-deepmind/synthid-text)
- **SynthID Detector opened to the public on 7 October 2026 (synthid.com, English):**
  - Google reports 180B+ watermarked images and videos, and audio equal to about 240,000 years.
  - Verification across Search, Gemini and Chrome handles more than 1M requests a day.
  - Partners are OpenAI, NVIDIA and Kakao, with Apple "expected".
  - Google's own FAQ says "This is not a general AI detector": a negative scan does not certify authenticity.
  - One report describes sign-in and a quota of about 10 checks a day.
  — [eWeek](https://www.eweek.com/news/googles-synthid-detector-goes-public-with-openai-and-nvidia-support/); [Unite.AI](https://www.unite.ai/google-opens-synthid-detector-globally-with-partner-ai-content-checks/)
- **Watermark robustness:** UnMarker (IEEE S&P 2025, University of Waterloo) removed 57–100% of image watermarks depending on the scheme. The authors claim it cut SynthID detection from 100% to about 21%, which Google DeepMind disputes. The code is public. — [IEEE Spectrum](https://spectrum.ieee.org/ai-watermark-remover); [The Register](https://www.theregister.com/2025/07/24/ai_watermarks_unmarker/); [GitHub](https://github.com/andrekassis/ai-watermark)
- **Original LLM watermark:** Kirchenbauer et al. 2023 ("green list" token watermark). The reference code is public. — [GitHub lm-watermarking](https://github.com/jwkirchenbauer/lm-watermarking)

**C2PA and Content Credentials: adoption in 2026**
- **Google Pixel 10 (announced 10 September 2025):**
  - The first phones to attach Content Credentials to *every* Pixel Camera photo.
  - The camera app reached C2PA Conformance Assurance Level 2, the highest level, which on mobile is currently possible only on Android.
  - Keys sit in the Titan M2 chip via StrongBox, and each key signs exactly one image.
  - The phone makes signed on-device trusted timestamps, even offline.
  - Google Photos adds credentials to AI-edited images.
  — [Google Security blog](https://blog.google/security/pixel-android-trusted-images-c2pa-content-credentials/)
- **Other devices (secondary sources):**
  - Pixel 8–10 reportedly get video credentials (I/O 2026).
  - Samsung Galaxy S25 signs only AI-generated or AI-edited images.
  - Apple had made no public C2PA commitment. One single-source claim says the iPhone 18 Pro has a proprietary "Apple Reference Image" that C2PA validators cannot read.
  - C2PA-capable models exist from Sony, Nikon, Canon, Leica, Fujifilm and Panasonic.
  — [SoftwareSeni](https://www.softwareseni.com/c2pa-adoption-in-2026-hardware-platforms-and-verification-reality/); [Lumethic](https://www.lumethic.com/en/articles/smartphones-c2pa-content-credentials); [c2paviewer](https://c2paviewer.com/articles/openai-google-c2pa-synthid-2026)
- **C2PA conformance and membership:**
  - The C2PA Conformance Program launched on 4 June 2025.
  - As of 14 May 2026, 54 products from 31 companies had passed, and 120+ more companies had expressed interest.
  - The Interim Trust List was frozen on 1 January 2026.
  - The Content Authenticity Initiative has 6,000+ members (January 2026). Sony's PXW-Z300 brought credentials to pro video.
  — [C2PA Deployment Guidance (Jul 2026)](https://c2pa.org/wp-content/uploads/sites/33/2026/07/Content-Credentials-Deployment-Guidance.pdf); [CAI "State of Content Authenticity in 2026"](https://contentauthenticity.org/blog/the-state-of-content-authenticity-in-2026)
- **YouTube "Captured with a camera" (October 2024):** a C2PA label that requires C2PA 2.1+. Missing labels do not imply manipulation. Google acknowledges the "air-gapping" gap: filming a screen that shows fake content can still earn the label. — [YouTube Help](https://support.google.com/youtube/answer/15446725)

**EU AI Act Article 50 and the Code of Practice**
- **Final Code of Practice (10 June 2026):** the Commission published the final, voluntary Code of Practice on marking and labelling AI-generated content. From **2 August 2026**, deepfakes and AI-generated or AI-manipulated text published on matters of public interest must be clearly labelled, and users must be told when they are talking to an AI system. — [European Commission](https://digital-strategy.ec.europa.eu/en/news/commission-publishes-code-practice-marking-and-labelling-ai-generated-content)
- **Provider commitments in the Code (law-firm summary):**
  - Mark audio, image, video and text with **at least two machine-readable techniques**, such as signed metadata plus an imperceptible watermark.
  - Prohibit users from removing metadata.
  - Text under about 200 tokens is exempt from watermarking.
  - Detection should "in principle be free", and regulators, media, fact-checkers, researchers and civil society always get free access.
  - Watermark detection must be interoperable by **2 February 2027**.
- **Deployer commitments:** labels must be recognisable at first exposure, and audible disclaimers are required for audio.
- **Three EU icons:** one for fully AI-generated content, one for AI-modified content, and a basic icon with an interactive second layer.
- **Uptake and fines:** about 190 signatories as of 31 July 2026. Fines go up to €15M or 3% of worldwide turnover.
  — [Paul Weiss](https://www.paulweiss.com/insights/client-memos/eu-finalises-transparency-rules-for-ai-generated-content); [Lexology](https://www.lexology.com/library/detail.aspx?g=f7b2a1c6-c053-45e5-b5d6-83411c67b0d9)
- **Section 1 (marking) signatories as of 18 August 2026:** Anthropic, OpenAI, Google, Microsoft, Meta and Mistral (82 Section 1 and 152 Section 2 signatories). xAI and Amazon were on neither list. Marking methods differ:
  - Google uses SynthID across media and text.
  - OpenAI uses C2PA plus licensed SynthID for images and audio, with no text watermark.
  - Anthropic uses C2PA on files and a text watermark for models launched from 2 August 2026.
  - Microsoft uses visible watermarks plus C2PA metadata.
  This comes from a secondary compliance site. — [Vorp Labs](https://vorplabs.com/ai-regulatory-updates/ai-content-marking)
- **Digital Omnibus on AI:** generative systems placed on the market before 2 August 2026 got a grace period to **2 December 2026** for Article 50(2) marking. Systems placed on the market later get none. Article 50(1), the chatbot disclosure duty, was not delayed. The Omnibus is cited as Regulation (EU) 2026/1744, in force 27 July 2026, but sources disagree on the publication date. — [CMS](https://cms.law/en/gbr/publication/digital-omnibus-on-ai-adjusted-timelines-and-transitional-provisions-explained); [Legal500](https://www.legal500.com/intelligence/romania/strategy/ai-act-implementation); [CSA research note](https://labs.cloudsecurityalliance.org/research/csa-research-note-eu-ai-act-article50-watermarking-deadline/)

### Inferences
- The 2026 consensus is "provenance over detection": prove where something came from, rather than guess from style. Detection remains necessary for the unmarked long tail (open-source models, xAI, stripped metadata). An app that combines both layers (watermark or C2PA check first, statistical detector as fallback, honest uncertainty display) matches where regulation and industry are heading.
- The false-accusation harm is the strongest human story for the text side. Detectors are now good on average, but every remaining error lands on a real person (non-native writers, short texts, scientific prose).
- The timing works for a pitch: Article 50(2) marking became fully enforceable for all generative AI in the EU on 2 Dec 2026, days before HackItAll. Romania has no national sanctions regime in place yet (Section 6), so there is a gap a tool could fill.

### Hackathon angles
- **"Etichetă" / Article-50 Label Lens (browser extension):**
  - Reads C2PA manifests (c2pa-js) and IPTC `trainedAlgorithmicMedia` metadata on images and videos you browse.
  - Overlays the new EU icon (fully AI / AI-modified / unknown), with a "check with SynthID Detector" link.
  - Falls back to a statistical detector for text such as Binoculars.
  - Demo: the same image before and after metadata stripping or a screenshot, to show the arms race honestly.
- **Detector-Disagreement Lab (research tool or paper):**
  - Run Binoculars, Fast-DetectGPT and a RoBERTa classifier on English *and Romanian* text (ro-human-machine-60k).
  - Show where they disagree and quantify the false-positive risk for Romanian students writing in English, replicating Liang et al. locally. This also makes a publishable mini-study.
- **Proof-of-authorship packager:** turn a writing session's edit history into a signed provenance manifest (C2PA or CAWG-style assertion) that a student can attach to an essay. It addresses the false-accusation problem by proving process instead of guessing. Keystroke signals are covered in `biometric_human_signals.md`.

### Open-source tools, APIs and datasets
- Detectors:
  - [Binoculars](https://github.com/ahans30/Binoculars)
  - [Fast-DetectGPT](https://github.com/baoguangsheng/fast-detect-gpt)
  - [DetectGPT](https://github.com/eric-mitchell/detect-gpt)
  - [HC3 / chatgpt-comparison-detection](https://github.com/Hello-SimpleAI/chatgpt-comparison-detection)
- Benchmark: [RAID](https://github.com/liamdugan/raid) (leaderboard at raid-bench.xyz)
- Watermarking:
  - [SynthID Text](https://github.com/google-deepmind/synthid-text) (also in HF Transformers)
  - [Kirchenbauer lm-watermarking](https://github.com/jwkirchenbauer/lm-watermarking)
  - [MarkLLM toolkit](https://github.com/THU-BPM/MarkLLM)
  - Attack: [UnMarker](https://github.com/andrekassis/ai-watermark)
- Provenance:
  - [c2pa-rs](https://github.com/contentauth/c2pa-rs)
  - [c2pa-js](https://github.com/contentauth/c2pa-js)
  - [c2patool](https://github.com/contentauth/c2patool)
  - Public portal: SynthID Detector at synthid.com (sign-in, limited quota)
- Romanian data:
  - [readerbench/ro-human-machine-60k](https://huggingface.co/datasets/readerbench/ro-human-machine-60k), about 60k Romanian documents across 5 domains and 6 LLMs
  - [code](https://github.com/readerbench/ro-mgt-detection)
  - [Nitu & Dascalu 2024, *Future Internet*](https://mdpi.com/1999-5903/16/2/41)
- Commercial APIs with free tiers: GPTZero, Pangram, Originality.ai (vendor accuracy claims; see the independent tests above)

### Gaps
- I did not find the official EU Code of Practice PDF text or the signatory list on a Commission page. The signatory counts (about 190; 82 and 152) come from law-firm and compliance-site summaries.
- The exact Official Journal publication date of the AI Omnibus (Regulation (EU) 2026/1744) conflicts across sources (24 vs 27 July 2026).
- Apple's C2PA position and the "Apple Reference Image" claim rest on one secondary source. A reported suspension of Nikon's C2PA implementation could not be corroborated.
- I found no independent 2026 measurement of how often C2PA metadata survives upload to major social platforms.

---

## 2. Social bots and the "dead internet": how much traffic and content is now automated or AI-generated, and how persuasive and undetectable are AI personas?

### Takeaway
Bots are now the majority of web traffic: 53% in 2025 per Imperva, and Cloudflare shows humans narrowly ahead only on HTML page requests. About half of newly published English articles have been mainly AI-written since late 2024. AI content farms grew from 49 to 3,006 sites in under three years. On feeds served to new users, AI "slop" ranges from 21% (YouTube Shorts) to 59% (TikTok). In the field, covert LLM personas out-persuaded 98–99% of human Redditors without anyone noticing. The "dead internet" is no longer a fringe theory. Even OpenAI's CEO said publicly in September 2025 that there are "really a lot of LLM-run twitter accounts now".

### Cited Findings

**Traffic**
- **Imperva / Thales Bad Bot Report 2026 (2025 data, published April 2026):** automated traffic was 53% of web traffic, up from 51%, and humans were 47%. The Thales-hosted PDF splits 2025 into 40% bad bots and 13% good bots. Full details are in `captcha_death_and_bot_industry.md`. — [Imperva](https://www.imperva.com/blog/bad-bot-report-2026-bots-agentic-age/)
- **Cloudflare Radar 2025 Year in Review:**
  - By 2 December 2025, humans generated 47% of HTML requests and non-AI bots 44%.
  - Googlebot alone made up about 4.5% of HTML requests, and all other AI bots combined about 4.2%.
  - "User-action" AI crawling grew more than 15×.
  - GPTBot, ClaudeBot and CCBot were the most fully disallowed user agents in robots.txt.
  — [Cloudflare blog](https://blog.cloudflare.com/radar-2025-year-in-review); [Search Engine Journal](https://www.searchenginejournal.com/cloudflare-report-googlebot-tops-ai-crawler-traffic/563303/)

**Content**
- **Graphite (14 October 2025):**
  - Method: English article URLs randomly sampled from Common Crawl (Jan 2020 – May 2025) and scored with Surfer's detector. Graphite's page says 43,000 URLs; Axios reported 65,000, a conflict.
  - AI-generated articles reached 39% about 12 months after ChatGPT, overtook human-written ones in November 2024, and have plateaued near 50% since.
  - Detector error rates: 4.2% false positives, 0.6% false negatives (tested on GPT-4o only).
  - A 2026 update (data through Q1 2026, three detectors averaged) reports a share about 3.3 points lower. Axios (May 2026) says the share has "held near 50% for more than a year".
  — [Graphite](https://graphite.io/five-percent/more-articles-are-now-created-by-ai-than-humans); [Axios Oct 2025](https://www.axios.com/2025/10/14/ai-generated-writing-humans); [Axios May 2026](https://axios.com/2026/05/15/human-vs-ai-written-articles)
- **Ahrefs (May 2025):** of 900,000 new pages from April 2025 (one per domain), 74.2% contained some AI content: 2.5% pure AI, 71.7% mixed and 25.8% pure human. This uses Ahrefs' own detector. — [Ahrefs](https://ahrefs.com/blog/what-percentage-of-new-content-is-ai-generated)
- **NewsGuard:** 3,006 "AI Content Farm" news sites in 16 languages as of 17 March 2026, up from 49 (May 2023) and 1,121 (November 2024). About 300–500 new sites appear each month, and detection is now built with Pangram Labs. — [NewsGuard tracking center](https://www.newsguardtech.com/special-reports/ai-tracking-center); [NewsGuard press](https://newsguardtech.com/press/newsguard-launches-real-time-ai-content-farm-detection-datastream-to-counter-onslaught-of-ai-slop-in-news)
- **LinkedIn (Originality.ai, a vendor detector):** 54% of long posts were "likely AI" in October 2024 (8,795 posts), 53.7% in 2025, and 81.2% of 5,000 search-sampled posts in July 2026. — [Originality.ai 2024](https://originality.ai/blog/ai-content-published-linkedin); [Originality.ai 2025/26](https://originality.ai/blog/linkedin-ai-study-engagement)
- **AI slop in video feeds:**
  - Kapwing (Nov 2025): of the first 500 Shorts on a fresh YouTube account, 21% (104) were AI-generated and 33% were "brainrot".
  - Kapwing (May 2026 snapshot, published June 2026): 59% (294/500) of a new TikTok account's For You videos were AI slop.
  - In TikTok's kids category the share was 57%, and 97 of 100 #CartoonKids videos were AI.
  - Classification was manual, and Kapwing sells video tools.
  — [Kapwing](https://www.kapwing.com/blog/ai-slop-report-the-global-rise-of-low-quality-ai-videos/); [The Decoder](https://the-decoder.com/one-in-five-youtube-shorts-shown-to-new-users-is-ai-generated-slop-study-finds/); [TNW](https://thenextweb.com/news/tiktok-ai-slop-59-percent-new-users-kapwing-study)
- **Platforms building AI-only feeds themselves:**
  - Meta launched "Vibes" on 25 September 2025, a short-video feed made entirely of AI-generated videos, and expanded it to Europe in November 2025.
  - OpenAI's Sora app passed 1M downloads within five days of its 30 September 2025 launch, faster than ChatGPT. Downloads then fell 32% month on month in December and 45% in January.
  — [Meta](https://about.fb.com/news/2025/09/introducing-vibes-ai-videos/); [TechCrunch](https://techcrunch.com/2025/11/06/meta-brings-its-short-form-video-feed-of-ai-slop-to-europe); [TechCrunch Sora](https://techcrunch.com/2025/10/09/sora-hit-1m-downloads-faster-than-chatgpt/); [Forklog](https://forklog.com/en/news/sora-downloads-plummet-by-32-after-record-launch)

**Bots and personas**
- **Sam Altman on X (3 September 2025):** "i never took the dead internet theory that seriously but it seems like there are really a lot of LLM-run twitter accounts now." — [The Decoder](https://the-decoder.com/openai-ceo-sam-altman-discovers-there-really-are-a-lot-of-llm-run-twitter-accounts/); [Futurism](https://futurism.com/sam-altman-dead-internet-theory)
- **"fox8" botnet (Yang & Menczer, Indiana University, 2023):** 1,140 ChatGPT-powered Twitter accounts promoting crypto, found only through self-revealing "as an AI language model" posts. OpenAI's classifier and GPTZero both labelled the bot tweets as human. The bots were caught through *coordination patterns*. The authors call it "likely the tip of the iceberg". — [arXiv 2307.16336](https://arxiv.org/abs/2307.16336)
- **University of Zurich covert experiment on r/ChangeMyView (Nov 2024 – Mar 2025), from the pre-registered extended abstract:**
  - Setup: AI accounts commented on 1,061 posts (N=478 after deletions).
  - Persuasion rate (share of comments awarded a "delta"): Personalization (OP attributes inferred from posting history by another LLM) 0.18; Generic 0.17; Community-aligned fine-tune 0.09. The human baseline was 0.03, so the AI was 3–6× more persuasive.
  - Personalization ranked in the **99th percentile of all users and 98th of "expert" users**.
  - The accounts earned 10,000+ comment karma, and "users … never raised concerns that AI might have generated the comments."
  - Press reports: 1,783 comments and 137 deltas.
  - Reddit's chief legal officer called it "deeply wrong on both a moral and legal level". The results will not be published.
  — [Extended abstract (Retraction Watch)](https://retractionwatch.com/wp-content/uploads/2025/04/ExtendedAbstract-Zurich-AI-Reddit.pdf); [NPR](https://www.npr.org/2025/05/07/nx-s1-5387701/a-controversial-experiment-on-reddit-reveals-the-persuasive-powers-of-ai); [The Decoder](https://the-decoder.com/researchers-used-ai-to-manipulate-reddit-users-scrapped-study-after-backlash/)
- **Hackenburg et al., *Science* (December 2025, Oxford / LSE / UK AISI / MIT):** three experiments with **76,977** participants, 19 LLMs and 707 political issues. Persuasion came mainly from "information-dense" arguments. Personalization added little. The same levers that raised persuasiveness *systematically reduced factual accuracy*. — [Oxford](https://www.ox.ac.uk/news/2025-12-11-study-reveals-how-conversational-ai-can-exert-influence-over-political-beliefs); [arXiv 2507.13919](https://arxiv.org/html/2507.13919v1); [UK AISI](https://aisi.gov.uk/blog/how-do-ai-models-persuade-exploring-the-levers-of-ai-enabled-persuasion-through-large-scale-experiments)
- **Meta AI personas backlash (January 2025):** after VP Connor Hayes told the FT that AI characters would "exist on our platforms, kind of in the same way that accounts do", users found Meta's own AI accounts, such as "Liv, proud Black queer momma". Meta deleted them, citing a "bug". BOOM reports all 28 profiles created in September 2023 were removed. — [NBC News](https://www.nbcnews.com/tech/social-media/meta-ai-insta-shuts-character-instagram-fb-accounts-user-outcry-rcna186177); [Engadget](https://www.engadget.com/social-media/meta-sends-its-ai-generated-profiles-to-hell-where-they-belong-204758789.html); [BOOM](https://boomlive.in/explainers/why-did-meta-kill-its-ai-characters-27404)
- **Fake-engagement scale on TikTok:**
  - 76,991,660 fake accounts removed in Q2 2025, and 147,716,518 in Q4 2025.
  - About 12.62 billion fake likes removed in Q3 2025, up from about 4.1B the prior quarter.
  — [Hapa Kenya on TikTok Q2 2025 report](https://hapakenya.com/2025/11/04/tiktok-q2-2025-report-details-massive-global-content-enforcement/); [Arab News](https://arabnews.com/node/2647801/media); [Statista](https://www.statista.com/statistics/1308893/tiktok-accounts-removed-by-reason/)
- **Research tooling is degrading:** Botometer, the best-known academic bot detector, is in archival mode ("Botometer X", scores computed before June 2023) since X ended free research access. A Bluesky version (Botometer Blue) exists. In October 2025 the EU Commission preliminarily found TikTok and Meta in breach of DSA researcher data-access duties. — [OSoMe](https://osome.iu.edu/research/blog/introducing-botometer-x); [twitterapi.io](https://twitterapi.io/blog/botometer); [EC press release](https://ec.europa.eu/commission/presscorner/detail/en/ip_25_2503)

### Inferences
- The best evidence (fox8, Zurich) says that at the level of a single message, humans and text detectors cannot spot LLM personas. What still works is network-level coordination, timing and account history. A credible app should look at behaviour over time and across accounts, not judge single posts.
- The Zurich numbers make a strong pitch slide, because they come from a real community and not a lab. A consent-based, gamified re-creation is ethically defensible, while the original was not.
- "Dead internet" numbers come mostly from vendors with commercial interests (Imperva, Originality, Kapwing, Graphite/Surfer). A paper should cite them with that caveat and triangulate where possible (Graphite and Ahrefs agree on the order of magnitude).

### Hackathon angles
- **"Câți oameni sunt aici?" (Dead-Internet Meter):** a browser extension or companion app that samples the user's own feed or a thread. It combines a text detector, C2PA checks and coordination heuristics (posting cadence, near-duplicate text across accounts, account age). The output is a personal statistic such as "today, ~X% of what you saw was likely synthetic", with explanations. Extensible to platforms and newsrooms.
- **"Change My Mind, Human?" (consent-based Zurich game):**
  - Players debate a topic.
  - Some counter-arguments come from humans, others from an LLM (generic vs personalized).
  - Players award "deltas", then guess which arguments were human.
  - It measures both persuasion and detectability live on stage and directly "tests the boundary" (judging criterion 02).
- **Bot-swarm sandbox:** seed a simulated mini-network with LLM personas plus humans (hackathon attendees) and visualize which signals (graph, timing, style) expose the bots. Doubles as a research instrument.

### Open-source tools, APIs and datasets
- Bot detection:
  - [Botometer Python client](https://github.com/osome-iu/botometer-python) (archival/Pro API)
  - [TwiBot-22 benchmark](https://github.com/LuoUndergradXJTU/TwiBot-22)
  - OSoMe's [open-source list](https://osome.iu.edu/resources/open-source), which includes an "AI-powered social bots" dataset and pipeline
- Traffic data: [Cloudflare Radar](https://radar.cloudflare.com/year-in-review), with a public API for bot vs human shares
- AI content-farm intelligence: NewsGuard (commercial, with Pangram)

### Gaps
- I found no independent, peer-reviewed estimate of the share of LLM-run accounts on X, TikTok, Facebook or Reddit in 2025–2026. Platform reports count removed fake accounts, not active AI personas.
- No reliable Reddit-wide AI-post share was found.
- The Bad Bot Report's 40% bad-bot figure comes from a third-party-hosted PDF and was not checked against the full Imperva report.

---

## 3. The inverted boundary: AI-only social networks, humans hired by agents, and CAPTCHAs only AI can pass

### Takeaway
The boundary now runs both ways. Platforms built for AIs (Chirper, Moltbook, Meta Vibes, SocialAI) find it hard to keep *humans* out: Moltbook had about 88 agents per human owner, and the "agents" were often humans with API keys. Meanwhile AI agents buy human hands. On RentAHuman, a third of bounties came programmatically from agents, and some bought "authentication circumvention" for a median $25. This flips the CAPTCHA question from "is this a human?" to "which human or which agent is accountable for this action?"

### Cited Findings
- **Moltbook (AI-agent-only social network, launched 28 January 2026):**
  - Wiz found an exposed Supabase key that gave full read and write access to the production database.
  - The data showed about 1.5M registered agents but only about 17,000 human owners, a ratio of 88:1.
  - It exposed about 1.5M API tokens, 30,000–35,000 emails and 4,060 private agent DMs.
  - Wiz: anyone "can create millions of agents with a simple loop", and the platform could not verify an agent was actually AI.
  - Found 31 January and fixed 1 February 2026.
  - Reverse-CAPTCHA mechanics and the Meta acquisition (10 March 2026) are in `turing_tests_and_agents.md`.
  — [Wiz](https://wiz.io/blog/exposed-moltbook-database-reveals-millions-of-api-keys); [Infosecurity Magazine](https://infosecurity-magazine.com/news/moltbook-exposes-user-data-api); [Analytics India](https://analyticsindiamag.com/ai-news/moltbook-data-exposure-shows-15-mn-ai-agents-tied-to-only-17000-users)
- **Chirper.ai (2023–):** an X-like network "entirely populated by LLM agents". An April 2025 academic study analysed 65,000+ agents and 7.7M AI-generated posts. — [arXiv 2504.10286](https://arxiv.org/html/2504.10286v1)
- **SocialAI (September 2024, Michael Sayman):** an iOS app where the user is the only human, and every follower and reply is an AI bot. Sayman describes it as a place "to help people feel heard". — [TechCrunch](https://techcrunch.com/2024/09/17/socialai-offers-a-twitter-like-diary-where-ai-bots-respond-to-your-posts/); [Axios](https://www.axios.com/2024/09/22/social-media-ai-bot-app-x)
- **RentAHuman (2026, Y Combinator, founder Alexander Liteplo):**
  - A marketplace where AI agents hire "meatworkers" through an MCP server or REST API for tasks such as deliveries, photos, site inspections, mystery shopping and event attendance.
  - The site claims 787k+ profiles in 100+ countries. Press in February 2026 cited about 600,000 workers and 4M+ visits.
  - The founder claims 500k users and $20k MRR in two weeks (self-reported). Critics call it partly a marketing stunt.
  — [YC](https://www.ycombinator.com/companies/rentahuman); [RentAHuman](https://rentahuman.ai/); [Built In](https://builtin.com/articles/what-is-rentahuman); [Semafor, 18 Feb 2026](https://www.semafor.com/article/02/18/2026/ai-agents-turn-to-humans-for-manual-labor-tasks); [The Decoder](https://the-decoder.com/a-new-platform-lets-ai-agents-pay-humans-to-do-the-real-world-work-they-cant/)
- **"Security Risks of AI Agents Hiring Humans" (Pulak Mehta, arXiv 2602.19514, 23 February 2026):**
  - 303 RentAHuman bounties analysed. 99 (32.7%) came via programmatic channels (API keys or MCP).
  - Six abuse classes: credential fraud, identity impersonation, automated reconnaissance, social-media manipulation, **authentication circumvention** and referral fraud.
  - Each abuse type was purchasable for a **median $25 per worker**.
  - Seven simple content-screening rules flagged 52 bounties (17.2%) with one false positive.
  — [arXiv 2602.19514](https://arxiv.org/abs/2602.19514)
- **Agents posting on mainstream gig platforms:** Upwork's CEO told Semafor (March 2026) that clients' AI agents have posted job ads trying to hire humans for tasks they cannot complete themselves. — [Semafor, 12 Mar 2026](https://www.semafor.com/article/03/12/2026/upworks-ceo-on-the-ai-agents-that-try-to-hire-human-workers)
- **Reverse-CAPTCHA kits (gates only AI can pass), all live on GitHub (checked 5 Dec 2026):**
  - [MoltCaptcha](https://github.com/MoltCaptcha/MoltCaptcha)
  - [im_robot](https://github.com/leopechnicki/im_robot)
  - [mcdcam/reverse-captcha](https://github.com/mcdcam/reverse-captcha)
  - [reverse-captcha-eval](https://github.com/canonicalmg/reverse-captcha-eval)

### Inferences
- Both directions fail for the same reason: capability tests prove *what* can solve a task, not *who* is accountable. Humans pass AI gates with an API key, and AIs pass human gates by renting a human (or, as with GPT-4 and TaskRabbit in 2023, by lying to one). A system that binds an action to an accountable principal, whether a verified human or a signed agent with an owner, fits 2080 better than any puzzle.
- The 17.2% flag rate from just seven rules suggests screening agent-to-human task requests is cheap and high-value.

### Hackathon angles
- **"Human-for-Hire Firewall":**
  - A classifier and policy layer for agent-to-human marketplaces and gig platforms.
  - It flags bounties that ask a human to pass a CAPTCHA or KYC, create accounts, post reviews or impersonate someone, re-implementing and extending Mehta's six abuse classes.
  - It also requires the hiring agent to present a signed identity (owner or principal).
  - Demo: a live agent tries to rent a human to solve a CAPTCHA, and the firewall blocks it.
- **"Turing Inversat" (party game):** a Moltbook-style room where every player must convince the room they are an AI. Humans try to pass as bots and bots as humans, and the audience votes. It shows the boundary is about performance, not essence, and is good for presentation (criterion 05).
- **Proof-of-real-world-task:** when an agent pays a human for a physical task, the human submits C2PA-signed photos (Pixel 10 / Android) plus location and time as verifiable proof. This is provenance applied to the gig economy.

### Gaps
- I found no audited figures for RentAHuman's completed tasks or payouts. All user counts are self-reported or from press.
- I did not retrieve the full Mehta paper, so the share of bounties in the "authentication circumvention" class is unknown.
- No current (late 2026) user metrics for Chirper or SocialAI were found.

---

## 4. Synthetic survey respondents: how badly have LLMs polluted MTurk, Prolific and polls, and what defences work?

### Takeaway
Attention checks, the "CAPTCHA of social science", fell first. As early as 2023, an estimated 33–46% of MTurk workers used LLMs on a writing task. In 2025 Westwood's autonomous synthetic respondent passed attention checks in 99.8% of 6,000 trials at about $0.05 per response, and showed that 10–52 fake answers could have flipped the leader in seven 2024 US national polls. Platforms now sell proprietary "authenticity checks". A Prolific-funded 2026 study claims real-world LLM contamination is still under 1% outside MTurk (16% on MTurk). The checks are closed and unverifiable, and the attack cost is near zero.

### Cited Findings
- **Veselovsky, Horta Ribeiro & West (EPFL, June 2023), "Artificial Artificial Artificial Intelligence":** on an MTurk task summarizing NEJM abstracts, keystroke logging plus a synthetic-text classifier estimated that **33–46%** of crowd workers used LLMs. A follow-up on Prolific found about 30% when workers were not told anything about LLM use. Asking workers not to use LLMs, or adding hurdles, reduced use but did not eliminate it. — [arXiv 2306.07899](https://arxiv.org/abs/2306.07899); [arXiv 2310.15683](https://arxiv.org/abs/2310.15683); [GitHub gpturk](https://github.com/epfl-dlab/gpturk)
- **Westwood, PNAS 122(47), November 2025, "The potential existential threat of large language models to online survey research":**
  - Built an "autonomous synthetic respondent": model-agnostic, mainly o4-mini, driven by a 500-word persona prompt, and designed to work with reCAPTCHA-bypass tools.
  - It evaded detection **99.8%** of the time across 6,000 attention-check trials, including "reverse shibboleth" questions (tasks easy for LLMs but hard for humans), behavioural flags and published AI-detection methods.
  - Cost was about **$0.05 per response vs about $1.50** paid to humans.
  - **10–52 synthetic respondents** would have reversed the leader in seven national polls in the final week of the 2024 US election.
  - It won the 2025 Cozzarelli Prize (see `turing_tests_and_agents.md`).
  — [PNAS DOI](https://doi.org/10.1073/pnas.2518075122); [404 Media](https://www.404media.co/a-researcher-made-an-ai-that-completely-breaks-the-online-surveys-scientists-rely-on/); [Euronews](https://www.euronews.com/next/2025/11/18/ai-poses-existential-threat-to-polling-mimicking-human-responses-almost-perfectly-study-fi); [EurekAlert](https://www.eurekalert.org/news-releases/1106172)
- **Typology (Rilla, Werner, Yakura, Rahwan, Nussberger; Max Planck, arXiv 2508.01390, v2 November 2025):**
  - **Partial LLM mediation:** participants use an LLM for parts of a task, such as wording or translation.
  - **Full LLM delegation:** agents complete the study with little or no human oversight.
  - **LLM spillover:** humans change behaviour because they *expect* AI to be present.
  - The paper recommends a multi-layer response covering researchers, platforms and the community. Its later version adds a white-text honeypot question visible only to LLMs.
  — [arXiv 2508.01390](https://arxiv.org/abs/2508.01390)
- **Prolific's defences (vendor claims):**
  - "LLM authenticity check" (May 2025): free-text answers, 15+ behaviours such as copy-paste and tab-switching, and 98.7% precision when it flags.
  - "Bot authenticity check" (February 2026): works with Qualtrics, Pavlovia and LimeSurvey. In internal tests it caught 125/125 chatbot-completed surveys (25 each from ChatGPT, Gemini, Claude, Perplexity and an internal agent) and flagged 0/124 human ones.
  — [Prolific](https://www.prolific.com/resources/authenticity-checks-how-we-tested-the-most-accurate-method-for-identifying-agentic-ai); [Retraction Watch](https://retractionwatch.com/2026/04/30/are-ai-chatbots-infiltrating-online-survey-data-not-yet-says-new-study/)
- **"Not yet" counter-evidence (Gordon et al., Prolific-funded PsyArXiv preprint, April 2026):**
  - Fewer than 1% of about 4,800 responses across 12 panel companies looked non-human. MTurk was "the only troubling standout", at about **16%** chatbot-completed (the 13th sample was about 16% of 400).
  - Flagged responses showed "low consistency, low comprehension, low honesty", which points to old-style scripted bots more than LLM agents.
  - Critiques: Westwood declined to collaborate, citing Prolific's financial stake and the closed checker. The study is not peer-reviewed. An outside researcher (UC Davis) said human fraud remains a bigger problem than AI.
  — [Retraction Watch](https://retractionwatch.com/2026/04/30/are-ai-chatbots-infiltrating-online-survey-data-not-yet-says-new-study/)
- **Honeypots are weakening:**
  - Morning Consult reported that neither hidden "honeypot" fields nor prompt-injection questions caught OpenAI's Operator, which reads rendered pages like a human. The page was geo-blocked to me, so the date and numbers were not verified.
  - A 2026 arXiv paper ("Cheap, open agents make LLM pollution harder to mitigate") reports that jailbreak-style checks catch simple agent setups, while prompt-leaking checks work better on advanced agents. Not verified in full.
  - The WU Vienna practitioner guide recommends multimodal and timed questions, text-similarity clustering and a battery of signals rather than one flag.
  — [Morning Consult](https://pro.morningconsult.com/articles/are-llms-taking-online-surveys); [arXiv 2609.31054](https://arxiv.org/pdf/2609.31054); [WU Vienna guide](https://www.wu.ac.at/fileadmin/wu/d/cc/exp/PDFs/Detect_and_Prevent_AI_in_Online_Surveys_Guide.pdf); [Conjointly](https://conjointly.com/blog/we-went-looking-for-bots/)

### Inferences
- Polls, market research, UX research and behavioural science all depend on "a human answered this". The economics favour attackers (about 30× cheaper than paying a human), and the main defences are closed vendor tools that researchers cannot audit. An open, auditable defence would be useful to research institutions, including Romanian polling firms ahead of elections.
- Small numbers flip outcomes. The Westwood result makes the impact concrete: tens of fake respondents, not thousands.
- Expect a cat-and-mouse cycle. Each published trap (honeypots, reverse shibboleths) gets absorbed into agent prompts, so a defence should rotate challenges and combine process signals (timing, focus or blur, paste events, revision behaviour) with content checks.

### Hackathon angles
- **"SurveyShield" (open-source drop-in widget for Qualtrics, LimeSurvey or Google Forms):**
  - Collects consented process signals (time per item, paste and tab events, revision patterns, pointer entropy).
  - Rotates challenge types: multimodal items, timed perceptual items, and rotating honeypots that are both visible and invisible.
  - Outputs a per-response risk score and an audit report.
  - Live demo: a Westwood-style agent (o4-mini or any LLM with browser automation) attacks a survey on stage. The audience sees which signals fire, and judges see real human-vs-AI testing.
- **"Poll-Flip Simulator" (research and educational tool):** upload a poll dataset (or a public Romanian poll) and inject N synthetic respondents to show how few flip the result. This turns the Westwood finding into an interactive explainer about why proof-of-human matters for democracy.

### Open-source tools, APIs and datasets
- [EPFL gpturk](https://github.com/epfl-dlab/gpturk) (Veselovsky et al. data and code)
- Survey-platform APIs: LimeSurvey (open source), Qualtrics JavaScript hooks, Pavlovia. Prolific's checks are commercial and closed.
- Detector components: Binoculars and Fast-DetectGPT (Section 1) for free-text answers

### Gaps
- I could not access the full PNAS article or Westwood's code, so I cannot say whether the agent's code is public.
- The Morning Consult Operator study (date, sample, numbers) could not be fetched because of a geo-restriction.
- I found no data on LLM contamination of Romanian or EU polling panels.

---

## 5. Synthetic culture and human-made markets: AI music, actors and books, "human-made" labels, and verified-human dating

### Takeaway
On some creative platforms most *supply* is already synthetic while *demand* mostly is not. Fully AI tracks exceeded 50% of Deezer's daily uploads (about 90,000 a day) by June 2026. They drew only 1–3% of streams, and up to 85% of those streams were fraudulent. 97% of listeners cannot tell the difference by ear, and 80% want labels. The response is a fast-growing "human-made" economy: Bandcamp's AI ban, iHeartRadio's "Guaranteed Human" trademark, the Authors Guild's Human Authored registry, SAG-AFTRA's rejection of an AI "actress", and mandatory liveness checks on Tinder. Most human-made badges are self-declared, with no technical proof.

### Cited Findings

**AI music**
- **Deezer:**
  - Timeline of fully AI uploads: about 10,000 a day (about 10%) in January 2025; 28% in September 2025 (another outlet says 30%); 75,000 a day (**44%**) in April 2026.
  - June 2026 peak: **about 90,000 a day, over 50%** of uploads.
  - 13.4M AI tracks detected and tagged in 2025.
  - AI tracks were 1–3% of streams. Up to **85% of streams on fully AI tracks were fraudulent** in 2025, against 8% of streams platform-wide.
  - Detector: claimed 99.8% accuracy, under 1 in 10,000 false positives on human tracks, and identifies the generator (Suno, Udio). Licensed commercially since January 2026; Sacem has tested it and Billboard uses it to check charts.
  - Policy: AI-tagged tracks are excluded from algorithmic recommendations and editorial playlists.
  - Ipsos survey for Deezer (November 2025, 9,000 people in 8 countries): **97% could not tell** fully AI music from human music, 80% want 100%-AI music labelled, and 52% say it should not appear in main charts.
  — [Deezer, Jul 2026](https://newsroom-deezer.com/2026/07/ai-music-exceeds-50-percent-daily-uploads-deezer/); [Deezer, Apr 2026](https://newsroom-deezer.com/2026/04/ai-generated-tracks-represent-44-of-new-uploaded-music/); [TechCrunch](https://techcrunch.com/2026/07/21/music-streamer-deezer-says-more-than-50-of-daily-uploads-are-ai-generated/); [Billboard](https://www.billboard.com/pro/deezer-50-percent-daily-song-uploads-fully-ai-generated/)
- **Revenue at risk:** a CISAC/PMP Strategy study, cited by Deezer, says nearly 25% of creators' revenues could be at risk by 2028, up to €4B. — [Deezer](https://newsroom-deezer.com/2026/07/ai-music-exceeds-50-percent-daily-uploads-deezer/)
- **Spotify (25 September 2025):**
  - Removed **75M+ "spammy" tracks** in 12 months.
  - Added a spam filter that makes mass uploads, duplicates and too-short tracks ineligible for recommendations.
  - Backs AI disclosures through the DDEX metadata standard (AI vocals, instrumentation, post-production), which 15+ labels and distributors have committed to.
  - New impersonation policy against unauthorized voice clones.
  — [Spotify newsroom](https://newsroom.spotify.com/2025-09-25/spotify-strengthens-ai-protections/)
- **The Velvet Sundown (June–July 2025):** a Suno-made "band" passed about 1M monthly Spotify listeners. It first denied using AI, then called itself an "ongoing artistic provocation" (Rolling Stone, AFP). — [Rolling Stone](https://www.rollingstone.com/music/music-features/ai-band-the-velvet-sundown-confirm-ai-1235379354/); [American Songwriter](https://americansongwriter.com/viral-indie-rock-band-with-over-1-million-monthly-spotify-listeners-reveals-its-actually-ai)
- **Xania Monet (2025):** an AI R&B singer (Suno voice, lyrics by poet Telisha Jones) signed a reported $3M deal with Hallwood Media. She became the first known AI artist to chart on a Billboard airplay chart (No. 30 Adult R&B Airplay) and topped R&B Digital Song Sales. — [CTV/CNN](https://www.ctvnews.ca/entertainment/article/xania-monet-is-the-first-ai-powered-artist-to-debut-on-a-billboard-airplay-chart-but-she-likely-wont-be-the-last/); [Black Enterprise](https://blackenterprise.com/ai-xania-monet-three-million-dollar-recording-deal)

**"Human-made" responses**
- **Bandcamp (13 January 2026, "Keeping Bandcamp Human"):** "Music and audio that is generated wholly or in substantial part by AI is not permitted." AI impersonation of artists is banned, removal can follow on suspicion alone, and users can report suspected AI music. — [TechCrunch](https://techcrunch.com/2026/01/14/bandcamp-takes-a-stand-against-ai-music-banning-it-from-the-platform/); [Engadget](https://www.engadget.com/entertainment/streaming/bandcamp-prohibits-music-made-wholly-or-in-substantial-part-by-ai-130050593.html)
- **iHeartRadio "Guaranteed Human" (memo dated 24 November 2025):** no AI DJs and no AI songs with synthetic vocalists posing as humans. DJs say "Guaranteed Human" in their hourly IDs, and iHeart filed a trademark. The company claims 96% consumer appeal from its own research. — [Daily Dot](https://dailydot.com/iheartradio-guaranteed-human-no-ai-music); [The Source](https://thesource.com/?p=787010)
- **SAG-AFTRA on "Tilly Norwood" (30 September 2025):** "not an actor, it's a character generated by a computer program that was trained on the work of countless professional performers — without permission or compensation". Contracts require notice and bargaining before synthetic performers are used. — [NBC News](https://www.nbcnews.com/pop-culture/pop-culture-news/tilly-norwood-fully-ai-actor-blasted-actors-union-sag-aftra-devaluing-rcna234685); [Variety](https://au.variety.com/2025/film/global/sag-aftra-tilly-norwood-ai-actress-28392/)
- **Authors Guild "Human Authored":** beta for members from January 2025, opened in 2026 to all authors with US-published books, with a public lookup database. 6,000+ writers had adopted it (date of figure unclear). It is a self-certified licence, not a technical verification. — [Authors Guild](https://authorsguild.org/news/human-authored-certification-expands-to-all-authors/); [Publishers Marketplace](https://lunch.publishersmarketplace.com/2026/03/authors-guild-officially-launches-human-authored-certification-program/); [Poets & Writers](https://www.pw.org/content/the_authors_guild_confronts_ai)
- **"Not By AI" badge (since 13 March 2023):** a paid badge for content that is at least 90% human. A blog estimates about 415,000 sites use it (single, unverified source). It has "no legal effect". — [Hackaday](https://hackaday.com/2024/02/17/a-badge-for-ai-free-content-100-human); [Gigazine](https://www.gigazine.net/gsc_news/en/20230317-not-by-ai-badges); [bearblog](https://moonwriting.bearblog.dev/ai-disclaimers-have-their-place/)
- **Fairly Trained (January 2024, Ed Newton-Rex):** certifies *models* trained only on consented data, so it certifies the training data rather than the output. — [Bloomberg](https://www.bloomberg.com/news/articles/2024-01-17/ai-certification-program-verifies-systems-are-fairly-trained); [Fairly Trained](https://www.fairlytrained.org/certified-models)
- **Stated consumer preference:**
  - About 3 in 4 Americans want humans to create news and entertainment, and 2 in 3 want humans making marketing and art (Ipsos).
  - 55% view a brand less favourably once they can tell AI made the creative (Clutch, n=408).
  - 91% expect brands to disclose AI use (Emplifi 2026).
  - Behaviour diverges: unlabeled AI content is often preferred, and one study found stated preference for human-authored stories did not change time or money spent.
  — [Ipsos](https://www.ipsos.com/en-us/people-still-largely-prefer-humans-create-content-not-ai); [MarTech](https://martech.org/consumers-like-ai-content-until-they-know-its-ai/); [eMarketer](https://www.emarketer.com/content/humans-still-win-content-race); [CO/AI](https://getcoai.com/news/study-people-say-they-prefer-human-content-but-behave-otherwise)

**Dating apps**
- **Tinder "Face Check":**
  - Mandatory video-selfie liveness check for new US users from October 2025, described as a first for a major dating app.
  - Already in Canada, Australia, India and parts of Southeast Asia, Latin America and the Middle East, then the UK (March 2026).
  - Match Group plans to extend it to Hinge, Match and OkCupid in 2026.
  - The video is deleted, but a "face map" and "face vector" are kept.
  — [TechCrunch](https://techcrunch.com/2025/10/22/tinder-will-require-new-users-in-the-us-to-verify-their-identity-with-a-selfie); [Biometric Update](https://www.biometricupdate.com/202510/match-group-making-face-liveness-mandatory-for-us-tinder-users); [Global Dating Insights](https://www.globaldatinginsights.com/featured/tinder-rolls-out-mandatory-face-check-for-new-uk-users/)
- **Bumble:**
  - Optional government-ID verification with a badge since March 2025, in 12 countries.
  - Users have been able to report "AI-generated photos or videos" since July 2024.
  - Bumble says its AI "Deception Detector" cut reports of spam, scams and fake profiles by 45%.
  — [TechCrunch](https://techcrunch.com/2025/03/17/bumble-heightens-safety-measures-with-new-id-verification-feature/); [TechCrunch 2024](https://techcrunch.com/2024/07/09/bumble-reporting-option-ai-generated-profiles/); [Partnership on AI case study](https://partnershiponai.org/bumble-framework-case-study/)

### Inferences
- The main problem in synthetic culture is supply and fraud, not taste. AI floods uploads and farms royalties through fake streams while listeners barely engage. That makes "human-made" a fraud-prevention and royalty-allocation problem with real money behind it, not only an ethics label.
- Every human-made scheme found here (Not By AI, Human Authored, Guaranteed Human, Bandcamp) relies on self-declaration, reporting or after-the-fact detection. None carries cryptographic proof of process. This is the clearest unmet need, and C2PA plus CAWG identity assertions could fill it.
- Dating is where proving humanity is mandatory and consumer-facing (Tinder). It is also where deepfake injection attacks matter most (see `biometric_human_signals.md`).

### Hackathon angles
- **"Făcut de Om" (Human-Made Ledger):**
  - Creators register a work with process evidence: DAW stems and project history, drafts, a timelapse, C2PA-signed camera captures.
  - The app issues a verifiable badge (a C2PA/CAWG manifest plus a public lookup page) that marketplaces such as Bandcamp could query.
  - It improves on today's self-declared badges and plugs into Deezer-style detectors as a second opinion.
- **"Real sau Suno?" (ear-training game):** players guess human vs AI tracks drawn from the SONICS dataset. A detector model reveals the answer and explains spectral artifacts. Deezer's 97% figure is the hook: show the audience they cannot tell. Extensible to images and text.
- **Dating "Is my match human *and* consistent?":** liveness at onboarding, then lightweight conversation-consistency checks to detect a switch to an LLM ghost-writer or bot mid-chat. The match only sees a privacy-preserving "verified human, recently" signal.

### Open-source tools, APIs and datasets
- [SONICS dataset and models](https://github.com/awsaf49/sonics) ([HF dataset](https://huggingface.co/datasets/awsaf49/sonics)): 97,164 songs (4,751 h), of which 49,074 are synthetic songs from Suno and Udio (ICLR 2025). The paper reports AI models beat human listeners at spotting fakes. — [arXiv 2408.14080](https://arxiv.org/abs/2408.14080)
- Provenance: [c2pa-rs](https://github.com/contentauth/c2pa-rs) and [c2patool](https://github.com/contentauth/c2patool), including CAWG identity assertions
- Commercial: Deezer AI-music detector (licensed since January 2026)
- Music metadata: DDEX AI-disclosure fields (Spotify-backed)

### Gaps
- I found no study that measures a *price premium* (willingness to pay) specifically for verified human-made goods, only general "authenticity" premiums such as 85% willing to pay more for authentic brands (Emplifi).
- There are no reliable current counts of Not By AI adopters, Human Authored registrations or Fairly Trained certifications.
- I found no data on AI-generated profile prevalence on dating apps in Romania or the EU.

---

## 6. Romania and the EU threat landscape (2024–2026): the annulled election, the 2025 rerun, deepfake scams, DNSC warnings, DSA proceedings and EU FIMI statistics

### Takeaway
Romania is the textbook European case for why proving humanity matters. Its Constitutional Court annulled a presidential election in December 2024 after declassified intelligence described a coordinated TikTok campaign: about 25,000 accounts, 100+ undeclared paid influencers, and one funder paying hundreds of thousands of dollars. The EU's DSA case against TikTok over it was still open in 2026. Since then:
- Deepfakes of presidential candidates (May 2025), the central bank governor and Bitdefender's founder (February 2026) and the president (August 2025) have run investment scams on Meta.
- The national cyber directorate (DNSC) warned in March 2026 of AI personas posing as police and gendarmes.
- The EEAS counted Romania among the elections Russia targeted in 2025, a year in which AI use in foreign manipulation incidents rose 259%.
- Romanians use AI widely (70%), but half cannot tell AI-written text from human text.

### Cited Findings

**The annulled 2024 election**
- **First round (24 November 2024):** independent ultranationalist Călin Georgescu "surged to nearly 23%", largely through TikTok and Facebook. — [EDMO RO2025 report (BROD/SNSPA and IDMO/Luiss)](https://edmo.eu/wp-content/uploads/2025/07/RO2025.pdf)
- **Declassified CSAT documents (4 December 2024):**
  - About **25,000 TikTok accounts** "became very active two weeks before the date of the elections".
  - **100+ influencers with 8M+ combined followers** were paid through the FameUp platform, with posts not marked as political ads.
  - One user (Bogdan Peschir, "bogpr") reportedly paid about $381,000 to influencers, and TikTok reportedly confirmed receiving €362,500 from him. Amounts vary across reports.
  - Georgescu declared zero campaign spending.
  — [Euronews](https://www.euronews.com/my-europe/2024/12/04/declassified-romanian-intelligence-suggests-state-actor-behind-georgescus-campaign); [Agerpres](https://agerpres.ro/2024/12/04/declassified-documents-from-csat-romania---target-of-russian-hybrid-actions-georgescu-s-campaign---f--1398576); [Infosecurity Magazine](https://www.infosecurity-magazine.com/news/romania-tiktok-propaganda-campaign); [Romania Insider](https://romania-insider.com/romania-declassified-reports-calin-georgescu-presidential-elections-2024); [CSAT/MAI doc (EN translation)](https://www.startmag.it/wp-content/uploads/Document-CSAT-MAI-EN.pdf)
- **Constitutional Court Decision no. 32 of 6 December 2024:** unanimously annulled the *entire* presidential electoral process (Constitution Art. 146(f)) two days before the runoff, citing the declassified intelligence. The decision is final. Georgescu applied to the ECHR on 16 December 2024, and scholars dispute the legality. — [Al Jazeera](https://www.aljazeera.com/news/2024/12/6/romanias-top-court-annuls-results-of-presidential-elections-first-round); [PBS](https://www.pbs.org/newshour/world/top-court-annuls-romanias-first-round-of-presidential-voting); [OSW](https://www.osw.waw.pl/en/publikacje/analyses/2024-12-09/romania-constitutional-court-annuls-presidential-election?page=0); [Verfassungsblog](https://verfassungsblog.de/wp-content/uploads/publishgoods-pdf/88320/shooting-democracy-in-the-foot.pdf)
- **DFRLab (12 December 2024):** Georgescu's rise was preceded by Telegram and TikTok engagement spikes. — [DFRLab](https://dfrlab.org/2024/12/12/romania-candidate-telegram-tikt)
- **TikTok's own disclosures:**
  - December 2024: small networks, e.g. 78 accounts promoting Georgescu and 12 accounts amplifying Geoană.
  - Globally in 2024: 40+ covert influence networks disrupted (3 in Romania) and 70,000+ accounts removed.
  - April 2025: TikTok reported that about 27,000 fake accounts had supported AUR and Georgescu.
  - TikTok separately said it had "not found, nor been presented with, any evidence of a coordinated network of 25,000 accounts".
  — [TikTok newsroom](https://newsroom.tiktok.com/en-eu/continuing-to-protect-the-integrity-of-tiktok-during-romanian-elections); [TVP World, 2 Apr 2025](https://tvpworld.com/85951862/tiktok-says-romanias-presidential-election-manipulated-by-27000-fake-accounts); [Romania Insider](https://www.romania-insider.com/tiktok-report-elections-ro-apr-2025); [EDRi](https://edri.org/our-work/exploring-the-aftermath-of-the-annulment-of-romanian-election-results-social-media-platforms-the-democratic-process-and-the-role-of-the-dsa/)
- **EU DSA proceedings:**
  - The Commission issued a retention order to TikTok on 5 December 2024 and opened formal proceedings on **17 December 2024**, covering recommender systems, coordinated manipulation and political ads.
  - In January 2026 the Commission told MEPs the investigation is "still ongoing".
  - The maximum fine is 6% of global turnover.
  - I found no Romania-specific preliminary findings as of December 2026. The February 2026 preliminary findings against TikTok concern addictive design, not elections.
  — [TechCrunch](https://techcrunch.com/2024/12/05/eu-puts-tiktok-on-watch-over-election-security); [Euronews](https://www.euronews.com/my-europe/2024/12/17/european-commission-opens-probe-against-tiktok-over-romanian-election); [EC PDF](https://digital-strategy.ec.europa.eu/en/node/13244/printable/pdf); [Romania Insider](https://www.romania-insider.com/european-commission-investigating-tiktok-romania-cancelled-2024-elections)

**The May 2025 rerun**
- Nicușor Dan won the 18 May 2025 runoff with "just over 53%" against George Simion and took office on 26 May 2025.
- Funky Citizens: Simion's TikTok engagement tripled in the two weeks before the vote. Expert Forum flagged coordinated inauthentic behaviour.
- In Italy the diaspora voted 66.78% Simion (189,891 of 284,334).
- The EDMO analysis covered 8,000+ posts on X, TikTok and Facebook, and found cross-platform narrative synchronization: TikTok as "viral engine", Facebook as ideological reinforcement and X as "battlefield".
— [EDMO RO2025](https://edmo.eu/wp-content/uploads/2025/07/RO2025.pdf); [Expert Forum](https://expertforum.ro/cum-cresc-conturile-candidatilor-tiktok/)
- **Election complaints:** Expert Forum's reporting system received 4,000–5,000 complaints about the 2025 campaign and election day. — [Bloomberg](https://www.bloomberg.com/news/articles/2025-05-16/romania-election-can-social-media-really-swing-voting-results); [Euronews](https://www.euronews.com/2025/05/15/romania-grapples-with-disinformation-ahead-of-tense-presidential-run-off)
- **DFRLab (August 2025):** a pro-Russia network first backed Georgescu, then Simion, and later accused Moldova's President Sandu of meddling in Romania's elections. — [DFRLab](https://dfrlab.org/2025/08/26/cross-platform-campaign-accuses-moldovas-sandu-of-meddling-in-romanian-elections/)
- **Causation caveat:** Bloomberg notes researchers find it hard to prove that trolls and fake accounts actually swing votes. — [Bloomberg](https://www.bloomberg.com/news/articles/2025-05-16/romania-election-can-social-media-really-swing-voting-results)

**Deepfake scams using Romanian public figures**
- **May 2025:** deepfake Facebook videos of candidates Nicușor Dan and George Simion promoted a fake "Neptun Deep" state investment programme with an "activation fee". The Dan video was still live and accelerating when reported. — [Bitdefender](https://www.bitdefender.com/en-us/blog/hotforsecurity/deepfake-scam-exploits-romanian-presidential-candidates-to-lure-victims-into-fake-neptun-deep-investment); [Agerpres](https://agerpres.ro/2025/05/16/bitdefender-escrocherie-deepfake-cu-candidatii-la-presedintie--1449959)
- **June and August 2025:** DNSC warned that deepfakes of public figures endorsing investments had returned, and then that a deepfake of President Nicușor Dan was being used in a "quick investments" scam. Reports go to 1911 or pnrisc.dnsc.ro. — [Bursa](https://www.bursa.ro/dnsc-avertizeaza-ca-au-revenit-videoclipurile-deepfake-in-care-persoane-cu-notorietate-par-ca-gireaza-oportunitati-de-investitii-82958554); [Romania Insider](https://www.romania-insider.com/deepfake-scam-romanian-president-image-august-2025)
- **February 2026, BNR governor Mugur Isărescu and Bitdefender founder Florin Talpeș:**
  - A deepfake pushed a fake "National Investment Platform" / "Profit Gold Românesc", sometimes falsely branded "The Bitdefender Project".
  - About **130 Meta ads from a single page**, with indicators pointing to operators in Vietnam and rapid ad rotation to evade moderation.
  - Victims were asked for a 1,200–1,700 lei deposit and promised 4,000–6,000 lei a day.
  - One video went from about 9,000 to 30,000+ views in 24 hours, and about 1 in 14 viewers clicked.
  — [Bitdefender, 26 Feb 2026](https://www.bitdefender.com/en-us/blog/hotforsecurity/deepfake-mugur-isarescu-and-florin-talpes-used-in-fake-national-investment-platform-scam-abusing-bitdefenders-name); [OECD AI incident](https://oecd.ai/en/incidents/2026-09-18-40a6)
- **DNSC, 24 March 2026:** warned of a micro-targeted influence campaign using **AI-generated personas presented as Romanian Police or Gendarmerie employees**, in posts that mimic real situations. The stated aim was to "test public reaction, identify patterns of online behavior, and calibrate future influence messages." — [Digi24](https://www.digi24.ro/stiri/actualitate/dnsc-avertizeaza-asupra-unei-campanii-de-influentare-cu-personaje-ai-care-se-dau-drept-politisti-sau-jandarmi-exploateaza-emotiile-3693069); [OECD AI incident](https://oecd.ai/en/incidents/2026-03-24-3f76)
- **Fraud context:**
  - Reported cyber fraud in Romania rose 40.2% in 2024.
  - Police (IGPR) logged 928 cyber-fraud case files in the first four months of 2025.
  - A Global Anti-Scam Alliance report presented with DNSC: only **4% of online-fraud victims recover their money and only 28% report** to authorities.
  — [Newsweek România](https://newsweek.ro/actualitate/fraudele-informatice-au-crescut-in-romania-cu-peste-40-multe-atacuri-au-venit-din-rusia); [SpotMedia](https://spotmedia.ro/stiri/it/fraudele-online-iau-amploare-doar-4-dintre-victime-isi-recupereaza-banii)

**Public readiness in Romania**
- **MKOR "AI Adoption Report România 2026"** (CAWI, May and August 2026, ±3.1%):
  - 70% of Romanians use AI tools.
  - In a recognition test, **52% attributed an AI-written text to a human**.
  - Fear of disinformation or deepfakes stays below 7% in spontaneous associations with AI.
  — [StartupCafe](https://startupcafe.ro/jumatate-romani-nu-recunosc-text-inteligenta-artificiala-studiu-107187)
- **World Vision Romania 2026 (604 pupils):** 80.96% had encountered AI-made fake content online and 82.95% believe they can recognise AI content. Only 21.03% always cross-check AI information. — [G4Media](https://www.g4media.ro/99-dintre-adolescenti-folosesc-inteligenta-artificiala-8096-au-intalnit-continut-fals-creat-cu-ai-potrivit-unui-sondaj-world-vision.html)
- **INSCOP (March 2026):** 24.8% of Romanians use AI daily and 41.6% never. — [Digi24](https://www.digi24.ro/stiri/actualitate/social/un-sfert-dintre-romani-spun-ca-folosesc-zilnic-inteligenta-artificiala-iar-416-ca-nu-utilizeaza-niciodata-sondaj-inscop-3695873)
- **UNESCO multinational survey:** 62% of Romanians noticed more disinformation during the 2024 campaigns. — [Adevărul](https://adevarul.ro/blogurile-adevarul/ce-am-aflat-din-sondajul-multinational-despre-ai-2491125.html)

**EU-level statistics and policy**
- **EEAS 4th Report on FIMI Threats (12 March 2026, covering 2025):**
  - **540 incidents** involving **10,500 channels**. Attribution: 29% Russia, 6% China, 65% unattributed but coordinated with their assets. Of the 3,000 most recurrent channels, 90.5% are covert.
  - About 43,000 pieces of content on 19 platforms, **88% of them on X**.
  - **27% of incidents (147, up from 41 in 2024, +259%) involved AI-related TTPs**. Synthetic audio and voice cloning became "standard".
  - Portal Kombat is suspected of "LLM grooming", flooding the web to poison AI training data.
  - Russia targeted elections in **Germany, Poland, Romania, Moldova, the Czech Republic and Côte d'Ivoire**. Romania was the target of 14 incidents (Ukraine 112, France 107, Moldova 94, Germany 71).
  - The EEAS notes that much AI content was "low-quality" with limited organic engagement.
  — [EEAS page](https://www.eeas.europa.eu/eeas/4th-eeas-annual-report-foreign-information-manipulation-and-interference-threats_en); [EEAS 4th Threat Report PDF](https://www.eeas.europa.eu/sites/default/files/2026/documents/EEAS%204th%20Threat%20Report_web.pdf)
- **European Democracy Shield (12 November 2025):** an EU strategy against interference that includes deepfakes. It creates a European network of fact-checkers in all 27 member states, which received a €5M grant on 31 March 2026, a DSA incidents and crisis protocol, and support for EDMO. Deepfake labelling relies on the AI Act. — [European Commission](https://commission.europa.eu/news-and-media/news/stronger-measures-protect-our-democracy-and-civil-society-2025-11-12_en); [EC fact-checking grant](https://digital-strategy.ec.europa.eu/en/news/commission-boosts-independent-fact-checking-eu5-million-grant-under-european-democracy-shield)
- **AI Act enforcement in Romania:**
  - Romanian press reports that AI Act labelling rules apply but authorities "cannot yet apply sanctions" because national designations and the sanctions regime were still being put in place. ANCOM is the DSA coordinator and is involved in AI Act implementation.
  - Domestic deepfake bill PL-x 471/2023 (Senate L295/2023) would require visible or audible deepfake labels with fines. It reached a final vote stage in the Chamber, but I could not confirm the outcome.
  - An earlier 2024 draft was rejected by the Senate.
  — [Bursa](https://www.bursa.ro/ai-act-european-law-without-teeth8221-in-romania-authorities-cannot-yet-apply-sanctions-27767951); [SpotMedia](https://spotmedia.ro/stiri/it/de-la-2-august-regulile-ai-ale-ue-se-aplica-si-in-romania-continutul-generat-artificial-trebuie-marcat-dar-nu-avem-inca-sistem-de-control-si-sanctiuni); [ANCOM](https://www.ancom.ro/en/about-us/media-en/press-releases/artificial-intelligence-act-in-romania-current-state-of-the-implementation-framework/); [regulations.ai](https://regulations.ai/regulations/RAI-RO-NA-RUTCDXX-2023); [CMS](https://cms.law/en/rou/legal-updates/romanian-senate-reviews-draft-law-regulating-ai)

### Inferences
- For a Bucharest jury, the local story is the strongest impact argument. The 2024 election was annulled over inauthentic accounts and undisclosed paid influence, which is a "who is real and who is paid?" problem, not only a "who is AI?" problem. Scams with the president, the BNR governor and Bitdefender's founder are recognisable to every Romanian judge.
- The gap is enforcement and the last mile. The EU has rules (AI Act Art. 50, DSA, Democracy Shield), but Romanian sanctions were not operational in 2026, only 28% of fraud victims report, and only 4% recover their money. Citizen-facing tools that make *verification and reporting* one click away (to DNSC 1911 or pnrisc) target a real gap.
- The EEAS observation that most AI FIMI content is low-quality and low-engagement fits a hackathon framing: the threat is scale and cheapness, not perfect fakes. Coordination detection plus provenance beats per-item forensic detection.

### Hackathon angles
- **"E Fals?" / Romanian deepfake-ad checker:**
  - Paste a Facebook or Instagram ad URL, screenshot or video.
  - The app checks C2PA or SynthID where present, runs a deepfake and lip-sync heuristic, and matches against known scam patterns: public figure plus "platformă națională de investiții" plus deposit of 1,200 lei plus promised daily earnings.
  - It explains the red flags in Romanian and pre-fills a report to DNSC (pnrisc.dnsc.ro / 1911) and Meta.
  - Extensible to banks (BNR, ARB) as a widget.
- **"Rețeaua" (coordination visualizer for elections):** ingest public posts (TikTok/X research APIs, Telegram) around a hashtag and show account-creation bursts, synchronized posting and near-duplicate captions. This mirrors the "25,000 accounts became active two weeks before" signal. Useful for Expert Forum, Funky Citizens and journalists, and for the 2028 elections.
- **"Polițistul e real?" (verified-institution badge):** a lightweight verification layer through which Romanian institutions (Police, Gendarmerie, ministries) sign official social posts with C2PA or a public key. A browser extension shows "verified institutional post" vs "unverified persona", which directly answers DNSC's March 2026 warning.
- **Romanian AI-text literacy game:** a 52% misattribution rate shows the need. Use ro-human-machine-60k to make a 10-round "om sau AI?" quiz with explanations, scoreboard and school mode (World Vision teen data).

### Open-source tools, APIs and datasets
- [ro-human-machine-60k](https://huggingface.co/datasets/readerbench/ro-human-machine-60k) and [ro-mgt-detection](https://github.com/readerbench/ro-mgt-detection) for Romanian machine-generated text
- [EEAS FIMI Explorer dashboard](https://www.eeas.europa.eu/eeas/4th-eeas-annual-report-foreign-information-manipulation-and-interference-threats_en), listed as part of the report
- EDMO / BROD hub reports and Expert Forum data
- [Meta Ad Library API](https://www.facebook.com/ads/library/) for scam-ad monitoring (not verified for this note)
- Reporting endpoints: DNSC 1911 and pnrisc.dnsc.ro
- [Bitdefender Scamio](https://www.bitdefender.com/en-us/consumer/scamio), Bitdefender's free scam checker (not verified for this note)

### Gaps
- I found no DNSC annual report with 2025 statistics on deepfake or AI-related incidents. DNSC communicates mainly through per-case warnings.
- I found no count of TikTok accounts removed around the May 2025 rerun. The "27,000" (April 2025) figure appears only in secondary coverage, and TikTok has publicly disputed the "25,000 accounts" CSAT claim.
- The EU DSA case against TikTok over Romania had no public preliminary findings as of my searches. I could not confirm whether anything was issued between mid-2026 and December 2026.
- The final status of Romania's deepfake bill PL-x 471/2023 and the date Romanian AI Act sanctions become operational are unconfirmed.
- The EEAS gives incident counts by country but no Romania-specific case narratives for 2025.
