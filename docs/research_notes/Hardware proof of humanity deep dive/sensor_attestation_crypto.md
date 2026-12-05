# Cryptographically attesting that a body-sensor reading is genuine, fresh and from a real body (security design guide, as of 5 Dec 2026)

Scope: the cryptography and security engineering for a hackathon device (ESP32 + PPG/ECG/GSR/breath/radar + random light/sound stimuli). The earlier notes (`Proof of humanity beyond CAPTCHA.md` and `hardware_hackathon_sensors.md`) already cover sensor parts, prices, published sensor spoofs (ECG injection 81%, PPG-from-video 0.62, radar actuators >80%, MetaHeart >98%), Ghost Talk EMI injection, the basic nonce → schedule → sign protocol sketch, and the ATECC608 ESP-IDF example. They are not repeated here except where a number is needed for the threat model.

Method note: the session's shared web-search budget ran out partway through the research. Later facts were checked by fetching primary pages (vendor docs, RFCs, GitHub, papers) directly. Where a fetch failed, the claim is either marked "(search snippet only)" or moved to Gaps. Integration times and build plans are my own estimates and are labelled as inferences.

---

## 1. What cryptography can and cannot guarantee about a sensor reading

### Takeaway
Signing proves *which key* (and therefore which device, if the key cannot leave its chip) produced a byte string, that the bytes were not changed, and, together with a server nonce, a monotonic counter and a time window, that they were produced *after* a given moment and only once. It proves nothing about what the analog front end was touching. The trust chain ends at the microcontroller's ADC/I²C pins, so "a living body" has to be argued by physics and physiology (unpredictable stimuli, closed-loop timing, cross-sensor coherence), not by cryptography. Every serious precedent (World Orb, Pixel C2PA, iProov) pairs a signing key with separate liveness or anti-spoof machinery for exactly this reason.

### Cited Findings
- The IETF remote-attestation architecture separates roles: the **Attester** produces Evidence, the **Verifier** appraises it against policy, the **Relying Party** acts on the Attestation Result, and **Endorsers/Reference Value Providers** (typically manufacturers) supply what the Verifier needs. It defines a "Passport" model (Attester carries the result to the Relying Party) and a "Background-Check" model (Relying Party forwards Evidence to the Verifier). Published January 2023 — [RFC 9334](https://www.rfc-editor.org/rfc/rfc9334.html)
- RFC 9334 freshness options: signed timestamps (needs a trustworthy clock, which "might not be available in some use cases"), **nonces from the appraiser**, which give only a "rough" epoch (claims were signed after the nonce was generated) and require the appraiser to keep per-nonce state, or **epoch IDs** distributed to both sides — [RFC 9334](https://www.rfc-editor.org/rfc/rfc9334.html)
- The Entity Attestation Token (EAT, RFC 9711, April 2025, Standards Track) is a CWT or JWT carrying attestation claims; freshness is the `eat_nonce` claim (examples use 12 random bytes, base64url) — [RFC 9711](https://www.rfc-editor.org/rfc/rfc9711.html). A rejected erratum argued that an **Attester-generated nonce gives no replay protection** because the Attester can replay old evidence, so nonces should come from the relying side — [RFC 9711 errata list](https://www.rfc-editor.org/errata_search.php?rfc=9711)
- World's Orb signs every iris code in a secure element "to make sure they originate from a legitimately provisioned Orb", **but** spoof detection is a separate subsystem: NIR LEDs at 740/850/940 nm, a wide-angle NIR camera, a 3D time-of-flight camera and a thermal camera, plus a separate security PCB whose tamper detection "can deactivate the device upon intrusion" — [World whitepaper: The Orb](https://worlddao.gitbook.io/worlddao-white-paper/technical-implementation/the-orb)
- Pixel 10 signs C2PA Content Credentials with keys generated in Android StrongBox on the Titan M2 chip, certified only after Android Key Attestation proves the key was made in that hardware; the trust chain starts at verified boot, a trusted clock in Tensor's secure environment produces signed timestamps offline, and the Pixel Camera app holds C2PA **Assurance Level 2** — [Google](https://blog.google/security/pixel-android-trusted-images-c2pa-content-credentials/)
- iProov's Flashmark makes the *stimulus* the freshness proof: the server (not the device) generates an unpredictable colour sequence that lights the face, sent with a time-limited session code, and the reflections must match; iProov says the sequence is never repeated for a user per service provider (vendor claim, no independent evaluation found) — [iProov blog](https://www.iproov.com/blog/the-replay-challenge), [iProov Genuine Presence Assurance](https://www.iproov.com/biometric-encyclopedia/genuine-presence-assurance)
- Analog sensors can be fed bogus signals without touching any digital interface: low-power EMI (<10 W) injected forged cardiac signals at 1–2 m (already in prior notes) — [Ghost Talk, IEEE S&P 2013](https://syssec.kaist.ac.kr/~yongdaek/doc/GhostTalk.pdf)
- A 2025 proposal for TEE-secured camera pipelines ("Signing Right Away") explicitly frames the weak point as the path from "silicon to silicon to signed file" and borrows the MIPI Camera Security Framework model (confidentiality, integrity, authentication, replay protection on the sensor bus) — [arXiv 2510.09656](https://arxiv.org/abs/2510.09656)

### Inferences
- **What a signature over (nonce, schedule, features, timestamps, device ID, counter, firmware hash) does prove:**
  1. *Origin:* a holder of private key K produced it. If K was generated inside a secure element and is non-exportable, that means "secure element #X".
  2. *Integrity:* none of the fields changed after signing.
  3. *Freshness:* it was produced after the server issued the nonce. With the server's own clock, it was also produced before the deadline.
  4. *Uniqueness:* the server accepts each nonce once, and the monotonic counter must increase.
  5. *Binding:* the features cannot be cut and pasted onto another session's nonce or schedule.
  6. *Code identity (partly):* with secure boot plus a firmware hash in the bundle, the features were computed by approved firmware, as far as the boot chain resists fault injection (see section 6).
- **What it can never prove:**
  1. The ADC saw a living body rather than a signal generator, an actuator or EMI.
  2. Which person it was (identity).
  3. The person was not paid or coerced (the "human for hire" relay).
  4. The secure element was not opened in a lab.
  5. The sensor chip on the other side of an unauthenticated I²C/analog line is genuine.
- **The "signing oracle" problem:** a secure element signs whatever 32-byte digest the MCU hands it. If the attacker controls the MCU firmware or the I²C bus, the SE faithfully signs fabricated features. The SE therefore protects the key, not the meaning of the data. Secure boot, flash encryption and a disabled debug port are what stop the MCU from becoming an oracle.
- **Freshness must come from the verifier side** (server nonce), per RFC 9334's nonce model and the EAT erratum discussion. A device-chosen nonce alone is worthless against replay.
- **Pitch sentence:** "Cryptography proves *this device, this session, just now, unmodified*. Physiology argues *a body*. Nothing proves *a willing, unpaid human*. That last part is an economic and social problem, not a crypto one."
- **Analog hole (my inference, no source found):** the same gap exists for C2PA cameras. A signed photo of a screen is a genuinely signed photo, so capture-time signing proves provenance of pixels, not of the scene.

### Gaps
- No published formal model was found of "attested biosensing" that composes RATS-style evidence with physiological liveness; the composition above is my own.
- The MIPI Camera Security Framework itself was not opened; it is cited only via the SRA paper's abstract.

---

## 2. Secure elements and hardware roots of trust a student team can actually use

### Takeaway
For a 24–36 h build the fastest robust option is an **ATECC608 breakout (Adafruit, US$4.95, STEMMA QT/I²C)** on an ESP32-S3 with Espressif's `esp-cryptoauthlib` (ESP-IDF) or `ArduinoECCX08` (Arduino). Microchip's Trust&GO variant ships pre-provisioned with a key and certificate chain. The OPTIGA Trust M Shield2Go (~US$7) is a CC EAL6+-class alternative, but it is in the EUCLEAK blast radius. The NXP SE050 kit (~US$72–78) is strongest on paper but has long lead times. ESP32-S3's own DS peripheral is **RSA-only**. Native eFuse-key **ECDSA P-256** hardware exists only on newer Espressif chips (ESP32-H2, P4, C61, H21). The RP2350 offers TrustZone-M and signed boot, but its hacking challenge broke secure boot four different ways.

### Cited Findings

#### Microchip ATECC608 (A/B/C) and Trust&GO / TrustFLEX
- Adafruit ATECC608 breakout (product 4314), STEMMA QT/Qwiic, I²C: **US$4.95** (1–9 units), US$4.46 (10–99). Supports ECDH, AES-128, RNG, SHA-256/HMAC. "Once you lock" it the private key cannot be read out and the chip only answers challenge-response. No public full datasheet — [Adafruit](https://www.adafruit.com/product/4314)
- ATECC608B-TNGTLS (Trust&GO) comes "pre-configured and pre-provisioned with default thumbprint certificates and key"; the server verifies the chain — [Microchip Trust&GO TLS](https://www.microchip.com/en-us/products/security-ics/trust-platform/trust-and-go/trust-and-go-tls). Microchip lists ATECC608B-TNGTLS as "Not Recommended for new designs"; successor ATECC608C-TNGTLS — [ATECC608B-TNGTLS](https://www.microchip.com/wwwproducts/en/ATECC608B-TNGTLS), [ATECC608C-TNGTLS datasheet](https://www.mouser.com/datasheet/2/268/ATECC608C_TNGTLS_CryptoAuthentication_Data_Sheet_D-3478247.pdf)
- The CryptoAuth Trust Platform Development Kit **DM320118** has an on-board ATECC608B with Trust&GO — [Microchip online docs](https://onlinedocs.microchip.com/oxy/GUID-59F7F830-64CA-4EE1-A21D-C5745DEC9509-en-US-2/GUID-E415D16F-9798-45C1-A1F9-1A0A1845CC31.html)
- CryptoAuthLib exposes **two monotonic counters** (IDs 0 and 1) via `calib_counter_increment` / `calib_counter_read` ("Increments one of the device's monotonic counters") — [cryptoauthlib calib_counter.c](https://github.com/MicrochipTech/cryptoauthlib/blob/main/lib/calib/calib_counter.c)
- Espressif's `esp-cryptoauthlib` supports ESP32, C2, C3, C5, C6, C61, H2, P4 and S3; it needs ESP-IDF ≥ release/v5.0; it ships an `examples/atecc608_ecdsa` example and a utility to "configure, generate resources as well as provision" the chip — [espressif/esp-cryptoauthlib](https://github.com/espressif/esp-cryptoauthlib), [component registry example](https://components.espressif.com/components/espressif/esp-cryptoauthlib/examples/atecc608_ecdsa)
- `ArduinoECCX08` targets "Atmel/Microchip ECC508 and ECC608 crypto chips" (139 commits, no tagged releases shown) — [arduino-libraries/ArduinoECCX08](https://github.com/arduino-libraries/ArduinoECCX08). SparkFun's ATECC608A Arduino library supports only SAMD21 boards (prior notes) — [The Pi Hut](https://www.thepihut.com/products/sparkfun-cryptographic-co-processor-breakout-atecc608a-qwiic)

#### NXP EdgeLock SE050
- Common Criteria **EAL 6+** "up to OS level". ECC curves: NIST up to 521 bits, Brainpool, Twisted Edwards, Montgomery. RSA up to 4096 bits. "Secure binding with host MCU/MPU, and bus encryption" via GlobalPlatform **SCP03** (AES-128/192/256). An application note covers key attestation. Plug & Trust middleware for Linux/RTOS/Android/Zephyr — [NXP SE050](https://www.nxp.com/products/SE050)
- OM-SE050ARD-E Arduino-header kit: about **US$72–78** per unit; Future Electronics showed 0 stock and a 13-week lead time, Avnet a 91-week lead time — [Future Electronics](https://www.futureelectronics.com/p/5159367), [Avnet](https://www.avnet.com/americas/product/nxp/om-se050ard-e/evolve-57690039), [NXP OM-SE050](https://www.nxp.com/OM-SE050)

#### Infineon OPTIGA Trust M
- Shield2Go board: **£6.70** (DigiKey UK, ex VAT) / **US$7.11**; Mouser describes it as having a "ready-to-use Arduino library"; the OPTIGA Trust Adapter for Arduino headers costs about €45 — [DigiKey UK](https://www.digikey.co.uk/en/products/detail/infineon-technologies/OPTIGATRUSTMV3S2GOTOBO1/15761865), [Mouser](https://www.mouser.co.za/infineon-optiga-m-shield2go-board), [DigiKey AT adapter](https://www.digikey.at/en/products/detail/infineon-technologies/OPTIGATRUSTADAPTERTOBO1/24420434)
- Host library is MIT-licensed, tagged for ECC/ECDSA/ECDHE/Brainpool/RSA and "protected-i2c"; host platforms listed: Native, FreeRTOS, Linux, Zephyr; an `azure-esp32-optiga-trust` repo exists — [Infineon/optiga-trust-m](https://github.com/Infineon/optiga-trust-m)

#### Espressif on-chip options
- **ESP32-S3 Digital Signature (DS) peripheral = RSA only.** It signs with AES-encrypted RSA key parameters stored in flash; the AES key is derived by the HMAC peripheral from an eFuse key that only DS can read. Six eFuse blocks (4–9) can hold HMAC keys, each with a key-purpose field — [ESP-IDF DS (S3)](https://docs.espressif.com/projects/esp-idf/en/v6.0.2/esp32s3/api-reference/peripherals/ds.html), [ESP-IDF HMAC (S3)](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32s3/api-reference/peripherals/hmac.html)
- ESP-IDF security overview for S3: "RSA_DS peripheral … software never has access to the private key"; JTAG is disabled once security features are on; UART download drops to Secure Download mode and can be permanently disabled — [ESP-IDF security (S3)](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/security/security.html)
- **Secure Boot v2 on ESP32-S3 uses RSA-PSS (RSA-3072).** Up to three public-key digests are stored in eFuse and can be permanently revoked individually. Aggressive revocation "could also brick the device permanently". Enabling it disables the ROM USB-OTG stack (no USB DFU/serial-emulation updates). `idf.py flash` stops flashing the bootloader — [ESP-IDF Secure Boot v2 (S3)](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/security/secure-boot-v2.html)
- **Flash encryption (S3)** uses XTS-AES-128 or -256 and has Development and Release modes. In development mode it can be disabled only "one time per chip". "If flash encryption was enabled accidentally, flashing of plaintext data will soft-brick the ESP32-S3". Pair it with Secure Boot — [ESP-IDF Flash Encryption (S3)](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/security/flash-encryption.html)
- **ECDSA peripheral with an eFuse-held private key** exists on ESP32-H2 (P-256 only by default from chip revision 1.2), ESP32-P4 (eFuse blocks 4–9 or Key Manager), ESP32-C61 (supports RFC 6979 deterministic signatures, key written with `esp_efuse_write_key()` and purpose `ESP_EFUSE_KEY_PURPOSE_ECDSA_KEY`) and ESP32-H21. The key is "accessible only to the hardware peripheral" — [ESP-IDF ECDSA H2](https://docs.espressif.com/projects/esp-idf/en/v6.1/esp32h2/api-reference/peripherals/ecdsa.html), [P4](https://docs.espressif.com/projects/esp-idf/en/latest/esp32p4/api-reference/peripherals/ecdsa.html), [C61](https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32c61/api-reference/peripherals/ecdsa.html)
- `esp_secure_cert_mgr` stores the device cert, CA cert and DS ciphertext in an `esp_secure_cert` partition. On chips with HMAC (C3, S2, S3, C6, H2) it can **derive an ECDSA secp256r1 key via PBKDF2-HMAC-SHA256 (2048 iterations) from an eFuse key with `HMAC_UP` purpose**. Provisioning uses `configure_esp_secure_cert.py` — [espressif/esp_secure_cert_mgr](https://github.com/espressif/esp_secure_cert_mgr)

#### Raspberry Pi RP2350
- Security features: Arm TrustZone for Cortex-M; "optional boot signing, enforced by on-chip mask ROM, with key fingerprint in OTP"; protected OTP for a boot-decryption key; hardware SHA-256; "hardware mitigations for fault injection attacks" — [Raspberry Pi RP2350](https://www.raspberrypi.com/products/rp2350/)
- Hacking challenge results: the prize was doubled to US$20,000 and paid in full to four winners. Attacks:
  - Aedan Cullen: OTP supply drop that enables debug. Erratum E16, "no mitigation".
  - Marius Muench: voltage glitch during a USB-bootloader reboot that runs unsigned RAM code. E20, mitigated by setting `BOOT_FLAGS0.DISABLE_WATCHDOG_SCRATCH`.
  - Kévin Courdesses: laser fault through the ground-down die back that makes the hash cover attacker data. E24, no mitigation.
  - IOActive: FIB/passive-voltage-contrast readout of antifuse OTP. Recommended fix is "chaffing".
  - Hextree (outside the contest): EMFI double fault that bypasses OTP locks. E21, mitigated by disabling the BOOTSEL USB interfaces.

  Sources: [Raspberry Pi results](https://www.raspberrypi.com/news/security-through-transparency-rp2350-hacking-challenge-results-are-in/), [USENIX WOOT '25](https://www.usenix.org/conference/woot25/presentation/muench). A further "double glitch" secure-boot bypass was presented at 39C3 (Dec 2025) — [media.ccc.de](https://media.ccc.de/v/39c3-of-boot-vectors-and-double-glitches-bypassing-rp2350-s-secure-boot)

#### Open FIDO firmware that runs on maker boards
- **Pico FIDO2** (Pico FIDO + Pico OpenPGP) supports CTAP 2.1/CTAP1, WebAuthn and U2F on **RP2350 and ESP32-S3**. The project warns that flash contents "can be easily dumped, potentially revealing private/master keys". Its README claims Secure Boot support on RP2350 and ESP32-S3, but a fork's feature table lists ESP32-S3 secure boot as TODO. The librekeys fork preserves the last community edition (9 Dec 2025) after the original repo was removed — [librekeys/pico-fido2](https://github.com/librekeys/pico-fido2), [polhenarejos/pico-fido](https://github.com/polhenarejos/pico-fido), [distrilab fork](https://git.distrilab.fr/librekeys/pico-fido2)
- Token2 sells RP2350 keys on modified pico-fido firmware ("not recommended for production use") and is moving to the open **RS-Key** firmware — [Token2 Pico](https://token2.com/pico), [RS-Key](https://github.com/TheMaxMur/RS-Key)
- **Google OpenSK** (Rust): "proof-of-concept and a research platform … NOT meant for a daily usage". The current branch is not FIDO-certified (the CTAP 2.0 version was). It runs on Nordic nRF52840 boards/dongles — [google/OpenSK](https://github.com/google/OpenSK)

### Inferences

#### Comparison table (prices sourced above; integration times are my estimates for a student who has used ESP-IDF or Arduino before)

| Root of trust | Signature alg. | Unit cost | Where key lives | Integration time (est.) | Best for | Main caveat |
|---|---|---|---|---|---|---|
| ATECC608 breakout + ESP32-S3 (`esp-cryptoauthlib` / `ArduinoECCX08`) | ECDSA P-256 | US$4.95 | SE slot, non-exportable once locked | **2–4 h** to first verified signature | **Default choice** | Config lock is permanent: buy 2–3 boards. ATECC508A laser key extraction is published (section 6) |
| ATECC608B/C Trust&GO (TNGTLS) | ECDSA P-256 + factory cert chain | not found (chip) | Pre-provisioned slot 0 | 3–5 h (cert parsing adds time) | Showing a real manufacturer-rooted chain | 608B is NRND; finding a breakout in RO is unverified |
| OPTIGA Trust M Shield2Go | ECC (NIST/Brainpool), RSA | ~US$7 | SE | 4–8 h (fewer ESP32 examples) | Shielded (encrypted) I²C story | EUCLEAK says the Infineon crypto library is affected |
| NXP SE050 (OM-SE050ARD-E) | ECC incl. Edwards/Montgomery, RSA-4096 | ~US$72–78 | SE, CC EAL6+ | 6–12 h (Plug & Trust middleware is heavy) | SCP03-encrypted host bus, key attestation | Lead times of 13–91 weeks: too late for this hackathon unless already owned |
| ESP32-S3 HMAC peripheral (eFuse key, `HMAC_UP`) | HMAC-SHA256 (symmetric) | 0 (on-chip) | eFuse | **1–2 h** | Fallback if no SE arrives | Server must hold the same secret, so a server breach means forgery. eFuse burn is irreversible |
| ESP32-S3 DS peripheral | RSA (≤ 4096) | 0 | eFuse-wrapped in flash | 4–8 h (`esp_secure_cert_mgr` provisioning) | No extra chip, asymmetric | RSA only; provisioning tooling is fiddly |
| ESP32-H2 / P4 / C61 ECDSA peripheral | ECDSA P-256 | dev board | eFuse, hardware-only | 2–4 h | Single-chip asymmetric P-256 | S3 does not have it; needs a different board |
| RP2350 (Pico 2) TrustZone + signed boot | ECDSA (boot) + software | not found | OTP / flash | 6–12 h for a TrustZone-split design | Pedagogy, and the "we read the hacking-challenge paper" story | Secure boot publicly broken (E16/E24 unmitigated) |
| TPM 2.0 module (on a Raspberry Pi) | ECDSA/RSA | not found | TPM | 4–8 h (tpm2-tools) | Linux host as the device | TPM-Fail history; extra Linux SBC |
| Pico FIDO2 on ESP32-S3 / RP2350 | ECDSA (FIDO) | 0 | Flash (dumpable) | 3–6 h to enumerate as a security key | "Our sensor box is a passkey" demo | Keys in flash; no hardware SE |

- **Recommendation:** use ESP32-S3 + Adafruit ATECC608 as the attested signer. Optionally burn Secure Boot v2 + flash encryption on a *spare* board in Development mode to show the hardening, never on the only demo board. Fall back to the S3 HMAC peripheral if the SE is missing on the day.
- **Curve choice:** ECDSA P-256 is the one curve every cheap SE above, the newer Espressif ECDSA peripherals and WebCrypto all support. Ed25519 is attractive and WebCrypto supports it (section 3), but the ATECC608 family is, as far as I know, a P-256 device (unverified here: no public full datasheet). Only the SE050's "Twisted Edwards" support points to Ed25519 in hardware.
- **Ready-made boards:** Arduino boards that already carry an ATECC608A (e.g. Nano 33 IoT, Nano RP2040 Connect, MKR WiFi 1010) would skip wiring entirely. That is general knowledge, not verified in this session (see Gaps).

### Gaps
- Microchip's product pages and the ATECC608B datasheet timed out or returned 403, so I could not verify: the maximum counter value, the "IO protection key" (encrypted I²C reads), the curve list, chip unit prices, and which slots are free on Trust&GO parts.
- Romanian availability (Optimus Digital, Sigmanortec, Robofun, eMAG) of ATECC608, OPTIGA Trust M and SE050 boards was not checked; the earlier notes also found none.
- I did not verify that Espressif's ESP32-WROOM-32SE module (ESP32 with integrated ATECC608A) is still sold, nor its price.
- TPM 2.0 module prices (e.g. Infineon SLB9672 boards for Raspberry Pi) and the RP2350/Pico 2 price were not retrieved.
- Function names in `ArduinoECCX08` (e.g. `ecSign`) could not be confirmed from the repo landing page. Check `src/ECCX08.h` before coding.

---

## 3. Protocol: nonce challenge-response, nonce-derived stimulus schedule, signing, web verification, relays and counters

### Takeaway
The protocol that a team can ship in a day has seven steps:
1. The server issues a single-use 32-byte nonce with a deadline.
2. The device draws its own secret randomness from the SE's TRNG and derives the stimulus schedule from *both* the nonce and that randomness.
3. The device runs the stimuli and closes the loop locally, at microsecond precision, on its own clock.
4. It increments a monotonic counter.
5. It signs a compact canonical bundle with ECDSA P-256 (the signature is a raw 64-byte r‖s).
6. The server verifies signature, nonce, window, counter and physiology.
7. The server returns only a verdict or token.

WebCrypto verifies raw r‖s natively. Python needs DER conversion. Network round-trip time cannot localise a device (1 ns ≈ 15 cm, so real distance bounding needs UWB-class hardware), and the "human for hire" attack is the distance-bounding literature's *terrorist fraud*, which no timing check stops.

### Cited Findings
- WebCrypto ECDSA signatures are "the `r` and `s` values … each in big-endian byte arrays … concatenated", i.e. **IEEE P1363 format**, which "differs from the X.509 signature structure, which is the default format produced by … OpenSSL". `SubtleCrypto.sign` supports RSASSA-PKCS1-v1_5, RSA-PSS, ECDSA, **Ed25519** and HMAC; "for Ed25519 the digest algorithm is always SHA-512" — [MDN SubtleCrypto.sign](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/sign)
- Python `cryptography`: `encode_dss_signature(r, s)` "Creates an ASN.1 encoded Dss-Sig-Value (as defined in RFC 3279) from raw r and s values", and `decode_dss_signature` goes the other way, both in `cryptography.hazmat.primitives.asymmetric.utils` — [cryptography.io](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/utils/)
- Node.js `crypto.sign(null, data, key)` / `crypto.verify(null, data, key, sig)` is the pattern for Ed25519 keys — [Node.js crypto docs](https://nodejs.org/api/crypto.html)
- Apple App Attest: the app creates a key and gets an attestation object over a **server-issued challenge** ("a challenge avoids replay attacks"). Later each request carries an assertion whose **counter** must be strictly greater than the last stored value per key ID. Apple also recommends checking receipt creation time within five minutes — [Apple: Establishing your app's integrity](https://developer.apple.com/documentation/devicecheck/establishing-your-app-s-integrity), [Apple: Assessing fraud risk](https://developer.apple.com/documentation/devicecheck/assessing-fraud-risk), counter rule from a third-party guide and library — [warden-supreme](https://a-sit-plus.github.io/warden-supreme/technical/ios), [bas-d/appattest](https://github.com/bas-d/appattest)
- WebAuthn authenticator data carries a 4-byte **signCount** ("Servers may optionally use this counter to detect authenticator cloning"; 0 if unsupported) and flags **UP** (user present) and **UV** (user verified "through a biometric, PIN, or other method") — [MDN Authenticator data](https://developer.mozilla.org/en-US/docs/Web/API/Web_Authentication_API/Authenticator_data)
- Play Integrity binds a token to a request via `requestHash` (standard) or `nonce` (classic) plus `timestampMillis`, and the server must check that both match and are fresh — [Android Play Integrity verdicts](https://developer.android.com/google/play/integrity/verdicts)
- Distance bounding (Brands and Chaum, EUROCRYPT '93): "a timing error of 1 ns corresponds to a distance error of 15 cm" — [Wikipedia: Distance-bounding protocol](https://en.wikipedia.org/wiki/Distance-bounding_protocol)
- Fraud classes:
  - **Distance fraud:** an untrusted prover shortens the measured distance.
  - **Mafia fraud:** an external attacker relays between an honest prover and verifier.
  - **Terrorist fraud:** "a dishonest prover collaborates with an external attacker" without revealing its long-term secret.

  A prover processing delay of ~100 ns already allows up to ~15 m of cheating, and practical designs need slot durations under ~100 ns and dedicated hardware (the prototype had ~19.5 ns prover delay) — [Low-Power Distance Bounding, arXiv 1404.4435](https://arxiv.org/abs/1404.4435)
- Search snippets from the distance-bounding literature describe UWB (802.15.4) radios as the usual physical layer, with ~10 cm resolution; I could not tie the snippet to one specific paper, so treat it as background. One candidate source: [Springer chapter on distance bounding](https://link.springer.com/chapter/10.1007/978-3-030-10591-4_7)
- ESP32-C61's ECDSA peripheral supports RFC 6979 deterministic nonces; the randomised mode needs the hardware RNG enabled — [ESP-IDF ECDSA C61](https://docs.espressif.com/projects/esp-idf/en/v5.5.2/esp32c61/api-reference/peripherals/ecdsa.html)
- Human labour markets already sell "authentication circumvention" to AI agents (median US$25 per bounty; from prior notes) — [Mehta 2026](https://arxiv.org/abs/2602.19514)

### Inferences

#### Protocol v1 (buildable in ~6–10 h on top of working sensors)

```
Browser/UI            Server (Node or FastAPI)                 Device (ESP32-S3 + ATECC608)
  |-- POST /session --->|  sid, nonce=rand(32), t_issue, deadline=t_issue+120 s
  |                     |  store {sid: nonce, used:false}
  |<-- {sid, nonce} ----|
  |-- nonce via WebSerial/BLE, or the device polls the server over Wi-Fi/TLS ------------>|
  |                                                   r_dev = SE TRNG (32 B)
  |                                                   seed  = SHA-256("sched"||nonce||r_dev)
  |                                                   schedule = derive(seed): 3 stimuli,
  |                                                     e.g. t in [8 s, 70 s], >= 15 s apart,
  |                                                     type in {LED-in-clip, tone, vibration}
  |                                                   run stimuli, sample sensors,
  |                                                     timestamp on device clock (µs)
  |                                                   ctr = SE counter0++  (monotonic)
  |                                                   bundle = CBOR/fixed-layout{
  |                                                     v, dev_id, sid, nonce, ctr, r_dev,
  |                                                     schedule, t0_us, t_end_us, fw_hash,
  |                                                     features{per-stimulus response
  |                                                       latency + amplitude, HR, RR series
  |                                                       summary, PAT median/IQR, RSA index,
  |                                                       SCR onsets, breath peaks},
  |                                                     raw_digest = SHA-256(raw buffer) }
  |                                                   sig = SE.sign(slot0, SHA-256(bundle))  // r||s
  |<------------------------------------------- {bundle, sig} ---------------------------|
  |-- POST /verify ---->|  1 parse; look up pubkey[dev_id]; reject if revoked
                        |  2 nonce == stored[sid] && !used; mark used (atomic)
                        |  3 now - t_issue <= 120 s; (t_end_us - t0_us) plausible
                        |  4 ctr > last_ctr[dev_id]; store ctr
                        |  5 ECDSA-P256 verify(sig, bundle)
                        |  6 recompute schedule from (nonce, r_dev); responses
                        |    time-locked to it; physiology coherence (section 5)
                        |  7 rate limit per dev_id; decide HUMAN / INCONCLUSIVE / LIKELY-BOT
                        |  8 return verdict or anonymous token; delete raw; keep {sid, verdict, ctr, sig}
```

- **Why mix the nonce with device randomness:** if the schedule depended on the nonce alone, anyone who sees the nonce (the browser, an AI agent driving it, a network observer) could compute the stimulus times and line up an *open-loop* signal generator. Mixing in `r_dev` from the SE's TRNG keeps the schedule secret until the bundle is revealed. Including `r_dev` in the signed bundle still lets the server check that the schedule was derived honestly, so it cannot be cherry-picked.
- **Unpredictability does not beat a closed-loop attacker.** A machine watching the LED can react within ~10 ms, so time-locking alone only defeats replay. Two countermeasures follow:
  - Deliver stimuli where only the body can perceive them: LED and vibration *inside* an opaque finger clip, tone through earphones.
  - Score joint physiology that a simple actuator does not produce (section 5).
- **All "time-locking" happens on the device clock.** Server-side timing only bounds freshness (minutes). Wi-Fi/Internet round-trip times are milliseconds, and light covers ~300 km per millisecond, so RTT says nothing about *where* the device is.
- **When distance bounding does matter:** for a kiosk, the verifier owns the sensor booth and the question becomes binding a user's phone to that booth. That needs NFC/UWB-class secure ranging (ns timing), which is out of hackathon scope. Show a QR code containing the `sid` instead, scanned at the booth.
- **Terrorist fraud is the right name** for the paid human relay. A legitimate human (prover) cooperates with the bot (attacker) without handing over any secret, and the distance-bounding literature treats it as the hardest class. Mitigations are economic and procedural, not cryptographic: rate limits per device and per person, a staffed or co-located kiosk, a per-event "one human, one pass" nullifier (section 4).
- **Counters vs nonces:** the nonce (server state, single use) is the primary anti-replay. The SE's monotonic counter is defence in depth:
  - it catches a database restore or a cloned-key replay across servers;
  - it gives forensic ordering;
  - a jump or reuse signals a cloned device (the same logic as WebAuthn signCount and App Attest).
- **ECDSA hygiene:**
  - Let the SE generate the per-signature nonce (or use RFC 6979). Never hand-roll k on the MCU; a reused k leaks the key (general cryptographic knowledge).
  - ECDSA signatures are malleable (s ↔ n−s), so deduplicate on `sid`/`nonce`/`ctr`, never on the signature bytes.
  - Sign the exact bytes the server will parse: a fixed binary layout or deterministic CBOR, not re-serialised JSON.

#### Code pointers (illustrative; check against the library versions you install)

Device (ESP-IDF + esp-cryptoauthlib; function names follow CryptoAuthLib's `atcab_*` API, and `atcab_counter_increment` corresponds to the `calib_counter_increment` source above):
```c
uint32_t ctr; uint8_t digest[32], sig[64], r_dev[32];
atcab_random(r_dev);                         // SE TRNG -> schedule secret
/* ... derive schedule, run stimuli, extract features, then increment the counter
   and write ctr into the bundle before hashing it ... */
atcab_counter_increment(0, &ctr);            // monotonic counter 0
mbedtls_sha256(bundle, len, digest, 0);      // or atcab_sha()
atcab_sign(0, digest, sig);                  // slot 0 private key -> raw r||s (64 B)
```
Server, browser or Node ≥ 18 (WebCrypto takes raw r‖s and hashes the message itself, so pass the bundle bytes, not the digest):
```js
const key = await crypto.subtle.importKey('raw', pub65 /* 0x04||X||Y */,
  { name: 'ECDSA', namedCurve: 'P-256' }, false, ['verify']);
const ok = await crypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, key, sig64, bundleBytes);
```
Server, Python (convert r‖s to DER first):
```python
from cryptography.hazmat.primitives.asymmetric import ec, utils
from cryptography.hazmat.primitives import hashes
pub = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), b"\x04" + xy64)
der = utils.encode_dss_signature(int.from_bytes(sig64[:32], "big"), int.from_bytes(sig64[32:], "big"))
pub.verify(der, bundle_bytes, ec.ECDSA(hashes.SHA256()))   # raises InvalidSignature
```
Node's classic API (`crypto.verify('sha256', data, { key, dsaEncoding: 'ieee-p1363' }, sig)`) should also accept raw r‖s. I know this from general Node.js knowledge, but the docs fetch truncated before that section.

#### Optional standards wrapper
Emit the verdict as an EAT-style JWT with `eat_nonce`, `ueid` (device ID) and custom claims (`liveness`, `fw_hash`). Judges recognise "RFC 9711". The device bundle is the RATS Evidence, the server is the Verifier, and the website is the Relying Party (Passport model).

### Gaps
- No published protocol was found that specifically derives physiological stimulus schedules from a verifier nonce and signs the response. The closest analogues are iProov Flashmark (server-generated colour sequences) and the patent family in the prior notes (US 9794260).
- The exact Node.js `dsaEncoding` wording was not retrieved.
- I found no benchmark for ATECC608 sign latency on ESP32 in this session. My expectation of tens of milliseconds is unverified and should be measured.

---

## 4. Standards and precedents: FIDO2/WebAuthn, Play Integrity/App Attest, C2PA, RATS/EAT, World Orb, iProov

### Takeaway
None of these standards proves "a living body". Each proves *device/app integrity plus freshness*, and the products bolt liveness on separately. The most demo-friendly reuse is:
- WebAuthn's **UV flag** semantics: the sensor box acts as an authenticator that sets UV only when the live-body test passed. Feasible with pico-fido on ESP32-S3, but keys sit in dumpable flash, and browsers generally drop custom extensions, so sensor features cannot ride inside WebAuthn.
- C2PA **custom assertions**: they can carry signed sensor summaries next to media.
- EAT/RATS: the vocabulary for the architecture slide.

### Cited Findings
- **WebAuthn extensions:** browsers are only *permitted* ("MAY") to forward unrecognised extensions, "ignoring an extension is never considered a failure", and in practice "most clients choose to discard unknown extensions". A 2025 issue proposes "authenticator-only extensions" to fix this — [W3C public-webauthn, Oct 2025](https://lists.w3.org/Archives/Public/public-webauthn/2025Oct/0013.html), [Aug 2025 thread](https://lists.w3.org/Archives/Public/public-webauthn/2025Aug/0066.html). MDN: "if a browser does not recognize a given extension, it will just ignore it"; authenticator extension outputs live in the authenticator data — [MDN Authenticator data](https://developer.mozilla.org/en-US/docs/Web/API/Web_Authentication_API/Authenticator_data), [MDN WebAuthn extensions](https://developer.mozilla.org/en-US/docs/Web/API/Web_Authentication_API/WebAuthn_extensions)
- WebAuthn attested credential data includes an **AAGUID** identifying the authenticator *model*, not the instance — [MDN Authenticator data](https://developer.mozilla.org/en-US/docs/Web/API/Web_Authentication_API/Authenticator_data)
- Open authenticator firmware: Pico FIDO2 (RP2350, ESP32-S3; CTAP 2.1; keys in dumpable flash), OpenSK (research, nRF52840), RS-Key (RP2350) — see section 2 sources: [pico-fido2](https://github.com/librekeys/pico-fido2), [OpenSK](https://github.com/google/OpenSK), [RS-Key](https://github.com/TheMaxMur/RS-Key)
- **Play Integrity** verdicts:
  - `MEETS_DEVICE_INTEGRITY`: on Android 13+, "hardware-backed proof that the device bootloader is locked" and a certified OS image.
  - `MEETS_STRONG_INTEGRITY`: on Android 13+, also security updates within the last year.
  - `MEETS_BASIC_INTEGRITY`: an unlocked bootloader is allowed.
  - `MEETS_VIRTUAL_INTEGRITY`: emulators for Play Games on PC.
  - Optional `recentDeviceActivity` levels (LEVEL_1 ≤10 standard requests/hour up to LEVEL_4 >50).
  - `appAccessRiskVerdict` flags apps that are `CAPTURING`, `CONTROLLING` or drawing `OVERLAYS`.

  Source: [Android Play Integrity verdicts](https://developer.android.com/google/play/integrity/verdicts)
- **Apple App Attest:** key attestation plus per-request assertions with a monotonic counter (section 3) — [Apple](https://developer.apple.com/documentation/devicecheck/establishing-your-app-s-integrity). Cloud phones that pass device attestation rent for US$0.10–0.50/h (prior notes) — [Malwarebytes/Group-IB](https://www.malwarebytes.com/?p=393115)
- **C2PA custom assertions:** label in reverse-domain notation (e.g. `com.mycompany.myproduct`), a `data` object holding "arbitrary information", optional `kind` of "Cbor", "Json", "Binary" or "Uri" — [CAI: Writing assertions and actions](https://opensource.contentauthenticity.org/docs/manifest/writing/assertions-actions). Rust SDK: [c2pa-rs](https://github.com/contentauth/c2pa-rs); JS: [c2pa-js](https://github.com/contentauth/c2pa-js) (prior notes)
- **C2PA hardware precedent:** Pixel 10 uses StrongBox/Titan M2 keys, Key Attestation-gated certificates, **one key and certificate per image** for unlinkability, a no-logging CA and a trusted on-device clock; Assurance Level 2 — [Google](https://blog.google/security/pixel-android-trusted-images-c2pa-content-credentials/)
- **IETF RATS/EAT:** RFC 9334 architecture (Jan 2023) and RFC 9711 EAT (Apr 2025), section 1 — [RFC 9334](https://www.rfc-editor.org/rfc/rfc9334.html), [RFC 9711](https://www.rfc-editor.org/rfc/rfc9711.html)
- **World Orb:**
  - The secure element signs iris codes (whitepaper).
  - The SE is "cryptographically paired to the NVIDIA Jetson during manufacturing", and some secure-element code was released while sensitive parts were forked for public use (search snippet only) — [Biometric Update, Mar 2024](https://www.biometricupdate.com/202403/worldcoin-makes-core-components-of-iris-biometric-imaging-software-open-source)
  - The security MCU source was removed from the public firmware; `orb-attest` was released (prior notes) — [worldcoin/orb-firmware](https://www.github.com/worldcoin/orb-firmware)
  - The mainboard is a Jetson Xavier NX carrier; an STM32 handles time-critical peripherals and boots the Jetson — [World whitepaper](https://worlddao.gitbook.io/worlddao-white-paper/technical-implementation/the-orb)
- **iProov Flashmark:** server-generated, never-repeated colour sequence with a time-limited session code; a replayed video shows the wrong colours (vendor claims) — [iProov](https://www.iproov.com/blog/the-replay-challenge). Virtual-camera injection attacks rose 2,665% in 2025 (prior notes) — [iProov report](https://www.iproov.com/press/annual-identity-verification-threat-intelligence-report)

### Inferences
- **The device as a custom FIDO authenticator** is feasible but only partly meaningful:
  - *What works:* fork Pico FIDO2 for ESP32-S3 and make `getAssertion` return UV=1 only after the on-device live-body test passes, the way fingerprint authenticators gate UV. Any website can then check `UV=1` and the AAGUID with zero custom server code. That is a strong "works with every browser today" demo.
  - *What does not work:* the website learns only "UV happened on an authenticator of model X". Sensor features cannot travel inside WebAuthn reliably, because browsers drop custom extensions. The flash-stored key is weaker than an SE.
  - *Hybrid:* the WebAuthn challenge = SHA-256(server nonce ‖ bundle hash). The separately uploaded signed bundle is then cryptographically tied to the passkey assertion.

  Integration estimate: 6–10 h, risky. A stretch goal only.
- **Play Integrity and App Attest** are the phone-world equivalent of section 3's protocol (server challenge, hardware-backed key, counter, freshness window, rate/activity signals). Cite them as proof that the design pattern is industry-standard. A phone-only variant (fingertip camera PPG) would use them, but rented attested cloud phones (US$0.10–0.50/h) show that device attestation is not humanness.
- **C2PA can carry sensor data:**
  - Put the signed liveness bundle, or its hash, into a custom assertion such as `ro.hackitall.liveness` with `kind: "Cbor"` inside the manifest of a selfie or video taken at the booth. That makes "this media was captured while a live-body test passed on device X" verifiable by any C2PA tool.
  - Doing this properly needs a C2PA signing certificate; a self-signed demo will show as untrusted in public validators (inference).
  - The Pixel "one key per image" pattern is a good privacy idea to copy: certify short-lived per-session keys with the long-term device key, so relying parties cannot link sessions.
- **The Orb is the best real-world analogue to cite.** It combines secure-element signing, secure-boot-style firmware control and tamper detection, *plus* multispectral, depth and thermal anti-spoofing. It still faces a market in sold credentials (about US$30 per World ID, prior notes). That is the same three-layer lesson: crypto, physics, economics.

### Gaps
- The W3C WebAuthn Level 3 text on attestation formats ("packed", "tpm", "android-key", "apple", "none") and FIDO Metadata Service was not fetched in this session. Attestation format details should be checked in the spec before claiming FIDO certification semantics.
- I could not confirm whether any 2026 browser forwards arbitrary authenticator extensions.
- The World Orb's secure-element part number and attestation key hierarchy were not found in open sources.

---

## 5. Zero-knowledge and privacy: proving "a live-body test passed" without revealing biometrics

### Takeaway
For a hackathon the privacy win is cheapest *without* heavy ZK:
- extract features on-device and send no raw waveforms;
- store only {session, verdict, counter, signature};
- hand the downstream site an unlinkable token (Privacy Pass, RFC 9578) or a Semaphore proof with a per-event nullifier.

A real zk-SNARK over the device signature is feasible as a stretch goal in **Noir**, whose P-256 ECDSA black-box proves in about **2 s in desktop Chrome and about 6 s on a mid-range Android phone**. Circom, SP1 and RISC Zero were reported "too heavy for browser" for P-256. zkML (EZKL) adds seconds-to-minutes and is not worth it in 24–36 h.

### Cited Findings
- **Semaphore V4:** a member proves group membership and casts a message with a **scope**. "The scope, together with the user's private key, is used to generate the nullifier", and "each user may only generate one valid proof" per scope. JS API: `generateProof(identity, group, message, scope)` and `verifyProof(proof)` from `@semaphore-protocol/proof` — [Semaphore docs: proofs](https://docs.semaphore.pse.dev/guides/proofs), [Semaphore docs](https://docs.semaphore.pse.dev/)
- Semaphore's official benchmarks (M2 Pro, 16 GB, Chrome 139, Node 23.10) present results only as charts — [Semaphore benchmarks](https://docs.semaphore.pse.dev/benchmarks). A third-party Semaphore-in-Noir port measured browser proofs of ~978 ms (1 member), ~1,543 ms (100) and ~1,844 ms (1,000) on an Intel i7 MacBook Pro, and reports Circom at ~200–300 ms in the browser — [HashCloak benchmarks](https://hashcloak.github.io/semaphore-noir-final-report/benchmarks.html)
- **Noir** has `std::ecdsa_secp256r1::verify_signature(pub_key_x: [u8;32], pub_key_y: [u8;32], signature: [u8;64], message_hash: [u8;32]) -> bool`, a black-box function that returns false for non-normalised signatures or off-curve keys — [Noir docs](https://www.noir-lang.org/docs/noir/standard_library/cryptographic_primitives/ecdsa_sig_verification)
- **P-256 proving benchmark:**
  - Noir UltraHonk (multi-thread): **2.06 s** in Chrome on an M1 MacBook and **~6 s** on a Samsung Galaxy A23.
  - Out of memory on iPhone 16/Pro Safari.
  - Circom, SP1 and RISC Zero: "Too heavy for browser".

  Source: [vladfdp/p256-proving-benchmark](https://github.com/vladfdp/p256-proving-benchmark). Base measured native Noir P-256 proving at ~1.1–2.1 s on cloud servers and WASM at 3.5–4× slower than native — [Base engineering blog](https://blog.base.dev/benchmarking-zkp-systems)
- **zkVMs:** a CPU-only benchmark on a 48-core AMD EPYC server put a Fibonacci (n=32768) workload at ~15 s (SP1) and ~17 s (RISC Zero) — [Starknet S-two benchmarks](https://docs.starknet.io/learn/S-two-book/benchmarks). SP1 has signature-verification precompiles (secp256k1, ed25519) that cut cycle counts 5–10× — [Succinct, Aug 2024](https://blog.succinct.xyz/sp1-benchmarks-8-6-24/)
- **zkML (EZKL):** one 2025 paper reports ~7.7–7.9 s per prove repetition across a MobileNet-v2 sweep (0.4–3.5M parameters; hardware not stated in the snippet) — [arXiv 2510.26576](https://arxiv.org/pdf/2510.26576). A vendor comparison argues EZKL's Halo2 arithmetisation adds gates for each addition — [Bionetta, arXiv 2510.06784](https://arxiv.org/abs/2510.06784v2)
- **Privacy Pass issuance (RFC 9578, June 2024):** one-round TokenRequest/TokenResponse. Two variants: a privately verifiable VOPRF (P-384, SHA-384) and a **publicly verifiable Blind RSA (2048-bit)** — [RFC 9578](https://www.rfc-editor.org/rfc/rfc9578.html). TypeScript implementation (prior notes): [cloudflare/privacypass-ts](https://github.com/cloudflare/privacypass-ts)
- **GDPR definitions:** *biometric data* is personal data "resulting from specific technical processing relating to the physical, physiological or behavioural characteristics of a natural person, which allow or confirm the unique identification" of that person (Art. 4(14)). *Data concerning health* is personal data "related to the physical or mental health … which reveal information about his or her health status" (Art. 4(15)) — [GDPR Art. 4](https://gdpr-info.eu/art-4-gdpr/). The EDPB view that deciding a *category* without unique identification falls outside Art. 9, and Romania's Law 190/2018 consent rule, are in the prior report — [EDPB 3/2019](https://edpb.europa.eu/sites/edpb/files/consultation/edpb_guidelines_201903_videosurveillance.pdf)

### Inferences
- **Privacy architecture, in order of effort:**
  1. *(30 min)* On-device feature extraction. Raw ECG/PPG never leaves the ESP32; the bundle carries only `raw_digest`, and the raw buffer is wiped after signing. The server stores `{sid, verdict, ctr, sig, timestamp}` and deletes features after scoring.
  2. *(2–4 h)* After a pass, the server issues a **Privacy Pass token** (publicly verifiable Blind RSA) or a short-lived signed JWT `{"human_present":true, "scope":…, "exp":…}` with no device ID. The relying site checks the issuer's signature and cannot link the token to the session (unlinkability holds for Blind RSA).
  3. *(4–8 h)* **Semaphore "one human, one pass per event":** the booth adds the user's identity commitment to a group after a pass. Later, the user proves membership with `scope = eventId`, so voting twice or claiming twice yields the same nullifier. This answers the "one hired human can't pass for 1,000 bots" question inside one scope, but it does not stop the same human being hired once per scope.
  4. *(stretch, 8–16 h)* **Noir circuit**:
     - private inputs: `bundle`, `sig`, `device_pk` (optionally hidden through a Merkle proof of membership in the device registry);
     - public inputs: `nonce`, `threshold`, `registry_root`;
     - circuit: `assert(verify_signature(pk_x, pk_y, sig, sha256(bundle)))`, then parse the score from fixed offsets and `assert(score >= threshold)`.

     Keep the bundle to ≤ 256 bytes so in-circuit SHA-256 stays cheap. Expected ~2–4 s in desktop Chrome, extrapolating from the 2.06 s P-256 figure plus hashing (inference). This hides even *which* device and *which* features from the relying party. It matters only if the relying party is not the same server that verified liveness.
- **Avoid in a hackathon:** RISC Zero/SP1 (no browser proving for P-256, minutes on a laptop CPU) and EZKL (proving a classifier over sensor features adds setup complexity for little pitch value). Use plain threshold logic inside Noir instead.
- **GDPR angle for the pitch:**
  - ECG/PPG/GSR are plausibly *data concerning health* even if never used for identification.
  - The design never builds a template that "allows or confirms unique identification", which supports the EDPB "category decision" reading.
  - Retention is pass/fail plus signature, and the token is unlinkable.
  - Say it as: "we can't leak your heartbeat because we never had it".

### Gaps
- Exact Semaphore V4 (Circom/Groth16) browser timings were in chart images I could not read.
- No laptop-specific EZKL or zkVM P-256 timing was found.
- No source was found for proof times of SHA-256 over ~256 bytes in Noir in the browser.

---

## 6. PUFs, tamper detection and sensor-fusion checks that are hard to synthesise jointly

### Takeaway
SRAM PUFs on ESP32/STM32 work in research. They need fuzzy extractors to cope with 15–25% raw bit noise and temperature drift, so a PUF is a nice talking point but a poor 24-hour dependency: an SE or eFuse key is simpler and stronger. The cheapest *physical* anti-synthesis lever is cross-sensor physiological coherence:
- ECG R-peak to finger PPG pulse arrival takes about **200 ± 10 ms** (seated, at rest) and shortens after exercise;
- heart rate speeds up on inhalation and slows on exhalation (respiratory sinus arrhythmia);
- R-peaks respect a refractory period.

An attacker has to synthesise all of these consistently, in closed loop, against stimuli hidden inside the sensor housing.

### Cited Findings
- An SRAM PUF authentication system on the **ESP32** (with error correction, ramp-rate effects) is the subject of a diploma thesis — [Lepuschitz, FH St. Pölten](https://phaidra.fhstp.ac.at/api/object/o:5828/download). A 2026 study compared SRAM-PUF temperature susceptibility on two closely related MCUs from 10–50 °C and found a fuzzy extractor makes authentication feasible — [arXiv 2603.15320](https://arxiv.org/abs/2603.15320)
- SRAM PUF raw error rates of **15–25%** against a target key-failure probability of **10⁻⁹** require strong error-correcting codes — [arXiv 1701.07320](https://arxiv.org/pdf/1701.07320). Measurements on >700 IoT MCUs quantify uniqueness — [TU Dresden](https://netd.inf.tu-dresden.de/papers/ksw-pcees-23.pdf). On RIOT OS, SRAM-PUF seeds gave 256-bit security and device-unique keys >128 bits on COTS MCUs with 64 kB SRAM — [arXiv 2301.07048](https://ar5iv.labs.arxiv.org/html/2301.07048)
- **Pulse arrival time** (ECG R-peak to PPG upstroke) for 13 young volunteers, seated at rest: ear **140 ± 20 ms**, finger **200 ± 10 ms**, toe **260 ± 20 ms**. Post-exercise finger: 180 ± 10 ms. Supine finger: 200 ± 10 ms. "PAT was shortest at the ear then finger and longest at the toe regardless of position or exercise status" — [Obata et al. 2017, PMC5292563](https://pmc.ncbi.nlm.nih.gov/articles/PMC5292563). PAT includes the pre-ejection period, not only transit time — [PubMed 33009445](https://pubmed.ncbi.nlm.nih.gov/33009445/)
- **Respiratory sinus arrhythmia:** "During inhalation the HR accelerates and during exhalation it decelerates", measurable from the R-R tachogram — [PMC7901929](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7901929/). Slower breathing gives larger RSA — [USPTO 9380948](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9380948)
- A forged-pulse check based on the heart's refractory period was proposed against EMI injection (prior notes) — [Ghost Talk](https://syssec.kaist.ac.kr/~yongdaek/doc/GhostTalk.pdf). HRV with PPG was used to reject fake ECG samples (prior notes) — [Karimian et al.](https://scholarworks.sjsu.edu/faculty_rsca/1789). The cross-signal attack BioForge synthesises ECG from PPG (prior notes, not opened) — [par.nsf.gov 10556855](https://par.nsf.gov/servlets/purl/10556855)
- **Tamper detection in production devices:** the Orb uses a dedicated security PCB that can deactivate the device on intrusion — [World whitepaper](https://worlddao.gitbook.io/worlddao-white-paper/technical-implementation/the-orb). NXP's SE050 is CC EAL6+ — [NXP](https://www.nxp.com/products/SE050)

### Inferences
- **Consistency checks to implement** (thresholds are my suggestions; tune on teammates):

| Check | Signals | Rule of thumb | Defeats |
|---|---|---|---|
| Beat-count agreement | ECG R-peaks vs PPG feet | Same count ±1 over 30 s | Replaying ECG and PPG from different recordings |
| Pulse arrival time | ECG → finger PPG | Median 120–350 ms with small but *non-zero* beat-to-beat jitter (Obata: 200 ± 10 ms seated) | A PPG LED phantom not phase-locked to the injected ECG |
| Refractory / physiological range | ECG R-R | No R-R < 250 ms (> 240 bpm); R-R not perfectly periodic | Naive function-generator ECG |
| RSA coupling | Breath (SHT31 humidity / radar phase / chest belt) vs instantaneous HR | Positive correlation of HR with the inhale phase; stronger at slow, paced breathing ("breathe in when the light rises") | Independent breath and heart generators |
| Stimulus response | Hidden LED/vibration/tone at the secret t_i → SCR within 1–5 s, HR change within a few beats | Present in ≥ 2 of 3 stimuli, absent at decoy times | Open-loop replay; actuators that cannot sense hidden stimuli |
| Paced-breathing challenge | Random breathing rhythm shown to the user | Breath phase tracks the cue with human lag (~0.5–1.5 s, to be tuned) and RSA follows | Pre-recorded breath |

- **Why joint synthesis is hard:** a single-channel spoof (resistor on GSR, AWG on ECG, LED on PPG) is easy, but a closed-loop multi-channel forgery must:
  - detect the hidden stimuli;
  - emit an SCR with the right lag;
  - modulate HR with the instructed breathing;
  - keep PPG phase-locked to ECG at ~200 ms;
  - do all of it inside the sensor enclosure.

  That moves the attack from "an LLM writes JSON" to "a custom multi-channel analog rig with sensors inside the clip". It is still possible (BioForge-style cross-signal synthesis exists), but it is expensive and physical.
- **PUF verdict:** skip it for the build and mention it in the pitch as the "no stored key at all" upgrade path. If someone insists, reading uninitialised ESP32 SRAM at boot needs a custom linker section and a fuzzy extractor (BCH/repetition code), likely 8–16 h and fragile with temperature (inference).
- **Cheap tamper evidence for a hackathon:** a light-dependent resistor or reed switch inside the enclosure feeds a `case_opened` flag into the bundle; with epoxy over the SE and the I²C lines, the stage story is "opening the box flips a signed flag". This is not real tamper resistance and should be described honestly.

### Gaps
- The ESP32 SRAM PUF thesis's numeric bit-error rates were not extracted (PDF not opened).
- No study was found that validates RSA or PAT coherence *specifically* as an anti-spoofing feature against synthetic multi-channel signals. Karimian et al. and Ghost Talk are the nearest.
- No source gave a quantitative RSA amplitude range for healthy adults.

---

## 7. Known attacks on secure elements, MCUs and attested sensors, and what they mean for the pitch

### Takeaway
Every hardware root of trust a student can buy has a published physical attack:
- **ATECC508A:** secret slot read with a single laser fault (2020). Microchip issued an advisory in **2026** on laser-fault private-key extraction (search snippet only).
- **Infineon crypto library (OPTIGA Trust M/TPM, YubiKey < 5.7):** EUCLEAK EM side channel.
- **Intel fTPM / ST TPM:** TPM-Fail timing.
- **ESP32 V1:** eFuse key readout by glitch, no software fix.
- **ESP32 V3:** single-glitch Secure Boot + Flash Encryption bypass.
- **ESP32-C3/C6:** side-channel flash-encryption bypass, no fix.
- **RP2350:** secure boot broken four ways.

All of these need physical possession, lab gear and expertise. None helps a *software* AI. That is the honest pitch: the design moves the attacker from "API call" to "lab bench".

### Cited Findings
- **ATECC508A (Ledger Donjon):** in 2020 "a vulnerability allowing an attacker to read a secret data slot using single Laser Fault Injection". The chip protected the seed in the Coldcard Mk2, and the attack recovered the PIN. Ledger says the root cause was in the secure memory chip, not Coldcard's firmware — [SSTIC 2021 paper](https://www.sstic.org/media/SSTIC2021/SSTIC-actes/defeating_a_secure_element_with_multiple_laser_fau/SSTIC2021-Article-defeating_a_secure_element_with_multiple_laser_fault_injections-heriveaux.pdf), [Black Hat USA 2020 slides](https://i.blackhat.com/USA-20/Thursday/us-20-Heriveaux-Black-Box-Laser-Fault-Injection-On-A-Secure-Memory.pdf), [Ledger disclosure](https://www.ledger.com/improving-the-ecosystem-disclosing-coldcards-pin-vulnerability). Follow-up work used multiple laser faults; Microchip released a new circuit revision; FDTC 2022 slides describe a path to extract EEPROM masking keys — [FDTC 2022 slides](https://fdtc.deib.polimi.it/FDTC22/slides/FDTC2022-slides-1-2.pdf), [Black Hat USA 2021](https://i.blackhat.com/USA21/Wednesday-Handouts/us-21-Defeating-A-Secure-Element-With-Multiple-Laser-Fault-Injections.pdf)
- **Microchip advisory (search snippet only; the page returned HTTP 403 to my fetch):** dated 08/31/2026, it says that "under highly specialized laboratory conditions" an attacker "with physical possession" may "extract the private key associated with that individual device using advanced laser fault injection", credits Ledger Donjon, and reports no known exploitation — [Microchip ATECC508A advisory](https://www.microchip.com/en-us/solutions/technologies/embedded-security/how-to-report-potential-product-security-vulnerabilities/atecc508a-secure-element)
- **EUCLEAK (NinjaLab, Sept 2024):**
  - Root cause: a non-constant-time modular inversion in Infineon's ECDSA.
  - "All YubiKey 5 Series (with firmware version below 5.7) are impacted"; the flaw "extends to the more recent" OPTIGA Trust M and OPTIGA TPM.
  - Cost of attack: "few local electromagnetic side-channel acquisitions, i.e. few minutes", plus physical access, "expensive equipment, custom software and technical skills".

  Sources: [NinjaLab EUCLEAK](https://ninjalab.io/eucleak/), [IACR ePrint 2024/1380](https://eprint.iacr.org/2024/1380)
- **TPM-Fail (2019):**
  - Timing leakage in ECDSA on Intel fTPM and an STMicroelectronics TPM (CC EAL4+ and FIPS 140-2 certified).
  - Local key recovery in 4–20 minutes; remote recovery against a VPN server in ~5 hours.
  - CVE-2019-11090 and CVE-2019-16863, both patched.

  Source: [tpm.fail](https://tpm.fail/)
- **ESP32:**
  - CVE-2019-17391: fault injection corrupts eFuse read-out and recovers Flash Encryption and Secure Boot keys on pre-V3 ESP32. "There is no software mitigation"; ESP32-D0WD-V3 added ROM checks — [Espressif advisory](https://www.espressif.com/en/news/Security_Advisory_Concerning_Fault_Injection_and_eFuse_Protections)
  - ESP32-V3 "doesn't resist EMFI", and a side-channel analysis of its AES accelerator targeted the flash-encryption key — [IACR ePrint 2023/090 "Unlimited Results"](https://eprint.iacr.org/2023/090), [Black Hat USA 2022](https://i.blackhat.com/USA-22/Wednesday/US-22-ABDELLATIF-Unlimited-Results-Breaking-Firmware-Encryption.pdf)
  - The first single-glitch FI attack bypassing *both* Secure Boot and Flash Encryption on ESP32 V3 — [USENIX WOOT '24, Delvaux et al.](https://www.usenix.org/conference/woot24/presentation/delvaux)
  - Espressif advisories: AR2023-005 (EMFI on ESP32 v3.0); AR2023-007 (CPA + FI on ESP32-C3/C6 bypassing flash encryption, "no software and hardware fix available") — [AR2023-005](https://www.espressif.com/sites/default/files/advisory_downloads/AR2023-005%20Security%20Advisory%20Concerning%20Bypassing%20Secure%20Boot%20and%20Flash%20Encryption%20Using%20EMFI%20EN.pdf), [AR2023-007](https://www.espressif.com/sites/default/files/advisory_downloads/AR2023-007%20Security%20Advisory%20Concerning%20Bypassing%20Secure%20Boot%20and%20Flash%20Encryption%20using%20CPA%20and%20FI%20attack%20on%20ESP32-C3%20and%20ESP32-C6%20EN.pdf)
- **RP2350:** five attack families (OTP supply manipulation, voltage glitch, laser, FIB/PVC, EMFI). Two errata have no mitigation, and Raspberry Pi revised its glitch-detector estimate downward — [Raspberry Pi](https://www.raspberrypi.com/news/security-through-transparency-rp2350-hacking-challenge-results-are-in/)
- **Pico FIDO2 keys in flash** "can be easily dumped" — [pico-fido2](https://github.com/librekeys/pico-fido2)
- **ESP32-S3 Secure Boot docs warn** that a leaked signing key compromises Secure Boot, and that signing should not be observable by third parties because of side channels — [ESP-IDF security (S3)](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/security/security.html)
- **Sensor-level attacks** (prior notes): ECG injection 81% vs Nymi [NDSS 2017](https://www.ndss-symposium.org/ndss2017/ndss-2017-programme/broken-hearted-how-attack-ecg-biometrics/); radar vibration actuator >80% [YU](https://www.yu.edu/node/28263); MetaHeart >98% [Rice 2026](https://news.rice.edu/news/2026/scientists-camouflage-heart-rate-invasive-radar-based-surveillance); EMI injection [Ghost Talk](https://syssec.kaist.ac.kr/~yongdaek/doc/GhostTalk.pdf)
- **Relay classes** (mafia vs terrorist fraud) and the nanosecond timing needed to stop them — [arXiv 1404.4435](https://arxiv.org/abs/1404.4435)

### Inferences
- **What this means for the pitch:**
  1. Say up front: "Our key lives in a US$5 secure element. A lab with a laser can extract it from *one* device; we use per-device keys, so that breaks one booth, not the system, and we can revoke it."
  2. Use per-device keys (never a fleet key), a revocation list, a server-side rate limit per device and anomaly detection (one device producing hundreds of passes an hour is a farm).
  3. Prefer the newest silicon revision (ATECC608B/C over 508A; ESP32-S3/V3 over V1). Do not claim certification-grade tamper resistance.
  4. The attack ladder on stage should stop at the software and replay rungs, which the design does stop. Then *name* the physical rungs (laser fault injection, EUCLEAK, a signal generator on the electrodes, a hired human) as what the design does not stop, with their cost. Judges reward that honesty.
- **I²C bus:** between ESP32 and ATECC608 the bus carries the digest to be signed and the signature, not the key, so sniffing it leaks nothing secret. An attacker who can *inject* on the bus can still get arbitrary digests signed. That is the signing-oracle problem again: epoxy, short traces and secure boot reduce it, and the SE050's SCP03 binding addresses it properly.

### Gaps
- The full text of the 2026 Microchip advisory (exact affected parts, including whether ATECC608A/B/C are affected) could not be retrieved; treat it as unconfirmed beyond the snippet.
- The SSTIC 2020/2021 papers' equipment cost and time-to-attack were not extracted (the PDF was saved but could not be rendered).
- I found no published attack targeting an *attested biosensor* (sensor + SE signing) as a system; the closest are hardware-wallet SE attacks and sensor-injection papers.
- No source was retrieved this session for contactless payment or car-key relay attacks beyond the distance-bounding theory.

---

## 8. Layered architecture, threat model table and 24–36 h build plan

### Takeaway
Use nine layers, L0–L8:

| Layer | What it adds |
|---|---|
| L0 Physical | Hidden stimuli inside the sensor housing |
| L1 Device identity | Per-device non-exportable SE key |
| L2 Freshness | Server nonce, window, counter |
| L3 Unpredictable closed-loop challenge | Schedule from nonce plus SE TRNG |
| L4 Physiological coherence | PAT, RSA, refractory period, stimulus responses |
| L5 Platform integrity | Secure boot, flash encryption, firmware hash, debug locked |
| L6 Verifier policy | Signature, counter, rate limits, revocation, three-way verdict |
| L7 Privacy | On-device features, unlinkable token, nullifier |
| L8 Standards wrapper | EAT JWT, optional WebAuthn UV / C2PA assertion |

Software AI and replay are stopped cryptographically (L1–L3). Signal generators are only *raised in cost* by physics (L0, L4). Compromised devices and stolen keys are bounded by L5–L6. The human for hire is not stopped by any layer, only rate-limited (L6–L7).

### Cited Findings
(All supporting facts are cited in sections 1–7. Key anchors: RATS roles and nonce freshness [RFC 9334](https://www.rfc-editor.org/rfc/rfc9334.html); P1363 signatures in WebCrypto [MDN](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/sign); ATECC608 counters [cryptoauthlib](https://github.com/MicrochipTech/cryptoauthlib/blob/main/lib/calib/calib_counter.c); ESP32-S3 Secure Boot/Flash Encryption caveats [ESP-IDF](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/security/flash-encryption.html); terrorist fraud definition [arXiv 1404.4435](https://arxiv.org/abs/1404.4435); PAT values [PMC5292563](https://pmc.ncbi.nlm.nih.gov/articles/PMC5292563); physical attacks [NinjaLab](https://ninjalab.io/eucleak/), [Raspberry Pi](https://www.raspberrypi.com/news/security-through-transparency-rp2350-hacking-challenge-results-are-in/), [WOOT '24](https://www.usenix.org/conference/woot24/presentation/delvaux); human labour market for CAPTCHA circumvention [Mehta 2026](https://arxiv.org/abs/2602.19514).)

### Inferences

#### Threat model (which layer stops what; "stops" = cryptographically or physically prevents, "raises cost" = makes it physical, expensive or detectable)

| # | Attacker | Concrete attack | Stopped by | Residual risk / honest statement |
|---|---|---|---|---|
| A1 | **Pure software AI** (LLM or agent with API access, no hardware) | Fabricates a plausible bundle JSON with realistic HR/HRV and posts it to `/verify` | **L1** (no valid ECDSA signature without the SE key) + **L2** (unknown nonce) | None, unless the server forgets to verify. Demo rung 1 |
| A2 | **AI + replay of digital evidence** | Re-submits a genuine signed bundle captured earlier, or replays the network session | **L2**: nonce single-use + 120 s window + counter must increase | None. Demo rung 2 |
| A2b | **AI + replay of analog recordings** (open loop) | Plays a recorded ECG/PPG into the electrodes or LED, or a recorded breath | **L3**: responses must be time-locked to a secret schedule derived from nonce + SE TRNG; **L4**: decoy times, PAT phase-lock | A recording made against another schedule cannot match. Demo rung 3 |
| A3 | **AI + signal generator / actuator on the sensor** (closed loop) | A camera or photodiode watches the stimuli; an AWG injects ECG; an LED drives the PPG; a potentiometer or relay drives GSR; a vibration motor fools the radar | **L0** (stimuli inside the opaque clip, tone in earphones) + **L4** (joint PAT/RSA/refractory/HRV coherence, multi-stimulus SCR) — *raises cost*, does not prove | A determined lab can build a multi-channel rig with sensors inside the clip (BioForge-style synthesis exists). Claim: "costs a custom analog rig per booth, not an API call" |
| A4 | **Human relay / human for hire** (terrorist fraud) | A paid person sits at the device while a bot uses the resulting token | **Nothing** in crypto or physiology. Mitigation: **L6** per-device and per-person rate limits, staffed kiosk; **L7** one pass per scope via nullifier; short token lifetime bound to the action | The design proves "a living body responded just now", not consent or accountability. Put this on a slide |
| A5 | **Compromised device** (modified firmware, MCU as signing oracle, I²C injection, sensor swapped) | Reflash the ESP32 so it reports "pass", or inject digests on I²C | **L5**: Secure Boot v2 + flash encryption (Release mode in production) + JTAG/UART download off + `fw_hash` in the bundle + epoxy/case-open flag; **L6**: anomaly detection | Fault injection bypasses Secure Boot + Flash Encryption on ESP32 V3 (WOOT '24). Per-device keys limit the blast radius |
| A6 | **Stolen key** (SE key extracted by laser FI or EUCLEAK, or the whole device stolen) | Signs arbitrary bundles off-device | **L1** per-device keys + **L6** revocation list, counter anomalies (a clone shows counter forks), geo/time anomalies, per-device rate caps; short-lived per-session certs (Pixel-style one key per session) | Lab-only today (ATECC508A, EUCLEAK, TPM-Fail). Stolen device: revoke on report; L4 still needs a body |
| A7 | **Compromised verifier or DB** | Steal secrets to forge passes | Asymmetric keys: the server stores only public keys; tokens signed by an HSM/KMS-held issuer key | If the HMAC fallback is used, a DB leak equals forgery. Say so |
| A8 | **Deepfake / virtual camera** (if a webcam module is added) | Injects synthetic video with a realistic pulse | Out of scope for contact sensors; would need a capture-signed camera (C2PA-style, StrongBox key) plus server-side Flashmark-like stimuli | Camera-only liveness is already losing (prior notes) |

#### Layer → implementation pointer → time (estimates)

| Layer | Implementation | Library / pointer | Time |
|---|---|---|---|
| L0 Physical | Opaque 3D-printed or cardboard finger clip holding the MAX30102, a white LED and a coin vibration motor; earphones for tones | — | 2–4 h |
| L1 Identity | ATECC608 slot-0 key generated on-chip, config locked; register pubkey/serial in the server DB | `esp-cryptoauthlib` (`atecc608_ecdsa` example) or `ArduinoECCX08` | 2–4 h |
| L2 Freshness | `/session` issues nonce + deadline; atomic single-use; SE counter 0 in the bundle | Node `crypto.randomBytes(32)` / Python `secrets.token_bytes(32)`; `calib_counter_increment` | 1–2 h |
| L3 Challenge | `seed = SHA-256(nonce‖r_dev)`; 3 stimuli + 2 decoys at secret times | `atcab_random` | 2–3 h |
| L4 Physiology | R-peak detection (Pan-Tompkins-style), PPG foot detection, PAT/RSA/SCR scoring | `neurokit2` or `scipy.signal` on the server *for development*, ported to on-device features for the final build | 6–10 h |
| L5 Platform | Secure Boot v2 + flash encryption (Development mode) on a spare S3; `fw_hash` = SHA-256 of the app image | ESP-IDF `idf.py menuconfig` → Security features | 2–3 h (risk of bricking: use the spare) |
| L6 Policy | Verify sig/nonce/window/counter; revocation table; per-device rate limit; three-way verdict with reasons | WebCrypto / Python `cryptography` code in section 3 | 2–3 h |
| L7 Privacy | Delete raw data; issue a Privacy Pass token or short-lived JWT; optional Semaphore group per event | `privacypass-ts`; `@semaphore-protocol/proof` | 2–6 h |
| L8 Standards | Verdict as an EAT JWT (`eat_nonce`, `ueid`); stretch: Pico FIDO2 UV gating or C2PA custom assertion on a booth selfie | RFC 9711; `pico-fido2`; `c2pa-rs` / `c2pa-js` | 3–10 h (stretch) |

#### Suggested 30 h schedule for 4 people (inference)
- **Hours 0–4:** two people wire the sensors and get raw streams. One person brings up the ATECC608 (sign + verify round-trip with a WebCrypto test page). One person builds the server skeleton (`/session`, `/verify`, DB).
- **Hours 4–12:** firmware: schedule derivation, stimuli, sampling with µs timestamps, bundle encoding, signing. Server: verification pipeline and a replay-rejection test.
- **Hours 12–20:** physiology features and thresholds tuned on all four teammates; decoy stimuli; the attack-ladder scripts (LLM-generated JSON, replayed bundle, replayed recording via a phone speaker/LED, a resistor on GSR).
- **Hours 20–26:** privacy token, UI (HUMAN / INCONCLUSIVE / LIKELY-BOT with per-layer reasons), hardening on the spare board.
- **Hours 26–30:** rehearse the demo; threat-model slide; "what we don't stop" slide (A3 lab rig, A4 hired human, A6 laser).

#### Ten implementation rules that prevent the classic hackathon security bugs
1. Verify the signature over the *exact received bytes*; never re-serialise JSON before verifying.
2. Make the nonce single-use with an atomic DB update; reject on reuse even if the signature is valid.
3. Reject when `ctr <= last_ctr`; log counter forks as clone evidence.
4. Convert ATECC608/WebCrypto raw r‖s to DER for Python/OpenSSL. WebCrypto/JWS take raw r‖s.
5. Prepend `0x04` to the 64-byte X‖Y public key for `importKey('raw')` / `from_encoded_point` (verify the SE's output format).
6. Keep the schedule secret until the bundle is returned; never send it to the browser beforehand.
7. Score "response present in window" plus coherence, never an exact latency; always allow INCONCLUSIVE and a non-biometric fallback (WCAG/GDPR, prior notes).
8. Use one key per device and never reuse the demo key in production; keep a revocation list.
9. Lock the ATECC608 config only after rehearsing on a second board, because locking is permanent.
10. Do not burn Secure Boot or flash-encryption eFuses on the only demo board; flashing plaintext after enabling encryption soft-bricks the ESP32-S3.

### Gaps
- None of the integration times above is sourced; they are estimates and should be checked against the team's experience on day 0.
- No measured false-reject rates exist for the proposed PAT/RSA thresholds on cheap AD8232/MAX30102 hardware; they must be calibrated on site.
- No source quantifies how much a multi-channel closed-loop spoofing rig would cost to build. The "raises cost" claim for A3 is a qualitative inference.
