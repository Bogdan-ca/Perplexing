# PULS — security and cryptography design

> Draft v1, 2026-12-05. Companion to `SPEC.md` (section 6 there is the short version).
> Labels: **[verified]** = checked in docs/papers this session, **[inferred]** = our reasoning, test it.

## 0. What we actually need: signing, not encryption

The token isn't secret. Anyone may read "a live human moved this cursor at time T for nonce N". What matters is that nobody can **forge** it or **reuse** it.

So the core primitive is a **digital signature** made by a key that never leaves the ring. Encryption is used in only two places:
- **flash encryption on the ESP32**, which protects the key and firmware at rest;
- **TLS** between browser and server, which is standard HTTPS.

Raw pulse and motion are never transmitted (except in demo debug mode, see section 7), so there's no biometric data to encrypt in transit.

## 1. Assets and attackers

Assets:
1. The signing key.
2. The firmware's honesty: it must sign only after real checks.
3. Freshness: one token, one use.
4. User privacy: no tracking, no biometrics leave the ring.

| Attacker | Capability | In scope? |
|---|---|---|
| A1 Remote bot / AI agent, no ring | Calls APIs, drives a browser | Yes: must always fail |
| A2 AI agent / malware on the user's computer, ring plugged in | Reads all mouse events, talks to the serial port, sees every message | Yes: the hard one (section 4) |
| A3 Attacker site relaying our challenge to its own visitors who wear rings | Shows our waypoints on its page | Partly (section 5) |
| A4 Physical attacker with the ring in hand | Reflash firmware, dump flash, fake the sensor bus, fake finger | Demo: no; production: yes (section 6) |
| A5 Paid human wearing the ring | Is a live human | Out of scope, say so |

## 2. Keys

**Demo (tonight):**
- **Ed25519**, using the Monocypher library on the ESP32 (one C file). It is deterministic, so it doesn't depend on the ESP32's random number generator.
- The server verifies with Node `crypto.verify(null, msg, pubKey, sig)`.
- The key is generated on the ring at first boot and stored in NVS, the ESP32's internal storage. The public key is printed once for the server config.
- Why not ECDSA via mbedTLS: ECDSA needs a fresh random value for every signature. A weak or repeated one leaks the private key; that is how the PS3 key was broken. The ESP32's `esp_random()` is truly random only while Wi-Fi/BT is running, or after `bootloader_random_enable()`. Otherwise treat it as pseudo-random **[verified: ESP-IDF RNG docs]**. If ECDSA is used anyway, use RFC 6979 deterministic signing.

**Production (slide):** the key is protected by hardware.
- **ESP32-S3 Digital Signature peripheral:** RSA signing where the private key is stored AES-encrypted in flash, and the AES key is derived from an eFuse key block that software can't read. "Neither the decryption key … nor the input key … can be seen by the software" **[verified: ESP-IDF DS docs]**. Provisioning: `esp-secure-cert-tool` (older docs: `configure_ds.py`). Burning the eFuse key block is permanent, but it doesn't brick the board.
- Or an **ATECC608B** secure element (P-256, the key is generated inside the chip). It isn't sold in Romania this weekend.
- **Caveat:** a hardware-protected key stops someone **copying** the key. It does **not** stop malicious firmware from asking the peripheral to sign a fake "PASS". Only secure boot stops that (section 6).

**Batch key vs per-device key:**
- **Demo:** one batch key shared by all rings, so the site can't tell which ring signed. That is what we want for a CAPTCHA.
- **Cost:** if one ring is broken open, every ring's tokens become forgeable. FIDO handles this with batches of at least 100,000 devices plus key rotation **[verified: WebAuthn spec, batch attestation]**.
- **Production:**
  - Each ring has its own key, shown only to our **Issuer**. The Issuer can revoke and rate-limit individual rings.
  - The Issuer hands the browser **Privacy Pass** tokens (RFC 9576–9578, blind RSA, RFC 9474), which sites verify without being able to link them to a ring.
  - So the Issuer knows the ring but not the site, and the site knows the site but not the ring. This is exactly Apple PAT's split **[verified: Cloudflare PAT post, RFC 9576]**.

## 3. Token format and verification

The ring signs **the exact bytes it sends**. The server verifies those bytes **before** parsing them. That rules out JSON canonicalisation bugs.

```
payload = UTF-8 JSON, fixed key order, no whitespace:
{"v":1,"kid":"batch-2026a","nonce":"<b64 32B>","origin":"https://bank.puls.demo",
 "action":"transfer","live":{"age_s":312,"l1":1,"l3":1},
 "motion":{"S":0.74,"lag_ms":38,"peaks":2,"tap":1},
 "trace_hash":"<b64 sha256 of trace bytes>","seq":3}
token = base64url(payload) + "." + base64url(Ed25519(payload))
```

Server `/verify`, in order:
1. `kid` known → signature valid over the payload bytes.
2. `nonce` issued by us, unexpired (60 s), not spent, and matching the `origin` + `action` it was issued for → mark spent **atomically**, so two parallel submits can't both win.
3. `sha256(trace) == trace_hash`, and the trace starts on waypoint A and ends on B (both issued with the nonce).
4. Policy: `l1 && l3 && S ≥ 0.6 && 0 ≤ lag_ms ≤ 100 && peaks ≥ 2 && tap == 1`.
5. Pass → set a short-lived session flag for that action.

`seq` is a counter that only lives for the current session. It catches a confused ring, and it resets on every new session, so it can't track anyone across sessions **[inferred]**.

## 4. The hard attacker: an AI agent on the same computer (A2)

**New attack found while designing this [inferred, must test]:**
1. The agent sees every real mouse movement the human makes for other reasons.
2. It requests a PULS challenge.
3. It takes a real recent human movement and rotates, scales and shifts it so it runs from A to B.
4. It sends that as the trace.
5. Our motion check compares **speed and acceleration magnitudes**, which don't change under rotation or scaling, so the ring sees matching motion and signs.

This is the same kind of flaw as the attack that broke ZEBRA ("tainted input").

Fixes, cheapest first:
1. **Intent tap (must-have).** Before the A → B move, the ring's LED blinks and the user taps the ring twice; the motion sensor detects the tap. The host can't fake a tap on a physical ring. This is the same role as the touch button on a FIDO key. It adds about 0.5 s.
2. **The ring opens the window.** The ring only accepts the motion that starts within 150 ms after the tap, and only for 3 s. Old human movement can't be reused.
3. **Origin on the ring.** If there's an OLED, show "bank.puls.demo · tap to confirm". The user sees if the site is wrong (also helps against A3).
4. **Direction check (stretch).** Calibrate the ring's orientation once against left/right moves, then compare **direction**, not just magnitude. A rotated trace then fails.

What A2 still can't do: create pulse, tremor or finger motion on the ring. Its only route is to wait for, or trick, the human into acting.

## 5. Relay through another site (A3)

The classic CAPTCHA-farm move: a bad site shows our challenge to its own visitors.

Defenses:
1. **Web Serial permission is per site.** The browser asks the user before a site can talk to the ring, so a random site can't silently use it **[inferred from the Web Serial permission model; verify in Chrome]**.
2. **The ring shows the origin it's signing for** (fix 3 above).

Limitation: the site sends the origin to the ring, and a malicious site can lie. True browser-enforced origin binding needs **WebAuthn**: a production path where PULS becomes a FIDO authenticator whose "user present" means "live pulse + tap" (pico-fido on ESP32-S3) **[verified: pico-fido README, WebAuthn spec]**.

## 6. Physical attacks (A4): demo vs production

| Attack | Demo | Production fix |
|---|---|---|
| Dump flash, steal the key (`esptool read_flash`) | **Works.** Say so. | Flash encryption + DS peripheral or secure element |
| Reflash firmware that signs "PASS" | **Works.** | Secure Boot v2 (only signed firmware runs) + JTAG disabled |
| Fake the sensor on the I2C bus (MCU at 0x57 serving fake samples) | Works | Pot the sensor, MCU and bus in epoxy; one sealed module |
| 3D-printed or silicone finger | **Fails:** no pulse, wrong red/IR ratio | Same, plus the LED-current challenge |
| Shutter-based fake finger (FakePPG) | Not tested | Raw-sample artifacts + red/IR blood-oxygen check (paper: it "cannot fabricate changes in SpO2") |

Secure boot and flash encryption burn eFuses **permanently**. Never on the only demo board. If we demo them, use a second, sacrificial board.

## 7. Privacy

- On the ring, raw pulse and motion live in RAM ring buffers only. They are wiped after each check and never written to flash.
- The token carries only coarse flags and scores, no waveform.
- **Demo debug mode** streams the waveforms to the dashboard for the pitch. It is a separate firmware build flag, off in the "production" build, and the dashboard says "DEBUG — raw biometrics visible".
- Pitch line: under GDPR, using biometric data to identify someone makes it sensitive personal data. PULS doesn't identify you, and your biometrics never leave the ring.

## 8. Build order (security parts)

1. Ed25519 key in NVS + sign/verify round trip ring → Node (≈1 h).
2. Nonce store with TTL + atomic spend + origin/action binding (≈1 h).
3. Trace hash + waypoint check on the server (≈1 h).
4. Intent tap detection on the IMU (≈1–2 h; double-tap = two acceleration spikes 100–400 ms apart).
5. Attack scripts for the demo: token replay, parallel double-submit, "agent reuses human movement" (shows the tap is required).
6. Stretch: OLED origin display; direction check; DS-peripheral key on a second board.
