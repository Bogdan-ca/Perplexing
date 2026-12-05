# Hardware inventory (PERPLEX band)

> Last updated: 5 Dec 2026, from photos of what the team has. Wiring and pins are proposals until the first signal tests.
> Placement on the arm: decided in §2c. **How the whole hardware works: `HOW_IT_WORKS.md`.** Pins and schematics: `WIRING.md`.

## 1. What we have

| # | Part | Qty | What it is | Role in the band | Power | Connects to | Notes |
|---|---|---|---|---|---|---|---|
| 1 | **Adafruit Feather HUZZAH ESP8266** (identified 5 Dec 2026; earlier listed as "ESP32 dev board") | 1 | ESP8266, Wi-Fi only (no BLE), 4 MB flash, LiPo charger, micro-USB | **Spare.** Cannot be the sensor hub: only one analog input (A0, 0–1 V) | 3.3 V logic, USB 5 V or 3.7 V LiPo | — | Not an ESP32. Could at most give a 3.3 V supply or a Wi-Fi debug link |
| 2 | **GY-521 (MPU6050) IMU** | 1 | 3-axis accel + 3-axis gyro, I2C | Arm/wrist motion for mouse correlation; muscle vibration (accel MMG at 1 kHz); wiggle-attack detection | VCC 3.3–5 V (on-board regulator) | I2C SDA/SCL (400 kHz), INT → GPIO | **Header pins not soldered yet.** Pins: VCC GND SCL SDA XDA XCL AD0 INT |
| 3 | **Electret microphone capsules** (bare, no board) | 2 | Condenser mic capsule, ~9.7 mm diameter (measure with calipers) | **MMG**: mic A in a sealed 3D-printed chamber on the muscle; mic B facing air as a **noise reference** (A − B removes keyboard clicks and room sound) | Bias 3.3 V via 2.2 kΩ | → coupling cap → LM358 | Wires must be soldered on. The pin joined to the case is GND (−) |
| 4 | **LM358P** dual op-amp (DIP-8) | 2 | 2 op-amps per chip, 4 in total | Mic preamps (1 per mic, ~100×), plus 2 spare (second gain stage, or buffers for flex/EDA) | 5 V | Output → 1 kΩ → ADC1 pin | Output only swings to ~Vcc − 1.5 V, so center the signal at 1.65 V |
| 5 | **Pulse sensor** (PulseSensor clone, heart logo) | 1 | Analog optical PPG | Live wearer: pulse, and pulse-vs-muscle timing consistency | **3.3 V** (so output stays ≤ 3.3 V) | Signal → ADC1 pin | Wires are green/blue/purple; check the S / + / − marks on the back |
| 6 | **Flex sensor** (~11 cm, resistive) | 1 | Resistance rises when bent (~25 kΩ flat → ~100 kΩ bent) | **Force myography (FMG)**: under the strap it picks up the muscle bulge. Or across the wrist for flexion/extension (mouse) | 3.3 V divider | Divider with ~47 kΩ → ADC1 pin | Reacts to bending, not stretching; test how much signal it gives on the arm |
| 7 | **3-lead snap cable** (3.5 mm jack) | 1 | Electrode leads | Skin contact and EDA (see #8). Plugs straight into an AD8232 if we get one | — | — | — |
| 8 | **Gel snap electrodes** (2 types) | several | Disposable ECG/EMG pads | **Skin contact** (electrode → ESP32 capacitive touch pin) and **EDA/GSR** (2 electrodes + resistor divider → ADC): live-wearer signals | — | Touch GPIO / ADC1 | Single use; bring spares |
| 9 | **MyoWare Cable Shield** | 1 | Jack-to-pins adapter only | None without the MyoWare sensor board | — | — | Can serve as a 3.5 mm jack breakout |
| 10 | **M5Stack Maker Watch Dev Kit v1.1** (no M5Core) | 1 | Watch frame + strap + **700 mAh 3.7 V LiPo** battery base + M-Bus proto board | **Strap and enclosure** for the band; battery for running unplugged (safety: not tied to a mains laptop) | 3.7 V LiPo | M-Bus pins | The battery is raw 3.7 V. A plain ESP32 dev board's AMS1117 regulator **cannot** run from it (it needs ≥ 4.3 V), so it needs a boost to 5 V or a low-dropout regulator. Ideal if we have an M5Stack Core2 (see §4) |
| 11 | **3D printer** | — | — | Sealed mic chamber, forearm cuff, ESP32 pod | — | — | — |
| 14 | **FSR, round, "ALPHA 20-33"** (force-sensing resistor, ~13 mm active area, pins already crimped) | 1+ (count them) | Resistance falls with pressure (>1 MΩ untouched → a few kΩ pressed) | **Force myography (FMG)**, our best muscle-bulge sensor: under the strap, the muscle pushes on it when the fingers or wrist contract. 3–8 FSRs around the forearm make an FMG array (the research reports ~90%+ gesture accuracy) | 3.3 V divider | Divider with **10 kΩ** to GND → ADC1 pin | Needs a **3D-printed bump (puck)** on top so the strap presses it onto the muscle. **Do not solder on the silver traces** (the plastic melts); use the crimped pins with female jumpers |
| 15 | **M5Stack Core2 bottom shells + `Core2_Ext` v1.0 boards** | 2 | The original Core2 base: frame with magnets, M-Bus pass-through, a **PDM MEMS mic (SPM1423)**, and probably the **MPU6886 IMU** (small chip next to the mic; to verify) | Evidence that **Core2 units (the top with the screen) exist in the lab**. If the IMU lives on `Core2_Ext`, move this board into the Maker Watch frame so the Core2 keeps its IMU and mic | — | M-Bus | Look for the Core2 tops (54×54 mm, screen, USB-C) |
| 16 | **M5Stack Core (Core1 family, 3 physical buttons, dark body)** | 1 | ESP32 (classic) + 2" screen + 3 buttons + IP5306 battery management. Variant to confirm from the back label: **Basic** (no IMU) / **Gray** (IMU) / Fire | **Band brain candidate**: fits the Maker Watch kit (listed as compatible with CORE1), charges the 700 mAh battery itself (no boost needed), and the screen shows the HUMAN/OWNER verdict on the wrist | 5 V USB-C / battery | M-Bus (ADC on GPIO35/36), Grove port A (I2C) | The `Core2_Ext` bottoms (#15) do **not** fit this; they belong to a Core2 |
| 17 | **Piezo discs**: 3 bare brass (~27 mm) + 1 coated (silver) contact pickup with an extended lead | 4 | Piezoelectric contact sensor: outputs voltage when bent or vibrated | **MMG contact microphone**: better than the electret for muscle vibration, because it hears what touches it and barely hears room sound (keyboard clicks) | No supply needed (passive) | 1–4.7 MΩ to Vref (low cut ~2–8 Hz) → LM358 ×10–50 → ADC1 | Press it onto the muscle with the strap or bump. A hard tap can produce tens of volts: always buffer it, never wire it straight to the ESP32 |
| 18 | **M5Stack Core2** (white body, touch screen with 3 touch circles) | 1+ | ESP32-D0WDQ6-V3 (classic, dual core, BLE 4.2), 16 MB flash, **8 MB PSRAM**, 2" capacitive touch screen, AXP192 power management, vibration motor, RTC. The **MPU6886 IMU and SPM1423 mic sit in the bottom** (the `Core2_Ext` board, #15) | **Recommended band brain**: fits the Maker Watch kit (CORE2 compatible); PSRAM gives room for the on-band ML model; the screen shows the HUMAN/OWNER verdict; the vibration motor gives haptic "unbound input" alerts | 5 V USB-C / battery | M-Bus, Port A (I2C: 32/33), Port B (26/**36**), Port C (13/14) | **Tested 5 Dec 2026 (COM11, CP210x → v1.0):** board = Core2 ✓; internal I2C shows AXP192 0x34, touch 0x38, RTC 0x51; touch and vibration confirmed by hand. **No ATECC608 (0x35/0x6A) → not the AWS edition. No IMU at 0x68 without `Core2_Ext`**. After fitting a `Core2_Ext` bottom, the **MPU6886 IMU shows at 0x68 ✓** (so the IMU lives on `Core2_Ext`). **Keep a `Core2_Ext` board in it**, or we lose the IMU and mic. The AWS edition has an ATECC608 |
| 19 | **M5Stack port-expansion base** (grey shell; Grove ports B, C, D, E + Port A header; DIP switches per port) | 1 | Routes the Core's GPIOs to Grove connectors; the DIP switches pick which GPIO each port uses (PortD1: 3/22/**34**, PortD2: 1/21/**35**, PortE1: 0/2/27, PortE2: 2/25/19) | **No-solder sensor wiring**: Grove cables to the analog front ends. Ports D and E can expose **GPIO34/35 (ADC1)** for analog sensors | via M-Bus | Grove | On a Core2, GPIO34 is the mic data pin, so do not use PortD1 = 34 while `Core2_Ext` is fitted. Fits Core1 (grey shell); check that it stacks on the Core2 |
| 12 | Silver tape / strip (seen in photo) | ? | Probably aluminium tape | Could be shielding for the mic leads, or a DIY dry electrode | — | — | To confirm |
| 13 | Round purple board (seen in photo) | ? | Unknown | — | — | — | To confirm |

**Also found (5 Dec 2026):** an **Arduino Nano 33 BLE Sense Rev2**, now the band's sensor hub (see §2c), an **Arduino Nano ESP32** (spare hub), plus an Arduino Pro Mini (3.3 V or 5 V unknown) and an **Arduino Nano** (ATmega328P, 5 V logic, 8 analog inputs A0–A7, 10-bit). It could read the FSR + pulse and send them to the Core2 over UART, with a divider on its TX because the Core2 is 3.3 V. The lab also has more Arduino, Raspberry Pi and Feather boards, not yet identified.

## 2. Verdict and what is still missing

**Verdict (5 Dec 2026): what we have is enough for a working prototype.** Core2 + Maker Watch (brain, battery, strap) · IMU ×2 (Core2 MPU6886 + GY-521) · piezo ×4 (MMG) · FSR (FMG) · pulse · electrodes (contact/EDA) · LM358 ×2 (4 op-amps). Only cheap consumables are missing.

**Must have:**

| Part | Why | Where |
|---|---|---|
| **Resistor assortment** (1 k, 10 k, 100 k, **1 M**, 4.7 M) | FSR dividers (10 k), piezo bias (1–4.7 M), gain, Vref | RoboRomania (600-piece, 30-value set) |
| **Capacitor assortment** (10 nF, 100 nF, 1 µF, 10 µF) | Vref decoupling, filtering | RoboRomania / Optimus |
| Mini breadboard (170 pt) + jumpers M-M, M-F + Grove-to-Dupont cables | Analog front end on the arm; connects to Core2 Port A / M-Bus | Lab (M5Stack box) or RoboRomania |
| Soldering iron + solder + heat shrink | GY-521 headers, extending the piezo leads | Lab |
| **Forearm cuff**: a tennis-elbow (epicondylitis) strap from a pharmacy, or an elastic/velcro band or sports armband, + kinesiology/medical tape + double-sided tape | The sensors sit on the forearm muscles, 5–10 cm below the elbow, not under the watch | Pharmacy / sports shop, or 3D-print a cuff |
| Thin flexible wire (~30 cm) | Cuff → watch | Lab |

**Nice to have:**

| Part | Why |
|---|---|
| **ADS1115** (I2C ADC, 4 channels) | Not needed since v3 (the hub reads the FSR + pulse). Only useful for extra slow channels (more FSRs, EDA). Only for **slow** signals (≤860 SPS total); piezos stay on the native ADC |
| More FSRs (3–4 total) | FMG array, which tells fingers apart |
| AD8232 | Real EMG. Not available in Bucharest today |

## 2b. Pin plan on Core2 (no ADS1115 needed)

| Signal | Pin | Why |
|---|---|---|
| Piezo A (flexors) → LM358 | **GPIO36** (Port B) | Native ADC1, 1–2 kHz sampling for MMG |
| Piezo B (extensors) → LM358 | **GPIO35** (M-Bus) | Native ADC1 |
| FSR | **GPIO32** (Port A, used as analog) | ADC1 |
| Pulse | **GPIO33** (Port A, used as analog) | ADC1 |
| GY-521 IMU | **Internal I2C 21/22** (M-Bus SDA/SCL) | Frees Port A for analog. **Set AD0 → 3.3 V (address 0x69)**, because the Core2's own MPU6886 is already at 0x68 |
| Electret mics | — (spare) | The piezos replace them; keep the electrets as a noise reference if needed |

Do not use GPIO34: it is the Core2 mic data pin.

> **Superseded (5 Dec 2026):** the band now uses all 4 piezos. The current pin map is in §2c and `WIRING.md`.

## 2c. Forearm band layout and wiring (decided 5 Dec 2026)

**Layout.** The Core2 sits at the wrist like a watch. A separate band goes round the forearm, 5–8 cm below the elbow, over the muscle bellies, because the wrist is mostly tendon. The sensors on the band:

| Sensor | Position on the band | Why |
|---|---|---|
| 4 piezos (each → its own LM358 channel; 2× LM358 = 4 channels) | 2 on the extensors (top of the forearm), 2 on the flexors (palm side) | Shows which finger is working. A desk knock reaches all 4 equally, while a muscle event shows locally, so it is hard to fake |
| FSR | Palm side, under the strap, with a 3D-printed bump on it | FMG: the muscle bulges |
| Pulse | Palm side, against the skin, shielded from light | Live wearer |
| Flex sensor | On a finger, wired to the band (A4) | Ground truth for training: when a finger bends. Replaces the GY-521, which is no longer used |

Every piezo and the FSR need steady pressure on the skin, so the band needs a pocket and a bump for each.

**Wiring (v4, 5 Dec 2026).** An **Arduino Nano 33 BLE Sense Rev2** (nRF52840, 3.3 V logic, 8 analog inputs, onboard BMI270 IMU and PDM mic) sits on the band as the sensor hub:
- It reads the 4 piezos (each through its own LM358 channel), the FSR, the pulse and the flex sensor, all at 1 kHz.
- Motion comes from its own BMI270. The flex sensor (finger) goes on A4, so the GY-521 is not used.
- It sends timestamped 162-byte frames to the Core2 over one Grove cable into Port C (5V, GND, TX/RX), and the same frames on its own USB. For the hackathon the Core2 only forwards them to the laptop (pass-through).

No ADS1115 is needed. Full schematics and pin map: **`WIRING.md`**.

## 3. Proposed analog channel (one per mic)

```
3.3V ─ 2.2kΩ ─┬─ mic(+)      mic(−) = GND
              └─ 1µF ─┬─ LM358 IN+
Vref 1.65V ─ 100kΩ ───┘
Vref = 10kΩ/10kΩ divider from 3.3V, 10µF to GND
Gain: Rf 100kΩ (10nF in parallel → low-pass ~160 Hz)
      Rg 1kΩ in series with 10µF to GND → ~100×
LM358 at 5V; output ─ 1kΩ ─ ADC1 pin (centered on 1.65V)
```

## 4. Open hardware questions

1. **ESP32 model**: classic ESP32 for now (Core2 and Core1 both use it). The P-256 key goes in software with flash encryption + eFuse, unless a Core2 for AWS (ATECC608) turns up.
2. ~~Do we have an M5Stack Core?~~ **Yes: a Core2 (#18) and a Core1 (#16).** Proposal: Core2 in the Maker Watch as the band brain, with the Core1 as a spare or as a bench rig for signal tests.
3. Placement of the mic chamber, IMU, flex sensor and electrodes on the forearm. Decide after signal tests.
4. ADC budget: see §2b. 4 native ADC1 pins on Core2 (32, 33, 35, 36). Anything more goes through an ADS1115. Never use ADC2 pins (they stop working while BLE/Wi-Fi is on).
