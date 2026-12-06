# How the PERPLEX hardware works (wiring v5, frame v2, 5 Dec 2026)

This is the whole hardware picture in one place: what sits where, what each part measures, how the data travels, and how one click gets proven.
- **Pins, parts and schematics:** `WIRING.md`.
- **Parts inventory:** `HARDWARE.md`.
- **How the software, server and chain fit together:** `ARCHITECTURE.md`. Band app protocol: `VERIFIER.md`. Full product design: `SOFTWARE.md`.

![system](wiring/system.png)

## 1. What sits where

![worn on the arm](wiring/band_on_arm.png)

| Place | What | Job |
|---|---|---|
| **Forearm band**, 60 mm wide, 5–8 cm below the elbow (over the muscle bellies; the wrist is mostly tendon) | 4 piezos, FSR, pulse sensor, and the hub pod (Nano 33 BLE Sense + 2× LM358 on 2 mini breadboards) | **Measures.** Senses the muscles, samples them and sends raw frames to the watch. Decides nothing |
| **Wrist** | M5Stack Core2 stack: Core2 on top, Ext.Port module, battery, watch base, strap | **Judges and signs.** Matches muscle activity to every input event, signs a page every ~1 s, shows HUMAN/OWNER, and powers the band |
| **Between them** | 1 Grove cable, ~25–30 cm, from the hub pod to Core2 **Port C** | 5V, GND and serial data (TX/RX crossed) |
| **Laptop** | Tauri app | Hooks every mouse, trackpad and key event, sends it to the watch over BLE, and relays the signed pages to the verifier |

| Back of the forearm (extensors) | Palm side (flexors) |
|---|---|
| ![top](wiring/band_on_arm_top.png) | ![palm](wiring/band_on_arm_palm.png) |

## 2. What each sensor measures

| Sensor | Physical effect | Circuit | Hub pin, rate | Used by the judge for |
|---|---|---|---|---|
| **Piezo ×4** | **MMG**: a contracting muscle vibrates (roughly 5–100 Hz). The piezo bends with the skin and makes a small voltage | 10 kΩ protection → LM358 non-inverting, gain ×11, biased at 1.65 V. Pass band ≈ 8–160 Hz: the low end comes from the piezo (~20 nF, estimate) with the 1 MΩ bias, the high end from Rf 100 kΩ ∥ 10 nF | A0–A3, 1 kHz | **Click and key timing:** when did the muscle fire, and which one. 2 on the extensors (lifting fingers and wrist), 2 on the flexors (pressing, gripping). **Locality:** a desk knock reaches all 4 equally, while a muscle event shows on 1–2 channels |
| **FSR** | **FMG**: the muscle bulges and presses the sensor under the strap | 10 kΩ divider from 3.3 V, on a 3D-printed bump | A6, 1 kHz (the useful content is < 10 Hz) | Grip and press force; slow muscle activity that confirms the piezo bursts |
| **Pulse (PPG)** | Blood volume under the skin changes with each heart beat (light reflection) | Module powered from 3.3 V, so its output stays ≤ 3.3 V | A7, 1 kHz (the useful content is 0.5–4 Hz) | **Live wearer:** 40–180 bpm with a clean waveform. **Consistency:** the same beats show as tiny ripples in the FSR |
| **BMI270 IMU** (on the hub) | Forearm acceleration and rotation | Onboard, internal I2C | 100 Hz | Arm motion vs cursor motion, and catching the "wiggle attack" |
| **Flex sensor** (~11 cm, on a finger) | Bends with the finger: ~25 kΩ flat, ~100 kΩ bent | 47 kΩ divider from 3.3 V. Bending **lowers** the voltage (~2.1 V → ~1.1 V) | A4, 1 kHz | **Ground truth for training:** when and how far a finger bent. Sent as 0 until it is wired |
| **MPU6886 IMU** (in the Core2 stack) | Wrist motion | Inside the Core2 stack, read by the Core2 itself | 100–1000 Hz | Wrist motion vs cursor motion (closer to the hand than the band). **It lives on the `Core2_Ext` bottom board, so check it is in the stack** |

**Power and references.** The Core2 battery feeds 5 V into the Grove port (AXP192). That 5 V goes to the hub VIN and both LM358s. The hub's 3.3 V pin then feeds VREF (1.65 V, the LM358 bias), the FSR divider, the pulse sensor and the flex divider.

## 3. Hub firmware (Nano 33 BLE Sense Rev2)

The hub only samples and forwards. It has no radio and makes no decisions, so all the trust stays in one place, the Core2.

**Loop:**
1. A 1 kHz loop reads A0, A1, A2, A3, A6, A7, A4 at 12 bits (`analogReadResolution(12)`). Channels not wired yet are sent as **0** (a bit mask, `CONNECTED`, in the firmware). If `analogRead` turns out too slow for 7 channels in 1 ms, switch to SAADC scan mode driven by a timer (nrfx).
2. Every 10 ms it reads the BMI270 once (100 Hz).
3. Every 10 samples it sends one frame, **identical on both paths**:
   - on native USB to the laptop, whenever a host has the port open (the baud rate is ignored);
   - on the TX pin (D1 = P1.03) at **460 800 baud** to the Core2, sent by the nRF52840's UARTE with DMA, so the CPU does not wait for it.

**Timing (measured 6 Dec 2026).** The library's IMU read took ~10.7 ms and a blocking `Serial1` write of one frame ~4.9 ms, so the first firmware only reached ~52 frames/s. Now the IMU is one 12-byte I2C burst (register 0x0C, Wire1 at 400 kHz, same axes and units as the library), the UART sends by DMA, and each slow job (IMU, USB write) gets its own 1 ms slot. Result through the Core2: **100.8 frames/s, 0 CRC errors, 0 gaps, frame spacing 10 000 ± 31 µs**.

Code: `packages/firmware/hub/hub.ino`.

**Frame v2 (162 bytes every 10 ms, so 16.2 kB/s, about 35% of the 460 800 baud line). All numbers are little-endian:**

| Offset | Size | Field |
|---|---|---|
| 0 | 2 | Sync `0xA5 0x5A` |
| 2 | 2 | `seq` (u16, little-endian), +1 per frame |
| 4 | 4 | `t0`: hub `micros()` at the first sample (u32) |
| 8 | 140 | 10 samples × 7 channels × u16 (12-bit ADC, 0–4095 over 0–3.3 V), sample by sample, in the order piezo 1, 2, 3, 4, FSR, pulse, flex. Unwired channels = 0 |
| 148 | 12 | BMI270: ax, ay, az in **mg**, gx, gy, gz in **0.1 °/s** (i16), read once per frame |
| 160 | 2 | CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF) over bytes 2–159 |

Sample `s` of a frame was taken at `t0 + s × 1000` µs. `t0` wraps every ~71.6 minutes. At rest the piezo channels sit near 2048 (1.65 V).

**Reading it on the laptop:** `packages/firmware/tools/hub_reader.py` finds the sync bytes, checks the CRC and `seq`, and writes one CSV row per sample:
- hub on USB: `python hub_reader.py COM7`
- via Core2: `python hub_reader.py COM11 --baud 921600`

It prints frames/s (want 100), CRC errors, gaps and the range of each channel once a second.

## 4. Core2 firmware

**Hackathon mode (now): pass-through.** `packages/firmware/core2_passthrough/` does three things:
- powers the hub through Port C;
- reads the frames at 460 800 baud;
- forwards every byte **unchanged** to USB at 921 600 baud.

The screen shows bytes/s (want 16 200). The judging runs in the model on the laptop. The judge, signing, BLE and the Tauri app below come after the hackathon.

**Product mode (after the hackathon): the judge.**

1. **Read the frames** from `Serial2` (G14 = RX, G13 = TX: verified 5 Dec 2026). Check the sync and CRC, and count any `seq` gaps.
2. **Align the clocks.** For each frame, note the Core2 time on arrival. Fit `core_time = a·hub_time + b` over the last few seconds, which absorbs the drift between the two crystals. Subtract the fixed ~3 ms transfer time of a frame. The app ↔ band clock sync (NTP-style, ±5 ms target) is in `SOFTWARE.md`.
3. **Extract features** (sliding windows):
   - **Piezo:** band-pass 10–100 Hz → TKEO → envelope → an onset time per channel.
   - **FSR:** low-pass 10 Hz → its rate of change.
   - **Pulse:** peak detection → bpm and a signal-quality score.
   - **IMU:** gyro and acceleration → an arm velocity estimate.
4. **Judge each input event** from the app (rules first, a small model later; see `SOFTWARE.md` §7):
   - **Click or key:** bound if a muscle onset falls in **[t − 250, t − 40] ms** before it (the window is to be tuned on our data).
   - **Mouse or trackpad move:** bound if the arm or wrist velocity correlates with the cursor `dx, dy` over 250 ms.
5. **Sign and show.** Every ~1 s, sign a page (ECDSA P-256 with `K_dev`) and send it over BLE. The screen shows HUMAN ✓/✗ and OWNER ✓/✗. The watch vibrates on an unbound input.

## 5. One click, step by step

| Time | What happens |
|---|---|
| t − ~150 ms (estimate) | The brain fires the finger flexors. The flexor piezos (3/4) see a burst; the extensors barely do |
| t − ~140 ms | The hub has sampled the burst; within ≤ 10 ms it goes out in a frame, ~3 ms later it is on the Core2 |
| t | The finger presses the mouse button. The OS hook in the app sees `btn_down` with `injected = false` |
| t + a few ms | The app sends the event over BLE with a band-time timestamp |
| t + ~10 ms | The judge finds a flexor onset 150 ms before t, inside [t − 250, t − 40], so the event is **bound** |
| end of the 1 s window | The event is counted in the page (`n_ev`, `n_bound`), and the page is hashed into the chain and signed |

**An AI clicking instead** produces the same `btn_down` with no muscle onset before it, so the event stays **unbound**. Software injection also sets the `injected` flag. A USB robot does not set the flag, but it still has no muscle onset.

## 6. Power budget (estimates, to be measured)

| Load | Current |
|---|---|
| Nano 33 BLE Sense, radio off | ~10–20 mA |
| 2× LM358 | ~1–2 mA |
| Pulse sensor | ~4 mA |
| FSR divider + VREF | < 0.5 mA |
| **Band total, at 5 V** | **~20–30 mA** |
| Core2 with the screen on | ~100–200 mA |

With the 700 mAh battery in the watch base, plus the Core2's own battery, that is a few hours. That is enough for the demo. For long tests, use a power bank, **never a laptop plugged into the mains** while sensors touch skin.

## 7. What it can and cannot do (say it honestly)

**It can:**
- Tell when the forearm muscles fire, and roughly which group (extensors or flexors).
- Tell grip and press force (FSR).
- Detect a live wearer (pulse).
- Match all of this to the timing of clicks and keys, and arm or wrist motion to cursor motion. This is exactly the core claim: "this input physically came from this arm".

**It cannot:**
- Measure the muscles' electrical signal. That needs EMG; MyoWare is the pro version.
- Tell individual fingers apart reliably with only 4 piezos and 1 FSR.
- Rebuild the exact cursor path from muscles alone.

**It depends on contact.** The piezos and the FSR only work when pressed firmly on the skin, which is why the band is tight and each sensor has a bump.

**Go / no-go test before building everything:**
1. Build one channel: piezo 1 → LM358 → A0.
2. Hold it under the band on the forearm, make a fist, then click a mouse.
3. If A0 jumps clearly above the noise each time, carry on. If not, try more gain (Rf 470 kΩ → ×48, with the optional cap across Rf at 2.2 nF instead of 10 nF, to keep the top of the band near 150 Hz) or more pressure (a taller bump) before deciding on an EMG sensor.

## 8. Building it in practice

- **The band.** Pharmacy or orthopaedic shop: a **tennis-elbow (epicondylitis) strap**. It sits just below the elbow, closes with velcro and has a pressure pad. Other options: a sports sweatband or compression sleeve, or 5–6 cm wide elastic with velcro from a haberdashery.
- **Breadboard wire.** A mini breadboard takes solid wire of about 0.4–0.8 mm. Thicker wire does not fit, and stranded wire does not stay in. Good sources:
  - **an old Ethernet cable**: 8 solid wires inside, the classic breadboard wire (check that they are solid)
  - the leads cut off resistors and capacitors
  - old telephone cable
- **Piezo ends.** Solder each lead to a header pin or 2 cm of thin solid wire, then heat shrink (see `WIRING.md` §5 and `wiring/piezo_ends.png`).
- **Two mini breadboards.** One for the hub, which takes 15 of the 17 columns, and one for the 2 LM358s with their resistors and capacitors.

## 9. Open items

1. Does the hub power up from the Grove 5 V on VIN (is the power LED on)?
2. ~~Which Grove wire colour is G13 and which is G14?~~ Resolved 5 Dec 2026: the hub's TX (white wire on TX1) arrives on G14.
3. Is the `Core2_Ext` bottom (MPU6886 IMU at the wrist) in the watch stack, together with the Ext.Port module?
4. Measure the Ext.Port module, the watch base and the battery before printing the case.
5. The go / no-go signal test (§7).
6. Tune the [t − 250, t − 40] ms window and the motion correlation threshold on our own recordings.
