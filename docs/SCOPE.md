# Project scope (HackItAll 2026, "ESTI UMAN?")

> Working name: **PERPLEX** (muscle signature). The name is not final.
> Status: scope agreed in the grilling session on 5 Dec 2026. The open decisions are listed at the end.

## 1. What we build

A forearm band that proves **every mouse movement, trackpad gesture, click and key press on a PC came from the muscles of the live human wearing it**, not from an AI that injects input.

It is **not a one-time gate**. There is no "approve, then let the AI continue": the proof runs continuously, for every input.

**Two-tier verdict, shown live:**
- **HUMAN ✓/✗:** the input matches a muscle signal from a live wearer.
- **OWNER ✓/✗:** the wearer is the enrolled person.

## 2. Decisions made

| Topic | Decision |
|---|---|
| What the band proves | Both: a live human has worn it since unlock (pulse, skin contact, pulse-vs-muscle consistency), **and** identity (a per-user model) |
| Inputs | Mouse, trackpad, clicks and keyboard. All four are kept and ranked by reliability, with a live confidence score for each |
| Human puppet (a person typing what an AI tells them) | Out of scope. We claim "the input physically came from a human", and say so openly |
| Unlock | A muscle-key gesture (the fuzzy-extractor key from the muscle signal) |
| Live-wearer signals | Pulse, skin contact, and pulse-vs-muscle timing consistency |
| Our own algorithm | **Muscle key** (a fuzzy extractor: a noisy body signal plus the chip secret gives a stable key, and no template is stored) **+ causal/match proof** (a signed, hash-chained stream; an input counts only if a matching muscle event exists). **Zero-knowledge proof as a stretch goal** ("score ≥ threshold" proved without revealing data). It is built on standard crypto (ECDSA P-256); we invent no cipher |
| Where the ML runs | Try everything on the band first. If that is too slow, split it between the band and the server |
| PC side | A **Rust + Tauri** desktop app (Windows first, then macOS and Linux). It takes system-wide input hooks and reads the Windows "injected" flag (LLMHF/LLKHF_INJECTED) as a free first filter. The app is only a messenger and **fails closed** |
| Browser integration | **Server relay + event cross-check.** The site's JS SDK sends the events *it saw* and its challenge to our verifier; the verifier matches them against the band-signed muscle stream. No localhost, no extension, no Chrome prompts. The account is linked to the band once, with a code shown in the app |
| On failure | Set per site: **strict** blocks injected input; **normal** reports and marks the unbound periods |
| Blockchain (Base Sepolia) | **Device registry** (the public keys of genuine bands, which can be revoked) and an **attestation registry** (a hash, pass/fail and a timestamp per session). No payments. **Never biometrics on-chain** |
| Data | Store no biometric data on our servers or on-chain, unless storing it makes the product clearly better (then decide case by case, encrypted, with consent) |
| First market | **Online exams and remote hiring** |
| EU AI Act | **Compliance as a moat.** These uses are high-risk (Annex III). We do no emotion recognition (it is banned in education), store no biometric template, keep a human reviewing every flag, and offer a non-biometric fallback |
| Training data | Our team, plus volunteers recruited at the event (this doubles as the paper's pilot study) |
| Demo | **A live attack ladder:** an AI agent alone → the wiggle attack → a replayed recording → the human (green) → a different wearer (OWNER ✗). Then **the jury tries to cheat** |
| Paper | A draft **written during the hackathon**, shown at the demo |

## 3. Hardware we have

> **The current, detailed inventory is in `HARDWARE.md`** (from photos, with wiring and open questions). The table below is the original snapshot.

| Part | Status | Role |
|---|---|---|
| ESP32 (model to be confirmed: S3 or classic) | ✅ have | The band's brain, BLE, signing |
| IMU (MPU6050 class) | ✅ coming | Arm and wrist motion; the mouse; the wiggle attack; a possible second muscle-vibration sensor |
| Analog optical pulse sensor (RoboRomania) | ✅ have | Live wearer |
| Electret microphone module (RoboRomania) | ✅ have | **Muscle sound (MMG)**: replaces EMG |
| LM358 op-amp | ✅ have | Mic preamp, ~100× gain, powered at 5 V, output divided down to 3.3 V |
| MyoWare Cable Shield + snap cables | ✅ have | Useless without the MyoWare sensor board |
| 3D printer | ✅ have | Sealed mic chamber, forearm cuff, ESP32 pod |
| **EMG sensor (MyoWare)** | ❌ none | Replaced by MMG (mic + IMU) |
| **Secure element (ATECC608)** | ❌ none | Replaced by the ESP32's own key protection (flash encryption + eFuse; the Digital Signature peripheral if it is an S3) |
| Gel snap electrodes | ❌ not needed | Only needed if an EMG sensor turns up |
| Power bank | ⬜ get one | Safety: never run skin sensors from a mains-connected laptop |

**Consequence:** the muscle signal is **mechanomyography** (muscle vibration measured with the mic in a sealed chamber, plus the IMU), not EMG. The pitch: "a €10 sensor and no electrodes. EMG is the pro version."

## 4. Architecture (short)

This is the sketch from the scoping session. Since then the hardware became a sensor hub on the forearm plus an M5Stack Core2 on the wrist (`HOW_IT_WORKS.md`), and in the hackathon build the laptop app signs. The system as built: `ARCHITECTURE.md`.

```
[band: ESP32 + mic/LM358 + IMU + pulse]
   │  signs (key in ESP32): muscle events + motion + pulse + server nonce + counter, hash-chained
   ▼ BLE
[Tauri app: OS-wide hooks + "injected" flag]  ── relays the signed stream ──►  [verifier server]
                                                                                 ▲   │
[website + our JS SDK] ── events the page saw + challenge ──────────────────────┘   │
                                                                                     ▼
                                          match? → signed verdict (HUMAN / OWNER)
                                          → hash on-chain (attestation registry)
                                          device key checked in the device registry
```

## 5. Software

The full software spec is in **`SOFTWARE.md`** (flows, data models, APIs, contracts, team split). Since this scope was written, we have also decided:
- **The band signs the verdict** (on-band ML). The server only relays and checks.
- **Core claim, hybrid:** for clicks and keys, the muscle fires *before* the input (~100–140 ms, estimated). For mouse and trackpad, the hand motion *matches* the cursor.
- **Base Sepolia** for the demo; the same contracts are also deployed on Ethereum Sepolia.
- The chain gets a **Merkle root every ~1 min**, and anyone can verify a single page fully on-chain on demand.
- **Infrastructure:** TypeScript on Cloudflare Workers with Durable Objects, Supabase Postgres and Upstash Redis.
- The site gets a **signed verdict token** and verifies it locally.
- **Keyboard:** timing and key class only.
- **Raw signals stay on the band and laptop**, except in a consented training mode.
- **One owner plus a guest mode** per band.
- The demo site is a **fake exam platform**.
- **ZK stretch goal:** anonymous "I own a genuine band".
- Correction: the ESP32-S3's Digital Signature peripheral is RSA-only, so P-256 signing runs in software, with the key in flash-encrypted NVS.

## 6. Open decisions

1. ~~Core claim~~ Decided: hybrid (see section 5).
2. **Sensor placement** on the arm. To be decided after the first signal tests. The research favours an MPU6050 on the forearm extensors, sampled at 1 kHz, with the mic in a 7 mm × 5 mm sealed cone as a secondary sensor.
3. **ESP32 model**: S3 or classic. Affects BLE, the ML on the band and key protection.
4. Final project name.
5. Paper venue after the hackathon (CHI posters 21 Jan 2027, NDSS posters 8 Jan 2027, or arXiv first).
