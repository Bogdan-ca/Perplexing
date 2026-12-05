# Cost, market and business model for a hardware "proof of human presence" device (as of 5 Dec 2026)

Scope: inputs for the HackItAll 2026 pitch slide on cost and business plan. The prior report (`docs/Proof of humanity beyond CAPTCHA.md`) and `hardware_hackathon_sensors.md` already cover sensor physiology, spoofing, retail prototype prices in Romania and the regulatory design rules; they are referenced, not repeated.

Conventions and caveats:
- **FX assumption (not sourced in this session, verify with BNR/ECB before the pitch):** 1 EUR ≈ 1.16 USD ≈ 5.09 RON ≈ 0.87 GBP, so 1 USD ≈ 0.86 EUR. EUR figures converted from USD/GBP are my arithmetic.
- **Bias flags:** [MR] = paid market-research publisher (sells the report; definitions differ, numbers not audited). [V] = vendor or competitor marketing (e.g. Didit writing about rivals). [C] = compliance consultancy selling the service it prices. [T] = token-funded project's own press release.
- Distributor prices are cached snapshots from LCSC/Mouser/DigiKey/findchips listings; they move weekly.
- **The session's web-search budget ran out partway through**, so some items (FCC costs, PCBA quotes, EIC Pathfinder/EIT Jumpstarter/ROSENC deadlines, Gartner/Juniper figures, KYC market size, panel/proctoring price anchors) are listed as gaps rather than researched.

---

## 1. What does the device cost: prototype BOM vs 1k / 10k / 100k units, plus manufacturing and certification?

### Takeaway
The requested device (ESP32-S3 + ATECC608 + MAX30102 + GSR + mmWave radar + enclosure) costs about **350–450 RON (≈ €70–90) in parts as a hackathon prototype**. At **10k units** the estimate is **≈ €33 ex-certification (≈ €36 with CE/RED amortised)**, and a stripped-down finger-only "Pulse Key" without radar comes to about €16–18. Only the core silicon has hard volume prices (ESP32-S3 module ≈ €2.9, ATECC608B ≈ €0.5–0.65, MAX30102 ≈ €4.5–5.6, 24 GHz presence radar ≈ €2.5). The 60 GHz vital-sign radar, PCBA and certification lines are estimates. One-off costs (CE/RED testing €2k–10k+, injection-mould tooling €2.6k–8.6k) dominate unit cost at 1k units and become negligible at 100k.

### Cited Findings
**Core silicon at volume (USD list, cached snapshots)**
- ESP32-S3-WROOM-1-N8R2 module: $3.33 at 650+ on LCSC; N8R8 $3.42 at 650+; N16R8 $3.51 at 650+ and $3.44 at 1,300+; N16 about $3.73 at 650+ and $3.65 at 1,300+. LCSC price breaks are 100+/650+/1,300+, so the 1,000-unit price is an inference from the tiers — [LCSC N8R2](https://www.lcsc.com/product-image/C2913204.html); [LCSC N8R8](https://lcsc.com/product-detail/WiFi-Modules_Espressif-Systems-ESP32-S3-WROOM-1-N8R8_C2913201.html); [LCSC N16R8](https://www.lcsc.com/product-image/C2913202.html); [LCSC N16](https://www.lcsc.com/product-detail/image/ESP32-S3-WROOM-1-N16_C2913199.html)
- ATECC608B secure element: Mouser tier $0.753 at 1,000 and about $0.695 at 9,000 (UDFN-8, findchips snapshot); DigiKey $0.90 at 1 unit and $0.7468 at 3,000; DigiKey SOIC-8 reel $0.7714 at 4,000; LCSC $0.6096 at 1,000+ (SOIC-8) — [findchips ATECC608B-MAHDA-S](https://www.findchips.com/search/ATECC608B-MAHDA-S); [DigiKey ATECC608B-SSHDA-T](https://www.digikey.com/en/products/detail/microchip-technology/ATECC608B-SSHDA-T/13415162); [LCSC ATECC608B-SSHDA-T](https://lcsc.com/datasheet/lcsc_datasheet_2410010304_Microchip-Tech-ATECC608B-SSHDA-T_C1518769.pdf)
- MAX30102 PPG sensor (bare IC): MAX30102EFD+ $17.01 at 1 unit falling to $6.45 at 1,000+ on LCSC; MAX30102EFD+T snapshots range from $8.18 to $13.73 at 1 unit and $11.05 at 100+; findchips shows $5.25–10.50 across distributors. Snapshots conflict, so verify live — [LCSC C7458628](https://www.lcsc.com/product-detail/C7458628.html); [LCSC C6454833](https://www.lcsc.com/product-detail/C6454833.html); [findchips MAX30102EFD+T](https://origin-www.findchips.com/search/MAX30102EFD%2BT)
- 24 GHz presence radar HLK-LD2410-P: about $4.46 at 1 unit and $2.87 at 1,000+ on LCSC (another snapshot $2.73); LD2410B-P $2.81 at 1,000+; an Alibaba supplier quotes $3.00 sample price with MOQ 1,000 for custom logo. Note: the LD2410 detects presence/motion, **not** breathing or heart rate — [LCSC LD2410-P](https://www.lcsc.com/product-detail/C5183133.html); [LCSC LD2410B-P](https://www.lcsc.com/product-detail/C5183132.html); [Alibaba](https://www.alibaba.com/product-detail/Hilink-HLK-LD2410B-24Ghz-Smart-Human_1600960728524.html)
- 60 GHz vital-sign radar: Seeed MR60BHA2 kit (radar module with 3D-printed case + XIAO ESP32C6) is $26.90 retail. No volume tiers are listed, only "Request Custom / Bulk Quote". The page lists only FCC and RoHS certificates, makes no medical claim, and says breathing/heartbeat accuracy holds for one person at 1.5 m, tested "in the empty deployment environments" — [Seeed MR60BHA2](https://www.seeedstudio.com/MR60BHA2-60GHz-mmWave-Sensor-Breathing-and-Heartbeat-Module-p-5945.html)
- Retail prototype parts in Romania/EU (from the earlier notes, not re-checked): MAX30102 module about 25–50 RON; GY-MAX30100 1.73 EUR at Sigmanortec; analog pulse sensor 15 RON; AD8232 ECG 33.98 RON; Grove GSR €8.90 at Botland / €9.26 at DigiKey (no Romanian stock found); MLX90640 thermal 370–1,049 RON — [Sigmanortec](https://sigmanortec.ro/en/pulse-sensor-oximeter-optical-gy-max30100-i2c); [Electronic Market](https://www.electronicmarket.ro/en/product/ad8232-heart-rate-and-ecg-sensor-module/electronic-boards); [Botland](https://botland.store/grove-medical-sensors/11314-grove-gsr-sensor-electrical-resistance-of-the-skin-5903351246545.html); [Optimus Digital MLX90640](https://optimusdigital.ro/ro/camere/11468-camera-termica-cu-un-unghi-de-110-grade-mlx90640.html)

**Enclosure and tooling** [V/C: sourcing-agent and manufacturing-service blogs]
- Palm-sized two-part enclosure: single-cavity P20 steel mould $4,000–10,000; multi-cavity or hardened steel $12,000–30,000+; hard aluminium mould for a basic electronics enclosure about $3,000 on average; machined steel $20,000+ — [DEV/China sourcing agents](https://dev.to/china-sourcing-agents/injection-mold-tooling-costs-for-electronics-enclosures-16dl); [Formlabs](https://formlabs.com/blog/injection-molding-cost/); [Xometry](https://www.xometry.com/resources/injection-molding/injection-molding-cost/)
- Low-volume China tooling $500–8,000 plus $0.50–5.00 per part for runs of 100–10,000. The sourcing guide claims China tooling costs 60–80% less than US/EU for the same mould — [DEV/China sourcing agents](https://dev.to/china-sourcing-agents/injection-mold-tooling-costs-for-electronics-enclosures-16dl)
- Worked example in these guides: an $8,000 mould with a $1.20 moulded part works out to $8 of tooling per unit at 1,000 units and $0.80 at 10,000. A 3D-printed polymer mould costs about $100. I did not confirm which of the guides above the example comes from — [Formlabs](https://formlabs.com/blog/injection-molding-cost/); [DEV](https://dev.to/china-sourcing-agents/injection-mold-tooling-costs-for-electronics-enclosures-16dl)

**Certification (CE / RED / EMC; ISO 30107 PAD testing)**
- RF (radio) lab testing about €1,000–2,000. Electronics usually also need EMC and RoHS testing. Whole CE programmes are quoted at €1,890–7,290 total, and a CE-marking service at €3,800 per product, with RED adding "€1,000 or more" on top of EMC/LVD for a wireless device. The EU charges nothing for the CE mark itself [C]. I could not attribute each figure to a single one of these guides — [ComplianceGate](https://www.compliancegate.com/ce-marking-cost/); [GetReadyCompliance](https://getreadycompliance.eu/ce-marking-cost/); [EcoComply](https://ecocomply.ai/cn/blog/what-does-ce-marking-cost-for-your-product)
- DEKRA + Deutsche Telekom IoT "CE Mark" (RED) testing package for IoT devices: "from 9,800 €"; Sigfox variant from €10,850 — [DEKRA IoT CE Mark package](https://hardware.iot.telekom.com/Document/8237707119678723414/DEKRA%20IoT%20-%20CE%20Mark%20-%20Package%20Details.pdf)
- RED cybersecurity: Delegated Regulation (EU) 2022/30 (Art. 3(3)(d)(e)(f): network protection, personal data/privacy, fraud) "entered into application in August 2025". It is repealed by Delegated Regulation (EU) 2026/339 effective **11 Dec 2027**, when the Cyber Resilience Act's main obligations apply (the CRA entered into force 10 Dec 2024). Only notified bodies may issue certificates for harmonised products; voluntary certificates do not prove compliance — [European Commission RED page](https://single-market-economy.ec.europa.eu/sectors/electrical-and-electronic-engineering-industries-eei/radio-equipment-directive-red_en)
- iBeta does not publish a price list for ISO/IEC 30107-3 presentation-attack-detection (PAD) testing. Attack-instrument cost caps are $30 for Level 1 and $300 for Level 2 (vendor blog; Level 2 cap not confirmed in a second source). iBeta says it is accredited for ISO 30107 parts 1, 3 and 4 as accepted by NIST — [Mantra blog](https://blog.mantratec.com/PAD-Level-Explained-for-Buyers); [iBeta ISO PAD vs FIDO comparison](https://ibeta.com/wp-content/uploads/2022/06/iBeta-Biometrics-ISO-PAD-and-FIDO-Comparison.pdf)
- iBeta Level 2 is becoming the market benchmark. "Five vendors clear iBeta PAD Level 2" (Aug 2026), Veriff publishes its Level 2 letter, and Iris ID got a Level 2 confirmation letter dated 30 Dec 2025 — [Biometric Update](https://www.biometricupdate.com/202608/five-vendors-clear-ibeta-pad-level-2-as-biometric-security-benchmark-rises); [Veriff trust center](https://www.veriff.com/trust-center/ibeta-level-2); [iBeta letter](https://www.ibeta.com/wp-content/uploads/2026/01/251230-Iris-ID-PAD-Level-2-Confirmation-Letter.pdf)

### Inferences
**A. Hackathon prototype BOM (1 unit, Romanian/EU retail)**

| Part | Price | Basis |
|---|---|---|
| ESP32-S3 dev board | ~50–90 RON | estimate (not sourced this session) |
| ATECC608B (bare chip on adapter) or ATECC608 breakout | €0.77 chip (DigiKey 1 pc) + adapter; breakout price not captured | DigiKey via findchips |
| MAX30102 module | 25–50 RON | earlier notes |
| Grove GSR | €8.90 (~45 RON) | Botland |
| 60 GHz MR60BHA2 kit (radar + XIAO ESP32C6) | $26.90 (~€23, ~118 RON) | Seeed |
| or 24 GHz LD2410 presence radar | $4.46 (~€3.8) | LCSC 1 pc |
| AD8232 ECG (optional) | 33.98 RON | Electronic Market |
| SHT31 breath sensor, LEDs, buzzer, vibration motor, wires, 3D-printed case | ~50–80 RON | estimate |
| **Total** | **≈ 350–450 RON (≈ €70–90)** with 60 GHz radar; ≈ 150–250 RON without radar | sum; partly estimated |

**B. Volume COGS per unit (EUR, my estimates built on the sourced silicon prices; 100k column extrapolated)**

Tier 1 "Pulse Key": USB-C/BLE fob with fingertip PPG + GSR electrodes + LED/vibration/piezo stimulus + secure element.

| Line | 1k | 10k | 100k | Basis |
|---|---|---|---|---|
| ESP32-S3-WROOM-1 (N8R2) | 2.95 | 2.86 | ~2.5 | LCSC tiers (sourced); 100k extrapolated |
| ATECC608B | 0.65 | 0.60 | ~0.55 | Mouser/findchips (sourced); 100k extrapolated |
| MAX30102 | 5.55 | ~4.5 | ~4.0 | LCSC 1k (sourced); findchips low; extrapolated |
| GSR front-end (op-amp, electrodes, passives) | 0.8 | 0.6 | 0.5 | estimate |
| Stimulus (RGB LED, vibration motor, piezo) | 0.8 | 0.6 | 0.5 | estimate |
| USB-C, LDO, ESD, passives | 1.2 | 1.0 | 0.8 | estimate |
| PCB + SMT assembly | 5.0 | 2.5 | 1.3 | estimate (no PCBA quote obtained) |
| Moulded enclosure (tooling amortised + part) | 7.9 | 1.7 | 1.1 | $8k tool + $1.20 part example (sourced) |
| Test, firmware flash, key provisioning, packaging | 2.0 | 1.2 | 0.9 | estimate |
| **Subtotal ex-certification** | **≈ 27** | **≈ 16** | **≈ 12** | |
| CE/RED/EMC (+FCC) amortised, €15–25k budget | ~20 | ~2 | ~0.2 | ranges sourced; total is an estimate |
| **Landed COGS** | **≈ €47** | **≈ €18** | **≈ €12** | |

Tier 2 "Liveness Pod" (the device asked about): Tier 1 + 60 GHz vital-sign radar + 24 GHz presence radar + humidity (breath) + LED ring/speaker + larger enclosure.

| Add-on line | 1k | 10k | 100k | Basis |
|---|---|---|---|---|
| 60 GHz vital-sign radar module (bare, MR60BHA2-class) | ~15 | ~11 | ~8 | estimate; only the $26.90 retail kit is sourced |
| 24 GHz LD2410 presence radar | 2.5 | ~2.3 | ~2.0 | LCSC 1k (sourced) |
| SHT31-class humidity sensor | 1.5 | 1.2 | 1.0 | estimate |
| LED ring + speaker | 2.0 | 1.5 | 1.2 | estimate |
| Larger PCB/enclosure delta | 4.0 | 1.5 | 1.0 | estimate |
| **Pod ex-certification** | **≈ €52** | **≈ €33** | **≈ €25** | Tier 1 subtotal + add-ons |
| **Pod with certification amortised** (two radios, budget €20–30k) | **≈ €77** | **≈ €36** | **≈ €26** | |

Tier 3 "Kiosk" (events, exam rooms, public-service desks): Pod + camera + 7–10" touchscreen + MLX90640 thermal + metal housing + PoE + tamper switch. Rough estimate **€250–450 per unit at 1k**. Only the MLX90640's retail price (370–1,049 RON) is sourced; every other line is unsourced.

- The radar line is the biggest swing factor: dropping vital-sign radar and keeping only the LD2410 presence radar takes about €9 off the Pod at 10k. Pitch the 60 GHz radar as "a breathing chest is present", not as accurate heart rate (Seeed's accuracy claim is for empty rooms).
- Using Espressif's pre-certified module should limit RF re-testing to the integration (inference). A 60 GHz radar is a second intentional radiator, so plan for a fuller RED assessment. From 11 Dec 2027 the CRA adds product-cybersecurity conformity work; the signed-attestation design helps here.
- Retail/list price targets (my proposal, not sourced): Pulse Key €39–59 ex-VAT; Pod €149 one-off or rented under the hardware-as-a-service subscription in section 8; Kiosk ≈ €1,500 + monthly fee.

### Gaps
- No PCBA quote (the JLCPCB pricing page returned 404); PCB + assembly lines are estimates.
- No volume price for a bare 60 GHz vital-sign radar module (MR60BHA2, Infineon BGT60, TI IWRL6432), MLX90640, SHT31, camera or touchscreen.
- FCC Part 15 cost (SDoC vs certification when using a pre-certified module) was not researched (search budget exhausted).
- No public iBeta / ISO 30107-3 test fee. The device is not a face/iris PAD product, so whether iBeta testing is even the right certification is an open question (CEN/TS 18099 for injection attacks is noted in the prior report).

---

## 2. How big are the markets, and how fast are they growing (with bias)?

### Takeaway
Identity verification is the large, well-documented pool (≈ $15.8–16.5B in 2026, 11–16% CAGR). Liveness detection is a ≈ $1.4–2.8B niche growing 16–20%. Bot management is ≈ $1–2B growing 20–24%. Deepfake detection is the fastest-growing segment (deepfake AI ≈ $0.85–1.24B in 2025–26 at 28–48% CAGR; detection algorithms 56% CAGR per MarketsandMarkets). CAPTCHA alone is small (≈ $0.42B). Age verification is a regulatory tailwind, with estimates spanning $1.2B to $18.6B depending on definition. All figures come from paid research publishers whose 2030s forecasts differ by 2–3x, so quote ranges and the source, not one number.

### Cited Findings
**Identity verification (IDV)** [MR]
- MarketsandMarkets: $14.34B (2025) → $16.48B (2026) → $33.36B (2031), CAGR 15.1% (2026–31) — [MarketsandMarkets](https://www.marketsandmarkets.com/market-reports/identity-verification-market-178660742.html)
- Fortune Business Insights: $13.75B (2025) → $15.84B (2026) → $50.58B (2034), CAGR 15.6% — [Fortune BI](https://www.fortunebusinessinsights.com/identit-tspr-fungsmarkt-106468)
- Mordor Intelligence: $15.78B (2026) → $26.8B (2031), CAGR 11.18% — [Mordor](https://www.mordorintelligence.com/industry-reports/identity-verification-market)
- IMARC: $50.2B by 2034, CAGR 13.28% (2026–34) — [IMARC](https://www.imarcgroup.com/global-identity-verification-market)

**Liveness detection** [MR]
- Next Move Strategy Consulting: $1.42B (2025), $1.65B (2026) → $7.85B (2035), CAGR 18.9%; its separate "AI liveness detection" report has $2.36B (2025) → $14.82B (2035) — [NextMSC liveness](https://www.nextmsc.com/report/liveness-detection-market-ic5133); [NextMSC AI liveness](https://www.nextmsc.com/report/ai-liveness-detection-market-5148)
- Market Intelo: $2.1B (2025) → $9.8B (2034), CAGR 18.5% — [Market Intelo](https://marketintelo.com/report/liveness-detection-market)
- Dataintelo: $2.8B (2025) → $9.4B (2033), CAGR 16.2% — [Dataintelo](https://dataintelo.com/report/liveness-detection-market)
- Mordor: $5.03B by 2032, CAGR 20.38% (2027–32); its 2026/2027 base figures are internally inconsistent in the snippet — [Mordor](https://www.mordorintelligence.com/industry-reports/liveness-detection-market)
- Global Info Research (software only): $1.084B (2024) → $1.895B (2031), CAGR 8.4% — [MarketResearch.com](https://www.marketresearch.com/GlobalInfoResearch-v4117/Global-Liveness-Detection-Software-Company-41377788)
- A much narrower estimate: face liveness detection "to reach $250M by 2027" (headline only, not opened) — [Biometric Update](https://www.biometricupdate.com/202503/face-liveness-detection-market-to-reach-250m-by-2027)

**Bot management / mitigation** [MR]
- QKS Group: bot management $2.2B by 2030 (press release headline: "the $2.2 billion opportunity") — [finanzen.net/QKS](https://finanzen.net/nachricht/aktien/bot-management-market-disruptions-the-2-2-billion-opportunity-vendors-can-t-afford-to-miss-14376575)
- Virtue Market Research: $1.08B → $4.87B by 2030, CAGR 24% (2024–30) — [Virtue](https://virtuemarketresearch.com/report/bot-management-solution-market)
- TechSci: bot mitigation $520M (2024), CAGR 22.55% (2025–30) — [TechSci](https://www.techsciresearch.com/report/bot-mitigation-market/22496.html)
- Grand View: "bot security" $2.59B by 2030, CAGR 20.2% — [Grand View](https://www.grandviewresearch.com/industry-analysis/bot-security-market-report)
- MarkWide: bot mitigation $3.8B (2026) → $18.74B (2035); notes behavioural biometrics is reducing reliance on legacy CAPTCHA — [MarkWide](https://markwideresearch.com/bot-mitigation-market)

**Deepfake AI / detection** [MR]
- MarketsandMarkets: deepfake AI $0.85B (2025) → $7.27B (2031), CAGR 42.8%; detection algorithms are the fastest-growing segment at 56.1% CAGR — [MarketsandMarkets](https://www.marketsandmarkets.com/PressReleases/deepfake-ai.asp)
- Mordor: $1.14B (2025) → $8.11B (2030), CAGR 48.06% — [Mordor](https://mordorintelligence.com/industry-reports/deepfake-ai-market)
- Global Market Insights (Nov 2026 report): $0.85B (2025), $1.24B (2026) → $11.71B (2035), CAGR 28.33% — [GMI](https://www.gminsights.com/industry-analysis/deepfake-ai-market)
- Technavio (Aug 2025): AI deepfake detector tools to grow by $2.73B over 2024–29 at 26.1% CAGR — [Technavio](https://www.technavio.com/report/ai-deepfake-detector-tool-market-industry-analysis)

**CAPTCHA** [MR]
- TrendX Insights: about $422M (2025) → about $1.15B (2034), implied CAGR 11.8% — [TrendX](https://trendxinsights.com/syndicated-market-research-reports/captcha-market/)
- Deployment share, not revenue: reCAPTCHA and Cloudflare Turnstile account for nearly nine in ten CAPTCHA deployments — [Zyte 2026](https://www.zyte.com/sowa/2026/barriers/captcha)

**Age verification / assurance** [MR]
- Mordor: $5.37B (2025) → $6.27B (2026) → $13.37B (2031) — [Mordor](https://www.mordorintelligence.com/industry-reports/age-verification-market)
- Market Intelo: $18.6B (2025) → $59.2B (2034) — [Market Intelo](https://marketintelo.com/report/age-verification-market)
- Bosson Research: $3.317B (2025), CAGR 8.9% — [MarketResearch.com](https://www.marketresearch.com/Bosson-Research-v4252/Global-Age-Verification-Service-Research-44584623/)
- Fact.MR (narrower "age verification & online safety compliance services"): $1.2B (2025), $1.5B (2026) — [Fact.MR](https://www.factmr.com/report/age-verification-and-online-safety-compliance-services-market)
- Biometric Update published a 2026 age assurance & digital age credentials market report (not opened) — [Biometric Update](https://www.biometricupdate.com/202607/2026-age-assurance-digital-age-credentials-market-report)
- EU regulatory driver: the Commission's Recommendation on an EU age-verification framework (29 Apr 2026), app "technically ready" 11 May 2026, member-state implementation plans encouraged by 30 Jun 2026, and **at least one EU-compliant age-verification solution available in each Member State by 31 Dec 2026**; the blueprint is aligned with the EUDI Wallet and returns only yes/no — [Covington Inside Privacy, 13 May 2026](https://www.insideprivacy.com/?p=16226)

### Inferences
- Slide-ready framing: "We sit where three growing markets overlap: identity verification (~€14B, +11–16%/yr), liveness (~€1.2–2.4B, +16–20%/yr) and bot management (~€1–2B, +20–24%/yr), pushed by deepfakes (+28–56%/yr)." Always show the range and add "estimates by paid research firms".
- The CAPTCHA pool (≈ €0.36B) is too small and too cheap per check (section 3) to be the headline market. Pitch "CAPTCHA is dead" as the problem and liveness/IDV step-up as the revenue pool.
- Divergences: liveness 2025 estimates vary 2x ($1.42B vs $2.8B) and age verification about 15x ($1.2B vs $18.6B). For the age figures, scope (services only vs all age-gating tech) explains most of the gap, and a pitch should use the conservative end.
- None of these reports measures "proof of personhood" or hardware liveness as its own category. For the slide, that is either a gap (honest) or a "category we create" claim (pitch language).

### Gaps
- No Gartner, Juniper or Acuity numbers were retrieved (Gartner press release returned 403; search budget exhausted). The well-known Gartner prediction that by 2026, 30% of enterprises would no longer consider IDV/authentication reliable in isolation because of deepfakes could not be re-verified this session.
- No KYC-specific market size, no proof-of-personhood market size, no Europe/Romania split for any market.
- Market-research methodologies are paywalled. Definitions (software vs services, face-only vs all liveness) were not checked.

---

## 3. What do comparable vendors charge, and how do World, Humanity and token/hardware models work?

### Takeaway
There is a clear price ladder per check. CAPTCHA/bot challenges cost **≈ €0.001**. Cloud face liveness costs **≈ €0.01** (AWS) to **€0.09–0.13** (Didit). Enterprise liveness costs **€0.14–1.87** (iProov, UK public listing). Full document + selfie IDV costs **€0.28** (Didit) to **€0.69–1.63** (Veriff) and **€1.16–1.59** (Sumsub), with monthly minimums of €40–260. A hardware-attested "a living human is here now" signal can credibly be priced between cloud liveness and full IDV (**≈ €0.05–0.30 per check**) or as a per-device subscription. World runs the opposite model: free to users and developers, hardware enrolment subsidised by token grants and operator commissions, and funded by token sales ($135M, $65M, $52.5M in 2025–26). Its USD-denominated incentive shrank as WLD fell to about $0.27.

### Cited Findings
**Identity verification and liveness vendors (USD list unless noted)**
- Veriff self-serve: Essential $0.80/verification ($49/month minimum), Plus $1.39 ($99), Premium $1.89 ($209). Enterprise (custom) is "best for businesses with more than 5,000 verifications/month". Self-serve is capped at 10,000 sessions/month; free trial of 50 live verifications. Veriff bills decisions, not retries — [Veriff pricing](https://www.veriff.com/pricing); [usagepricing.com](https://www.usagepricing.com/blueprint/veriff)
- Sumsub: Basic $1.35/verification ($149 minimum monthly commitment; includes ID verification, liveness & face match, reusable KYC); Compliance $1.85 ($299 minimum; adds AML screening/monitoring, address verification); Custom plan quote-only; charges only successful verifications — [Sumsub pricing](https://sumsub.com/pricing/)
- Persona: free Starter of 500 government-ID verifications/month (blog updated 21 Jan 2026); Essential from $250/month on an annual contract, including 500 services, then $1.50 per service; Growth/Enterprise quote-only; Startup Program gives 500 free verifications/month for a year, then $1 or $1.50 overage (sources conflict on which rate applies) — [Persona plans overview](https://help.withpersona.com/articles/6oZbzp7jb7AWGClF5vpY3K/); [Persona Startup Program](https://help.withpersona.com/articles/1XNnqukfZY9VamF2e7jkuJ/); [Persona blog](https://withpersona.com/blog/free-identity-verification)
- Didit (aggressive price leader; its page conflicts on the free allowance): full KYC $0.33/finished session (Growth $0.3168, Scale $0.297); passive liveness $0.10; active liveness $0.15; age estimation $0.10; face match $0.05; free plan $10 monthly credit (≈ 30 KYC checks); Growth $99/month (−4%), Scale $299/month (−10%), Enterprise from $15,000/year; first 50,000 authentication active users free, then $0.02–0.012. Other Didit pages advertise 500 free KYC/month — [Didit pricing](https://www.didit.me/pricing); [Didit free KYC](https://updates.didit.me/products/free-kyc/)
- iProov: no public rate card. Its UK Digital Marketplace listing shows £0.12–1.63 per check (≈ €0.14–1.87). Third-party planning estimates are $0.90–1.80 (10–25k checks), $0.40–0.90 (100–500k) and $0.15–0.35 (1M+), with buyer-reported $50–150k annual minimums and $22.5–50k integration cost. These are [V]-grade estimates from an Aug 2026 article — [FintechSpecs](https://fintechspecs.com/blog/iproov-pricing-per-check-cost-alternatives/)
- Amazon Rekognition Face Liveness about $0.01 per check in standard US regions (per the same article, citing AWS list price); "full KYC bundles (Jumio/Onfido category)" estimated at $1.50–5.00 per check (unsourced in the article) — [FintechSpecs](https://fintechspecs.com/blog/iproov-pricing-per-check-cost-alternatives/)
- Jumio: no public per-check price; Vendr reports a median buyer contract of $55,850/year — [Vendr](https://www.vendr.com/buyer-guides/jumio)
- Onfido (Entrust IDV): quote-based pay-per-check; a competitor (Didit) estimates $2–3 per verification [V] — [Shufti guide](https://shuftipro.com/blog/best-liveness-detection-software/); [Didit comparison](https://updates.didit.me/blog/onfido-vs-jumio-vs-didit-the-definitive-2026-comparison/)
- FaceTec: no public price found; it sells liveness + face match only (no document/KYC/AML) — [Didit FaceTec alternative](https://didit.me/switch/facetec-alternative) [V]
- Yoti (age estimation): no public per-check price; business pricing is set in an order form, and one comparison notes an annual lock-in [V] — [Didit vs Yoti](https://didit.me/blog/didit-vs-yoti/); [Yoti age verification](https://www.yoti.com/business/age-verification)

**CAPTCHA / bot management**
- Google reCAPTCHA: first 10,000 assessments/month free per organisation; 10,001–100,000 at an $8 flat fee; above 100,000 $0.001 per assessment ($1 per 1,000). Sources disagree whether Enterprise is a published rate or sales-led — [Google Cloud billing](https://docs.cloud.google.com/recaptcha/docs/billing-information); [compare tiers](https://docs.cloud.google.com/recaptcha/docs/compare-tiers)
- hCaptcha: Basic free up to 100,000 requests/month; Pro $139/month ($99/month billed annually) including 100,000 evaluations, then $0.99 per 1,000; Enterprise quoted, with committed-volume discounts above ~1M evaluations/month — [hCaptcha Pro](https://hCaptcha.com/pro)
- Arkose Labs: no public pricing; an AWS Marketplace listing shows a 12-month contract at $250,000 including professional services, 24x7 SOC and a set number of sessions, plus $1,000 per million extra sessions — [AWS Marketplace](https://aws.amazon.com/marketplace/pp/prodview-jgqogfxt34fku)
- Cloudflare: the Turnstile product page shows no prices (it links to a plans page), and Bot Management pricing was not found publicly — [Cloudflare Turnstile](https://www.cloudflare.com/application-services/products/turnstile/)

**World (Worldcoin / Tools for Humanity) model** [T where noted]
- Orb operators were originally paid in USDC on a commission basis tied to sign-ups. In Oct 2023 the Foundation piloted paying operators in WLD and aimed to move all of them to WLD by Nov 2023; per-scan pay was not disclosed — [CoinDesk](https://www.coindesk.com/markets/2023/10/23/sam-altmans-worldcoin-switches-orb-rewards-plan-to-boost-wld-supply); [The Block](https://www.theblock.co/post/258862/worldcoin-to-pay-orb-operators-in-wld-rather-than-usdc); [World whitepaper, operations](https://worlddao.gitbook.io/worlddao-white-paper/advancing-decentralization/operations)
- User incentive: Oct 2023 coverage reported a 25 WLD grant (~$39 at the time) and >800,000 Orb-verified users having claimed about 34M WLD. The figures appear in that coverage, but I did not pin them to a single article — [Cryptonews](https://cryptonews.com/news/eyeball-scanning-project-worldcoin-to-reward-operators-in-wld-token-instead-of-usdc/); [CoinMarketCap Academy](https://coinmarketcap.com/academy/article/worldcoin-foundation-will-start-paying-orb-operators-in-wld-instead-of-usdc)
- Orb hardware: production outsourced to Jabil in 2021 (TFH kept shipping/manufacturing roles); one article cites $50M spent on designing the Orb. No per-unit cost found — [The Block](https://www.theblock.co/post/220402/ncrooks@theblock.co); [AI Topics "The Orb Will See You Now"](https://aitopics.org/doc/technology:584CFBBF)
- Orb Mini: a portable, phone-like iris device also pitched as a point-of-sale concept; launched with US storefronts in Austin, Atlanta, LA, Miami, Nashville and San Francisco (Apr 2025). No price found — [Blockworks](https://blockworks.co/news/sam-altman-worldcoin-orb-mini-eye-scan); [TechCrunch](https://techcrunch.com/2025/04/30/sam-altmans-world-unveils-a-mobile-verification-device/)
- Financing through token sales: $135M (2025) — [AOL/Yahoo Finance](https://www.aol.com/finance/sam-altmans-worldcoin-raises-135m-010204254.html); $65M OTC token sale to four counterparties at an average of $0.2719/WLD (Apr 2026), "to support growth in Orb manufacturing operations", with Orb deployments in US and Japanese retailers — [Biometric Update](https://www.biometricupdate.com/202604/world-raises-65m-in-token-liquidation-to-fund-more-biometric-orbs); $52.5M one-year-locked WLD sale led by Pantera (24 Jul 2026), with no equity in TFH, aimed at World ID for AI agents and enterprises; Orb verifications passed 18 million — [The Paypers](https://thepaypers.com/fraud-and-fincrime/news/world-raises-usd-525-million-via-crypto-sale-to-strategic-investors); [Crypto Briefing/Eightco](https://cryptobriefing.com/eightco-holdings-nasdaq-orbs-announces-its-participation-in-world-foundations-52-5m-funding-round-as-world-shifts-from-building-the-network-to-scaling-utility/) [T]
- Earlier risk evidence (prior report): regulatory action in at least ten jurisdictions (e.g. Kenya, Colombia) and verified World IDs sold for about $30 on a black market — [The Block](https://www.theblock.co/news/regulation/2025-05-06-kenya-court-rules-against-sam-altmans-world-orders-data-deletion-and-halts-biometrics-collection-353182); [The Block](https://www.theblock.co/post/231433/worldcoin-iris-black-market)

**Humanity Protocol model**
- Raised $30M at a $1B valuation (May 2024, led by Kingsway) and $20M at a $1.1B fully diluted valuation (Jan 2025, co-led by Pantera and Jump Crypto), both via SAFTs (simple agreements for future tokens) — [The Block](https://www.theblock.co/post/294631/web3-digital-identity-startup-humanity-protocol-raises-30-million-at-a-1-billion-valuation); [Yahoo/Reuters](https://finance.yahoo.com/news/humanity-protocol-valued-1-1-120709429.html); [Cointelegraph](https://cointelegraph.com/news/humanity-protocol-valued-1-billion-fundraise)
- Infrared palm-vein scanners for events, building check-in and payments, in Point-of-Sale and Access-Control models; purchase terms "to be announced"; token airdrop planned with OKX Wallet — [Humanity docs](https://docs.humanity.org/introduction/palm-scanner); [Humanity scanners](https://www.humanity.org/scanners); [Yahoo/Reuters](https://finance.yahoo.com/news/humanity-protocol-valued-1-1-120709429.html)

### Inferences
**Per-check price ladder (EUR at the FX assumption)**

| Product class | Example | € per check |
|---|---|---|
| CAPTCHA / bot challenge | reCAPTCHA >100k, hCaptcha overage, Arkose overage | ≈ 0.0009 |
| Cloud face liveness (commodity) | AWS Rekognition | ≈ 0.009 |
| Low-cost liveness / age estimation | Didit passive €0.086, active €0.13, age €0.086 | 0.09–0.13 |
| Enterprise liveness | iProov (UK public listing) | 0.14–1.87 |
| Full IDV (doc + selfie) | Didit €0.28; Veriff €0.69–1.63; Sumsub €1.16–1.59; Persona overage €1.29 | 0.28–1.63 |
| Full KYC bundles (estimate) | Jumio/Onfido class | ≈ 1.3–4.3 |

- **Positioning:** a hardware-attested "living human present now" check is not identity, so it cannot charge IDV prices. It is, however, much harder to fake than webcam liveness (the injection-attack evidence is in the prior report), which supports **€0.05–0.30 per check**, or a device subscription where the per-check cost is near zero.
- **World's incentive economics, my arithmetic:** a 25 WLD grant was worth ~$39 in 2023 but only ~$6.80 at the Apr 2026 sale price of $0.2719. Token-subsidised user acquisition is volatile, and in the EU it carries regulatory risk (see enforcement history). A Romanian student startup should not copy the token model. A verifiable-credential output (EUDI-compatible, no token) keeps the Web3 option open without the liability.
- **Hardware-as-a-service vs sale:** World and Humanity keep the hardware and push enrolment through operators or venues. For a B2B beachhead, renting Pods to venues or panels (HaaS) with a per-check fee matches this, and it avoids consumer hardware retail.

### Gaps
- No per-scan Orb operator rate after 2023, no Orb or Orb Mini unit cost or price, and no World ID business pricing were found.
- No Humanity scanner price or zkProofer/node-sale terms; DePIN node-sale economics in general were not researched (search budget exhausted).
- Cloudflare Turnstile/Bot Management pricing not verified; Onfido/Jumio/FaceTec list prices are not public.

---

## 4. How much have comparable startups raised in 2023–2026 (investor appetite)?

### Takeaway
Investors fund this space at every stage. **Persona** raised $200M at $2B (Apr 2025). The proof-of-personhood networks raised **unicorn-valued token rounds**: Humanity $1–1.1B FDV; World $135M + $65M + $52.5M in token sales. Deepfake/liveness detection startups raise steady **$13–33M Series A/B rounds** (Reality Defender, GetReal, Resemble, Modulate, Bureau), and **European seed rounds of €1.7–5M** (Neuramancer, IdentifAI) show the realistic bracket for an EU early-stage team.

### Cited Findings
| Company | Round | Date | Notes / source |
|---|---|---|---|
| Persona (IDV, "verified identity layer for agentic AI") | $200M Series D at $2B | 30 Apr 2025 | Founders Fund + Ribbit; prior $150M Series C at $1.5B (Sep 2021) — [Persona](https://withpersona.com/blog/series-d); [SiliconANGLE](https://siliconangle.com/?p=694627) |
| Humanity Protocol (palm-vein PoP) | $30M at $1B (SAFT) | May 2024 | [The Block](https://www.theblock.co/post/294631/web3-digital-identity-startup-humanity-protocol-raises-30-million-at-a-1-billion-valuation) |
| Humanity Protocol | $20M at $1.1B FDV (SAFT) | Jan 2025 | Pantera, Jump Crypto — [Yahoo/Reuters](https://finance.yahoo.com/news/humanity-protocol-valued-1-1-120709429.html) |
| World (iris PoP) | $135M token sale | 2025 | [AOL/Yahoo Finance](https://www.aol.com/finance/sam-altmans-worldcoin-raises-135m-010204254.html) |
| World | $65M OTC token sale (avg $0.2719) | Apr 2026 | For Orb manufacturing — [Biometric Update](https://www.biometricupdate.com/202604/world-raises-65m-in-token-liquidation-to-fund-more-biometric-orbs) |
| World Foundation | $52.5M locked WLD sale | 24 Jul 2026 | Pantera lead; some headlines misprint "$525M" — [The Paypers](https://thepaypers.com/fraud-and-fincrime/news/world-raises-usd-525-million-via-crypto-sale-to-strategic-investors) |
| Reality Defender (deepfake detection) | $15M | Oct 2023 | [TechCrunch](https://techcrunch.com/2023/10/17/reality-defender-raises-15m-to-detect-text-video-and-image-deepfakes/) |
| Reality Defender | $33M | date not confirmed in results | Expansion into financial sector — [SecurityWeek](https://www.securityweek.com/reality-defender-banks-33m-to-tackle-ai-generated-deepfakes/amp/) |
| Clarity (deepfake detection) | $16M | Feb 2024 | [TechCrunch](https://techcrunch.com/2024/02/15/clarity-raises-16m-to-fight-deepfakes-through-detection) |
| GetReal Security | $17.5M Series A | Mar 2025 | [TechCrunch](https://techcrunch.com/2025/03/26/has-getreal-cracked-the-code-on-ai-deepfakes-18m-and-an-impressive-client-list-says-yes) |
| IdentifAI (EU) | €5M | Jul 2025 | [tech.eu](https://tech.eu/2025/07/24/identifai-raises-eur5m-to-tackle-the-rise-of-deepfakes-with-ai-driven-detection-platform/) |
| Resemble AI | $13M | 8 Dec 2025 | [SiliconANGLE](https://siliconangle.com/2025/12/08/resemble-ai-hauls-13m-different-approach-deepfake-detection/) |
| Neuramancer (Germany) | €1.7M pre-seed | 12 Mar 2026 | Insurance focus — [tech.eu](https://tech.eu/2026/03/12/neuramancer-lands-eur17m-pre-seed-to-scale-deepfake-detection-tools/) |
| Modulate (voice deepfake detection) | $25M | 29 Sep 2026 | Future Ventures lead, Hyperplane, Lakestar; total $60M; prior valuation ~$170M — [Crypto Briefing](https://cryptobriefing.com/modulate-raises-25m-deepfake-detection/) |
| Bureau (deepfakes + payment fraud) | $30M | date not confirmed | [SecurityWeek](https://www.securityweek.com/bureau-raises-30m-to-tackle-deepfakes-payment-fraud/) |

- Romanian signal: Fynalyze, a deepfake-KYC project, was among the Innovation Labs 2025 winners in Romania — [Romania Insider](https://www.romania-insider.com/business/innovation-labs-winners-2025)

### Inferences
- Slide line: "Since 2023 investors have put at least $600M into proof-of-human and deepfake defence; Persona alone is valued at $2B and two hardware proof-of-personhood networks at about $1B each." The arithmetic sums only the rounds in the table, and token sales are not equity, so label them.
- Realistic ask for a Romanian student team: pre-seed €0.15–0.5M (Innovation Labs/EGV pool, Co-Creation Accelerator ticket up to €250k), then seed €1.5–5M if pilots convert. The bracket follows the Neuramancer/IdentifAI comparables.

### Gaps
- Not retrieved (search budget exhausted): Veriff, Sumsub, Incode, Prove and Fingerprint rounds; the Entrust–Onfido deal value; 2026 rounds by bot-management/agent-identity startups; Billions/Privado ID, Self, Holonym/human.tech rounds; a Reality Defender date check.

---

## 5. Which customer segments, and which beachhead for a Romanian student startup?

### Takeaway
Recommended beachhead: **"verified-human respondents" for market-research, polling and civic-consultation panels in Romania/CEE**. Deliver it as an SDK plus mailed Pulse Keys for premium panelists and Pods in focus-group or consultation venues. The pain is quantified (an AI survey-taker passes 99.8% of attention checks at ~$0.05/response). The buyers are few, B2B and reachable from Bucharest. The use case needs no identity, so it avoids KYC regulation and the AI Act's education high-risk category. Use **events/hackathon kiosks** as the showcase channel and **AI-agent "human present" step-up** plus **EUDI/RO Wallet attestation** as the expansion story. Defer banks/KYC (iBeta Level 2 expectations, long sales cycles) and exam proctoring (AI Act high-risk) until later.

### Cited Findings
- Survey/poll fraud: an AI survey respondent passed 99.8% of 6,000 attention checks at about $0.05 per response, and 10–52 fake responses would have flipped seven 2024 US polls — [Westwood, PNAS](https://doi.org/10.1073/pnas.2518075122)
- Social platforms are moving to hardware-backed human checks: Reddit asks for passkeys, Face ID or World ID and labels declared bots (Mar 2026) — [TechCrunch](https://techcrunch.com/2026/03/25/reddit-bots-new-human-verification-requirements)
- Google Cloud Fraud Defense (Apr 2026) includes a QR-code challenge that proves human presence on a second device, which shows the incumbents' direction of travel — [Google Cloud](https://cloud.google.com/blog/products/identity-security/introducing-google-cloud-fraud-defense-the-next-evolution-of-recaptcha)
- Humanity Protocol targets events, building check-in and payments with palm scanners; World places Orbs in US and Japanese retailers — [Humanity docs](https://docs.humanity.org/introduction/palm-scanner); [Biometric Update](https://www.biometricupdate.com/202604/world-raises-65m-in-token-liquidation-to-fund-more-biometric-orbs)
- Romanian public-identity timeline: RO Wallet launches 14 Jan 2027; none of 27 EUDI wallets were certified on 30 Nov 2026; every Member State should have an EU-compliant age-verification solution by 31 Dec 2026 — [Juridice](https://www.juridice.ro/868577/lansarea-ro-wallet-este-programata-in-2027.html); [EUDI index](https://eudigo.eu/en/eudi-index/); [Inside Privacy](https://www.insideprivacy.com/?p=16226)
- Elections/civic: Romania's 2024 presidential election was annulled after declassified intelligence described about 25,000 coordinated TikTok accounts (TikTok disputes the figure) — [Euronews](https://www.euronews.com/my-europe/2024/12/04/declassified-romanian-intelligence-suggests-state-actor-behind-georgescus-campaign)
- Regulated KYC expects certified liveness: iBeta PAD Level 2 is now a common bar (five vendors cleared it in Aug 2026; Veriff publishes its L2 letter); enterprise contracts run around $55,850/year median (Jumio) — [Biometric Update](https://www.biometricupdate.com/202608/five-vendors-clear-ibeta-pad-level-2-as-biometric-security-benchmark-rises); [Veriff](https://www.veriff.com/trust-center/ibeta-level-2); [Vendr](https://www.vendr.com/buyer-guides/jumio)
- AI Act: emotion recognition is high-risk (Annex III 1(c)), and remote biometric identification is high-risk while 1:1 biometric verification is excluded (Annex III 1(a)). Emotion inference in workplaces and education is banned (Art. 5(1)(f)). Annex III point 3 lists AI used in education, including monitoring and detecting prohibited behaviour of students during tests, as high-risk. Only point 1 was re-read this session — [AI Act Annex III](https://artificialintelligenceact.eu/annex/3/); [Art. 5](https://artificialintelligenceact.eu/article/5/)

### Inferences
**Segment screen (scores are my judgement, 1 = poor, 5 = strong)**

| Segment | Pain evidence | Willingness-to-pay anchor | Regulatory friction | Hardware fit | Reach from Bucharest | Verdict |
|---|---|---|---|---|---|---|
| Market research / polling / civic consultations | Strong (PNAS) | Cost per complete (gap) | Low (no identity) | Medium: keys for premium panels, Pods in venues | High (few local firms) | **Beachhead** |
| Events, hackathons, conferences, festival entry (kiosk/Pod) | Medium | Per-event fee | Low–medium (GDPR consent on site) | High | High (HackItAll, Innovation Labs, UPB) | **Showcase / pilot channel** |
| AI-agent payments: "a human approved this now" step-up | Strong narrative (prior report: agent signatures prove the operator, not presence) | Per-transaction step-up | Medium (PSD2/SCA interplay) | High: the key works like a FIDO-style token | Medium | **Expansion 1** |
| EUDI / RO Wallet "liveness attestation" credential | Policy driven | Public procurement | High | Medium | Medium | **Expansion 2 (2027+)** |
| Banks / fintech KYC step-up | Strong (injection attacks) | €0.7–1.6 per IDV check | High (AML, iBeta L2 expected) | Low at home, high in branch | Low (long sales cycles) | Later |
| Online exams / hiring | Strong | Proctoring fees (gap) | **High (AI Act Annex III education high-risk; Art. 5(1)(f))** | Test centres only | Medium (universities) | Later, careful |
| Dating / social apps | Strong | Low per user | Medium | Low: phone-only needed | Low | Partner via phone SDK later |
| Ticketing / anti-scalping | Medium | Per-ticket fee | Low | Low for online queues | Medium | Later |
| Gaming / esports | Medium | Per-seat at LAN events | Low | Medium (LAN) | Medium | Opportunistic |
| Elections / official petitions | Very strong in Romania | Public procurement | Very high (politically sensitive, legal basis) | Medium | Low | Pilot only with NGOs on unofficial consultations |

- **Why the panel/polling beachhead:** (1) a crisp, recent, quantified harm (99.8% pass at $0.05); (2) the buyer pays for data quality, and "hardware-attested human" can be sold as a premium tier; (3) no identity is needed, so liveness-only claims are honest (the prior report's "humanness ≠ identity" frame); (4) small sample sizes (n ≈ 1,000) mean a few thousand keys or a few venue Pods cover a national panel (inference); (5) the obvious residual attack, a paid human relay, matters less when the panel already knows its panelists.
- **Pitch sequencing:** beachhead panels (2027) → events and kiosks as marketing and revenue → agentic-commerce step-up key → EUDI/RO Wallet credential issuer → regulated KYC after ISO 30107-3 / CEN TS 18099 testing.

### Gaps
- No price anchors were retrieved for online panels (cost per complete), online proctoring per exam, or ticketing bot-protection fees (search budget exhausted). Romanian polling and panel firms were not profiled.
- No data on Romanian event/festival verification spending.

---

## 6. What are the EU regulatory costs and hurdles (GDPR, AI Act, CE/RED/CRA, medical-device boundary)?

### Takeaway
Hardware compliance is a **five-figure euro problem** (CE/EMC/RED testing about €2k–10k+, more with notified-body or cybersecurity work, and CRA obligations from 11 Dec 2027). Data protection and the AI Act are **design problems** with low cash cost if the product (a) decides liveness, never identity; (b) measures physiological responses, never emotions; (c) processes on the device and sends only signed pass/fail features; (d) collects explicit consent and offers a non-biometric alternative. Physiological sensing stays outside the Medical Device Regulation as long as nothing is claimed about health or disease.

### Cited Findings
- CE/RED/EMC cost ranges, the DEKRA RED package from €9,800, the RED cybersecurity delegated act applied from Aug 2025 and repealed effective 11 Dec 2027 when the CRA applies — see section 1 sources: [ComplianceGate](https://www.compliancegate.com/ce-marking-cost/); [DEKRA IoT](https://hardware.iot.telekom.com/Document/8237707119678723414/DEKRA%20IoT%20-%20CE%20Mark%20-%20Package%20Details.pdf); [European Commission RED](https://single-market-economy.ec.europa.eu/sectors/electrical-and-electronic-engineering-industries-eei/radio-equipment-directive-red_en)
- AI Act Annex III point 1 (biometrics): (a) remote biometric identification is high-risk, but "this shall not include AI systems intended to be used for biometric verification" whose sole purpose is to confirm a person is who they claim to be; (b) biometric categorisation by sensitive or protected attributes is high-risk; (c) emotion recognition is high-risk — [AI Act Annex III](https://artificialintelligenceact.eu/annex/3/)
- Emotion inference is banned in workplaces and education (Art. 5(1)(f)), but Recital 18 says physical states such as pain or fatigue are not emotions — [Art. 5](https://artificialintelligenceact.eu/article/5/); [Recital 18](https://artificialintelligenceact.eu/recital/18/)
- The EDPB treats deciding a category (e.g. human or not) without uniquely identifying anyone as outside GDPR Art. 9, provided templates are deleted and a non-biometric alternative is offered — [EDPB Guidelines 3/2019](https://edpb.europa.eu/sites/edpb/files/consultation/edpb_guidelines_201903_videosurveillance.pdf)
- Romania: Law 190/2018 Art. 3 requires explicit consent for automated decisions based on biometric or health data — [DLA Piper](https://www.dlapiperdataprotection.com/index.html?t=law&c=RO); the data-protection authority ANSPDCP fined retailer Tip Top 26,236 lei (Sep 2026) for fingerprint time clocks and ordered a non-biometric alternative — [StartupCafe](https://startupcafe.ro/gdpr-2026-firma-romaneasca-amendata-pentru-pontaje-107448)
- Off-the-shelf vital-sign radar is sold with FCC/RoHS only and no medical claims ("healthcare monitoring" is marketing language) — [Seeed MR60BHA2](https://www.seeedstudio.com/MR60BHA2-60GHz-mmWave-Sensor-Breathing-and-Heartbeat-Module-p-5945.html)
- The earlier hardware notes advise never presenting the device as a medical device or a lie detector (polygraph rigour is disputed) — [CEUR Vol-3917](https://ceur-ws.org/Vol-3917/paper31.pdf)

### Inferences
| Regime | Applies? | Cost / effort | Mitigation |
|---|---|---|---|
| CE: EMC + RoHS (+ LVD if mains-powered) | Yes | ~€1–3k lab (estimate within the sourced ranges) | USB 5 V power avoids LVD; pre-scan in-house |
| RED (Wi-Fi/BLE + 60 GHz radar) | Yes | €1–2k per radio lab; packages from €9.8k | Pre-certified ESP32-S3 module; consider a 24 GHz or no-radar SKU |
| RED cyber delegated act (Aug 2025 – Dec 2027), then CRA | Yes (connected device processing personal data) | Documentation + testing (no figure found) | Secure boot, flash encryption, signed OTA, ATECC608 keys, vulnerability-handling process |
| GDPR Art. 9 / DPIA (Art. 35) | Likely: heart-rate/GSR are arguably health data; treat as special-category | Mostly team time; a DPO/lawyer review costs extra (no figure found) | On-device processing, no raw-signal storage, pass/fail only, explicit consent, non-biometric fallback |
| AI Act | Not Annex III 1(a) if no identification; avoid 1(c) emotion recognition; avoid the education-test monitoring use case | Low if scoped | Never label emotions; "physiological response present in window" wording |
| MDR (medical device) | No, if the intended purpose excludes diagnosis/monitoring of disease | None | No health/HR readouts marketed as health; disclaimers |
| ISO/IEC 30107-3 / iBeta | Only needed for regulated KYC buyers | Unknown (quote-only) | Defer until the bank segment |

- One-off compliance budget for the first SKU: about **€15–30k** (CE/RED/EMC testing + legal/DPIA review + CRA-readiness work), excluding iBeta. This is the main reason unit cost at 1k units is ~€20 higher than at 10k (section 1).

### Gaps
- The MDCG 2019-11 guidance PDF returned 403; the MDR "intended purpose" boundary is stated from the earlier notes and general knowledge, not re-verified this session.
- No cost figures for CRA conformity, DPIA preparation, or Romanian ANSPDCP DPIA-list requirements.
- FCC Part 15 cost not researched.

---

## 7. Which Romanian/EU funding routes fit a student hardware startup in 2026–2027, and when are the deadlines?

### Takeaway
In order of fit: **Innovation Labs 2027** (student teams, a 30-hour hackathon into a 10-week pre-accelerator; Early Game Ventures invests up to €500k across the cohort; the 2026 cycle ran March–May, so expect registration around March 2027); **Startup Nation** (up to 250,000 lei after mandatory courses, but budget uncertain); **28DIGITAL (formerly EIT Digital) Co-Creation Accelerator** (up to €250k for 3.5–7% equity; needs TRL 4, 2 FTEs and an industrial partner); **Techcelerator / cloud credits** (Google for Startups up to $200k, or $350k for AI startups; AWS up to $100k); and the **EIC Accelerator** (grant up to €2.5M + €1–10M equity) only once the product reaches TRL 6–8, at the 2027 cut-offs (20 Jan, 17 Mar, 1 Sep, 4 Nov 2027).

### Cited Findings
- **Innovation Labs 2026:** registration deadlines 13 Mar (outside Bucharest) / 18 Mar (Bucharest); national hackathon 21–22 Mar 2026 at POLITEHNICA Bucharest; Demo Day 25 May 2026; about 40 teams in a 10-week mentorship programme; Early Game Ventures to invest up to €500k total in one or more teams (third consecutive year) — [Forbes România, 6 Mar 2026](https://www.forbes.ro/innovation-labs-deschide-inscrierile-pentru-editia-2026-si-organizeaza-cel-mai-mare-hackathon-national-490845). 41 teams were selected for 2026; student teams of up to 4 eligible; a university spin-off track supported by Orange Romania and UEFISCDI — [StartupCafe](https://startupcafe.ro/innovation-labs-2026-s-au-deschis-inscrierile-online-pentru-cel-mai-mare-hackaton-din-romania-95555). The 2026 Demo Day picked 4 winners from 17 finalists — [Spotmedia](https://spotmedia.ro/stiri/it/finala-innovation-labs-demo-day-2026-a-desemnat-cele-4-echipe-castigatoare-dintre-cele-17-participante)
- **Startup Nation 2026:** grants up to 250,000 lei, available only after mandatory entrepreneurship courses; a second session planned for autumn 2026; 7,923 course-graduate firms applied between 1 Oct 2025 and 29 May 2026; payment budget not yet secured in the 2026 draft budget — [StartupCafe](https://startupcafe.ro/startup-nation-2026-vom-lansa-si-a-doua-sesiune-in-toamna-aceasta-ministrul-economiei-106760); [StartupCafe](https://startupcafe.ro/?p=102394); [StartupCafe](https://startupcafe.ro/ajutoare-2026-firme-romanesti-program-fonduri-elvetiene-startup-nation-plati-femeia-antreprenor-buget-ministerul-economiei-96030); [Digi24](https://www.digi24.ro/digieconomic/companii/start-up-nation-redeschide-inscrierile-cine-poate-participa-si-ce-finantare-este-disponibila-121109)
- **Co-Creation Accelerator 2026–2027 (28DIGITAL, formerly EIT Digital):** up to €250k for 4-month projects, no cash co-financing; 3.5–7% equity via share transfer, proposed by the applicant and fixed after selection; requires TRL 4 (functional prototype/validated proof of concept), <50 employees, ≤5 years old, ≥2 FTE, ownership of the core IP and an industrial partner; continuous submission with two cut-offs. The last cut-off reported was **8 Sep 2026, 17:00 CEST**, with projects starting 16 Nov 2026; needs a PIC code — [StartupCafe, 15 Jul 2026](https://startupcafe.ro/startup-urile-romanesti-pot-primi-pana-la-250-000-eur-fara-cofinantare-cat-din-firma-trebuie-sa-cedeze-in-schimb-103360)
- **EIC Accelerator:** grant up to €2.5M (TRL 6–8; grant-only once per Horizon Europe period) plus €1–10M equity/quasi-equity (TRL 6–9); short proposal at any time (12-page form, ≤10-slide deck, ≤3-minute video; feedback in ~4–6 weeks), then full proposal, then jury interview; 2027 full-proposal cut-offs **20 Jan, 17 Mar, 1 Sep, 4 Nov 2027** (17:00 Brussels) — [EIC Accelerator](https://eic.ec.europa.eu/eic-funding-opportunities/eic-accelerator_en). The 2026 cut-offs were 7 Jan, 4 Mar, 6 May, 8 Jul, 2 Sep and 4 Nov 2026 — [FFG](https://www.ffg.at/en/europa/heu/eic/calls/accelerator_open_2026)
- **Techcelerator:** stage programmes START (Startup Reaktor incubator for MVP testing), EARLY and INVESTMENT (Scale Match, investment readiness); Google for Startups covers Google Cloud/Firebase "up to $200,000" over 2 years or "up to $350,000 for AI startups"; AWS "up to $100,000" credits; backed by GapMinder VC (€45M fund); upcoming: Founders Club Bucharest 14 Dec 2026, Startup Awards 25 Feb 2027. No ticket size or deadline is listed — [Techcelerator](https://techcelerator.co/)
- **Startarium (Impact Hub + ING):** the 2025 "Românii sunt antreprenori" pitch had 7 finalists and three prizes totalling €50,000; ING invested over €3M in Startarium over five years; no 2026–27 call confirmed — [StartupCafe](https://startupcafe.ro/startarium-criterii-bani-proiect-startup-htm-4012); [Știripesurse](https://www.stiripesurse.ro/ing-bank-a-investit-in-startarium-peste-trei-milioane-de-euro-pentru-dezvoltarea-continua-a-platformei-pentru-antreprenori_1835084.html)

### Inferences
| Route | Ticket | Stage needed | Next window (as of 5 Dec 2026) | Fit |
|---|---|---|---|---|
| Innovation Labs 2027 + EGV | share of up to €500k | idea/prototype, student team | Expected ~Mar 2027 (inferred from the 2026 cycle; unconfirmed) | **Best first step** |
| Techcelerator Founders Club / Startup Awards | network, credits | any | 14 Dec 2026; 25 Feb 2027 | Networking |
| Google for Startups / AWS credits | up to $200k/$350k; $100k | incorporated startup | rolling | Cloud backend costs |
| Startup Nation | ≤ 250,000 lei grant | new SRL + course | autumn 2026 session; 2027 not announced | Medium (budget risk) |
| Co-Creation Accelerator (28DIGITAL) | ≤ €250k for 3.5–7% equity | TRL 4, 2 FTE, industrial partner (e.g. a polling firm) | next 2027 cut-off not published | Good after a pilot partner signs |
| EIC Accelerator | ≤ €2.5M grant + €1–10M equity | TRL 6–8, company | short proposal any time; cut-offs 20 Jan / 17 Mar / 1 Sep / 4 Nov 2027 | 2027–28, after pilots |

### Gaps
- Not verified this session (search budget exhausted): EIC Pathfinder Open 2026/2027 deadlines (the official page showed only 2025 content), EIT Jumpstarter, ROSENC, Bitdefender/UiPath ecosystem programmes, university incubators (UPB, ASE), and the dates of Innovation Labs 2027 and Startarium 2026/27.

---

## 8. Business model canvas and a simple unit-economics example

### Takeaway
Sell **"Human Seal"**, hardware-attested proof that a living human is present right now, **as B2B hardware-as-a-service plus a per-check API**. Illustrative numbers at 10k units: a Pod costs ≈ €36 to make (≈ €40 landed) and rents for €19/month including 500 checks. That gives ≈ €14 gross profit per Pod-month (~73% gross margin) and a marginal cost of ≈ €0.01 per check. It undercuts Didit's €0.086 liveness and is far below IDV prices (€0.28–1.63). The fixed €25–35k for certification and tooling is recovered after ≈ 1,800–2,500 Pod-months (≈ 50–70 Pods on 3-year contracts). All unit-economics figures below are illustrative assumptions built on the sourced inputs above.

### Cited Findings
- Price benchmarks used: Didit passive liveness $0.10 / active $0.15 / KYC $0.33; Veriff $0.80–1.89 with $49–209 minimums; Sumsub $1.35–1.85 with $149–299 minimums; AWS face liveness ~$0.01; reCAPTCHA $0.001 above 100k — [Didit](https://www.didit.me/pricing); [Veriff](https://www.veriff.com/pricing); [Sumsub](https://sumsub.com/pricing/); [FintechSpecs](https://fintechspecs.com/blog/iproov-pricing-per-check-cost-alternatives/); [Google Cloud](https://docs.cloud.google.com/recaptcha/docs/billing-information)
- Cost inputs: the silicon, enclosure and certification sources in section 1.
- Funding/credit inputs: Google for Startups credits up to $200k/$350k (AI), AWS up to $100k — [Techcelerator](https://techcelerator.co/)

### Inferences
**Business model canvas (filled for the beachhead)**

| Block | Content |
|---|---|
| Customer segments | (1) Market-research, polling and civic-consultation panels in RO/CEE (beachhead); (2) event/hackathon/conference organisers (showcase); later (3) agentic-commerce merchants and payment providers; (4) EUDI/RO Wallet ecosystem relying parties; (5) regulated KYC (banks/fintech) |
| Value proposition | "A living human answered this, now." A signed, time-locked physiological response to unpredictable stimuli that an LLM, replayed recording or virtual camera cannot produce. No identity, no stored biometrics, a pass/fail token. Fails closed to INCONCLUSIVE with a non-biometric fallback |
| Channels | Direct B2B sales in Bucharest; pilots via Innovation Labs/UPB/HackItAll; JS SDK + REST API docs; venue Pods; mailed Pulse Keys to premium panelists |
| Customer relationships | Pilot → annual contract; dashboard with "humanness rate" per survey/event; public attack-ladder transparency report |
| Revenue streams | Pod HaaS €19/month incl. 500 checks; overage €0.05/check; Pulse Key panel bundle at €0.25–0.50 per attested session (or sale at €39–59); kiosk €1,500 + €49/month; later per-check API for agentic step-up (€0.02–0.10) |
| Key resources | Firmware and signing protocol (ATECC608 key per device), sensor-fusion scoring, attack-ladder test suite, certifications (CE/RED, later ISO 30107-3), DPIA |
| Key activities | Hardware DFM and certification; red-teaming against AI agents and replay/injection; SDK maintenance; pilots |
| Key partners | EMS/PCBA in China or Romania; LCSC/Mouser; test lab (CE/RED); polling firms as design partners (also the Co-Creation "industrial partner"); UPB; EGV/Techcelerator; later EUDI wallet providers |
| Cost structure | COGS (≈ €18 key / ≈ €36 Pod at 10k); one-off €15–30k compliance + €3–9k tooling; cloud (minimal; credits); salaries; support/returns |

**Illustrative unit economics (my assumptions, EUR, 10k-unit scale)**

*Pod as a service (venue/panel facility):*
- Landed device cost: €36 COGS + ~€4 shipping/provisioning/warranty reserve ≈ **€40**, amortised over 36 months = **€1.11/month**.
- Price: **€19/month incl. 500 checks** (effective €0.038/check).
- Monthly costs per Pod: device €1.11 + cloud verification/logging 500 × ~€0.001 = €0.50 + support/ops ~€3.00 + payment/admin ~3% = €0.57 → **≈ €5.20**.
- **Gross profit ≈ €13.80/Pod-month (~73%)**; marginal cost ≈ **€0.010 per check** vs price €0.038 (or €0.05 on overage).
- Fixed costs of certification + tooling ≈ €25–35k ÷ €13.80 ≈ **1,800–2,500 Pod-months** to recover, i.e. **≈ 50–70 Pods on 36-month contracts**.

*Pulse Key for remote panelists:*
- Key landed ≈ €18 COGS + €3 shipping = **€21**, lent to the panelist.
- Panel firm pays **€0.50 per attested complete**; a panelist doing 4 surveys/month → €2/month → device payback in ~10.5 months; over 36 months ≈ €72 revenue vs €21 + ~€0.15 cloud → **~70% contribution margin**, before panel churn and lost keys. At €0.25/complete the payback doubles to ~21 months, so price low only if the key is sold to the panelist.
- *Alternative consumer sale:* Key at €49 ex-VAT; 25% channel → €36.75 net; minus €21 landed → **€15.75 gross (43%)**; relying parties then pay €0.02–0.05 per check through the API.

*Price positioning vs the market (per check):* CAPTCHA €0.001 < **Human Seal €0.04–0.50** (depending on model) ≈ Didit liveness €0.09–0.13 < iProov €0.14–1.87 < IDV €0.28–1.63. The pitch line: "Cheaper than identity, stronger than a webcam, and it never learns who you are."

*Sanity checks for the slide:*
- Hardware margin is not the business; the recurring per-check/subscription revenue is (gross margin ≈ 70%+ in both models).
- The dominant risks to these numbers: certification cost overrun, radar module price (±€9 per Pod), human-relay attacks reducing perceived value, and slow B2B sales cycles.

### Gaps
- No sourced cost-per-complete for Romanian panels, so the €0.25–0.50/session price is a hypothesis to validate in customer interviews.
- Cloud cost per check (€0.001) and support cost (€3/Pod-month) are assumptions, not sourced.
- A bottom-up SAM/SOM for Romania/CEE could not be built without panel-industry data.
