# AI-free and human-only interaction: human-only platforms, co-presence and authorship hardware, AI-mediated humans, AI voice on phone calls, 18 hackathon ideas, and the "no AI" debate (status: 5 December 2026)

*Scope note.* This file deliberately skips what the earlier notes already cover in depth (CAPTCHA collapse, body-signal liveness booths, Heart-to-Heart ECG pairing, family safe words, Moltbook/RentAHuman, survey pollution, human-made music labels, Tinder Face Check, Cluely and DPRK interview deepfakes). Those are referenced in one line with their original sources where needed. *Method note:* the session's web-search quota was exhausted before this task started, so every new finding below comes from a direct fetch of a primary page (product page, GitHub README, paper abstract, Wikipedia article, press release) made in this session; findings marked "(prior notes)" reuse sources already verified in `research_notes/Proof of humanity beyond CAPTCHA/`. Some late-2026 product claims could not be checked and are listed under Gaps rather than asserted.

---

## 1. What human-only or AI-free platforms exist in 2025–2026, and how do they verify?

### Takeaway
"Human-only" spaces in 2026 follow three models. (a) **Credential-gated humanness**: World ID inside Zoom and Tinder, Reddit's passkey/World ID step-up, Tinder's mandatory Face Check. (b) **"No AI content" community rules**: Wikipedia banned LLM-generated article text in March 2026, plus Cara, Procreate, Bandcamp, diVine and Clarkesworld; several of these enforce the rule with AI detectors such as Hive and ProofMode. (c) **Channels with no AI in the loop by construction**: offline mesh chat (bitchat, Meshtastic, Briar), closed devices (Tin Can, Light Phone) and phone-free spaces (Yondr, Brick). Verification badges such as Bluesky's prove authenticity or notability, not humanness. **No platform found proves that the verified human is not relaying AI-written words**, and that is the gap for a hackathon.

### Cited Findings

**Credential-gated humanness**
- World (17 Apr 2026): "Nearly 18 million people have verified their humanness at an Orb", in 160 countries. Products listed are "World ID for Zoom" and "World ID for Tinder", plus AgentKit to show that a verified human stands behind an AI agent. The page also pitches protecting video calls against deepfakes and limiting "governance and participation systems... to real humans". — [World blog](https://world.org/blog/announcements/world-id-full-stack-proof-of-human)
- Reddit (25–26 Mar 2026): accounts with automation signals must verify humanness (passkeys, Face ID, and in some reports YubiKey, World ID or government ID), and approved bots get an "[APP]" label. (prior notes) — [TechCrunch](https://techcrunch.com/2026/03/25/reddit-bots-new-human-verification-requirements)
- Tinder made a video-selfie liveness check (Face Check) mandatory for new US users from October 2025. Match Group planned to extend it to Hinge, Match and OkCupid in 2026. (prior notes) — [TechCrunch](https://techcrunch.com/2025/10/22/tinder-will-require-new-users-in-the-us-to-verify-their-identity-with-a-selfie)
- Bluesky verification (21 Apr 2025): blue badges for "authentic and notable accounts", plus "Trusted Verifiers" (e.g. the New York Times verifying its journalists) shown with scalloped badges. Domain handles, launched in 2023, cover more than 270,000 accounts. The post says nothing about verifying that an account is a human. — [Bluesky blog](https://bsky.social/about/blog/04-21-2025-verification)

**"No AI content" communities and marketplaces**
- **Wikipedia**:
  - WikiProject AI Cleanup's founding members signed up on 4 Dec 2023.
  - Since **March 2026**, policy WP:LLM "bans using LLMs to generate or rewrite article content", with exceptions for translation and basic copyediting.
  - Criterion G15 allows speedy deletion of "any pages... that are clearly entirely LLM-generated". When fetched, the project listed 555 open AI cleanup cases.
  - It relies on a human-written "signs of AI writing" guide (WP:AISIGNS), not a detector.
  — [Wikipedia: WikiProject AI Cleanup](https://en.wikipedia.org/wiki/Wikipedia:WikiProject_AI_Cleanup)
- **Cara** (artist network, launched 15 Dec 2022, founder Zhang Jingna):
  - It will not host AI-generated portfolios.
  - It uses **third-party Hive moderation (an AI classifier)** to keep AI art off, and auto-tags posts "NoAI" to deter scrapers.
  - It grew from about 40,000 to 650,000 users in one week after Meta announced, in June 2024, that it would train AI on user content.
  — [Wikipedia: Cara](https://en.wikipedia.org/wiki/Cara_(app))
- **Procreate**: "AI is not our future", "No generative AI", "Creativity is made, not generated." — [Procreate](https://procreate.com/ai)
- **diVine** (Vine reboot):
  - Jack Dorsey announced the beta on 14 Nov 2025. Evan Henshaw-Plath built it on Nostr, and it was in both app stores by 29 Apr 2026.
  - It uses **ProofMode from the Guardian Project**, described as "AI detection technology", which "will attempt to filter and remove videos with AI content".
  - It restores 150,000–200,000 archived Vines.
  — [Wikipedia: diVine](https://en.wikipedia.org/wiki/DiVine)
- **ProofMode**: open-source capture and verification tools from the Guardian Project, WITNESS and Okthanks, under development since 2013.
  - It includes a Capture app with "built-in provenance and authentication for chain of custody" and an Identify service "for device verification and attestation signing".
  - It supports C2PA and AI detection.
  - It names **RealReel**, "a social platform built only for media that is verifiably real".
  — [proofmode.org](https://proofmode.org/)
- **Clarkesworld** (science-fiction magazine):
  - Spam submissions were normally under 20 a month. They rose to about 25 in Nov 2022, 50 in Dec, over 100 in Jan 2023, and nearly 350 by mid-February 2023, when 38% of spam submissions led to bans.
  - Submissions were closed on 20 Feb 2023.
  — [Neil Clarke](http://neil-clarke.com/a-concerning-trend/)
- **Other labels** (prior notes), all self-declared or report-based:
  - Bandcamp banned music made "wholly or in substantial part by AI" (Jan 2026) — [TechCrunch](https://techcrunch.com/2026/01/14/bandcamp-takes-a-stand-against-ai-music-banning-it-from-the-platform/)
  - iHeartRadio "Guaranteed Human" — [Daily Dot](https://dailydot.com/iheartradio-guaranteed-human-no-ai-music)
  - Authors Guild "Human Authored" — [Authors Guild](https://authorsguild.org/news/human-authored-certification-expands-to-all-authors/)
  - "Not By AI" badge — [Hackaday](https://hackaday.com/2024/02/17/a-badge-for-ai-free-content-100-human)

**Channels with no AI in the loop by construction (offline, closed or phone-free)**
- **bitchat**:
  - Messaging over Bluetooth LE mesh plus Nostr: "No accounts, no phone numbers, no central servers."
  - The mesh is encrypted with the Noise protocol and works "completely offline", relaying "through nearby devices (max 7 hops)".
  - The repo has 37.3k stars and is released under the Unlicense (public domain).
  - The mesh uses a persistent per-device identifier that nearby radios can observe.
  — [GitHub permissionlesstech/bitchat](https://github.com/permissionlesstech/bitchat)
- **bitchat adoption and security**:
  - Jack Dorsey revealed it on 6 July 2025.
  - Downloads spiked during unrest and shutdowns: about 70,000 in one week from Madagascar (Sept 2025), nearly 50,000 from Nepal on 8 Sept 2025, and rises in Uganda and Iran during blackouts (Jan 2026).
  - Apple removed it from the China App Store in April 2026. It had 330,000 active users in India on 23 July 2026.
  - Soon after the beta, a researcher showed that users could be **impersonated**, and Dorsey said it "had not received an external security review".
  — [Wikipedia: Bitchat](https://en.wikipedia.org/wiki/Bitchat)
- **Meshtastic**: inexpensive LoRa radios that form an encrypted mesh, with "No phone required for mesh communication". The record range is 331 km. — [Meshtastic docs](https://meshtastic.org/docs/introduction/)
- **Briar**: peer-to-peer messaging over Bluetooth, Wi-Fi or Tor that works without internet. The site announced on 9 July 2026 that "Briar is in maintenance mode". — [Briar](https://briarproject.org/)
- **Tin Can**: a Wi-Fi "landline" for children: "No screens. No algorithms. Just real conversations with your favorite humans."
  - "Approved contacts only", scheduled calling hours.
  - Calls between Tin Cans are free; the plan that adds other phone numbers costs $9.99 a month.
  — [tincan.kids](https://www.tincan.kids/)
- **Light Phone**: a "reaction against problematic smartphone use".
  - Light Phone II raised $3.5M from 10,732 Kickstarter backers.
  - Light Phone III shipped on 27 Mar 2025 with no app store. The company announced an SDK in April 2026, and a "Light Flip" is slated for April 2027.
  — [Wikipedia: Light Phone](https://en.wikipedia.org/wiki/Light_Phone)
- **Yondr**: lockable pouches for phone-free schools, concerts, comedy, courts and workplaces, used by "thousands of schools across the nation" and covered by US patents 9,819,788 and 10,623,957. — [Yondr](https://www.overyondr.com/)
- **Brick**: a $59 physical blocker. You tap the phone on the Brick to block apps, and exiting requires a "rescan": "No overrides, no workarounds." — [Brick](https://getbrick.com/)

**Demand signals**
- Pew Research Center (5,023 US adults, June 2025):
  - **76%** say it is extremely or very important to be able to tell whether pictures, video or text were made by AI or by people, and **53%** are not confident they can.
  - 50% expect AI to worsen people's ability to form meaningful relationships.
  - About six in ten want more control over AI in their lives.
  - About **two-thirds** say AI should play no role in judging whether two people could fall in love, and 73% say it should play no role in advising on faith.
  — [Pew, 17 Sep 2025](https://www.pewresearch.org/science/2025/09/17/how-americans-view-ai-and-its-impact-on-people-and-society/)
- "Chatfishing", using chatbots to conduct dating conversations:
  - 26% of US singles used AI to "enhance their dating lives" (Match/Kinsey Singles in America, 10 Jun 2025).
  - A 2026 *Telematics and Informatics* study names the "Cyrano effect": senders see AI as a route to their "true" self, while recipients who find out feel deceived.
  - Prevalence is unknown, and the article describes no dating-app countermeasure.
  — [Wikipedia: Chatfishing](https://en.wikipedia.org/wiki/Chatfishing)

### Inferences
- **A taxonomy for the pitch**:

| Model | Example | What it proves | What it does not prove |
|---|---|---|---|
| Biometric/credential gate | World ID, Face Check, Reddit step-up | A unique, live human enrolled or is present at sign-in | That the human, not an AI, writes the messages afterwards |
| Content rule + moderation | Wikipedia WP:LLM, Cara, Bandcamp, diVine | Nothing cryptographic; relies on reports, human judgement and AI detectors | Anything once AI text is polished |
| Provenance capture | ProofMode, C2PA cameras | This device captured this media at this time | That no AI wrote the script or the text |
| Physical/offline channel | bitchat, Meshtastic, Tin Can, Yondr | No cloud service is in the path; the sender was within radio range or on an approved list | That the sender is not pasting AI text from a local model |

- **"Human-only" platforms ironically depend on AI to stay human**: Cara uses Hive and diVine uses ProofMode's AI detection. A hackathon can make that irony the hook ("we keep AI out without asking an AI").
- **Offline and mesh tools are proven in crises but immature on identity.** bitchat's impersonation bug and Briar's maintenance mode suggest that a "verified humans only" layer for a mesh (keys exchanged at an in-person ceremony) is still an open niche.
- **The strongest consumer demand is in intimacy**: two-thirds of Americans want no AI in matchmaking, chatfishing is now named and studied, and dating apps verify faces but not who is writing.

### Gaps
- World Chat (World's messenger with verified-human indicators) could not be verified: the expected page returned 404.
- No data found this session on Polis-style deliberation restricted to verified humans, or on forums branded "humans only". Search was unavailable, so the absence is weak evidence.
- Stack Overflow's ChatGPT ban page and Steam's AI-disclosure policy could not be fetched (blocked or empty).
- There is no independent evaluation of how well diVine/ProofMode or Cara/Hive keep AI content out.

---

## 2. What hardware projects prove co-presence or human authorship?

### Takeaway
**Co-presence** has mature, cheap building blocks:
- in-person ceremonies (Encointer meetups, PGP key-signing parties)
- NFC signing chips with zero-knowledge "I met N people" proofs (Cursive's Jubmoji on Arx HaLo chips; Zupass)
- sensor correlation (Bump matched "which two phones felt the same physical bump")
- BLE proximity logs (Google/Apple Exposure Notification)
- in-person code comparison (Apple Contact Key Verification)
- distance bounding as the theoretical anti-relay tool

**Human authorship** is dominated by software process recorders (Grammarly Authorship, GPTZero Writing Replay) and provenance cameras (ProofMode, C2PA). **No commercial signing keyboard or signing pen was found**, and 2026 research shows keystroke timing "confirm[s] a human operated the keyboard, but not whether that human originated the text".

### Cited Findings

**In-person ceremonies**
- **Encointer**:
  - Proof of personhood through "key-signing meetups, which are held simultaneously at regular intervals in all locations", where "random selections of participants meet at random locations". The premise is that "a person can only be in one place at one time", and "so long as the majority of a community is honest, misuse is not possible".
  - It pays a community currency to all active participants. Live communities: Nyota (Dar es Salaam) and PayNuq (Zaria, Nigeria).
  — [encointer.org](https://encointer.org/)
- **Encointer FAQ**:
  - Attestation is mutual: you must "have attested enough legit attendees" and "have been attested by enough legit attendees".
  - A group of more than 5 people can proceed with one missing attestation.
  - Ceremonies can grow by only one-third from one to the next, and two-thirds of participants need previous reputation.
  - The live test had "a few dozen participants".
  — [Encointer FAQ](https://encointer.org/faqs/index.html)
- **Key-signing parties**: people present public keys in person with identity documents. Participants generally avoid computers and exchange short written key fingerprints, then sign each other's keys to build PGP's web of trust. — [Wikipedia: Key signing party](https://en.wikipedia.org/wiki/Key_signing_party)
- **Critiques** (prior notes):
  - Pseudonym parties exclude people "physically or legally unable to attend" at the set time — [arXiv 2011.02412](https://arxiv.org/pdf/2011.02412)
  - Idena's synchronous ceremonies fell from 8,283 validated identities to about 86 — [Idena API](https://api.idena.io/api/Epoch/242/IdentityStatesSummary)

**NFC, BLE and sensor proximity proofs**
- **Cursive "Jubmoji.quest"**: "Proving physical interactions with digital signatures".
  - **201 NFC cards** were distributed at Zuconnect/Devconnect, each with "a BabyJubJub ECDSA private key stored in its trusted hardware".
  - "When a user taps an NFC Card, the card increments a nonce and signs the pair (nonce, randomSalt)."
  - Users prove quests with a **client-side ZK proof**, "I own N Jubmojis which were given by unique cards in this list", for example to prove they met everyone at an event.
  - Arx supplied the cards.
  — [GitHub cursive-team/jubmoji.quest](https://github.com/cursive-team/jubmoji.quest)
- **Other Cursive repos**: "zk-summit" ("Connect with ZK Summit 11 attendees by tapping NFC cards to share digital signatures") and "rokid-apps" (apps for Rokid AI glasses). — [GitHub cursive-team](https://github.com/cursive-team)
- **Arx HaLo chips**:
  - NFC chips with three secp256k1 keypairs that "sign messages and transactions like hardware wallets". You "simply tap the chip and redirect to your custom web app that can request signatures from within the browser" (no native app needed).
  - Form factors: 27 mm disc, hang tag, CR80 card, 74 mm wristband.
  - Use cases: in-person token gating at events.
  — [arx.org](https://arx.org/)
- **Zupass**: stores "Proof-Carrying Data".
  - Examples include proving "a valid Zuzalu passport" without revealing who you are, proving Devconnect attendance, gating a Discord server, and anonymous Zupoll voting.
  - 365 stars, GPL-3.0.
  — [GitHub proofcarryingdata/zupass](https://github.com/proofcarryingdata/zupass)
- **POAP**: "collectible proofs of attendance"; the homepage says nothing about bot or farming resistance. — [poap.xyz](https://poap.xyz/)
- **Bump** (2009–2014):
  - Two people bumped phones, each phone sent sensor data to a server, and an algorithm "figured out which two phones felt the same physical bump". It used no NFC.
  - It reached 125M downloads by Feb 2013. Google acquired it on 16 Sep 2013 and shut it down on 31 Jan 2014.
  — [Wikipedia: Bump](https://en.wikipedia.org/wiki/Bump_(application))
- **Google/Apple Exposure Notification (GAEN)**:
  - Phones exchange BLE "Rolling Proximity Identifiers" that change every 15–20 minutes and store them for 14 days.
  - Proximity is inferred from RSSI, which proved imprecise (the NHS trial reported less reliable distances).
  - The service shut down in 2023.
  — [Wikipedia: Exposure Notification](https://en.wikipedia.org/wiki/Exposure_Notification)
- **Distance bounding**: a verifier times challenge-response bits to bound the prover's distance. "A timing error of 1 ns corresponds to a distance error of 15 cm." The idea goes back to Brands & Chaum (EUROCRYPT '93). — [Wikipedia: Distance-bounding protocol](https://en.wikipedia.org/wiki/Distance-bounding_protocol)
- **Apple iMessage Contact Key Verification**: both people open "Verify Contact" and compare the codes on their devices "in person, via FaceTime, or through another secure call". It protects against server-level impersonation but "isn't designed to prevent fraud such as phishing". — [Apple Support](https://support.apple.com/en-us/118246)
- **Second-device presence** (prior notes): Google Cloud Fraud Defense added a QR-code challenge "that proves human presence on a second device". — [Google Cloud](https://cloud.google.com/blog/products/identity-security/introducing-google-cloud-fraud-defense-the-next-evolution-of-recaptcha)

**Hardware for AI-free zones (detecting AI wearables)**
- **Nearby Glasses** (Yves Jeanrenaud; iOS version since 24 Mar 2026; AGPL-3.0; 2.6k stars):
  - Scans BLE adverts for manufacturer IDs: Meta 0x01AB and 0x058E, Luxottica 0x0D53, Snap 0x03C2, Zhuhai Jieli 0x05D6.
  - Also matches names such as "rayban" and "HeyCyan".
  - Alerts at RSSI ≥ −75 dBm, roughly 10–15 m in open space or 3–10 m indoors.
  - "False positives are likely" (for example VR headsets).
  - Warns: "HARASSING someone because you think they are wearing a covert surveillance device can be a criminal offence."
  — [GitHub yjeanrenaud/yj_nearbyglasses](https://github.com/yjeanrenaud/yj_nearbyglasses)
- **Smart glasses as an exam threat** (prior notes): glasses-generated answers scored 92.5% on an HKUST undergraduate exam (top five of 100+ students), and China's Ministry of Education classes smart glasses as cheating devices. — [Times Higher Education](https://www.timeshighereducation.com/news/checkmate-looms-traditional-tests-amid-ai-glasses-epidemic)

**Human authorship: process recorders, provenance, research**
- **Grammarly Authorship**:
  - Opt-in. It "automatically tracks your writing process" in Google Docs, Microsoft Word and the Grammarly Editor, labelling text as typed, pasted or AI-assisted.
  - It produces a colour-coded report of "each sentence's source" and a replay "from the first ideas to the last keystroke". The user decides whether to share it.
  - It is free in Grammarly Free and Pro. Vendor pitch: "AI detectors only guess from the final draft."
  — [Grammarly Authorship](https://www.grammarly.com/authorship)
- **GPTZero Writing Replay** (prior notes): rebuilds Google Docs revision history and flags pastes. GPTZero acknowledges "autotyper" tools and claims 98.5% accuracy at detecting them (vendor claim). — [GPTZero](https://gptzero.me/news/gptzero-writing-report); [GPTZero autotyper](https://gptzero.me/news/autotyper-detection-software/)
- **Condrey** (arXiv, 24 Jan 2026):
  - Timing-forgery and copy-type attacks evade five keystroke-based authorship classifiers **≥99.8%** of the time, on 13,000 sessions.
  - Composition and transcription are statistically distinguishable (Cohen's d = 1.28), but both sit 2–4× above detection thresholds.
  - Key quotes: "These systems confirm a human operated the keyboard, but not whether that human originated the text." "Securing provenance requires architectures that bind the writing process to semantic content."
  — [arXiv 2601.17280](https://arxiv.org/abs/2601.17280)
- **Kundu et al.** (IEEE IJCB 2024): keystroke dynamics, using a modified TypeNet, separate genuine from AI-assisted writing at 74.98–85.72% accuracy when conditions are known, but only 52.24–80.54% when they are not. — [arXiv 2406.15335](https://arxiv.org/abs/2406.15335)
- **Provenance capture**: ProofMode's attestation signing (above), and C2PA Content Credentials on every Pixel 10 photo (prior notes). — [Google](https://blog.google/security/pixel-android-trusted-images-c2pa-content-credentials/)

### Inferences
- **Building blocks for a hackathon, with their honest limits:**

| Building block | Proves | Main attack | Hackathon cost |
|---|---|---|---|
| NFC signing chip tap (Arx/Cursive pattern) | A phone was within a few cm of this chip now (nonce + counter) | Relay with two phones and an accomplice; lending the chip | Low: chips or an ESP32+NFC module, web app |
| Mutual-attestation ceremony (Encointer pattern) | N distinct bodies were at N places simultaneously | Collusion; exclusion of people who cannot attend | Medium: scheduling and stations |
| Sensor correlation (Bump pattern) | Two devices experienced the same physical event | One person holding both devices; replaying a recorded trace | Medium: IMU + BLE |
| BLE RSSI proximity (GAEN pattern) | Rough nearness over minutes | RSSI is imprecise; relays | Low |
| In-person code comparison (Apple CKV, key-signing) | The humans compared codes face to face | Social engineering | Very low |
| Distance bounding / UWB | Physical distance bound against relays | Needs ns-level timing; not realistic on an ESP32 in 24 h | High |

- **Co-presence proves bodies, not minds.** Every co-presence token proves where a body was. A human who tapped in can still relay an LLM, so a "human-only room" must bind *messages* to the room session (short-lived keys, typing provenance), or say openly that it certifies presence, not authorship. This is the "humanness ≠ agency" split from the main report.
- **Signing pens and keyboards are open territory.** The only authorship tools found are software recorders, which the author controls and could fake. A hardware witness (a secure element on the input device) is the missing piece Condrey calls for: binding the writing process to the content.
- **Cursive is the closest prior art for a "proof that we met" build** and should be cited. It also keeps a repo of apps for Rokid AI glasses, which suggests (our reading) that the same builders work on both human-proof and AI-wearable tooling. Note that cursive.team now redirects to mailroom.org, so the team's current focus is unclear.

### Gaps
- Mayrhofer & Gellersen's "Shake Well Before Use" (accelerometer-based pairing by shaking two devices together) is relevant prior art, but IEEE and Springer blocked fetching, so venue and results are unverified.
- The security properties of IEEE 802.15.4z / FiRa UWB secure ranging, and the state of Apple NameDrop, were not verified.
- No commercial "signing keyboard" or "signing pen" turned up. With search unavailable this is weak evidence; check Hackster and Devpost before claiming novelty.
- Cyborg Unplug (Julian Oliver's wearable-surveillance blocker) was unreachable (connection refused), so it is not cited.
- Leica's Content Credentials page was truncated, so in-camera signing details are unverified.

---

## 3. What research exists on detecting AI-mediated humans, and on AI-free exams and interviews?

### Takeaway
The AI-mediated communication (AI-MC) literature finds three things:
- People cannot reliably tell AI-written self-presentations from human ones (six experiments, 4,600 participants).
- Partners judge people more harshly when they *suspect* AI help.
- Secret AI use is judged less acceptable than open use.

Detecting a live human who relays AI output is barely studied. Keystroke dynamics reach only 52–86%, and copy-typing defeats timing entirely. Institutions are therefore not detecting; they are **moving the assessment into supervised physical settings**: the University of Sydney's "two-lane" model, and in-person interview rounds at Google, McKinsey and Cisco. Smart glasses are now eroding even those (prior notes).

### Cited Findings

**AI-mediated communication**
- **Definition** (Hancock, Naaman & Levy, *JCMC* 2020): AI-MC is mediated communication in which "an intelligent agent operates on behalf of a communicator by modifying, augmenting, or generating messages".
  - The paper cites the "Replicant Effect": profiles suspected of being AI-written were rated less trustworthy (Jakesch et al. 2019).
  - It notes that Google Duplex was criticised for not identifying itself as a bot.
  - It warns that broad disclosure rules could affect anonymous speech and **people who rely on accessibility tools**.
  — [JCMC](https://academic.oup.com/jcmc/article/25/1/89/5714020)
- **Jakesch, Hancock & Naaman** (*PNAS* 2023; six experiments, 4,600 participants):
  - People could not reliably distinguish AI-written from human-written self-presentations in professional, hospitality and **dating** profiles.
  - They relied on flawed heuristics (first-person pronouns, contractions, family topics) that AI can exploit to seem "more human than human".
  - The authors propose **"AI accents"** to mark AI-generated text.
  — [arXiv 2206.07271](https://arxiv.org/abs/2206.07271)
- **Hohenstein et al.** (two randomised experiments, n = 1,036): smart-reply suggestions sped up conversations and made language more positive, and partners rated users more positively. When partners *suspected* algorithmic responses, they rated the user more negatively. — [arXiv 2102.05756](https://arxiv.org/abs/2102.05756)
- **Purcell, Dong, Nussberger, Köbis & Jakesch** (UK n = 477, US n = 765): secret use of AI communication tools is judged less acceptable than open use, and people overestimate how much others use them and expect others to use them irresponsibly. — [arXiv 2305.01670](https://arxiv.org/abs/2305.01670)
- **Chatfishing and the "Cyrano effect"**, and the 26% of US singles using AI in dating (see section 1). — [Wikipedia: Chatfishing](https://en.wikipedia.org/wiki/Chatfishing)
- **Human-labelled empathy** (prior notes; Rubin et al., *Nature Human Behaviour* 2025; 9 studies, n = 6,282): identical LLM text was rated more empathic when labelled human, and perceived empathy dropped even when AI had only *helped*. Some participants would wait days or weeks for a human reply. — [EurekAlert](https://www.eurekalert.org/news-releases/1088883)

**Detecting AI assistance from the writing process**
- Keystroke dynamics reach 74.98–85.72% when conditions are known and 52.24–80.54% when they are not. — [Kundu et al.](https://arxiv.org/abs/2406.15335)
- Copy-typing and timing forgery evade classifiers ≥99.8% of the time: timing proves a hand, not origin. — [Condrey 2026](https://arxiv.org/abs/2601.17280)
- Commercial process recorders: [Grammarly Authorship](https://www.grammarly.com/authorship); [GPTZero](https://gptzero.me/news/gptzero-writing-report) (prior notes).

**Live copilots, earpieces and glasses in interviews and exams** (prior notes; summarised, not repeated)
- Interview Coder and Cluely ("cheat on everything"; $15M from a16z). — [TechCrunch](https://techcrunch.com/2025/06/20/cluely-a-startup-that-helps-cheat-on-everything-raises-15m-from-a16z)
- Counter-tools named "Truely" exist, with no independent accuracy data. — [TechCrunch](https://techcrunch.com/2025/04/29/startups-launch-products-to-catch-people-using-ai-cheating-app-cluely/)
- Google, McKinsey and Cisco reintroduced in-person interview rounds. — [Axios](https://www.axios.com/2025/08/12/in-person-job-interview-artificial-intelligence)
- AI glasses scored 92.5% on an HKUST exam. — [Times Higher Education](https://www.timeshighereducation.com/news/checkmate-looms-traditional-tests-amid-ai-glasses-epidemic)

**AI-free assessment design**
- **University of Sydney "two-lane" approach** (published 12 Jul 2023, updated 19 May 2025):
  - "There isn't going to be a way to design take-home assessments that are 'AI-proof'."
  - Lane 1 is secured assurance of learning: in-class tasks, viva voces, interactive oral assessments, live simulations, and supervised exams used sparingly.
  - Lane 2 openly allows human–AI collaboration and carries more weight. "We do not foresee a viable middle ground between the two lanes."
  — [University of Sydney](https://educational-innovation.sydney.edu.au/teaching@sydney/what-to-do-about-assessments-if-we-cant-out-design-or-out-run-ai/)
- **Center for Democracy & Technology** (survey Nov–Dec 2023, published Mar 2024):
  - A majority of US teachers use school-endorsed AI detectors "even though research shows these tools are ineffective", and discipline for AI use rose.
  - **Students with disabilities and English learners** are flagged as particularly at risk of disciplinary action.
  - Teachers at schools that ban AI report more distrust and more discipline.
  — [CDT](https://cdt.org/insights/report-up-in-the-air-educators-juggling-the-potential-of-generative-ai-with-detection-discipline-and-distrust/)
- **Detector bias** (prior notes): GPT detectors flagged 61% of TOEFL essays by non-native writers as AI. — [Liang et al.](https://arxiv.org/abs/2304.02819)

### Inferences
- There are two failure modes (prior notes): the *wrong human* (proxy, deepfake) and the *right human with a synthetic mind* (copilot, glasses, chatfishing). **AI-free interaction is about the second**, which no identity check fixes. Only constraints of channel (no device, closed network), time (closed-loop latency, live interruption) or place (supervised room) help.
- The research has an empty cell: **no study measures whether a human reading LLM replies in real time in text chat or voice can be detected**. The prior notes' "Who is behind the human?" proposal still stands, and a hackathon demo can produce pilot data.
- **"AI accents" (Jakesch) and "open use is acceptable" (Purcell) point to a disclosure-first design**: make AI help visible to the recipient instead of trying to detect it. This is cheap, cooperative and works for people who legitimately need AI.

### Gaps
- Press reports of a handwriting and blue-book revival, and of typewriter assignments, could not be verified (search unavailable; paywalls).
- No accuracy data was found for detecting earpieces or AI copilots in interviews.
- Turnitin's process-tracking product (Clarity) was not verified.
- The full text of the 2026 *Telematics and Informatics* "Cyrano effect" paper was not read (cited only through Wikipedia).

---

## 4. What is the state of AI voice detection on phone calls in 2026?

### Takeaway
**Mainstream phone features screen *callers* and *scam patterns*, not synthetic voices.**
- Google's on-device Scam Detection (Gemini Nano) watches conversation patterns and makes no claim to detect AI voices.
- Google Call Screen, Apple's iOS 26 Call Screening and Truecaller put an *AI* in front of the human.

**Synthetic-voice detection is sold B2B with vendor-only accuracy claims**: Hiya claims real-time detection during live calls with deployment through operators and OEMs; Pindrop serves contact centres and meetings; Resemble sells an API. Open-source detectors such as AASIST score under 1% error on their own benchmark but about 43% in the wild. Hiya reports that 1 in 3 consumers have received deepfake calls.

The twist for the theme: **AI is now routinely in the loop on calls as the *defender*** (Call Screen, Truecaller's cloned-voice assistant, O2's "Daisy" scam-baiter). So "no AI in the conversation" is no longer the default even for honest calls.

### Cited Findings

**Threat level**
- Hiya State of the Call 2026 (12,000+ consumers, 6 countries): **"1 in 3 get deepfake calls"**, average losses over $800, and **86% of unknown calls go unanswered**. — [Hiya](https://hiya.com/state-of-the-call)
- Voice clones (prior notes): listeners mistook a clone's identity for the real speaker 80% of the time, and a three-second clip gives an 85% voice match. — [Barrington et al.](https://arxiv.org/html/2410.03791v2); [Fortune](https://fortune.com/2026/10/24/ai-voice-cloning-scam-fake-kidnapping-safe-word/)
- AI-voiced robocalls:
  - More than 20,000 New Hampshire voters got an AI "Biden" robocall in 2024, and the FCC banned AI-faked voices in robocalls in February 2024.
  - Carrier Lingo Telecom agreed to a $1M FCC settlement (Aug 2024). The consultant behind the calls was acquitted by a jury in June 2025.
  - Detectors trained mainly on English perform worse on non-English audio.
  — [Wikipedia: Audio deepfake](https://en.wikipedia.org/wiki/Audio_deepfake)

**Platform features (screening, not synthetic-voice detection)**
- **Google Scam Detection** (4 Mar 2025):
  - Calls are analysed "with Gemini Nano... on Pixel 9 devices" and fully on-device; it is off by default for calls, never runs on calls with contacts, and plays a beep.
  - It targets conversational scam patterns. **The post does not claim to detect AI-generated voices.**
  - Availability was English-speaking Pixel 9+ users in the US at the time.
  — [Google blog](https://blog.google/security/new-ai-powered-scam-detection-features/)
- **Google Call Screen**:
  - "Your Call Assist answers the call and asks who's calling and why", showing a live transcript.
  - Automatic screening is available in AU, CA, IE, UK and US; manual screening also in FR, DE, IN, IT, JP and ES.
  - "Call Screen works on your device," and AI replies are generated on-device. The help page already references Pixel 11.
  — [Google Support](https://support.google.com/phoneapp/answer/9118387)
- **Apple iOS 26** (9 Jun 2025): Call Screening "builds on Live Voicemail" to gather information from unknown callers. Messages from unknown senders "remain silenced until a user accepts them". — [Apple Newsroom](https://www.apple.com/newsroom/2025/06/apple-elevates-the-iphone-experience-with-ios-26/)
- **Truecaller and Microsoft** (May 2024):
  - Truecaller's AI Assistant can answer calls in **a digital copy of the user's own voice** (Azure Personal Voice, created after a consented script recording).
  - The greeting is restricted to make clear callers hear a "digital" version, and Azure watermarks the output "to let a detector tool identify synthetic audio".
  — [TechCrunch](https://techcrunch.com/2024/05/22/truecaller-partners-with-microsoft-to-let-its-ai-respond-to-calls-in-your-own-voice/)
- **Truecaller family protection** (Mar 2026):
  - An admin protects up to five people and can **remotely hang up** suspected scam calls (Android).
  - Planned AI features would auto-disconnect calls on scam phrases such as "digital arrest". The article does not mention deepfake-voice detection.
  - Truecaller reported 500M monthly users (31 Mar 2026 headline).
  — [TechCrunch](https://techcrunch.com/2026/03/12/truecallers-now-lets-you-hang-up-on-scammers-on-behalf-of-your-family/); [TechCrunch tag listing](https://techcrunch.com/tag/truecaller/)
- **O2 "Daisy"** (14 Nov 2024):
  - An AI "granny" that answers scam calls and keeps fraudsters talking for up to about 40 minutes.
  - Architecture: speech-to-text, then a custom LLM persona, then custom text-to-speech, in real time. It was trained with scam-baiter Jim Browning.
  - O2 calls it "completely indistinguishable from a real person".
  — [Virgin Media O2](https://news.virginmediao2.co.uk/o2-unveils-daisy-the-ai-granny-wasting-scammers-time/)

**Synthetic-voice detectors (vendor claims)**
- **Hiya AI Voice Detection**:
  - Claims to "identify synthetic, deepfake, or AI-generated voices during live phone calls", with "Over 99% accuracy vs. the most complex 'In-the-wild' datasets", in "fractions of a second", independent of language and channel.
  - Ships in Hiya-powered apps and "can also be deployed at the network level by mobile operators and device manufacturers". A linked press release title refers to Hiya's acquisition of Loccus AI.
  — [Hiya AI Voice Detection](https://hiya.com/products/protect/ai-voice-detection)
- **Hiya's reach**:
  - It claims 28B+ calls analysed a month, 550M subscribers, 40+ countries and 21+ operator and OEM partners.
  - Logos shown "Embedded By": Deutsche Telekom, Vodafone, Telefónica, Samsung, OPPO, Vivo.
  - The operator page lists "AI voice and live scam detection" but does not say which operators deploy which feature.
  — [Hiya](https://www.hiya.com/); [Hiya operators](https://hiya.com/solutions/operators)
- **Hiya's free Chrome extension** checks voices in web audio and video (it does not cover phone calls) and publishes no accuracy metrics. — [Hiya Deepfake Voice Detector](https://www.hiya.com/products/deepfake-voice-detector)
- **Pindrop Pulse**:
  - Products for contact centres ("synthetic speech in phone interactions") and for Teams, Zoom and Webex.
  - Claims: 81 of 84 samples in an NPR test, 99% on known deepfake engines, over 90% on unseen ones, under 1% false positives.
  — [Pindrop](https://www.pindrop.com/products/pindrop-pulse/)
- **Resemble Detect**: claims "up to 99.5% accuracy", works inside Zoom, Teams, Meet, Webex "and phone systems", and "catches fakes in under a few seconds" through an API (on-prem available). — [Resemble](https://www.resemble.ai/detect/)

**Open-source detectors and benchmarks**
- **AASIST**:
  - 0.83% EER on ASVspoof 2019 LA. The light version, AASIST-L, has 85,306 parameters and 0.99% EER.
  - MIT licence, pretrained weights available.
  — [GitHub clovaai/aasist](https://github.com/clovaai/aasist)
- **AASIST in the wild** (prior notes): the same checkpoint scores 12.35% EER on ASVspoof 2021 LA, 17.04% on 2021 DF and **43.01% on In-the-Wild**. — [HF benchmark](https://huggingface.co/SpeechAntiSpoofingBenchmarks/AASIST)
- **In-browser detector** (prior notes): a wav2vec2 detector running in the browser reports 8.4% out-of-domain EER. — [arXiv 2606.30780](https://arxiv.org/abs/2606.30780)
- **ASVspoof 5**: the latest challenge cycle ran 2023–2024, with a workshop at Interspeech 2024. — [asvspoof.org](https://www.asvspoof.org/)

**Disclosure law relevant to calls and chats** (prior notes unless marked)
- **EU AI Act Art. 50(1)**: systems that interact with people must inform them they are dealing with AI. This chatbot-disclosure duty was not delayed by the Digital Omnibus. — [AI Act Art. 50](https://artificialintelligenceact.eu/article/50/); [CMS](https://cms.law/en/gbr/publication/digital-omnibus-on-ai-adjusted-timelines-and-transitional-provisions-explained)
- **California SB 243** (in force 1 Jan 2026): companion chatbots must disclose AI status when a reasonable person could be misled. Customer-service bots are excluded. — [RecordingLaw](https://www.recordinglaw.com/us-laws/ai-laws/california-ai-laws/)
- **Utah AI Policy Act**: AI use must be disclosed on request, and proactively in high-risk regulated interactions. — [Taft](https://www.taftlaw.com/news-events/law-bulletins/the-big-long-list-of-u-s-ai-laws-2/)
- **GDPR Art. 22** (fetched this session): the "right not to be subject to a decision based solely on automated processing" and "the right to obtain human intervention on the part of the controller". This is the closest EU anchor for a "right to a human". — [gdpr-info.eu](https://gdpr-info.eu/art-22-gdpr/)

### Inferences
- **For a hackathon "AI-voice flag" device, detection alone is not credible.** Open models collapse in the wild, vendor claims are unaudited, and a human-driven voice converter has a real human underneath. The defensible design pairs a detector score with **a live challenge** (closed-loop latency, interruption, an out-of-band code) and with **out-of-band verification**, which is what the FBI and FTC already advise (call back, safe word; prior notes).
- **Romanian is a real local angle.** Detection degrades on non-English audio, and no Romanian-language deepfake-call product or carrier deployment was found. A team could record a small consented Romanian clone/real set to show the gap.
- **Cascaded voice bots have a turn-taking signature.** Daisy is speech-to-text, then LLM, then text-to-speech, so pipelines like it add latency between the end of the caller's speech and the reply. A challenge that measures how fast the other side handles a barge-in is a plausible *temporal* test. This is our inference and unmeasured, and full-duplex speech models may erase it.
- **"Protect people from unknowingly talking to AI" now cuts both ways.** Callers may unknowingly talk to Call Screen, a Truecaller voice twin or Daisy. A fair 2080 design labels *both* directions: "you are talking to an AI on behalf of X" and "a verified human is on the line".

### Gaps
- Truecaller's "AI Call Scanner" (reportedly 2024), Honor's on-device deepfake detection, McAfee's Deepfake Detector (the page timed out) and Korean carrier products could not be verified. Do not cite them without checking.
- No Romanian operator (Orange, Vodafone RO, DIGI, Telekom RO) deepfake-call feature or statistic was found.
- No independent benchmark of Hiya, Pindrop or Resemble on real phone-network audio (narrowband codecs) was found.
- The FCC declaratory ruling PDF could not be parsed. The February 2024 ban is cited through Wikipedia.

---

## 5. Which concrete hackathon ideas (favouring hardware) follow from this?

### Takeaway
The richest unbuilt space is **"AI-free channels anchored in bodies and places"**. Concretely, that means a room, handshake or ceremony that issues keys only to bodies present; an input device that witnesses a human hand; and call and room devices that label AI in the loop. Each idea below pairs a cheap build with a live AI attack and an honest weakness, because the prior research found that judges reward an honest erosion story. The most coherent hardware story combines ideas 1, 2 and 4 as **"Om lângă om" (Human beside human)**: proof that bodies met, then an offline channel that only those bodies can use. Ideas 8 and 11 have the clearest real-world impact.

### Cited Findings (evidence the ideas rest on)
- "A person can only be in one place at one time" (Encointer's Sybil premise). — [Encointer](https://encointer.org/)
- Tap-to-sign NFC cards plus ZK proofs that "I met N people from this list" already work at events. — [Jubmoji.quest](https://github.com/cursive-team/jubmoji.quest); [Arx](https://arx.org/)
- Sensor correlation can match "which two phones felt the same physical bump". — [Bump](https://en.wikipedia.org/wiki/Bump_(application))
- Offline mesh chat is demanded in shutdowns (bitchat: about 50,000 Nepal downloads in one day) but shipped with impersonation bugs. — [Wikipedia: Bitchat](https://en.wikipedia.org/wiki/Bitchat)
- Keystroke timing proves a hand, not authorship. — [Condrey](https://arxiv.org/abs/2601.17280)
- Physiological hand tremor sits in a 5–12 Hz band (prior notes). — [PMC9547012](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9547012/)
- Two people can co-move in sync to under 40 ms in the mirror game (prior notes). — [PNAS 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3248496)
- AI wearables advertise detectable BLE manufacturer IDs. — [Nearby Glasses](https://github.com/yjeanrenaud/yj_nearbyglasses)
- ESP32 + ATECC608 can sign sensor data (prior notes). — [ESP-IDF example](https://components.espressif.com/components/espressif/esp-cryptoauthlib/examples/atecc608_ecdsa)
- Open voice detectors are small (AASIST-L, 85k parameters) but fragile in the wild. — [AASIST](https://github.com/clovaai/aasist); [HF benchmark](https://huggingface.co/SpeechAntiSpoofingBenchmarks/AASIST)
- Disclosure law: AI Act Art. 50(1) and SB 243; GDPR Art. 22 human intervention. — [Art. 50](https://artificialintelligenceact.eu/article/50/); [GDPR Art. 22](https://gdpr-info.eu/art-22-gdpr/)
- Two-thirds of Americans want no AI in matchmaking, and 76% want to know what is AI-made. — [Pew](https://www.pewresearch.org/science/2025/09/17/how-americans-view-ai-and-its-impact-on-people-and-society/)
- AI-accent marking is proposed in the literature, and open AI use is judged more acceptable than secret use. — [Jakesch](https://arxiv.org/abs/2206.07271); [Purcell](https://arxiv.org/abs/2305.01670)

### Inferences: 18 concrete ideas

Build times assume a 24-hour hackathon and 3–4 people. Hardware prices for ESP32, ATECC608 and the sensors are in the prior hardware notes. NFC module and LoRa board prices were **not verified this session**. Technical feasibility statements are our engineering judgement, not cited facts. "Overlap" flags ideas that extend something in the earlier reports.

**Group A: co-presence (bodies in one place)**

**1. "Camera Umană" (The Human Room): a room token that issues session keys only to people physically present.**
- *What:* An ESP32 box at the door with an NFC module and a small screen. A phone joins the room's chat by tapping the box and typing the 4-digit code shown on its screen, an in-person comparison like Apple's Contact Key Verification. The box rotates a session key every few minutes, and staying in the chat requires re-tapping. Every message is signed with the current session key, so the wall reads "everyone here tapped in within the last 10 minutes".
- *How it resists AI:* An online agent has no body to tap and cannot see the code.
- *Honest weakness:* A present human can paste or relay LLM text (humanness ≠ agency). An accomplice in the room can relay NFC and the code. Phones can be lent.
- *Hardware/software:* ESP32 + NFC module + OLED, optional ATECC608 to sign the session keys; WebSocket server; browser client (Web NFC on Android Chrome assumed, not verified this session).
- *Build:* 10–14 h.
- *Stage demo:* The audience taps in and posts to a live wall. A browser agent opens the URL and gets "no tap, no seat". Then a teammate in the room pastes ChatGPT text, and the wall shows a "pasted 280 chars" flag: the honest weakness, mitigated by idea 8.
- *Prior art to cite:* Encointer, key-signing parties, Jubmoji.

**2. "Strângere de mână" (Handshake proof): two wristbands prove two bodies touched.**
- *What:* ESP32-C3 wristbands with IMUs. A handshake or high-five creates matching acceleration spikes, and the bands exchange signed (nonce, trace hash, timestamp) over BLE. A verifier checks cross-correlation and a time offset of a few milliseconds, as Bump did with "the same physical bump". The output is a co-signed "met in person" credential in both phones' contact books.
- *How it resists AI:* It needs two physical sensors in contact at the same instant. A remote agent cannot produce a matching trace.
- *Honest weakness:* One person holding both bands, or the bands knocked together, proves that the bands met, not that two humans did. Add a PPG sensor per band and require two independent pulses (overlap: the prior Heart-to-Heart design). Robot hands are the 2080 attack.
- *Build:* 14–20 h.
- *Stage demo:* Two judges high-five and both phones show "Met: Ana ↔ Mihai, 14:03:22, Δt 3 ms". A teammate then knocks both bands together alone and gets "single pulse source". A variant uses a clapping game on piezo pads for drama (prior mirror-game evidence).

**3. "Agenda IRL" (Met-in-person contact graph).**
- *What:* A messenger in which a contact can only be added by an in-person tap (an Arx-style signing card or phone-to-phone). Each contact edge stores a signed "met at place/time" record that decays unless renewed in person. Strangers' messages carry "0 in-person links", and friends-of-friends show "met by 3 people you met". A ZK proof (Semaphore or Zupass style) can show "met ≥ N verified people" without revealing who.
- *How it resists AI:* Each in-person edge costs human time, which AI personas cannot cheaply accumulate.
- *Honest weakness:* An account can be taken over after the meeting, a real person can later hand the chat to an LLM (chatfishing), and colluding humans can vouch for bots (prior notes: authentication farms, [Adler et al.](https://arxiv.org/abs/2408.07892)).
- *Build:* 12–16 h.
- *Stage demo:* Judges receive cards and tap each other. A perfectly charming LLM persona then DMs a judge and is labelled "never met anyone you know".
- *Dating angle:* "met IRL before the second date".

**4. "Plasă Umană" (Human Mesh): offline mesh chat that only ceremony-verified humans can join.**
- *What:* 3–5 LoRa boards running Meshtastic, or phones on a BLE mesh. Member keys are issued only at an in-person tap or ceremony (ideas 1 or 5). Messages hop without internet, each is signed, and the UI shows the hop path.
- *How it resists AI:* There is no internet path for cloud agents, and nobody without a member key can post.
- *Honest weakness:* Phones can run local LLMs offline, keys can be stolen, and implementation bugs bite (bitchat's impersonation flaw); sustainability too (Briar's maintenance mode).
- *Hardware/software:* LoRa dev boards (ESP32 + SX1262) with Meshtastic firmware and API, plus a signing layer.
- *Build:* 10–16 h.
- *Stage demo:* "Bucharest blackout, 2080": venue Wi-Fi off, messages hop across the hall, and an internet-connected LLM bot has nowhere to post.

**5. "Ceremonia" (Pseudonym party in a box).**
- *What:* 3–4 ESP32+NFC stations around the venue. At a random time, the server assigns each registered participant to a random station. Within a 3-minute window, everyone at a station taps in and taps each other (Encointer-style mutual attestation), and each body gets one pseudonymous token usable as a one-person-one-vote nullifier.
- *How it resists AI:* Sybil personas need bodies at different stations at the same moment.
- *Honest weakness:* Colluding humans, the majority-honest assumption, excluding people who cannot attend ([Ford critique](https://arxiv.org/pdf/2011.02412)), bodies for hire, and the retention collapse Idena suffered.
- *Build:* 14–20 h.
- *Stage demo:* 12 volunteers at 3 stations. A teammate runs between stations to claim two identities, and the overlapping-window check rejects the second claim.

**6. "Bilet de om + Agora" (Human ticket and humans-only deliberation wall).**
- *What:* At check-in, a human volunteer activates each attendee's NFC wristband (Arx wristband form factor). The event's online poll and forum accept a post or vote only with a fresh wristband signature and a ZK membership proof (Zupass/Jubmoji pattern), then cluster opinions Polis-style.
- *How it resists AI:* Bot farms cannot vote without wristbands.
- *Honest weakness:* Wristbands can be lent or sold (verified World IDs sold for about $30, [The Block](https://www.theblock.co/post/231433/worldcoin-iris-black-market)), and humans can write AI-generated statements (pair with idea 17).
- *Build:* 10–14 h.
- *Stage demo:* The audience votes on "Should HackItAll 2027 ban AI?". A script fires 500 API votes and none are accepted.
- *Overlap:* the physical-wristband version of the prior "one human, one seat" idea.

**Group B: a witness for the human hand (authorship)**

**7. "Pix semnat" (Signing pen).**
- *What:* A pen-shaped enclosure with ESP32-S3, IMU and ATECC608 that records pen motion at about 100–200 Hz while the user writes on paper, then signs hash(trace, nonce, time). A verifier app photographs the page and checks duration, stroke count and the presence of tremor-band energy (5–12 Hz).
- *How it resists AI:* AI text must pass through a living hand, and a pen plotter's motion lacks physiological tremor.
- *Honest weakness:* A human copying AI text by hand passes. This is Condrey's copy-type attack, so the certificate says "hand", not "author". The trace can be synthesised if the key leaks.
- *Build:* 16–24 h.
- *Stage demo:* A teammate writes "Sunt om" and gets a certificate. A judge then copies a printed ChatGPT paragraph and passes "hand" while the UI shows "authorship: unknown", which tells the honest story. Optionally a pen plotter attempts it and fails the tremor test.
- *Prior art:* none found (see Gaps in section 2).

**8. "Tastatura martor" (Witness keyboard).**
- *What:* A USB passthrough dongle (RP2040 or ESP32-S3 as USB host plus device, assumed feasible, not verified) between keyboard and laptop. It hash-chains and signs every keystroke. An editor plug-in exports the final text, and the verifier replays the signed log to check that the replay equals the document (no paste, no injected text). It also scores composition against transcription features: revisions, and pauses at word and sentence boundaries.
- *How it resists AI:* Software autotypers and pastes never pass through the dongle. This is the hardware "binding of process to content" that Condrey calls for.
- *Honest weakness:* A human retyping AI output passes the "typed" check. Composition-versus-transcription is only statistical (Cohen's d = 1.28 in Condrey; 52–86% in Kundu). A HID injector placed *between* keyboard and dongle is a physical attack.
- *Build:* 16–24 h. Risk: USB host firmware; fallback is a signed in-browser editor.
- *Stage demo:* Three essays. Written live: passes. Pasted from ChatGPT: "312 chars with zero keystrokes". Retyped AI text: "typed by hand, composition likelihood: low". This beats software-only tools (Grammarly Authorship, GPTZero) because the record comes from hardware the writer does not control.

**9. "Martor de atelier" (Studio witness): a signed process timelapse for human-made art or music.**
- *What:* A Raspberry Pi and camera over a drawing desk (or a mic in a rehearsal room) that captures a timelapse with hand-in-frame detection, signs per-frame hashes into a C2PA manifest, and issues a "Făcut de om" badge that a platform could verify.
- *How it resists AI:* A finished AI image cannot appear without 40 minutes of a hand drawing it.
- *Honest weakness:* Tracing a projected AI image by hand, staged footage, key extraction.
- *Build:* 12–18 h.
- *Stage demo:* An artist teammate sketches during the hackathon and the badge verifies. An uploaded AI image gets "no process".
- *Context:* Cara relies on Hive, diVine on ProofMode, and Bandcamp on reports. This is the hardware version of the prior "Făcut de Om ledger" idea.

**Group C: calls and voice**

**10. "Ecoul" (Echo): a phone stand or dongle that flags AI voices and starts a live challenge.**
- *What:* A clip-on stand with ESP32-S3, MEMS mic and LED ring that listens to speakerphone audio and streams it to a phone or laptop running AASIST-L or a wav2vec2 detector. Green or amber triggers a prompted live challenge: "ask them to repeat the word I'm showing you, backwards, now", or a family code from the prior safe-word idea.
- *How it resists AI:* Detector artefacts plus closed-loop timing.
- *Honest weakness:* In-the-wild error around 43% for AASIST; a human-driven voice converter passes; speakerphone and narrowband audio; Romanian-language degradation.
- *Build:* 12–16 h.
- *Stage demo:* With consent, a teammate's voice clone calls, then the real teammate calls, and the LED and challenge outcome show live. Show one miss on purpose.

**11. "Om la capăt" (Human on the line): attestation that a human agent is on the call.**
- *What:* A desk unit for human call-centre agents (ESP32 + secure element + presence button, optionally the prior pulse clip). When the agent answers, it sends the caller's app a signed "human agent present, desk 3, 14:02" token, or reads out a one-time code the app verifies. AI agents must instead self-declare ("Sunt un asistent AI", per Art. 50(1)), and the caller's app shows "Om verificat" or "AI declarat".
- *How it resists AI:* An AI voice agent cannot produce a fresh hardware-signed token from a staffed desk.
- *Honest weakness:* A human agent reading AI scripts is still "human"; a colluding operator can relay tokens; it needs the institution's cooperation.
- *Build:* 12–16 h.
- *Stage demo:* A "bank call" with a human volunteer, then with a voice agent. The badge flips, and the agent is forced to disclose.
- *Impact:* Maps onto GDPR Art. 22 human intervention and SB 243. Romanian banks were the targets of deepfake-ad scams (prior notes).

**12. "Paznicul apelului" (Call gatekeeper): an AI-disclosure and turn-taking challenge for unknown callers.**
- *What:* A Call Screen-like answering service that asks "Ești om sau AI?" and runs a barge-in challenge ("count to ten; when I say a colour, repeat it immediately"), measuring response latency and overlap handling. Honest AIs disclose; dishonest cascaded bots show pipeline latency.
- *How it resists AI:* The temporal closed loop.
- *Honest weakness:* Full-duplex speech models may close the gap; it penalises people with speech or cognitive disabilities and the elderly; and it is itself an AI screening humans, an irony worth naming on stage.
- *Hardware/software:* Phone + SIP/Twilio + Whisper + timing logic (software-leaning).
- *Build:* 10–14 h.
- *Stage demo:* A teammate and a Daisy-style cascaded bot call in, and the latency histograms appear side by side.

**Group D: AI-free zones and devices**

**13. "Liniște AI" (AI-quiet beacon).**
- *What:* An ESP32 beacon that (a) scans BLE adverts for AI wearables using the Nearby Glasses company IDs (Meta, Luxottica, Snap) and shows a room status such as "AI-ears present: 1", and (b) broadcasts an "AI-free zone" advert that a companion keyboard or app can honour by disabling AI suggestions and labelling messages composed in the zone.
- *How it resists AI:* It catches advertising wearables and nudges cooperative devices.
- *Honest weakness:* False positives (VR headsets), devices with Bluetooth off, phones running local AI (undetectable), legal and harassment risk (the project's own warning), and people who use smart glasses as assistive technology.
- *Build:* 6–10 h.
- *Stage demo:* A phone app advertises Meta's manufacturer ID and the beacon turns red.

**14. "Masa fără AI" (AI-free exam or interview desk).**
- *What:* A desk kit with a phone dock box (Brick/Yondr-style; NFC or weight sensor confirms the phone is inside), the BLE sweep from idea 13, and a signed log such as "14:00–15:30: phone docked, no AI wearables advertising", attached to an oral or handwritten "lane 1" assessment.
- *How it resists AI:* It removes the easy channels and makes breaking the protocol visible.
- *Honest weakness:* Non-advertising earpieces, a second phone, human accomplices, memorised AI content.
- *Build:* 10–14 h.
- *Stage demo:* A candidate lifts the phone mid-interview and the attestation breaks live. Emulated smart glasses are flagged.

**15. "Cutia poștală 2080" (Family mailbox): a closed analog channel between generations.**
- *What:* Two paired boxes (ESP32 + thermal printer + physical keypad or pen pad), paired in person by tapping them together. Messages can only originate from a box and are printed at the other end. When a call claims "it's me, I'm in trouble", grandma presses VERIFY, the box prints a challenge, and only the real grandchild's box can answer. This is an out-of-band call-back as the FTC advises. — [FTC](https://consumer.ftc.gov/scams/family-emergency-scams)
- *How it resists AI:* A voice clone cannot inject into a paired, closed channel.
- *Honest weakness:* It proves a channel and identity, not humanness; device theft; the sender can still copy AI text.
- *Build:* 12–16 h.
- *Stage demo:* A voice-clone "nepot" (grandchild) call, the printed challenge, and the real box answering.
- *Precedent:* Tin Can's "approved contacts only". *Overlap:* the hardware version of the prior safe-word idea.

**16. "Sigiliu" (Seal): NFC-sealed handwritten letters and sneakernet.**
- *What:* A signing NFC sticker (Arx-style) fixed to a handwritten letter or a USB stick. The courier taps at handover, and the recipient taps to see "handed over in person by X at place Y; content hash Z".
- *How it resists AI:* Physical delivery proves a human courier, and there is no network path to forge in transit.
- *Honest weakness:* The content may be AI-written and then handwritten; non-secure tags can be cloned.
- *Build:* 6–8 h.
- *Stage demo:* Hand a sealed note to a judge, who taps and reads its provenance. Good as an add-on to ideas 3 or 15.

**Group E: software-leaning complements**

**17. "Accent AI" (AI-accent keyboard): make AI help visible instead of detecting it.**
- *What:* An Android keyboard or browser extension that renders every AI-suggested or AI-rewritten span with a persistent marker that survives copy-paste (an underline plus a zero-width tag). The recipient's client shows "37% AI-suggested". It implements Jakesch's "AI accents" and rests on Purcell's finding that open use is judged more acceptable than secret use.
- *How it resists AI:* It does not; it serves cooperative transparency.
- *Honest weakness:* Markers can be stripped and other tools used; it works only for honest users, including those who legitimately need AI (compare Wikipedia's translation and copyedit exceptions).
- *Build:* 8–12 h.
- *Stage demo:* Compose a dating message with AI help, and the match sees the accent.

**18. "Cine vorbește?" (Who's really talking?): detect a human relaying AI in a live chat or interview.**
- *What:* Measures the response-latency distribution, gaze-away events (MediaPipe) and the effect of interruption challenges, adding the BLE sweep from idea 13 and a 60-second pen-and-paper round.
- *How it resists AI:* Time pressure and physical prompts.
- *Honest weakness:* False positives for non-native speakers and neurodivergent people; practised users. No validated study exists, so present it as pilot data.
- *Build:* 12–16 h.
- *Overlap:* extends the prior "Interview 2080" idea and the "Who is behind the human?" paper idea.

**Quick comparison (our judgement, 1–5 against the jury rubric)**

| # | Idea | Proto | Theme/UX | Orig | Impact | Pitch | Total | Hardware intensity |
|---|---|---|---|---|---|---|---|---|
| 1+2+4 | "Om lângă om" combo (room token + handshake + human mesh) | 4 | 5 | 4 | 4 | 5 | **22** | Medium |
| 8 | Witness keyboard | 3 | 5 | 5 | 5 | 4 | **22** | Medium-high |
| 11 | Om la capăt (human on the line) | 4 | 4 | 5 | 5 | 4 | **22** | Low-medium |
| 2 | Handshake proof (alone) | 4 | 4 | 4 | 3 | 5 | 20 | Medium |
| 5 | Ceremonia | 4 | 4 | 4 | 4 | 4 | 20 | Medium |
| 7 | Signing pen | 3 | 5 | 5 | 3 | 4 | 20 | High |
| 10 | Ecoul AI-voice dongle | 4 | 4 | 3 | 4 | 5 | 20 | Low-medium |
| 15 | Family mailbox | 4 | 3 | 4 | 4 | 4 | 19 | Medium |
| 13+14 | AI-quiet beacon + exam desk | 4 | 4 | 4 | 4 | 3 | 19 | Low |
| 6 | Human ticket + Agora | 4 | 4 | 3 | 4 | 4 | 19 | Low |
| 3 | Agenda IRL | 4 | 4 | 3 | 4 | 3 | 18 | Low |
| 9 | Studio witness | 4 | 3 | 3 | 4 | 3 | 17 | Medium |
| 12 | Call gatekeeper | 4 | 4 | 3 | 3 | 3 | 17 | None |
| 17 | AI-accent keyboard | 4 | 3 | 4 | 4 | 2 | 17 | None |
| 16 | NFC seal | 5 | 2 | 3 | 2 | 3 | 15 | Low |
| 18 | Who's really talking? | 3 | 4 | 2 | 3 | 3 | 15 | Low |

- **Theme fit warning.** The brief rewards *testing* the human/AI boundary. An "AI-free" build scores well only if a real AI tries to get in on stage and the team shows where it fails *and* where it succeeds (the relay or copy-type attack). Each demo above includes that beat.
- **Framing that unifies all of them:** "In 2080 you can't prove a mind is unassisted; you can prove a *body*, a *place* and a *moment*, and make AI help *visible*."

### Gaps
- No BOM prices were verified this session for NFC modules (PN532/NTAG), LoRa boards or USB-host-capable microcontrollers; check Romanian shops (Optimus Digital, Sigmanortec) before committing.
- Web NFC browser support, RP2040 USB-host passthrough feasibility and on-microcontroller AASIST-L inference are engineering assumptions, not verified facts.
- Novelty against Devpost and Hackster for ideas 2, 7, 8, 11 and 13 was not checked (search unavailable). The prior Devpost scrape (`devpost_projects_raw.json`) should be grepped for "handshake", "keyboard", "pen", "NFC", "mesh".

---

## 6. Is "AI-free" desirable? Social and ethical debate, accessibility, and what experts and communities say

### Takeaway
The public wants to *know* when AI is involved more than it wants AI *banned*:
- 76% of Americans want to be able to tell AI-made content from human-made.
- About 60% want more control over AI in their lives.
- AI-MC studies find that *secret* AI use, not AI use as such, damages trust.

Total bans carry real costs. Detectors and bans fall hardest on disabled students and English learners, broad disclosure rules can burden people who rely on assistive tools, and physical "human-only" ceremonies exclude people who cannot attend. Communities that draw lines successfully carve out exceptions: Wikipedia allows translation and copyediting, and Sydney's model splits secure assessment from open assessment. Physical anti-AI tooling can slide into surveillance or harassment of wearers. The defensible 2080 position is **"AI-disclosed and human-attested", not "AI-free"**, with opt-in AI-free zones that offer accessible alternatives.

### Cited Findings
**Demand for knowing, and for human-only domains**
- Pew (June 2025, n = 5,023):
  - 76% want to be able to tell AI-made from human-made content, and 53% are not confident they can.
  - About 60% want more control over AI in their lives.
  - About two-thirds want no AI role in matchmaking.
  - 50% think AI will worsen people's ability to form meaningful relationships.
  — [Pew](https://www.pewresearch.org/science/2025/09/17/how-americans-view-ai-and-its-impact-on-people-and-society/)
- People value a response *because* a human gave it (Rubin et al.; prior notes): identical text was rated more empathic when labelled human, and some would wait days for a human reply. — [EurekAlert](https://www.eurekalert.org/news-releases/1088883)
- A 2026 preprint found limited evidence for a general bias against AI-labelled content (prior notes; only a summary was read). — [arXiv 2602.17293](https://www.arxiv.org/pdf/2602.17293)
- Suspected AI help lowers how partners are rated, while the help itself raised ratings. — [Hohenstein et al.](https://arxiv.org/abs/2102.05756)
- Secret use is judged worse than open use. — [Purcell et al.](https://arxiv.org/abs/2305.01670)
- Recipients of undisclosed AI courtship feel deceived (the "Cyrano effect"), and critics call it "false advertising" that can "distort expectations and undermine trust when people meet offline". — [Wikipedia: Chatfishing](https://en.wikipedia.org/wiki/Chatfishing)

**Accessibility and fairness costs of AI bans and detection**
- Hancock, Naaman & Levy warn that broad AI-disclosure rules could affect anonymous speech and **people who rely on accessibility tools**, and they note that auto-correct needs no disclosure. — [JCMC](https://academic.oup.com/jcmc/article/25/1/89/5714020)
- CDT found that students with disabilities and English learners are at particular risk of AI-related discipline, that most teachers use detectors despite evidence that they do not work, and that AI bans correlate with more distrust. — [CDT](https://cdt.org/insights/report-up-in-the-air-educators-juggling-the-potential-of-generative-ai-with-detection-discipline-and-distrust/)
- Detectors flagged 61% of non-native English (TOEFL) essays as AI (prior notes). — [Liang et al.](https://arxiv.org/abs/2304.02819)
- WCAG 2.2 SC 3.3.8 forbids cognitive-function tests in authentication without an alternative (prior notes). — [W3C](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html)
- Pseudonym-party ceremonies exclude people "physically or legally unable to attend" (prior notes). — [arXiv 2011.02412](https://arxiv.org/pdf/2011.02412)

**How communities draw the line**
- Wikipedia (March 2026) bans LLM-generated or LLM-rewritten article content but allows translation and basic copyediting. — [Wikipedia](https://en.wikipedia.org/wiki/Wikipedia:WikiProject_AI_Cleanup)
- The University of Sydney says there is no "viable middle ground": secure lane-1 tasks, plus an open lane 2 that assumes AI is used and is weighted more. — [Sydney](https://educational-innovation.sydney.edu.au/teaching@sydney/what-to-do-about-assessments-if-we-cant-out-design-or-out-run-ai/)
- Procreate rejects generative AI on moral grounds ("a moral threat", "Built on a foundation of theft") while still calling machine learning "a compelling technology with a lot of merit". — [Procreate](https://procreate.com/ai)
- Cara and diVine keep AI out by using AI detectors (Hive, ProofMode). — [Cara](https://en.wikipedia.org/wiki/Cara_(app)); [diVine](https://en.wikipedia.org/wiki/DiVine)

**When AI passing as human is celebrated, and the surveillance risk**
- O2 markets Daisy as "completely indistinguishable from a real person" and deploys it against scammers. Deception of bad actors is presented as a public good. — [Virgin Media O2](https://news.virginmediao2.co.uk/o2-unveils-daisy-the-ai-granny-wasting-scammers-time/)
- Truecaller's assistant answers in a clone of the user's own voice, with a restricted greeting and an Azure watermark as safeguards. — [TechCrunch](https://techcrunch.com/2024/05/22/truecaller-partners-with-microsoft-to-let-its-ai-respond-to-calls-in-your-own-voice/)
- The Nearby Glasses author warns that harassing someone over a suspected device "can be a criminal offence" and that false positives are likely. — [GitHub](https://github.com/yjeanrenaud/yj_nearbyglasses)
- Legal anchors for a "right to a human": GDPR Art. 22 (human intervention in automated decisions) and EU AI Act Art. 50(1) (disclosure of AI interaction). — [GDPR Art. 22](https://gdpr-info.eu/art-22-gdpr/); [AI Act Art. 50](https://artificialintelligenceact.eu/article/50/)
- Expert positions from the main report (Dennett's "counterfeit people", Russell's "absolute right to know", Bengio's humans-only social media "ideally in person", Suleyman's "AI that only ever presents itself as an AI") are already sourced in `Proof of humanity beyond CAPTCHA.md` and are not repeated here.

### Inferences
- **"AI-free" is the wrong product promise; "no *undisclosed* AI" is the right one.** The evidence (Pew, Purcell, Hohenstein, Cyrano effect) says the harm comes from not knowing. That favours ideas 11, 17, 1 and 6, which label AI or attest humans, over ideas that try to detect and punish.
- **Every AI-free build needs an accessibility path.** Examples: a declared-assistance mode in idea 8 ("typed with dictation software" counts as human-originated), an alternative channel for people who cannot attend ceremonies (ideas 5 and 6), and no penalty for slower speech in idea 12. Saying this on stage turns a likely jury objection into a strength.
- **Anti-AI hardware is dual-use.** A wearable sniffer (idea 13) can become a tool to shame or harass, including people who use smart glasses as assistive tech (our inference; not verified this session). Design it to report a room-level count, never to identify a person, and make zones opt-in and signposted.
- **The irony to own on stage:** human-only platforms use AI to stay human (Cara, diVine), and phone users let AI answer for them (Call Screen, Truecaller, Daisy). A 2080 pitch can argue that the boundary is not *AI vs no AI* but *who knows that AI is present*.

### Gaps
- No primary statements were found this session from disability organisations specifically about "AI-free" spaces or AI-glasses detectors. That is an important missing voice: check disability-advocacy sources before the pitch.
- No Romanian or EU survey on attitudes to AI-free spaces or human-only platforms was found.
- Spain's reported customer-service law guaranteeing a right to be attended by a human, China's draft rules on human-like ("anthropomorphic") interactive AI, and New York's companion-chatbot disclosure law could not be verified without search. Treat them as leads only.
