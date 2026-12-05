# Proof of Personhood, Identity Rails, and the Deepfake/Liveness Arms Race (state as of 5 December 2026)

Scope note: this file covers personhood credentials, World ID and other proof-of-personhood (PoP) systems, EU/Romanian identity rails, deepfake/injection/liveness, and hiring/exam fraud. Browser rPPG, the iris/pupil science, iProov's 2025/2026 injection statistics and GOTCHA-style challenge-response are covered in `biometric_human_signals.md`, so they appear here only as short cross-references. Unless another date is given, GitHub stars, licences and last-push dates were pulled from the GitHub REST API on 2026-12-05.

---

## 1. Personhood credentials (Adler, Hitzig, Jain et al. 2024): the proposal, critiques and follow-ups 2025-2026

### Takeaway
The PHC paper names two requirements that every later design is measured against: at most one credential per person, and unlinkable per-service pseudonyms. It also explicitly ties PHCs to "verified delegation" to AI agents. By late 2026 the idea has turned into products (World ID 4.0 plus AgentKit, Polkadot Ring-VRF aliases, the EU age-verification ZK app) and new proposals (the "Clear Human Web" built on wallet PID). The published critiques do not dispute the goal. They target issuer power, exclusion, coercion, and the fact that uniqueness and privacy pull against each other.

### Cited Findings
- arXiv:2408.07892, "Personhood credentials: Artificial intelligence and the value of privacy-preserving tools to distinguish who is real online", first submitted 15 Aug 2024; v4 dated 17 Jan 2025. Corresponding authors are Steven Adler, Zoë Hitzig (OpenAI) and Shrey Jain (Microsoft). There are about 32 co-authors, from OpenAI, Microsoft, a16z crypto, Harvard, MIT, Oxford, UC Berkeley, OpenMined, Partnership on AI, the Decentralized Identity Foundation, the Collective Intelligence Project and others. — [arXiv abs](https://arxiv.org/abs/2408.07892); [arXiv HTML v4](https://arxiv.org/html/2408.07892v4)
- Definition: PHCs are digital credentials that let a holder show an online service that they are a real person, not an AI, without disclosing identifying information. Issuers can be governmental or other trusted institutions, local or global, and need not use biometrics. — [arXiv HTML v4](https://arxiv.org/html/2408.07892v4)
- The two foundational requirements:
  - (1) Credential limits: at most one credential per eligible person per issuer.
  - (2) Unlinkable pseudonymity: service-specific pseudonyms that cannot be traced by the issuer or linked across services, "even if providers and issuers collude".
  — [arXiv HTML v4](https://arxiv.org/html/2408.07892v4)
- Claimed benefits: fewer sockpuppets, fewer bot attacks (suspended abusers cannot re-register), and verified delegation to AI agents. Challenges the authors list themselves: equitable access, free expression, checks on issuer and provider power, and robustness to attack and error. — [arXiv HTML v4](https://arxiv.org/html/2408.07892v4)
- Recommendations:
  - Pilot PHCs, for example on top of digital driver's licences.
  - Let PHCs substitute for ID checks where appropriate.
  - Re-examine selfie-based remote identity verification standards.
  - Measure how prevalent deceptive accounts are.
  - Build norms and trust infrastructure for agentic AI.
  Systems cited include British Columbia's Person Credential, W3C VCs and DIDs, the EU Digital Identity Wallet, anonymous credentials, and blockchain PoP. — [arXiv HTML v4](https://arxiv.org/html/2408.07892v4)
- The authors say the paper does not advocate for or against any particular PHC system. They favour multiple issuers with democratic oversight over a single centralised authority. — [arXiv HTML](https://arxiv.org/html/2408.07892)
- Follow-up user study (Ide & Sharma, arXiv:2502.16375, Feb 2025): participants worried about the centralised power of the issuer, uncertain regulation, how authentic PHCs are, and misuse of anonymity. It also found friction from users' misunderstandings. — [arXiv 2502.16375](https://arxiv.org/abs/2502.16375)
- USENIX PEPR 2025 talk "Verifying Humanness: Personhood Credentials for the Digital Identity Crisis" (Sharma): trusted issuers and centralised versus decentralised issuance. — [USENIX PEPR '25](https://www.usenix.org/conference/pepr25/presentation/sharma)
- Follow-up design, "Clear Human Web: Where a Person Vouches for Every Client" (Lorenzo Porcelli, arXiv:2611.06286, 4 Nov 2026):
  - A wallet presents its person identification data (PID) once, to a single issuer that is the only registered relying party.
  - The wallet then receives a bounded number of attribute-free blind-signed tokens, and the browser spends one per gated site.
  - The guarantee is at most k identities per person per site per epoch, with k = 1 optimal if the wallet enforces one pseudonym per person.
  - The optimal variant replaces tokens with a ZK proof of PID possession plus a per-site pseudonym.
  - Single author, v1, no implementation or evaluation reported.
  — [arXiv 2611.06286](https://arxiv.org/abs/2611.06286)
- Older critiques of PoP that apply to PHCs:
  - Bryan Ford's analysis of pseudonym parties: people who are physically or legally unable to attend at the set time are excluded.
  - It is "hard to envision" free and private use of a PoP token by someone under constant surveillance (coercion).
  — [arXiv 2011.02412](https://arxiv.org/pdf/2011.02412); [Wikipedia: Proof of personhood](https://en.wikipedia.org/wiki/Proof_of_personhood)
- "Who Watches the Watchmen?" (arXiv:2008.05300) reviews subjective, social-trust Sybil resistance and its failure modes. — [arXiv 2008.05300](https://arxiv.org/pdf/2008.05300)
- Vitalik Buterin, "What do I think about biometric proof of personhood?" (24 Jul 2023, the day Worldcoin launched):
  - "No ideal form" of PoP exists; he proposes combining social-graph, general-hardware biometric and specialised-hardware biometric approaches.
  - He names four risks of Worldcoin's design: privacy, accessibility, centralisation and security.
  - He also argues that having no PoP at all carries its own risks.
  — [vitalik.eth.limo](https://vitalik.eth.limo/general/2023/07/24/biometric.html); [The Block summary](https://www.theblock.co/amp/post/241088/vitalik-buterin-four-major-risks-worldcoin)
- Essay framing: "uniqueness and privacy pull in opposite directions… the tension does not resolve; it only gets relocated". Biometrics can also fail or exclude people, since some people have no eyes or hands. — [Noema](https://www.noemamag.com/we-need-a-way-to-prove-personhood-online/); [Ontology essay](https://ont.io/news/proof-of-personhood-ai-training/)

### Inferences
- PHCs answer "is there a unique human behind this account?", not "is a human typing right now?". Once agents can be delegated a PHC (which the paper explicitly anticipates), a 2080 adversary does not need to fake a human. It only needs to rent, buy or coerce one. A 2080 design therefore has to rate-limit per human (k = 1 per site per epoch, as in Clear Human Web) and make delegation visible, rather than trying to detect AI.
- Hackathon angle: a "PHC playground" that implements the two requirements live, with a toy issuer, blind-signed tokens or Semaphore group membership, and per-site nullifiers. Then show the attack the paper worries about: one verified human handing their token to 50 agents, and how per-site, per-epoch caps contain it.

### Gaps
- I found no formal published rebuttal of the PHC paper from civil-society groups such as EFF or Access Now (search returned nothing attributable). I did not read Ohlhaver's Harvard Ash Center PoP paper in full.
- No measured deployment of a PHC that satisfies both requirements at national scale was found.

---

## 2. World (ex-Worldcoin) / World ID: Orb, scale, World ID 4.0 and AgentKit, regulatory actions, black markets, SDK usability

### Takeaway
World is the largest PoP network: about 18 million Orb-verified humans, about 39 million network members and more than 475 million World ID proofs as of July 2026. In 2026 it shipped World ID 4.0 (April) and AgentKit (March) to bind agents to verified humans. It is also the most-sanctioned identity project in data-protection history, with suspensions or deletion orders in at least ten jurisdictions since 2023, and it has a documented black market in verified IDs. For a hackathon, IDKit 4.x plus the staging simulator is the fastest real PoP integration available. It needs a small backend, because requests must be signed with an RP key.

### Cited Findings
**Scale and product**
- April 17, 2026: World announced its "most significant World ID protocol upgrade yet", World ID 4.0. It added:
  - multiple authenticators (an open-sourced World ID SDK lets any app become an authenticator);
  - multi-key support, key rotation and recovery, and session management;
  - "human continuity", meaning the same unique human is present across interactions;
  - one-time-use nullifiers;
  - TACEO's distributed OPRF network for proof generation;
  - AgentKit for "human-backed agents".
  "Nearly 18 million people have verified their humanness at an Orb", in 160 countries. Partners named: Tinder, Zoom, Okta, Browserbase, Exa. — [World blog](https://world.org/blog/announcements/world-id-full-stack-proof-of-human)
- July 26, 2026: World raised $52.5M in a one-year-locked token sale led by Pantera, with Bain Capital Crypto, Susquehanna Crypto, Eightco and Selini. Figures given: 39 million+ World Network members, about 18 million Orb-verified, 160 countries, 475 million+ World ID proofs since launch. Enterprise integrations named: Zoom, DocuSign, Okta, Vercel, Tinder. — [BiometricUpdate](https://www.biometricupdate.com/202607/world-raises-52-5m-as-investors-back-proof-of-human-infrastructure-for-ai)
- Conflicting figure: an April 2026 piece says "over 26 million verified humans", which does not match World's own roughly 18 million Orb figure. Treat it as unreliable or as counting lower tiers. — [Glitchwire](https://glitchwire.com/news/world-id-becomes-a-full-stack-proof-of-human/)
- Earlier milestones: 10 million verified in January 2025 (see `biometric_human_signals.md`). US launch on 30 April 2025 in six cities (Atlanta, Austin, LA, Miami, Nashville, San Francisco), not New York. The Orb Mini (phone-shaped) was unveiled with shipping slated for 2026. Also announced: a World Visa card, and Razer, Stripe and Tinder integrations. — [IDTechWire](https://idtechwire.com/world-digital-id-platform-launches-in-six-us-cities-plans-major-expansion/); [Blockworks](https://blockworks.co/news/sam-altman-worldcoin-orb-mini-eye-scan); [The Block](https://www.theblock.co/amp/post/352679/sam-altmans-world-project-launching-in-us-with-plans-for-visa-card-and-tinder-pilot-program)
- World ID credentials in the current docs:
  - Proof of Human: Orb, highest-assurance uniqueness.
  - Proof of Attributes: NFC government-document checks, for age and document-backed access.
  - Proof of Presence: selfie liveness and face similarity, for sign-up and bot defence.
  — [World docs overview](https://docs.world.org/world-id/overview)
- AgentKit (17 March 2026) is a beta toolkit that connects World ID to Coinbase's x402 payment protocol. Verified humans delegate their World ID to agents, which can then show they are human-backed without revealing who the human is. One human can delegate to multiple agents. Platforms can demand micropayments, proof of human backing, or both. Coinbase says x402 had processed more than 100M payments. Access is limited to developers who already hold a verified World ID. The Register's coverage was sceptical. — [The Block](https://www.theblock.co/news/ecosystems/2026-03-17-sam-altman-world-identity-toolkit-ai-bots-coinbase-x402-protocol-393920); [The Defiant](https://thedefiant.io/news/infrastructure/world-launches-agentkit-to-let-ai-agents-carry-proof-of-human-backing); [PYMNTS](https://www.pymnts.com/artificial-intelligence-2/2026/world-and-coinbase-turn-ai-agents-into-trusted-shoppers/); [The Register](https://www.theregister.com/2026/03/17/worldcoin_identity_ai_agents_whatever/)

**Regulatory actions (chronological)**
- Kenya: registration suspended in 2023. On 5 May 2025 the High Court (Justice Aburili) ordered Worldcoin to erase all Kenyan data within seven days. — [CyJurII case commentary](https://www.cyjurii.org/case-laws/case-laws-commentaries/the-worldcoin-case-in-kenya); [FXStreet](https://www.fxstreet.com/cryptocurrencies/news/worldcoin-risks-losing-1b-valuation-as-sam-altmans-update-compounds-bans-in-kenya-and-indonesia-202505062127)
- Spain (AEPD): temporary ban in March 2024, which World challenged in court. On 16 Feb 2026 the AEPD issued a warning over World's planned resumption of Orb processing in Spain. — [BiometricUpdate 2024](https://www.biometricupdate.com/202403/worldcoin-fights-spanish-regulators-ban-in-court); [Digital Policy Alert 2026](https://digitalpolicyalert.org/event/37801-spanish-data-protection-agency-issued-a-warning-to-tools-for-humanity-concerning-the-resumption-of-operations-in-spain-for-the-world-project)
- Portugal (CNPD): 90-day stop on biometric collection in March 2024, after more than 300,000 Portuguese had given iris data and minors had been scanned. I found no source on how it ended. — [TechCrunch](https://techcrunch.com/2024/03/26/worldcoin-portugal-ban/); [BiometricUpdate](https://www.biometricupdate.com/202403/portugal-orders-worldcoin-to-stop-collecting-iris-biometrics-for-90-days); [Portugal Resident](https://www.portugalresident.com/portugals-data-regulator-suspends-iris-scanning-project/)
- Hong Kong (PCPD): on 22 May 2024 it ordered all iris and face scanning to stop after finding at least 8,302 people scanned. It called the collection "unnecessary and excessive", including retention for up to 10 years for AI training. — [The Block](https://www.theblock.co/post/295910/hong-kong-orders-worldcoin-halt-operations)
- Germany (BayLDA, lead EU authority): on 19 Dec 2024 it ordered a GDPR-compliant deletion procedure. It ordered erasure of iris codes collected 24 Jul 2023 to 13 Dec 2024 that were still used for passive comparison. It reprimanded World for storing iris codes in plain text from 24 Jul 2023 to 14 May 2024 (an Art. 32 breach). World appealed to the Ansbach court to settle whether its MPC system counts as "anonymisation". In July 2025 the appeal was still pending, and World paused German operations for an Orb update. I found no 2026 court ruling. — [BayLDA press release (EN, PDF)](https://lda.bayern.de/media/pm/pm2024_08_en.pdf); [EDPB decision](https://edpb.europa.eu/system/files/2025-02/decision1594_0.pdf); [TechCrunch](https://techcrunch.com/2024/12/19/worldcoin-must-let-europeans-comprehensively-delete-their-data-under-privacy-order); [BiometricUpdate Jul 2025](https://www.biometricupdate.com/202507/world-pauses-german-operations-for-orb-update-amid-regulatory-faceoff)
- Brazil (ANPD), January 2025: ordered World to stop compensating people (in tokens) for biometric data, with fines of BRL 50,000 per day. — [CoinGeek](https://coingeek.com/worldcoin-ordered-to-suspend-incentives-for-biometric-data/); [Laika Labs summary](https://laikalabs.ai/news/worldcoin-regulatory-bans-privacy-concerns-2024-2025)
- Indonesia (Komdigi), May 2025: suspended registration, because the local affiliate PT Terang Bulan Abadi lacked an Electronic System Operator certificate. — [FXStreet](https://www.fxstreet.com/cryptocurrencies/news/worldcoin-risks-losing-1b-valuation-as-sam-altmans-update-compounds-bans-in-kenya-and-indonesia-202505062127)
- Philippines (NPC), October 2025: immediately executory cease-and-desist order to stop all Orb scanning and pull World App from Philippine app stores. TFH said it would seek reconsideration; I found no outcome. — [BusinessWorld](https://bworldonline.com/the-nation/2025/10/09/704329/tools-for-humanity-asked-to-stop-operations/); [GMA](https://www.gmanetwork.com/news/topstories/nation/961830/npc-orders-tools-for-humanity-to-stop-operations-over-data-privacy-concerns/story/); [NPC](https://privacy.gov.ph/npc-issues-cease-and-desist-order-against-tools-for-humanity/)
- Colombia (SIC): Resolution 78798 of 3 Oct 2025 ordered the "immediate and permanent" shutdown of sensitive-data processing. Resolution 45710 of 18 Jun 2026 upheld it on appeal, finalised 8 Jul 2026. Reasons:
  - consent not free or informed;
  - payment for biometrics undermines free will;
  - encryption and fragmentation do not make iris data anonymous;
  - no clear account of how deletion works.
  — [Provimarcas summary of SIC](https://provimarcas.com/en/the-sic-confirms-the-immediate-and-permanent-shutdown-of-the-sensitive-data-processing-operation-carried-out-by-world-foundation-and-tools-for-humanity-corporation-in-colombian-territory/)
- Thailand (PDPC), 24 Nov 2025: ordered iris collection suspended and about 1.2 million iris-scan records deleted. This followed an October raid. TFH Thailand suspended verification. — [Nation Thailand](https://www.nationthailand.com/news/general/40058731); [The Record](https://therecord.media/thailand-world-iris-scans-ban); [BiometricUpdate](https://www.biometricupdate.com/202511/thailand-shuts-down-world-iris-scanning-operation-orders-deletion-of-biometrics)

**Black markets and failures**
- May 2023: Chinese outlets reported people paid about $30 to register their World ID to a third party's World App. World said "several hundred" fraud cases involved sold World IDs, not raw iris scans. It responded with Orb re-verification to reclaim an ID and with "Face Auth". — [The Block](https://www.theblock.co/post/231433/worldcoin-iris-black-market); [Gizmodo](https://gizmodo.com/worldcoin-black-market-iris-data-identity-orb-1850454037); [BiometricUpdate](https://www.biometricupdate.com/202305/worldcoin-may-have-a-biometric-data-black-market-problem)
- Speculators allegedly got people in Cambodia and Kenya to sign up and then sell their World IDs and WLD for cash. These are allegations reported secondhand. — [The Conversation](https://theconversation.com/worldcoin-is-scanning-eyeballs-to-build-a-global-id-and-finance-system-governments-are-not-impressed-210980)

**Developer and hackathon usability (IDKit 4.x)**
- Packages:
  - `@worldcoin/idkit` (React) and `@worldcoin/idkit-core` (JS), latest 4.x;
  - Swift `idkit-swift`, Kotlin `com.worldcoin:idkit`, Go `github.com/worldcoin/idkit/go/idkit`.
- Developer Portal (developer.world.org) gives `app_id`, `rp_id` and `signing_key`. The backend must sign each request (`signRequest` from `@worldcoin/idkit-core/signing`); it must never be signed client-side. The backend forwards the result to `POST https://developer.world.org/api/v4/verify/{rp_id}` and stores nullifiers with `UNIQUE (nullifier, action)`.
- Testing: set `environment: "staging"` and use the simulator at https://simulator.worldcoin.org/.
— [World docs: IDKit integrate](https://docs.world.org/world-id/idkit/integrate.md)
- A staging action only verifies against the simulator. A staging action used with the production World App "silently produce[s] zero proofs". One docs mirror notes that simulator verification can take 3 to 5 minutes. — [skill file mirror](https://skillsmp.com/skills/worldcoin-developer-docs-world-id-skill-md); [docs preview mirror](https://world-id-docs-630u638fn-main-worldcoin.vercel.app/quick-start/testing)
- Repositories (stars / licence / last push):
  - [worldcoin/idkit-js](https://github.com/worldcoin/idkit-js): 486 / MIT / 2026-04-14 (older JS toolkit).
  - [worldcoin/idkit](https://github.com/worldcoin/idkit): 12 / MIT / 2026-12-03 (new core SDK, "World ID SDK for Relying Parties").
  - [worldcoin/world-id-protocol](https://github.com/worldcoin/world-id-protocol): 44 / MIT / 2026-12-05.
  - [worldcoin/agentkit](https://github.com/worldcoin/agentkit): 25 / MIT / 2026-10-20.
  - [worldcoin/simulator](https://github.com/worldcoin/simulator): 24 / MIT / 2026-12-01.
  - [worldcoin/minikit-js](https://github.com/worldcoin/minikit-js): 91 / no licence.
  - [worldcoin/open-iris](https://github.com/worldcoin/open-iris): 424 / MIT.

### Inferences
- Weaknesses against 2080 AI:
  - (a) Orb uniqueness proves that a human eye was scanned once. It does not prove that a human is acting now. AgentKit makes delegation the official path, so a single "rented" verified human can front many agents unless per-human caps are enforced.
  - (b) The economics are broken wherever paying for an iris scan is cheaper than the value of a verified ID. Regulators in Brazil, Colombia and Thailand specifically attacked the payment-for-biometrics model.
  - (c) The lower tiers (Proof of Presence = selfie liveness, Proof of Attributes = NFC document) inherit every deepfake and injection weakness in section 5.
- For "ANALIZA IRIS": World is the obvious real-world reference, and also the cautionary tale. The regulatory record (Spain, Portugal, Germany, Kenya, Hong Kong, Brazil, Indonesia, Philippines, Colombia, Thailand) gives a strong slide on why a 2080 iris check must be on-device, ephemeral and unpaid.
- Hackathon angle: IDKit staging plus the simulator can gate a "humans-only" room in a few hours (a Next.js route for signing and verifying, a Postgres or SQLite nullifier table). Pair it with a live AgentKit-style "delegated agent" to show the 2080 problem: the agent passes because a human vouched for it.

### Gaps
- I could not confirm whether World operates Orbs in Romania or the wider EU outside Germany in late 2026.
- No 2026 Ansbach court ruling was found. Outcomes for the Portugal 90-day order and the Philippines reconsideration are unknown.
- No independent audit of Orb presentation-attack resistance was found. Academic work only says iris PAD is "not yet a solved problem" ([arXiv 1804.00194](https://arxiv.org/pdf/1804.00194)) and shows digital iris-swap attacks on eye-tracking liveness ([arXiv 2404.13827](https://arxiv.org/html/2404.13827v1)).

---

## 3. Other proof-of-personhood systems: designs, adoption numbers, attacks and failures

### Takeaway
Outside World, the PoP field is small and shrinking, or pivoting into "verifiable credentials" more broadly. The clearest data point is primary on-chain data: Idena, the synchronous flip-puzzle network, fell from about 4,860 validated identities in January 2021 to about 86 in December 2026. Humanity Protocol dropped the "proof of personhood" framing in February 2026. Gitcoin Passport was sold to Holonym, and Polkadot's PoP is still provisional. The approaches with momentum are NFC passport ZK proofs (Self, zkPassport, Anon Aadhaar). They piggyback on government documents, so they prove "holds a document", not "is human now".

### Cited Findings
**Idena (synchronous "flip" ceremonies)**
- Format: every participant must be online at the same moment worldwide to solve "flips", which are image sequences that tell a story. — [Idena Medium](https://medium.com/idena/how-to-prove-your-identity-anonymously-919bdfe5249a); [Harvard Ash Center PoP paper](https://ash.harvard.edu/wp-content/uploads/2024/06/proof-of-personhood_ohlhaver.pdf)
- Idena's own "Idena AI", trained on about 30,000 flips, scored 75% on training data and 68% on validation flips. Its stated purpose is to help users create flips that are hard for bots and to filter out easy ones. — [Idena Chronicles](https://medium.com/idena/idena-chronicles-epochs126-130-ca6ed9e78c11)
- Network size, from the public Idena API (validated = Human + Verified + Newbie):

  | Epoch | Validation date | Validated identities | Breakdown |
  |---|---|---|---|
  | 60 | 3 Jan 2021 | ≈4,860 | 2,199 / 1,295 / 1,366 |
  | 100 | 2 Feb 2023 | ≈2,275 | |
  | 150 | 7 Dec 2024 | ≈739 | |
  | 200 | 12 May 2026 | ≈150 | |
  | 230 | 9 Oct 2026 | ≈120 | |
  | 242 | latest | ≈86 | 72 Human / 7 Verified / 7 Newbie |

  The next validation is scheduled for 2026-12-07, and the online-identities count is 86. — [Idena API epoch 60](https://api.idena.io/api/Epoch/60/IdentityStatesSummary); [epoch 150](https://api.idena.io/api/Epoch/150/IdentityStatesSummary); [epoch 200](https://api.idena.io/api/Epoch/200/IdentityStatesSummary); [epoch 242](https://api.idena.io/api/Epoch/242/IdentityStatesSummary); [last epoch](https://api.idena.io/api/Epoch/Last)
- Mid-2021 peak cited by Idena: 8,283 validated identities. — [Idena 2021 community report](https://medium.com/idena/idena-2021-community-report-c7b2b1b262dc)
- Repos: [idena-network/idena-go](https://github.com/idena-network/idena-go) 151 stars / LGPL-3.0 / 2025-12-22; [idena-desktop](https://github.com/idena-network/idena-desktop) 102 / MIT / last push 2024-04.

**Humanity Protocol (palm)**
- Palm-scan app launched (June, per Humanity's blog). One wiki claims mainnet on 12 Aug 2025 with 8M "pre-reserved" Human IDs (low-quality source). — [Humanity blog](https://www.humanity.org/blog/palm-scanning-begins-on-humanity-protocol); [IQ.wiki](https://iq.wiki/wiki/humanity-protocol.md)
- On 23 Feb 2026 it pivoted from PoP to a "Proof-of-Trust" network of biometric-backed verifiable credentials (age, residency, employment eligibility). It claims more than 8 million Human IDs issued, a Mastercard partnership for financial credentials, and the 2025 acquisition of Moongate. — [BiometricUpdate Feb 2026](https://www.biometricupdate.com/202602/humanity-protocol-pivots-from-proof-of-personhood-but-sticks-with-palm-biometrics); [IDTechWire](https://idtechwire.com/humanity-shifts-platform-focus-from-proof-of-humanity-to-proof-of-trust-framework/)

**Human Passport (ex-Gitcoin Passport) / Holonym**
- Holonym Foundation acquired Gitcoin Passport for about $10M. The deal was completed in December 2024 and announced 10 Feb 2025, then rebranded Human Passport. Figures given: about 2M users, 110+ partner organisations, roughly 34.5M ZK credentials projected (company claims). — [Cointelegraph](https://cointelegraph.com/news/zk-identity-holonym-acquire-gitcoin-passport-10-million); [BiometricUpdate](https://www.biometricupdate.com/202502/holonym-acquires-gitcoin-passport-in-proof-of-personhood-expansion); [Gitcoin governance](https://gov.gitcoin.co/t/passport-update/19966)
- Repos: [passportxyz/passport-sdk](https://github.com/passportxyz/passport-sdk) 84 stars; [holonym-foundation/vole-zk-prover](https://github.com/holonym-foundation/vole-zk-prover) 37.

**NFC passport / national-ID ZK proofs**
- Self (Self Labs):
  - Reads a passport or ID NFC chip and generates a zk-SNARK on the phone, disclosing only chosen attributes (for example "over 18").
  - Added Aadhaar in September 2025; a Google Cloud partnership was announced July 2025; a $9M seed round in November 2025.
  - One secondary source claims more than 120M "verified human proofs" and documents from 180+ countries by early 2026 (unverified; country counts differ by source).
  — [BiometricUpdate Aadhaar](https://www.biometricupdate.com/202509/self-integrates-aadhaar-to-enable-age-identity-verification-with-zkps); [BiometricUpdate seed](https://www.biometricupdate.com/202511/self-completes-9m-seed-round-introduces-points-scheme-for-verification); [Celo docs](https://docs.celo.org/build-on-celo/build-with-self); [Google Cloud case study](https://services.google.com/fh/files/misc/self_case_study.pdf)
  - Repo: [selfxyz/self](https://github.com/selfxyz/self) 1,267 stars / licence NOASSERTION / 2026-12-04.
- zkPassport: [zkpassport/circuits](https://github.com/zkpassport/circuits) 95 stars / Apache-2.0 / 2026-12-03 ("passport and national ID zero-knowledge identity proofs"); [zkpassport-sdk](https://github.com/zkpassport/zkpassport-sdk) 31 / Apache-2.0.
- Anon Aadhaar: [anon-aadhaar/anon-aadhaar](https://github.com/anon-aadhaar/anon-aadhaar) 258 stars / MIT / last push 2025-04.
- Semaphore (ZK group membership plus nullifiers, the building block behind many of these): [semaphore-protocol/semaphore](https://github.com/semaphore-protocol/semaphore) 1,096 stars / MIT / 2026-11-22.

**Social-graph and vouching systems**
- BrightID: claims 78,000+ verified users (Gitcoin grant listing, March 2025, self-reported). Verification has moved to "Aura", described as an open network of independent evaluators. — [Gitcoin checker](https://checker.gitcoin.co/public/application/dRdOArxRjx/show); [Aura](https://aura.brightid.org/)
  - Repos: [BrightID/BrightID](https://github.com/BrightID/BrightID) 244 / ISC; [BrightID-Node](https://github.com/BrightID/BrightID-Node) 52 / ISC.
- Proof of Humanity (Kleros): v1 (2021) registered almost 19,000 users through vouching plus video, with disputes handled by Kleros courts and deposits. v2 is deployed on Ethereum and Gnosis. — [Kleros docs](https://docs.kleros.io/products/proof-of-humanity); [PoH v2 integration guide](https://docs.kleros.io/products/proof-of-humanity/proof-of-humaity-2.0-integrations-guide)
  - Repo: [Proof-Of-Humanity/proof-of-humanity-v2-web](https://github.com/Proof-Of-Humanity/proof-of-humanity-v2-web) 3 stars.
- Circles (Gnosis): v2 live since 21 May 2025. Each human avatar mints 1 CRC per hour (14-day backlog cap), and personal currencies swap 1:1 along trust links. It reported 25,391 registered humans at end of Q2 2026, up 62.6% quarter on quarter (management estimate). The 100k waitlist at launch is not an active-user count. — [Gnosis Q2 2026 report](https://docs.gnosis.io/docs/knowledge/quarterly-report-2026-q2); [Gnosis analytics docs](https://docs.analytics.gnosis.io/protocols/circles/); [BusinessWire](https://www.businesswire.com/news/home/20250521225718/en)
  - Repo: [aboutcircles/circles-contracts-v2](https://github.com/aboutcircles/circles-contracts-v2) 12 / AGPL-3.0.
- Encointer (physical "pseudonym party" meetups that reward attendance with UBI): the mechanism is documented, but I found no participation numbers. — [Gitcoin/Optimism listing](https://vote.optimism.io/retropgf/3/application/0xa9833d02614a828dbce1c5a02c8c0bfd809fa0399db60f3ab9692a8421f01307)
  - Repo: [encointer/encointer-node](https://github.com/encointer/encointer-node) 25 / Apache-2.0.
- SybilRank (Cao et al., NSDI 2012): ranks accounts by the landing probability of short random walks seeded from trusted accounts. At Tuenti (11M users), almost 100% and 90% of the top 50K and 200K suspicious accounts were fake, against about 5% for user reports, and it found 18x more fakes. The follow-up Íntegro (NDSS 2017) reached 95% precision against SybilRank's 43%. — [USENIX NSDI '12](https://www.usenix.org/conference/nsdi12/technical-sessions/presentation/cao); [Íntegro NDSS 2017](https://www.ndss-symposium.org/wp-content/uploads/2017/09/07_4_2.pdf)

**Polkadot Proof of Personhood (Individuality / DIM)**
- Gavin Wood (Web3 Summit 2025) announced DIM1 (Proof of Individuality) and DIM2 (Proof of Verified Individuality), backed by a roughly $3M treasury proposal; no launch date. — [crypto.news](https://crypto.news/polkadots-gavin-wood-lays-out-launch-plan-for-proof-of-personhood-debut/)
- Developer docs ("Provisional", last updated 29 Jun 2026) describe two tiers:
  - PoP Full: a biometric scan plus ongoing peer attestation in recurring online sessions; the key joins a membership ring on the People Chain.
  - PoP Lite: a governance-authorised attester, with Lite supply bounded by governance.
  Products get per-domain Ring-VRF aliases through `getAnonymousAlias()`, so users cannot be linked across products. The exact verification flow is "still being finalized". — [Polkadot developer docs](https://developers.polkadot.com/reference/apps/hosts/polkadot-app/pop/)
- An August 2026 Parity blog post describes a recurring "recognition game" plus Ring-VRF, still in development and testing. I was unable to fetch the page directly (connection reset); this comes from the search snippet. — [Parity blog](https://www.parity.io/blog/how-polkadot-proof-of-personhood-works)

**Economic / cost approaches**
- AgentKit lets platforms charge x402 micropayments instead of, or as well as, requiring proof of human backing. — [Cointelegraph](https://cointelegraph.com/news/world-launches-agentkit-coinbase-integration-enable-human-verified-ai-agents-embargo)
- Polkadot frames DIMs as "personhood games" that make it costly for one person to appear as many (single explainer source). — [Polkadot preview blog](https://polkadot-preview.vercel.app/blog/proof-of-personhood-polkadot-project-individuality)
- PoH v1 used deposits for removal challenges, adjudicated by Kleros. — [PoH registry policy](https://blog.kleros.io/content/files/ipfs/Qmc7ag5XohnSAozvsKsLCUbvaFyasyLtyi3H7g3mmxznPU/proof-of-humanity-registry-policy.pdf)

### Inferences
- Idena's collapse (about 98% down from its 2021 peak) is the key lesson for a synchronous "ceremony" UX. Requiring everyone online at once is strongly Sybil-resistant, but it has a large retention cost. A hackathon game can reuse the mechanic (a short, scheduled, multiplayer "human hour") for drama without asking users for lasting commitment.
- 2080 weakness by family:
  - Puzzle and ceremony systems (Idena) fall as soon as multimodal models solve the puzzles; Idena's own 2023 model already hit 68%.
  - Vouching and social-graph systems (BrightID, PoH, Circles) fall to humans who vouch for bots for pay, and to AI personas that earn real trust over time.
  - Document-ZK systems (Self, zkPassport, Anon Aadhaar) prove possession of a document chip, so anyone who has your document or phone passes.
  - Palm and iris systems are strongest at the sensor but face the regulatory backlash in section 2.
- Hackathon angle: Self, zkPassport and Semaphore are the most hackable open-source pieces. A Romanian CEI or passport NFC read plus a ZK "unique human for this room" nullifier would be a European, Orb-free answer to the poster's "ANALIZA IRIS".

### Gaps
- Civic was not researched in this pass; no current adoption data.
- No current Aura-only, Encointer, PoH v2 or Human Passport active-user counts. All figures found are self-reported or stale.
- Whether Self or zkPassport supports the Romanian CEI's chip (as opposed to passports) was not verified.
- The Self "120M proofs" figure is unverified (secondary wiki).

---

## 4. EU and Romanian identity rails: EUDI Wallet, age verification, ROeID/CEI/RO Wallet, and pseudonymous personhood on EUDI

### Takeaway
eIDAS 2.0 requires every member state to offer an EUDI Wallet by end-2026. On 30 November 2026, 0 of 27 wallets were certified. Romania's MAI-built "RO Wallet" (on Germany's open-source solution) plans an invite-only beta on 22 Dec 2026 and launch on 14 Jan 2027, with full certified compliance by December 2027. The EU age-verification app has a production ZK path (Google's Longfellow ECDSA anonymous credentials, peer-reviewed May 2026, in Google Wallet and Bumble). That is the most concrete building block for a privacy-preserving, wallet-derived "proof of personhood" in Europe. The open problem: EUDI's core cryptography (ECDSA P-256 in secure elements) does not give issuer and verifier collusion-resistant unlinkability, and there is no "one credential per person per site" primitive yet. Proposals such as the Clear Human Web try to add it.

### Cited Findings
**EUDI Wallet status**
- Regulation (EU) 2024/1183 requires each member state to make at least one EUDI Wallet available within 24 months of the implementing acts entering into force. Trackers date this to 24 Dec 2026. — [Wikipedia: Regulation 2024/1183](https://en.wikipedia.org/wiki/Regulation_(EU)_2024/1183); [myID.ie tracker](https://myid.ie/business/eu-digital-wallet-tracker/deadline/)
- Eudigo EUDI Index (status 30 Nov 2026): 0 of 27 wallets certified. Selected countries:

  | Country | Wallet | Status |
  |---|---|---|
  | Denmark | AltID | live 3 Jun 2026, not yet fully eIDAS 2-compliant |
  | Italy | IT-Wallet in App IO | live since Dec 2024 |
  | Greece | Gov.gr Wallet | |
  | France | France Identité | 5M+ users, Oct 2026 |
  | Poland | mObywatel | pilot Dec 2026 |
  | Germany | "d-you" | planned 2 Jan 2027; Digital Identities Act passed 15 Oct 2026 |
  | Spain | Cartera Digital | announced |
  | Romania | "RO Wallet" | announced; sandbox from 31 Oct 2026, beta 22 Dec 2026, launch 14 Jan 2027 |

  Registry tracker: 0 of 27 APIs reachable (4 Dec 2026). The index flags some entries as not fully verified. — [Eudigo EUDI Index](https://eudigo.eu/en/eudi-index/)
- Reference implementations (EUPL-1.2 or Apache-2.0):
  - [eudi-doc-architecture-and-reference-framework](https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework) 782 stars.
  - [eudi-app-android-wallet-ui](https://github.com/eu-digital-identity-wallet/eudi-app-android-wallet-ui) 245 / EUPL-1.2 / 2026-12-04.
  - [eudi-app-ios-wallet-ui](https://github.com/eu-digital-identity-wallet/eudi-app-ios-wallet-ui) 93 / EUPL-1.2.
  - [eudi-web-verifier](https://github.com/eu-digital-identity-wallet/eudi-web-verifier) 38 / Apache-2.0.
  - [eudi-srv-web-issuing-eudiw-py](https://github.com/eu-digital-identity-wallet/eudi-srv-web-issuing-eudiw-py) 35 / Apache-2.0 (PID, mDL and EAA issuer over OID4VCI).

**EU age-verification app (the de facto ZK "proof of attribute" rail)**
- Commission recommendation of 29 Apr 2026 (non-binding): national implementation plans by 30 Jun 2026; at least one compliant solution by 31 Dec 2026. There is no fine for missing the date. Frontrunners: Cyprus, Denmark, France, Greece, Ireland, Italy, Spain. — [Commission news](https://digital-strategy.ec.europa.eu/en/news/commission-urges-member-states-rollout-eu-age-verification-app); [Inside Privacy](https://www.insideprivacy.com/minors/eu-sets-the-clock-on-age-verification-rollout-urged-by-end%E2%80%912026/); [xident](https://xident.io/blog/eu-age-verification-app-rollout-relying-party-integration-2026/)
- How it works:
  - Users certify their age once, by biometric passport or ID, national eID, a bank app, or in person at a post office.
  - The app keeps only an "over age" attestation and sends a yes/no answer to sites.
  - Transactions are unlinkable, there is no browsing record, and the issuer cannot track use.
  - The Commission admits circumvention (for example via VPN) is "technically possible". Official apps will be allowlisted with the app stores.
  — [Commission FAQ](https://digital-strategy.ec.europa.eu/en/faqs/eu-age-verification-solution)
- ZK scheme (Annex B of the technical specification, status July 2026):
  - Selected scheme: ECDSA Anonymous Credentials ("Longfellow", Frigo & shelat), chosen over BBS+, pairing-free BBS+ and Crescent because it works with the ECDSA keys in mobile secure hardware and needs no change to issuance.
  - Reviews: Trail of Bits (Aug 2025), ISRG (Oct 2025) and a Ligero academic panel (Dec 2025). Trail of Bits and ISRG found under-constrained witness variables in the mdoc circuit, now fixed.
  - Peer-reviewed in IACR Communications in Cryptology (4 May 2026). The IETF draft (draft-google-cfrg-libzk) has not been adopted by CFRG.
  - Implementations: a C++ reference and a bit-compatible Rust implementation by ISRG.
  - Platform ZKP support: iOS 27 and Android 10+.
  - Deployed in Google Wallet and Bumble; wwWallet and Multipaz are integrating it.
  — [av-doc-technical-specification, Annex B](https://github.com/eu-digital-identity-wallet/av-doc-technical-specification/blob/main/docs/annexes/annex-B/annex-B-zkp.md); [Google blog, Jul 2025](https://blog.google/technology/safety-security/opening-up-zero-knowledge-proof-technology-to-promote-privacy-in-age-assurance/)
- Repos:
  - [longfellow-zk/longfellow-zk](https://github.com/google/longfellow-zk) 1,342 stars / Apache-2.0 / 2026-11-29.
  - [abetterinternet/zk-cred-longfellow](https://github.com/abetterinternet/zk-cred-longfellow) (ISRG Rust implementation).
  - [eu-digital-identity-wallet/av-app-android-wallet-ui](https://github.com/eu-digital-identity-wallet/av-app-android-wallet-ui) 309 / EUPL-1.2 / 2026-11-07.
  - [av-doc-technical-specification](https://github.com/eu-digital-identity-wallet/av-doc-technical-specification) 99.

**Romania**
- Two state eID schemes exist: ROeID (operational since 2023) and the identity on the electronic ID card (CEI, launched 2025). Romania ranks among the lowest EU countries for eID use (Commission figures cited by Edge Institute). Estonia, by contrast, needed about two decades to pass 90% adoption. — [Digital Skills & Jobs România, 12 May 2026](https://digital-skills-romania.eu/stiri/romania-portofel-digital-eudiw-eidas2-2026/)
- CEI rollout: more than 1.5 million cards issued in the first year (March 2026). The government cut the number of free cards from 5M to 3.5M. A search summary attributes "over 2.36 million issued by 7 Aug 2026" to carteadeidentitate.gov.ro, but I did not fetch that page directly. — [Romania Insider](https://www.romania-insider.com/electronic-id-cards-romania-march-2026); [Profit.ro](https://profit.ro/perspective/ultima-ora-bolojan-taie-gratuitatea-la-cartile-electronice-de-identitate-pentru-1-5-milioane-de-romani-autoritatile-pregatesc-caravane-si-preluarea-exclusiv-online-a-cererilor-22153304)
- ROeID demand spike and backlog, September 2026:
  - About 25,000 validation requests were pending, with about 10,000 new requests a day.
  - Validation is mostly manual, with anti-impersonation checks. 40 trained staff were being expanded by 19, with training from the National Institute of Forensics.
  - Automated validation at assurance level HIGH depends on an eIDAS Cooperation Network audit due October 2026.
  - The trigger was enrolment problems on the e-SănătateaMea health platform.
  — [Știripesurse (ADR measures)](https://www.stiripesurse.ro/adr-takes-measures-to-immediately-increase-validation-of-digital-identities-through-roeid_3917154); [Wall-Street.ro](https://www.wall-street.ro/articol/sanatate/accesul-la-e-sanatateamea-se-loveste-de-25000-de-cereri-in-asteptare)
- National EUDI wallet decision (26 Jun 2026): Romania will build on Germany's open-source wallet. Phase 1 (2026) covers the mobile app, PID issuance, age verification and the legal framework. The ministry gave the example of proving over-18 without revealing the CNP. ZF reports ADR is excluded from the project: MAI is the PID source, the economy and digitalisation ministry is the supervisor, and STS handles the technical roles. — [Economedia, 28 Jun 2026](https://economedia.ro/portofelul-european-pentru-identitate-digitala-ministrul-digitalizarii-mai-putine-drumuri-la-ghiseu-mai-mult-control-asupra-propriilor-date-ce-documente-vom-avea-direct-pe-tele.html); [Radio România](https://www.radioromania.ro/Actualitate/romania-face-un-pas-spre-identitatea-digitala-europeana-guvernul-stabileste-arhitectura-portofelului-digital-si-adopta-solutia-tehnica-germana-id194033.html); [ZF](https://www.zf.ro/business-hi-tech/guvernul-romaniei-isi-admite-incapacitatea-crea-solutie-proprie-23182889)
- RO Wallet timeline (government noted status 11 Nov 2026):

  | Date | Milestone |
  |---|---|
  | 29–30 Oct 2026 | First version shown at the Commission Launchpad |
  | Early Nov 2026 | Test environment opened for businesses |
  | 22 Dec 2026 | Invite-only beta and start of certification (date is an estimate) |
  | 14 Jan 2027 | Launch with PID, mobile driving licence, domicile/residence attestations and online age verification |
  | From Feb 2027 | More attestations and qualified e-signature |
  | Dec 2027 | Full certified compliance |

  CEI holders get access first; holders of the old ID card can enrol only from Q3 2027. MAI asked for extra staff from December and funding from January 2027. — [Juridice.ro, 13 Nov 2026](https://www.juridice.ro/868577/lansarea-ro-wallet-este-programata-in-2027.html); [Digi24](https://www.digi24.ro/stiri/economie/roewallet-va-fi-lansat-oficial-in-ianuarie-2027-ce-documente-vor-putea-avea-romanii-pe-telefon-4033405); [DC Business](https://www.dcbusiness.ro/ro-wallet-are-nevoie-de-angajari-si-finantare-inainte-de-lansare_701784.html)
- Secondary report: draft law L32/2026, already passed by the Senate, would make ROeID the single authentication mechanism for public institutions. A civic association has asked how far it would be mandatory. — [R3 Media](https://r3media.ro/portofelul-digital-al-romaniei-oficial-bruxelles-patria-prima-ministerul-economiei-obligativitate/)

**Can a pseudonymous PoP be built on EUDI?**
- Lehmann & Bormann (EIC 2026): the wallet relies on ECDSA P-256 because secure elements only support that, and approved crypto must be in the SOG-IS catalogue. BBS-style anonymous credentials therefore need bridging through ECDSA plus zkSNARKs. — [HPI slides](https://hpi.de/oldsite/fileadmin/user_upload/fachgebiete/lehmann/Projects/EIC_anoncreds_26_CB_AL_fin.pdf)
- Flamini, Lehmann, Zacharakis (EUDI-ON): the current approach "does not achieve unlinkability/untraceability if IdP and RP collude". ETSI is developing a ZKP-wallet standard. — [HPI EUDI-ON slides](https://hpi.de/oldsite/fileadmin/user_upload/fachgebiete/lehmann/Projects/EUDI-ON_HPI.pdf)
- arXiv:2510.05419 on EUDI pseudonyms: pseudonyms fit non-KYC scenarios and add privacy only together with selective disclosure. Tied to a platform, they could curb sock-puppets. — [arXiv 2510.05419](https://arxiv.org/html/2510.05419v1)
- netzpolitik.org (older) reported that the Commission removed the Pseudonym Rule Book from the repository. — [netzpolitik.org](https://netzpolitik.org/?p=460739)
- Clear Human Web (arXiv:2611.06286): one issuer reads the wallet PID once and issues a bounded set of attribute-free blind tokens; sites learn only "a valid token was spent", giving k ≤ 1 identity per site per epoch. — [arXiv 2611.06286](https://arxiv.org/abs/2611.06286)
- The PHC paper itself cites the EUDI Wallet as a relevant privacy-preserving initiative. — [arXiv HTML v4](https://arxiv.org/html/2408.07892v4)

### Inferences
- Yes, a pseudonymous PoP can be built on EUDI, but not "out of the box". The age-verification ZK pattern (one-time attestations plus Longfellow proofs) delivers "is an EU adult". It does not deliver "is a unique human on this site", because there is no per-site nullifier. Adding per-site pseudonyms or nullifiers, or a Clear Human Web-style token issuer, is the missing piece. That makes a strong research-paper thesis for the team.
- 2080 weakness: wallet PoP proves that a government once enrolled a human and that the device holds the key. It says nothing about who or what is operating the device now. Delegation to AI agents, coerced or rented wallets, and stolen phones all pass. Romania's manual ROeID video validation is itself a liveness check that deepfakes target (section 5).
- Hackathon angle (Bucharest-specific): mock "RO Wallet" and "Romanian CEI" flows using the EUDI reference issuer and verifier (Apache-2.0) and the age-verification app. Add a toy per-site nullifier, for example a Semaphore group seeded by wallet PID presentation, and show a "one human, one seat" chat for the Hackathon 2080 room. Frame it as "Europe's answer to the Orb: no iris, no payment, no central biometric DB".

### Gaps
- No official count of activated ROeID accounts was found; the latest CEI total was not directly verified.
- It is unconfirmed whether the RO Wallet will include the Longfellow ZK presentation path or pseudonyms at launch.
- Current Commission position on pseudonyms in the ARF: not verified in this pass.

---

## 5. Deepfakes and liveness: presentation vs injection attacks, certification, detection in the wild, real-time face swap, voice cloning, CEO fraud, Romanian scams

### Takeaway
The attack surface has moved from presentation attacks (photo, mask or screen held up to a camera) to injection attacks (a virtual camera or hooked SDK feeding synthetic video). The standard PAD certification (ISO/IEC 30107-3, iBeta levels) does not cover injection. Vendor data shows deepfakes and injection rising: Entrust reports deepfakes at 1 in 5 biometric fraud attempts and injection up 40%; Sumsub reports deepfake attempts in France +96% and the UK +94% in 2025. Off-the-shelf detectors lose about half their AUC on in-the-wild content (Deepfake-Eval-2024). The attack tools are among GitHub's most-starred projects (Deep-Live-Cam about 99k). Voice authentication was publicly declared "fully defeated" by Sam Altman in July 2025. Challenge-response liveness (head pose, compound gestures, response time) still separates live from swapped feeds in 2026 lab tests (AUC 0.988), but with small samples.

### Cited Findings
**Injection vs presentation; certification**
- Gartner (1 Feb 2024) predicted that by 2026, 30% of enterprises would no longer consider identity verification and authentication reliable in isolation because of AI deepfakes. Injection attacks rose 200% in 2023, while presentation attacks remained the most common vector. Current PAD testing standards do not address injection. Recommended layers: PAD, injection attack detection and image inspection, plus device and behavioural signals. — [Gartner press release](https://www.gartner.com/en/newsroom/press-releases/2024-02-01-gartner-predicts-30-percent-of-enterprises-will-consider-identity-verification-and-authentication-solutions-unreliable-in-isolation-due-to-deepfakes-by-2026); [iTnews](https://www.itnews.com.au/news/traditional-identity-verification-unusable-by-2026-gartner-604713)
- ISO/IEC 30107-3 defines no conformance "levels"; iBeta Level 1 and 2 are lab labels. A PAD certificate "says nothing about injection resistance". CEN/TS 18099 (2024) covers injection via virtual webcams, APIs and manipulated inputs, and ISO 25456 is in development. FIDO Face Verification certification covers presentation attacks, including presented deepfakes (vendor sources). — [HyperVerge](https://hyperverge.co/blog/iso-pad-level-3-meaning/); [iProov blog, 16 Feb 2026](https://www.iproov.com/blog/cen-ts-18099-standard-proves-injection-attack-resilience)
- iProov's injection statistics (2025 and 2026 reports: virtual camera +2,665%, iOS injection +741% in 2025) are already in `biometric_human_signals.md`.

**Fraud-report statistics (vendor data)**
- Entrust/Onfido Identity Fraud Report 2026 (data September 2024 to September 2025): deepfakes are 1 in 5 biometric fraud attempts, deepfake selfies rose 58% in 2025, and injection attacks rose 40% year on year. Fraud peaks at 2–4 am UTC. — [Entrust newsroom](https://www.entrust.com/company/newsroom/deepfakes-social-engineering-and-injection-attacks-on-the-rise); [Entrust exec summary](https://www.entrust.com/cybersecurity-institute/reports/identity-fraud-executive-summary)
  - Conflicting newer numbers: CFO Dive cites a deepfake detected "every three minutes" and injection +224%, for a September 2025 to August 2026 period. This may be a later edition; unverified. — [CFO Dive](https://www.cfodive.com/news/deepfake-detections-surge-fraudsters-utilize-ai-report-finds/875693/)
- Sumsub Identity Fraud Report 2025–2026 (25 Nov 2025):
  - Deepfake attempts in 2025: France +96%, UK +94%, Spain +84%, Germany +53%.
  - Multi-step "sophisticated" fraud rose from 10% to 28% of identity fraud.
  - Top first-party fraud types: synthetic identity 21%, deepfakes 11%.
  - One in five fraudulent attempts in Europe used an edited or forged ID.
  — [Sumsub PR](https://tools.prnewswire.com/en-us/live/20813/release/20251125EN32903); [Sumsub newsroom](https://sumsub.com/newsroom/sumsubs-annual-report-fraud-shifts-to-complex-multi-step-schemes-in-2025-agentic-ai-scams-poised-to-surge-in-2026/); [FintechWeekly](https://www.fintechweekly.com/magazine/articles/europe-fraud-surge-sumsub-identity-fraud-report-2025-2026)
- Sumsub 2026 edition:
  - Global identity fraud rate 1.6% (2.2% in 2025, 2.6% in 2024); deepfake fraud +31% year on year.
  - 53% of businesses detected or suspected fraud involving AI agents; only 37% verify who authorises an agent; only 12% can suspend one.
  - Digitally edited IDs are 17% of confirmed fraud (5% in 2024).
  — [Sumsub 2026 report blog](https://sumsub.com/blog/guides-reports/identity-fraud-report-2026/)

**KYC-bypass tooling**
- ProKYC (Cato CTRL, 9 Oct 2024): an underground tool that generates fake documents plus matching deepfake video to pass crypto-exchange KYC (Bybit demo), for about $629 a year. A newer version emulates target liveness requirements (Black Hat USA 2026 talk per Dark Reading). Sensity counted 47 tools built to bypass KYC. — [Cato Networks](https://www.catonetworks.com/blog/prokyc-selling-deepfake-tool-for-account-fraud-attacks/); [Dark Reading](https://darkreading.com/threat-intelligence/ai-global-crime-syndicates-fraud-nirvana); [Kaspersky](https://www.kaspersky.com/blog/how-deepfakes-threaten-kyc/51987/)

**Real-time face-swap / reenactment tools (attack side, GitHub on 2026-12-05)**
- [hacksider/Deep-Live-Cam](https://github.com/hacksider/Deep-Live-Cam): 99,300 stars / AGPL-3.0 / active 2026-12-04. "Real time face swap and one-click video deepfake with only a single image."
- [iperov/DeepFaceLive](https://github.com/iperov/DeepFaceLive): 31,018 / GPL-3.0 / last push 2024-11.
- [facefusion/facefusion](https://github.com/facefusion/facefusion): 30,948 / custom licence / active 2026-12-04.
- [iperov/DeepFaceLab](https://github.com/iperov/DeepFaceLab): 19,258 / GPL-3.0.
- [LivePortrait](https://github.com/KlingAIResearch/LivePortrait) (portrait reenactment, now under KlingAIResearch): 19,680.
- [s0md3v/roop](https://github.com/s0md3v/roop): 3,548 / AGPL-3.0.

**Detection accuracy in the wild**
- Deepfake-Eval-2024 (Chandra et al., arXiv:2503.02857; v5 27 May 2026):
  - Dataset: 45 h of video, 56.5 h of audio and 1,975 images that circulated in 2024, from 88 websites in 52 languages.
  - Off-the-shelf open-source detectors lose about 50% (video), 48% (audio) and 45% (image) AUC relative to older benchmarks.
  - Commercial and fine-tuned models do better but "do not yet reach the accuracy of deepfake forensic analysts".
  — [arXiv 2503.02857](https://arxiv.org/abs/2503.02857); dataset repo [nuriachandra/Deepfake-Eval-2024](https://github.com/nuriachandra/Deepfake-Eval-2024) (17 stars, no licence)
- Interactive liveness against real-time swaps ("Not All Challenges Are Equal", Firc et al., arXiv:2610.16417, BIOSIG 2026):
  - Setup: DeepFaceLive and FaceFusion through a virtual camera; 108 live sessions, 6 subjects, 24 impersonated identities; frozen UCF detector.
  - Static baseline AUC 0.878; randomised active gestures 0.988.
  - Head pose and compound gestures were strongest. Expressions gave no clear gain. Hand occlusion against FaceFusion (with occlusion mask) scored below the baseline.
  - Response time alone: AUC 0.732.
  — [arXiv 2610.16417](https://arxiv.org/abs/2610.16417)
- TrueMedia.org (Oren Etzioni's non-profit detector) shut down in January 2025 and open-sourced its models and app, including GenConViT; the repos are unmaintained. GeekWire later reported Georgetown's McCourt School taking over development. — [TrueMedia open-source post](https://www.truemedia.org/post/open-source-release); [GeekWire](https://www.geekwire.com/2025/truemedia-is-back-deepfake-detection-tool-revived-now-managed-by-georgetown-university/); [truemediaorg/GenConViT](https://github.com/truemediaorg/GenConViT)
- Open-source defence and detection repos:
  - [SCLBD/DeepfakeBench](https://github.com/SCLBD/DeepfakeBench): 1,148 stars / custom licence.
  - [ondyari/FaceForensics](https://github.com/ondyari/FaceForensics): 2,807.
  - [selimsef/dfdc_deepfake_challenge](https://github.com/selimsef/dfdc_deepfake_challenge): 868 / MIT.
  - [minivision-ai/Silent-Face-Anti-Spoofing](https://github.com/minivision-ai/Silent-Face-Anti-Spoofing): 1,860 / Apache-2.0 (passive PAD).
  - [yakhyo/face-anti-spoofing](https://github.com/yakhyo/face-anti-spoofing): 53 / Apache-2.0 (ONNX port, easy in-browser or edge use).

**Voice cloning and anti-spoofing**
- Sam Altman at a Federal Reserve conference (22 Jul 2025): AI "has fully defeated" voiceprint authentication, and "most of the ways that people authenticate currently, other than passwords". He warned of an imminent "fraud crisis". — [Axios](https://www.axios.com/2025/07/22/openai-chatgpt-sam-altman-ai-fraud); [Fortune](https://fortune.com/2025/07/23/sam-altman-financial-industry-fraud-crisis-ai-impersonates-voices-trick-security/)
- Consumer Reports (March 2025) assessed six voice-cloning products. ElevenLabs, Speechify, PlayHT and Lovo required only a self-attested checkbox. Only Descript's recorded consent statement was "somewhat effective"; Resemble's real-time recording check was bypassed by playing a recording. — [Consumer Reports Innovation Lab](https://innovation.consumerreports.org/new-report-do-these-6-ai-voice-cloning-companies-do-enough-to-prevent-misuse/); [NBC News](https://www.nbcnews.com/tech/security/ai-voice-cloning-software-flimsy-guardrails-report-finds-rcna195131)
- Cases:
  - Italian defence minister Guido Crosetto's voice was cloned in February 2025 to ask business leaders (Moratti, Tronchetti Provera, Bertelli, Della Valle) for "ransom" money for supposedly kidnapped journalists. Moratti sent nearly €1M; police reportedly froze the funds. — [Euronews](https://www.euronews.com/2025/02/10/scammers-clone-italian-defence-ministers-voice-with-ai-in-ransom-scheme); [AIID](https://incidentdatabase.ai/entities/unknown-scammers-posing-as-guido-crosetto/)
  - In June–July 2025 an AI voice and text impersonator of US Secretary of State Rubio contacted at least three foreign ministers, a senator and a governor via Signal. — [Axios](https://www.axios.com/2025/07/08/rubio-ai-impersonation-voice-cloning-risk)
- ASVspoof 5 (overview arXiv:2601.03944) had 53 teams and used crowdsourced, non-studio data. Per-attack EERs vary widely; one countermeasure has a 3.60% aggregate EER but 7.74% on generative attack A28. — [arXiv 2601.03944](https://arxiv.org/html/2601.03944); [arXiv 2610.08845](https://arxiv.org/pdf/2610.08845)
- Open voice-cloning models (attack side, GitHub on 2026-12-05):
  - [coqui-ai/TTS](https://github.com/coqui-ai/TTS): 46,306 / MPL-2.0 (stale since 2024; maintained fork [idiap/coqui-ai-TTS](https://github.com/idiap/coqui-ai-TTS) 2,361).
  - [2noise/ChatTTS](https://github.com/2noise/ChatTTS): 40,061 / AGPL-3.0.
  - [RVC-Project/Retrieval-based-Voice-Conversion-WebUI](https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI): 39,471 / MIT.
  - [myshell-ai/OpenVoice](https://github.com/myshell-ai/OpenVoice): 38,384 / MIT.
  - [fishaudio/fish-speech](https://github.com/fishaudio/fish-speech): 34,029.
  - [resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox): 28,476 / MIT.
  - [index-tts/index-tts](https://github.com/index-tts/index-tts): 25,431.
  - [CosyVoice](https://github.com/FunAudioLLM/CosyVoice): 24,642 / Apache-2.0.
  - [SWivid/F5-TTS](https://github.com/SWivid/F5-TTS): 15,721 / MIT.
- Defence side: [clovaai/aasist](https://github.com/clovaai/aasist) 318 / MIT (ASVspoof anti-spoofing baseline); [resemble-ai/Resemblyzer](https://github.com/resemble-ai/Resemblyzer) 3,312 / Apache-2.0 (speaker embeddings); [asvspoof-challenge/asvspoof5](https://github.com/asvspoof-challenge/asvspoof5) 80.

**CEO-fraud and video-call cases**
- Arup, Hong Kong (January 2024, disclosed in 2024): an employee on a video call with a deepfaked CFO and colleagues made 15 transfers to 5 accounts totalling HK$200M (about US$25.6M). Arup confirmed that fake voices and images were used. — [McAfee summary citing HK police](https://www.mcafee.com/blogs/ai/how-scammers-used-deepfake-video-to-dupe-a-company-out-of-millions/)
- Later 2026 claims (a $28M Fortune 500 deepfake-CFO call; a $2.3M Teams-style call where the second approver also got a deepfake confirmation) appear only in vendor blogs, with no primary source. — [iSECTECH](https://isectech.org/ceo-deepfake-fraud-executive-playbook-2026/); [SecurityToday.de](https://www.securitytoday.de/en/2026/04/04/deepfake-attacks-c-suite-ai-voices-ceo-fraud/)

**Romanian deepfake scams**
- On 5 Feb 2024 the National Bank of Romania warned that a manipulated video of governor Mugur Isărescu (image and voice) was running as paid Facebook advertising for an investment scam. A Ciolacu (then Prime Minister) investment deepfake was reported the same week. — [Romania Insider](https://www.romania-insider.com/bnr-mugur-isarescu-deepfake-february-2024); [Central Banking](https://www.centralbanking.com/fintech/cyber/7960782/head-of-romanias-central-bank-deepfaked-by-scammers); [Bloomberg](https://www.bloomberg.com/news/articles/2024-02-05/world-s-longest-serving-central-bank-chief-targeted-by-deepfake)
- Bitdefender (February 2026): an Isărescu deepfake plus a fake "partnership" with Bitdefender founder Florin Talpeș. About 130 fraudulent Meta ads from one page starting 22 Feb 2026 pushed a fake "National Investment Platform". Bitdefender says the same blueprint was used in 2025 with presidential candidates and a fake "Neptun Deep" investment story. — [Bitdefender HotForSecurity](https://www.bitdefender.com/en-us/blog/hotforsecurity/deepfake-mugur-isarescu-and-florin-talpes-used-in-fake-national-investment-platform-scam-abusing-bitdefenders-name)
- A deepfake advert using President Nicușor Dan circulated to promote a scam; DNSC warned about deepfake scam campaigns. An OECD AI incident entry (16 May 2025) records a "Deepfake-Enabled Political Scam in Romania". — [Digi24](https://www.digi24.ro/stiri/actualitate/deepfake-cu-nicusor-dan-o-reclama-falsa-cu-presedintele-folosita-pentru-promovarea-unei-inselatorii-circula-pe-internet-3380149); [OECD AIM](https://oecd.ai/en/incidents/2025-05-16-8483)

### Inferences
- 2080 weakness: every passive signal (pixels, pulse, blink, voice timbre) is ultimately renderable. What lasts is binding the sensor to the session: camera or device attestation, signed capture (C2PA-like), and server-randomised challenges whose correct response requires physically consistent light, geometry and latency. The arXiv 2610.16417 finding that response time alone gives AUC 0.732 hints that latency budgets are a durable signal until generation becomes instantaneous.
- Hackathon angle ("Deepfake Arena"):
  - Run Deep-Live-Cam or FaceFusion through an OBS virtual camera against an in-browser challenge sequence (random head-pose targets plus compound gestures, scored with MediaPipe), and show the score gap live.
  - Add a voice round: an F5-TTS or Chatterbox clone against a random-phrase read-back, scored with an AASIST model.
  - Use the Romanian Isărescu or Nicușor Dan deepfake ads as the opening hook for a local audience.
  - Be honest that hand occlusion can backfire, per arXiv 2610.16417.
- For the research paper: Deepfake-Eval-2024 (detectors lose about half their AUC in the wild) together with the certification gap (PAD ≠ injection) supports the claim that "detection" is the wrong framing for 2080 and "attested provenance plus challenge-response" is the right one.

### Gaps
- No independent benchmark of commercial liveness against injection (as opposed to presentation) attacks was found. CEN/TS 18099 lab results are vendor-reported.
- No reliable aggregate figure for deepfake fraud losses (for example "US$1.1B in 2025") was traced to a primary source.
- No Romanian police or DNSC statistic on deepfake fraud volume or losses was found.
- Whether the Crosetto clone ran in real time or was pre-recorded is unclear in reporting.

---

## 6. Remote hiring and exam integrity: North Korean IT workers, deepfake candidates, interview-cheating copilots, return to in-person

### Takeaway
Hiring is the most active commercial front of "are you human, and are you you?". Gartner forecasts that 1 in 4 candidate profiles worldwide will be fake by 2028. In 2026 the DOJ, plus an eleven-nation advisory, documented North Korean IT workers using real-time deepfakes in live interviews; the October 2026 case alone touched 70+ US companies. Pindrop reports that DPRK-linked applicants rose from 1 in 343 to 1 in 47 (Nov 2026). On the other side, AI copilots (Interview Coder, then Cluely, which raised $15M from a16z) make the human real but the answers synthetic. Google, Cisco and McKinsey reintroduced in-person rounds. Greenhouse added CLEAR selfie-plus-ID verification. AI smart glasses now beat in-person exams as well.

### Cited Findings
**Scale and forecasts**
- Gartner (31 Jul 2025): by 2028, 1 in 4 candidate profiles worldwide could be fake. In a survey of about 3,000 candidates, 6% admitted interview fraud (posing as someone else or having someone pose as them), and 39% used AI in their applications. Only 26% of applicants trust AI to evaluate them fairly. — [Gartner press release](https://www.gartner.com/en/newsroom/press-releases/2025-07-31-gartner-survey-shows-just-26-percent-of-job-applicants-trust-ai-will-fairly-evaluate-them); [Personnel Today](https://www.personneltoday.com/hr/by-2028-one-in-four-candidate-profiles-will-be-fake); [HR Dive](https://www.hrdive.com/news/fake-job-candidates-ai/757126/)
- Pindrop:
  - Of 300 profiles analysed for one posting (800+ applications in days), over a third were fraudulent.
  - November 2026: potential DPRK-linked applicants rose about 630% year on year, from 1 in 343 to 1 in 47; about 1 in 4 of those used deepfakes in interviews.
  — [Pindrop](https://www.pindrop.com/article/why-your-hiring-process-now-cybersecurity-vulnerability/); [SecurityBrief AU](https://securitybrief.com.au/story/pindrop-flags-surge-in-north-korean-job-application-fraud); [Yahoo (1 in 343)](https://www.yahoo.com/news/1-343-job-applicants-now-094331030.html)
- Surveys relayed second-hand by Pindrop (verify before citing): Greenhouse 2025, 18% of hiring managers caught deepfakes in video interviews; Checkr 2025, 31% had interviewed someone using a fake identity. — [Pindrop](https://www.pindrop.com/article/growing-trend-of-deepfakes-in-interviews/)
- Tech CEOs reported remote openings "flooded" with fake candidates. — [NBC News](https://www.nbcnews.com/tech/security/fake-job-seekers-are-flooding-us-companies-are-hiring-remote-positions-rcna200199)

**North Korean IT-worker schemes**
- DOJ, 13 Oct 2026:
  - An Ohio indictment of 14 people (10 China-based, 2 US, 2 sealed) over schemes affecting 70+ US employers and generating about $3M; two arrests.
  - The FBI searched 40+ suspected laptop-farm residences in Texas (21–25 Sep 2026) and seized about 187 laptops and KVM devices.
  - Rewards of up to $5M; 11 email indicators published.
  — [DOJ press release](https://www.justice.gov/opa/pr/justice-department-announces-coordinated-actions-combat-north-korean-remote-it-worker); [FBI PSA](https://www.ic3.gov/PSA/2026/PSA261013); [AHA](https://www.aha.org/news/headline/2026-10-26-doj-announces-actions-disrupting-north-korean-remote-it-worker-scheme)
- Eleven-nation advisory (31 Jul 2026): the US, Japan and South Korea, joined for the first time by France, Germany, Italy and the Netherlands.
  - Warns that DPRK IT workers use real-time deepfakes via virtual-camera drivers in live interviews.
  - Recommends unscheduled live video calls, unexpected physical actions or showing a specific object, in-person verification, ID checks against independent databases, bank details matched to ID before first pay, and post-hire geo/IP/KVM anomaly monitoring.
  - Context: two New Jersey laptop-farm operators sentenced in April 2026 (108 and 92 months; 100+ US companies; $5M+); eight facilitator sentences in 2026. CrowdStrike says FAMOUS CHOLLIMA was 47% of state-sponsored hands-on-keyboard intrusions against US tech in the 12 months to March 2026.
  — [Tech Times](https://www.techtimes.com/articles/322688/20260802/north-korean-it-workers-use-real-time-deepfakes-beat-hiring-checks-eleven-nations-warn.htm)
- Unit 42 (Palo Alto Networks): one researcher with no image-manipulation experience and a five-year-old computer (GTX 3070) built a real-time deepfake identity for job interviews in 70 minutes. Unit 42 notes that real-time deepfake systems have technical shortcomings that create detection opportunities. — [Unit 42](https://unit42.paloaltonetworks.com/north-korean-synthetic-identity-creation/)

**Interview-cheating copilots and counter-tools**
- Interview Coder, "an invisible desktop application to help you pass your technical interviews": [ibttf/interview-coder](https://github.com/ibttf/interview-coder), 4,440 stars, no licence. Co-founders Roy Lee and Neel Shanmugam were suspended from Columbia over it. — [TechCrunch, 21 Apr 2025](https://techcrunch.com/2025/04/21/columbia-student-suspended-over-interview-cheating-tool-raises-5-3m-to-cheat-on-everything)
- Cluely ("cheat on everything"):
  - $5.3M seed (Abstract Ventures, Susa) in April 2025.
  - $15M led by a16z in June 2025, at about $120M post-money per TechCrunch sources.
  - Lee claimed more than $3M ARR.
  — [TechCrunch, 20 Jun 2025](https://techcrunch.com/2025/06/20/cluely-a-startup-that-helps-cheat-on-everything-raises-15m-from-a16z); [a16z](https://a16z.com/announcement/investing-in-cluely/); [Bloomberg](https://www.bloomberg.com/news/articles/2025-06-21/andreessen-horowitz-backs-ai-startup-with-slogan-cheat-at-everything)
- Open-source Cluely-style overlay: [iamsrikanthnani/pluely](https://github.com/iamsrikanthnani/pluely) 2,817 stars / GPL-3.0.
- Counter-tools: Validia's "Truely" (April 2025, alarms when Cluely runs), and a separate "Truely" by Columbia student Patrick Shen (July 2025, Zoom/Meet/Teams). Lee called the detectors pointless; no independent accuracy data. — [TechCrunch, 29 Apr 2025](https://techcrunch.com/2025/04/29/startups-launch-products-to-catch-people-using-ai-cheating-app-cluely/); [TechCrunch, 9 Jul 2025](https://techcrunch.com/2025/07/09/why-cluelys-roy-lee-isnt-sweating-cheating-detectors/); [SFist](https://sfist.com/2025/07/19/tech-bro-builds-app-to-cheat-on-everything-former-classmates-create-one-to-detect-it)

**Employer responses**
- Google: Sundar Pichai (Lex Fridman podcast, June 2025) said Google will add "at least one round of in-person interviews". McKinsey asks hiring managers for at least one in-person meeting. Cisco added in-person interviews after candidates faked credentials or locations. — [Axios, 12 Aug 2025](https://www.axios.com/2025/08/12/in-person-job-interview-artificial-intelligence); [Entrepreneur](https://www.entrepreneur.com/business-news/google-mckinsey-reintroduce-in-person-interviews-due-to-ai/496041)
- A counterpoint argues in-person rounds don't stop AI-assisted cheating when questions have retrievable answers; the 39% of hiring managers adding in-person rounds (Greenhouse 2025) shows practice, not effectiveness. — [SocialTalent](https://www.socialtalent.com/blog/latest-news/stop-blaming-zoom-interview-questions-real-problem)
- Greenhouse and CLEAR (12 Jun 2025): candidates verify through CLEAR (selfie with liveness against a government ID, plus device and network signals, "60+ security signals"), and recruiters filter by Verified, Failed or Pending. CLEAR keeps the ID and selfie; Greenhouse does not receive them. — [Greenhouse newsroom](https://www.greenhouse.com/newsroom/greenhouse-and-clear-announce-partnership-to-enable-candidate-verification); [Greenhouse support FAQ](https://support.greenhouse.io/hc/en-us/articles/40497797083419-CLEAR-FAQ-for-candidates)

**Exam integrity**
- AI smart glasses:
  - In an HKUST test, glasses-generated answers scored 92.5% on an undergraduate exam, top five of 100+ students.
  - Incidents: University of Auckland (disciplinary case), a South Korean English-skills test, a Taiwan medical-school entrance exam (the frame was emitting heat).
  - China's Ministry of Education classes smart glasses as cheating; some provinces check glasses and use smart security gates.
  - Researchers (Deakin's Thomas Corbin): wearable AI "is as much of a challenge to exams as ChatGPT was to essays in 2022".
  — [Times Higher Education](https://www.timeshighereducation.com/news/checkmate-looms-traditional-tests-amid-ai-glasses-epidemic); [THE ("No defence")](https://www.timeshighereducation.com/node/742661); [CTV](https://www.ctvnews.ca/world/article/ai-glasses-are-aiding-cheating-in-exams-test-obsessed-asia-is-ground-zero/)
- A proctoring vendor admits detecting wearables "remains a significant challenge" for AI proctoring (vendor claim). — [Talview](https://www.talview.com/blog/wearable-tech-exam-integrity-ai-proctoring)

### Inferences
- There are two distinct failures, and an app should name both. (1) The wrong human, or no human: deepfake proxies and DPRK workers. Identity rails (CLEAR, EUDI PID) plus challenge-response liveness address this. (2) The right human with a synthetic mind: Cluely and smart glasses. No identity check fixes it; only task design does (reasoning out loud, live adaptation, physical-world prompts) or controlled environments do.
- 2080 weakness: in-person rounds are the current fallback, but by 2080 wearables and implants make even a physical room "AI-assisted". The test then shifts from "is it a human?" to "what can this human do unaided, and do they disclose their augmentation?".
- Hackathon angle: an "Interview 2080" app. A candidate joins a WebRTC call; the system runs the advisory's countermeasures automatically (random physical-action prompts scored by MediaPipe, a virtual-camera and latency heuristic, an optional EUDI/World ID proof). Meanwhile an AI interviewer asks adaptive follow-ups designed to expose copilot latency. Show a three-way demo: honest human, Deep-Live-Cam proxy, Cluely/Pluely-assisted human.

### Gaps
- No independent measure of how often deepfake candidates succeed after detection controls was found.
- No Romanian or EU-specific hiring-fraud statistics were found.
- I found no source confirming a remote proctored exam invalidated specifically over smart glasses; the reported cases are in-person.
- Cluely's 2026 business status and any pivot were not checked.
