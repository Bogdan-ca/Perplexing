**Build it as a physical-presence step-up for a high-value action.** The strongest demo claim is “a registered device signed a fresh measurement after someone followed a breathing cue.” The leap from that to “the person controlling this session is human” is where the design breaks. A paid human with a registered key can pass, and a compromised sensor path can make the key sign fabricated evidence.

## 1. Threat model

Cost and skill are relative estimates for this prototype. Assume the server pins a provisioned device key. If clients can register arbitrary keys, a software bot can register its own and sign any verdict.

| Attack | Cost / skill | What holds |
|---|---|---|
| Software-only bot | Low / low | A pinned key and server-side signature verification stop a bot that lacks access to a registered signer. |
| Replay signed response | Low / low | Bind an expiring nonce to the session and action. Consume it atomically, so concurrent submissions yield at most one success. |
| Light injection | Low parts cost / medium–high skill | An opaque clip and signal-quality checks help against crude interference. Random LED modulation can reject some unsynchronized light. Responsive injection remains possible. |
| Pumped fake finger | Medium / medium–high | Shape and cue matching may reject a crude fixed-rate pump. A driven phantom that produces plausible optical signals can pass in principle. |
| Sensor I²C MITM | Low parts cost / medium skill with physical access | The exposed sensor bus is the cheapest credible hardware bypass. The signer trusts the samples it receives. Enclosure raises the access cost. [MAX30102 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX30102.pdf) |
| Key extraction or signer abuse | Low–medium on an unlocked dev board / higher for protected-key extraction | Hardware-backed signing raises extraction cost. Firmware integrity and debug lockdown matter because compromised firmware may still use the signer. |
| Paid-human relay | Recurring labor and a registered key / low skill | Passes. Per-key rate limits cap throughput. A witness adds another participant a farm can supply. |
| Coerced human | Requires access and leverage / little technical skill | Passes. The signal cannot establish consent. |

## 2. Is the breathing challenge robust?

**It’s a plausible freshness signal under a trusted sensor path. Its reliability in a 30–60 second window is unknown.** RSA strength and phase vary across people and breathing rates. Finger PPG measures pulse arrivals, which also reflect transit-time variation. The on-screen cue measures what you asked the person to do. Drop the **95–100% SpO₂ gate**. It buys little spoof resistance and adds rejection risk from poor perfusion and measurement error. [RSA variability study](https://pubmed.ncbi.nlm.nih.gov/14751864/), [PPG timing study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6774289/), [FDA oximetry review](https://www.fda.gov/media/175828/download#page=34)

If an attacker controls the samples and sees the cue, a plausible pulse waveform whose beat spacing tracks the cue can satisfy both morphology and timing checks. A full schedule sent upfront gives them the entire target. Cue-by-cue disclosure limits preparation, but physiological lag gives a responsive attacker time. Optical injection adds alignment and synchronization work. Digital sample substitution bypasses that work. Even a reflector can return the LED code, so a matching reflection alone establishes little about tissue.

**Decision test by hour 8:** Use comfortable, mildly varied cues and a fixed lag window. Score each trace against its true cue and several similarly paced wrong cues. Freeze the scoring rule, then repeat with another person and include motion and no-finger trials. If the true cue repeatedly fails to win, demo signed pulse detection and show RSA as experimental.

## 3. Web Serial for the hackathon

Use **desktop Chrome on localhost**, a tested USB cable, a **Connect key** button, and a browser pacer timed to the device’s capture. Firmware computes the verdict and signs a versioned payload containing the nonce, action, schedule digest and verdict. The server verifies against the pinned key. Keep raw PPG local. A single-use nonce is enough for the demo. Use whichever hardware signer works early. If provisioning stalls, label the firmware key honestly. ATECC608 uses P-256 ECDSA. The S3 DS peripheral uses RSA. [Chrome Web Serial](https://developer.chrome.com/docs/capabilities/serial), [Microchip datasheet](https://onlinedocs.microchip.com/oxy/GUID-5C346303-A9CB-4341-B67F-4354AB92FE04-en-US-3/GUID-7BD9A337-4F8E-4D6B-9EE3-80FBBD24BA4B.html), [Espressif DS docs](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/ds.html)

CTAP2 adds USB HID interoperability and credential lifecycle work. WebAuthn is worthwhile later for origin-bound account authentication. Its user-presence flag does not independently establish physiological liveness. [CTAP2 specification](https://fidoalliance.org/specs/fido-v2.1-ps-20210615/fido-client-to-authenticator-protocol-v2.1-ps-20210615.html), [WebAuthn specification](https://www.w3.org/TR/webauthn-2/)

## 4. Three-minute demo

- **0:00–0:25** — “It’s 2080. An agent is about to approve a high-value transfer. This site asks for a fresh physical check.” Start capture immediately.
- **0:25–1:25** — Breathe with the cue. Show the real pulse and cue on one timeline. Let the server unlock the mock transfer on acceptance.
- **1:25–2:05** — Start another approval and resubmit the exact signed response using a demo button. Show **Signature valid · Challenge mismatch · Transfer locked**. This demonstrates freshness.
- **2:05–3:00** — Show actual trial counts and the true-cue versus wrong-cue result. Close with “A paid human can still approve. Our target is unattended automation at high-value moments.”

## 5. Build risks and 20-hour plan

1. **Dirty PPG** — Use an opaque finger rest, live signal quality and an explicit retry.
2. **Weak RSA discrimination** — Use the hour-8 gate. Avoid tuning on the presenter alone.
3. **Signer provisioning** — Time-box it. Integrate firmware signing first if needed.
4. **Cue drift or USB failure** — Use device timestamps, rehearse reconnect, carry a spare data cable.
5. **Session bugs or stage failure** — Test expiry, wrong action and duplicate submissions. Keep a clearly labeled backup recording.

**Owners:** firmware/sensor, signal/QA, browser/server. A fourth person owns demo and integration. With three, signal/QA owns rehearsal.

| Hours | One milestone per hour, in order |
|---|---|
| 1–5 | Agree protocol → read sensor → stabilize pulse → connect browser → verify first signature |
| 6–10 | Align clocks → collect true/wrong-cue trials → decide RSA scope → integrate verdict → enforce nonce/session/action binding |
| 11–15 | Test replay → test expiry and races → test motion and no-finger → polish retry UX → freeze features |
| 16–20 | Run fresh trials → rehearse live → fix blockers → record backup → verify stage laptop and submit |