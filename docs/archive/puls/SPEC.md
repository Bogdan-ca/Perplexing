# PULS — CAPTCHA-ul care are inimă

> Hackathon 2080 · "Ești uman? CAPTCHA a murit. Dovedește-o altfel."
> Status: draft v1, 2026-12-05. Open items are marked **[OPEN]**.
> Research backing every number: `web-search/2026-12-05-pulse-key/findings.md`.

## 1. Thesis

In 2080 a machine can think, write, talk and imitate any human behaviour on a screen. Every test that only looks at what you click or type is dead.
What a machine still cannot do on demand is **be a living body that is physically moving the cursor right now**.

PULS is a ring you wear. It feels your pulse and your finger's motion, and it decides locally, on the ring, whether the person moving the cursor is alive. The website never sees your body. It only receives a signed token: "a live human moved this cursor, just now, on a genuine device."

Pitch line: *"CAPTCHA a murit. Inima nu."* ("The CAPTCHA is dead. The heart isn't.")
Comparison: *"Apple's Private Access Tokens prove you hold a real iPhone. PULS proves a live human hand is on the mouse, using the same token mechanism."*

## 2. Honest claims (say these, never "cannot be faked")

PULS stops:
- AI agents and bots driving the cursor in software (no matching finger motion, no pulse).
- Replay of old tokens (single-use nonce, 60 s expiry).
- Replay of a recorded pulse or motion (random waypoints and random breathing rhythm are created on the spot).
- Dead fakes: a 3D-printed or silicone finger (no pulse, wrong red/infrared ratio).

PULS does not stop (state it before the judges do):
- A paid human wearing the ring and doing the CAPTCHA for a bot (human farm). That is still a live human.
- Someone who opens the device and reflashes it or fakes the sensor wires. Production fix: secure boot, flash encryption, potted electronics.
- Raises the cost of a fake from "one free API call" to "physical hardware per identity plus live signal synthesis, or a paid human".

Prior art to name ourselves: Nymi band (ECG, 2014 MasterCard pilot, spoofed 81% in NDSS 2017), ZEBRA (wrist motion vs keyboard, IEEE S&P 2014), Capital One patent US10621322 (change your heart rate to prove you're human), Apple/Cloudflare Private Access Tokens.
What's new: the combination, done locally, as a CAPTCHA, with motion-to-cursor matching in about 2 s.

## 3. User flow

1. **Put the ring on** (index finger of the mouse/trackpad hand). OLED/LED says "Respiră cu mine" ("Breathe with me").
2. **Wake-up check, once, ~45 s:** the ring paces a random slow breathing rhythm; it checks a real perfused finger and that the heart rate follows the rhythm. Result: session goes **LIVE**.
3. **While LIVE:** the ring keeps watching the pulse. If contact is lost for more than 3 s, the session **LOCKS** and step 2 is needed again.
4. **On any website:** the "Ești uman?" widget shows a target at a random spot (A), then a second one (B). The user moves the cursor A → B (~2 s). The ring compares its own motion with the cursor trace and signs a token. The site verifies the token. Done.

Target UX: steady-state CAPTCHA in **≤ 2.5 s**, wake-up check **≤ 60 s once per wearing**.

## 4. The checks (all run on the ring)

| Layer | When | What it checks | Pass rule (initial, calibrate on team) | Catches |
|---|---|---|---|---|
| L1 Contact and physics | always | finger present, real blood flow, red and IR pulse together, plausible red/IR ratio, LED-current challenge | IR DC ≥ 72k (off < 50k); red-vs-IR AC r > 0.9; ratio R in human band; DC tracks random LED current r > 0.99 | dead fakes, light injection, video pulse |
| L2 Breathing challenge | wake-up | heart rate follows a random breathing rhythm derived from the server nonce | r* ≥ 0.45 and p ≤ 0.01 vs 200 decoy rhythms; lag ≤ 3 s; ≥ 45 s | replayed or synthetic pulse |
| L3 Continuous pulse | while LIVE | beats keep coming, plausible intervals | IBI 300–1500 ms; < 15% bad beats; contact gap < 3 s | taking the ring off |
| L4 Motion ↔ cursor | each CAPTCHA | ring motion matches the cursor trace; ring moves first; tremor present | S ≥ 0.6; ring leads cursor by 0–60 ms, never > ~100 ms; 2 sub-movements matched; 8–12 Hz power present | AI agents, bots, remote relays |

Rules that matter:
- **L4 decides on the ring.** The page streams the cursor trace to the ring; ring motion never leaves the ring (otherwise a bot could puppet the cursor from it). The ring chooses the comparison window itself (fix from the ZEBRA attack paper).
- **L2 is experimental** until it passes the hour-8 test (section 9). If it fails, the wake-up check is L1 + L3 only and L2 is a "research" slide.
- Pulse = liveness, **not identity** (papers: cross-day PPG error 6–26%).

## 5. Architecture

```
 [Ring: MAX30102 + IMU]──4 wires──[ESP32 on wrist strap]──USB (Web Serial) / BLE──[Browser: widget]──HTTPS──[Server]
                                   decides + signs                                 streams cursor          issues challenges,
                                                                                   forwards token          verifies tokens
```

Components:
- **Firmware** (`firmware/`, PlatformIO + Arduino on ESP32): sensors, signal processing, session state machine, L1–L4, signing, transport.
- **Widget** (`web/widget/`, plain JS, one file `puls.js`): the "Ești uman?" box, waypoints, pointer capture (`pointerrawupdate` + `getCoalescedEvents`), Web Serial link, clock sync.
- **Demo site + server** (`web/server/`, Node + Express): a 2080 bank page "Aprobă transferul" plus login; `/challenge`, `/verify`; batch public key; nonce store.
- **Live dashboard** (`web/dashboard/`): big-screen view for the pitch with pulse wave, breathing cue vs heart rate, ring motion vs cursor overlay, the L1–L4 lights, attack log. Shown only from debug data the ring sends in demo mode.
- **Ring enclosure** (`hardware/ring.scad`): parametric OpenSCAD, black PLA/TPU, sensor window facing the palm, IMU on top, cable channel; sizes 17 / 18.5 / 20 mm.
- **Attack kit** (`attacks/`): a bot script that moves the cursor (Playwright/xdotool), a token-replay button, a 3D-printed finger, optionally an LED blinking a recorded pulse.

## 6. Protocol

Transport: newline-delimited JSON over Web Serial (115200+ baud), same messages over BLE later.

```
Server → widget   GET /challenge → {sid, nonce(32B b64), waypoints:[{x,y},{x,y}], exp}
Widget → ring     {"cmd":"sync","t_page":...}            (×5, clock offset = median)
Widget → ring     {"cmd":"captcha","nonce":...,"waypoints":[...]}
Widget → ring     {"cmd":"trace","pts":[[t,x,y],...]}    (batches every 20–40 ms)
Ring → widget     {"token":{v:1,nonce,origin,live:{age_s,l1,l3},motion:{S,lag_ms,peaks},trace_hash,t},"sig":...}
Widget → server   POST /verify {sid, token, sig, trace}
```

Server checks, in order: signature against the **batch public key** → nonce issued, unused, unexpired, bound to this origin/action → `sha256(trace) == trace_hash` → trace starts and ends on its waypoints → flags (`live`, `S`, `lag`) meet policy → mark nonce spent → pass.

Privacy:
- one batch key shared by every PULS device (no per-device ID or counter in the token, so sites can't track you)
- raw pulse and motion are deleted after the check
- the site sees only the token

Keys: P-256 ECDSA via mbedTLS with the key in NVS for the demo. Production: ATECC608B or the ESP32 HMAC/DS peripheral plus secure boot. Tier 2 stretch goal: Privacy Pass (RFC 9576–9578) issuer.

Wake-up (L2) uses its own nonce: `GET /wake → {nonce}`. Rhythm = `HKDF(nonce,"pace")` → 6–8 breaths, inhale 3–5 s, exhale 4–6.5 s, shown on the ring's OLED/LED, never by the computer.

## 7. Ring state machine

```
NO_FINGER ──contact──▶ WAKE_CHECK (45–60 s) ──pass──▶ LIVE ──captcha cmd──▶ CAPTCHA (≤3 s) ──signed──▶ LIVE
     ▲                      │fail                        │contact lost >3 s          │fail/timeout
     └──────────────────────┴────────── LOCKED ◀─────────┘                           └──▶ LIVE (token not issued)
```

## 8. Demo (3 minutes)

1. **0:00–0:20 Hook.** "2080. This AI can pass every CAPTCHA ever made." Show a computer-use agent clicking "Nu sunt robot" ("I'm not a robot") and passing an old CAPTCHA.
2. **0:20–0:50 The agent vs PULS.** The same agent tries the PULS widget. The cursor moves, the ring doesn't, so it gets **RESPINS** (rejected). The dashboard shows a flat ring-motion line next to the cursor curve.
3. **0:50–1:30 Human.** A judge wears the ring: pulse on screen, cursor A → B, **APROBAT** (approved) in about 2 s. Overlay of ring vs cursor curves.
4. **1:30–2:15 We attacked ourselves.** Token replay gets "Semnătură validă · Nonce folosit · RESPINS" ("Valid signature · Nonce used · REJECTED"). A 3D-printed finger shows no pulse and gets RESPINS. Show a table of our own attack results with numbers.
5. **2:15–3:00 Honest limits + impact.** "A paid human can still pass; nothing that reads the body can stop that. What we stop is unattended machines." Close on uses: payments approved by AI agents, voting, ticketing, account creation. "CAPTCHA a murit. Inima nu."

Backup: a full recorded run, in case the hardware dies on stage.

## 9. Plan (~20 h, team of 4 [OPEN: actual size])

| Owner | Hours 0–6 | 6–12 | 12–17 | 17–20 |
|---|---|---|---|---|
| Firmware | sensors read at 100 Hz (PPG) / 200 Hz (IMU), Web Serial link, signing | state machine, L1 + L3, L4 on device | integration, fix, demo mode debug stream | freeze, rehearse |
| Signal | algorithms in Python on recorded data from the lab sensors | **hour-8 gate: L2 test on 3–4 people** (real vs 200 decoys); L4 threshold from 20 genuine + 20 bot traces | port thresholds, attack table numbers | slides numbers |
| Web | widget + waypoints + pointer capture, server challenge/verify | dashboard | attack kit (bot script, replay) | polish |
| Demo/hardware | ring.scad, print sizes, wiring | finger fake (3D), pitch draft | recordings, backup video | rehearse ×3 |

Gates:
- **Hour 8:** L2 passes on the team, or it's demoted to a research slide.
- **Hour 12:** end-to-end token works with a real ring. If not, switch to the phone fallback.
- **Hour 17:** feature freeze.

## 10. Risks and fallbacks

| Risk | Fallback |
|---|---|
| Lab hardware missing a part **[OPEN: inventory]** | Phone as the device: camera + flash fingertip pulse, phone IMU, WebCrypto non-extractable key; ESP32 ring shown as the production design |
| Ring-base pulse too weak | Fingertip clip on another finger; ring keeps the IMU |
| L2 breathing check unreliable | Demote to slide; wake-up = L1 + L3 |
| BLE flaky | USB Web Serial only (Chrome/Edge desktop) |
| Clock-sync jitter > 20 ms | Drop the 0–60 ms lead rule, keep S ≥ 0.6 and the 100 ms relay cap |
| Live demo fails | Recorded run + dashboard screenshots |
| Judge asks about accessibility (arrhythmia, transplant, no hands) | Fallback path: classic verification; PULS is an option, not a gate |

## 11. Judging criteria → where we score

- **Prototype:** a working ring + token + server, plus measured attack results.
- **Theme & UX:** it tests the exact human/AI boundary of 2080, a living body moving the cursor; ~2 s per CAPTCHA.
- **Originality:** no product or paper combines local pulse liveness, motion-to-cursor matching and a signed CAPTCHA token.
- **Impact:** a drop-in widget for any site; privacy by design (no biometrics leave the ring); extends to payments and AI-agent approvals.
- **Presentation:** a live AI agent fails on stage, a judge passes, and we attack ourselves.

## 12. Open items

1. Lab hardware inventory: board, pulse sensor model, IMU model, OLED, 3D printer.
2. Team size and who takes which row in section 9.
3. Hackathon end time (for the real timeline).
4. Name: PULS (default) or another.
