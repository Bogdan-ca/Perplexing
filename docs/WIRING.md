# Wiring: PERPLEX forearm band (v5, 5 Dec 2026)

**How it all works** (data flow, frames, the judge, one click step by step, power): **`HOW_IT_WORKS.md`**.

**What is wired and tested on the bench** (pins, Bluetooth, how to run the tests, results): **`BAND_TESTS.md`**.

One schematic, used by everyone. **Change it only by editing the scripts in `wiring/src/` and re-rendering.** Never hand-edit the images.

## 1. The pictures

| Picture | What it shows |
|---|---|
| [`wiring/system.png`](wiring/system.png) | The whole system as blocks: sensors → hub → Core2 → laptop → verifier, site, chain. Source: `wiring/src/draw_system.py` |
| [`wiring/overview.png`](wiring/overview.png) | Core2 ↔ Arduino Nano 33 BLE Sense Rev2 hub, plus the FSR, pulse sensor and flex sensor |
| [`wiring/piezo_channel.png`](wiring/piezo_channel.png) | The shared VREF (build it once) and one piezo amplifier channel (build it 4 times) |
| [`wiring/band_parts_3d.png`](wiring/band_parts_3d.png) | Every part at real size (scale bar = 50 mm), for designing the 3D-printed sleeve. Sizes marked ~ are estimates: measure them before printing |
| [`wiring/band_on_arm.png`](wiring/band_on_arm.png), [`wiring/band_on_arm_top.png`](wiring/band_on_arm_top.png), [`wiring/band_on_arm_palm.png`](wiring/band_on_arm_palm.png) | The watch on the wrist and the band on the forearm, worn together: 3/4 view, back of the forearm, palm side (band drawn see-through) |
| [`wiring/parts_to_find.png`](wiring/parts_to_find.png), [`wiring/piezo_ends.png`](wiring/piezo_ends.png) | What each part to find looks like, and how to put a breadboard end on the piezo leads |

All 3D images come from `wiring/src/band_3d_v2.py` and `wiring/src/shop_3d.py` (Blender 5.1, 1 unit = 1 mm). The scene is saved in `wiring/band_parts.blend`.

How to read the schematics: **two tags with the same name are the same wire.** For example, every `3V3` tag connects to the hub's 3.3V pin.

![overview](wiring/overview.png)
![piezo channel](wiring/piezo_channel.png)
![3D parts](wiring/band_parts_3d.png)
![worn on the arm](wiring/band_on_arm.png)
![back of the forearm](wiring/band_on_arm_top.png)
![palm side](wiring/band_on_arm_palm.png)

## 2. Architecture

```
[forearm band]                                              [wrist]
4 piezos -> 2x LM358 -> A0..A3 ┐
FSR divider ---------> A6      ├ Nano 33 BLE Sense ==Grove cable (4 wires)==> Core2 Port C
pulse sensor --------> A7      │  (samples at 1 kHz,          5V, GND,          (judge, signing,
flex divider --------> A4 ┘   sends timestamped frames)  TX/RX crossed     BLE, screen)
```

**Why a hub:** the Core2 has only 4 free fast analog pins, and we have 6 analog signals. The **Nano 33 BLE Sense Rev2** has:
- 8 analog inputs that work at all times, even with BLE on.
- 3.3 V logic, like the Core2, so it needs no level shifting and no ADS1115.
- Its own IMU (BMI270 + BMM150) and PDM mic on the board, which makes the GY-521 optional. It also means a single 4-wire cable from the band to the wrist.

## 3. Pin map

| Signal | Hub pin (Nano 33 BLE Sense) | Notes |
|---|---|---|
| Piezo 1 (top of forearm, A) via LM358 U1-A + 1 kΩ | **A0** | |
| Piezo 2 (top of forearm, B) via LM358 U1-B + 1 kΩ | **A1** | |
| Piezo 3 (palm side, A) via LM358 U2-A + 1 kΩ | **A2** | |
| Piezo 4 (palm side, B) via LM358 U2-B + 1 kΩ | **A3** | |
| FSR (10 kΩ divider from 3V3) | **A6** | |
| Pulse sensor S | **A7** | |
| Flex sensor on a finger (47 kΩ divider from 3V3) | **A4** | Ground truth for training. Bending lowers the voltage. A5 stays free. **No GY-521 any more**: A4 is taken and the onboard BMI270 is enough |
| To Core2 RX (**G14**) | **TX1 (D1)**, white Grove wire | Grove Port C |
| From Core2 TX (G13) | **RX0 (D0)**, yellow Grove wire | Grove Port C |
| 5V in from the Core2 Grove (red) | **VIN** | Also feeds both LM358s (pin 8) |
| GND (Grove black) | **GND** | Common ground with the Core2 |
| 3V3 out → VREF, FSR, pulse +, flex | **3.3V** | |

**Rules:**
- **The hub's pins are NOT 5 V tolerant.** Only 3.3 V signals and the LM358 outputs go into A0–A7, and each LM358 output goes through its 1 kΩ.
- **Check the hub powers up from the Grove 5V on VIN** (green power LED) before wiring the sensors.
- **Core2 firmware calls `M5.Power.setExtOutput(true)`**, so the Grove 5V stays on when running from the battery.
- **Unplug the red 5V wire while the hub is on its own USB cable** for programming, so two 5V supplies never fight.
- **Verified 5 Dec 2026:** with white on TX1 and yellow on RX0, the hub's TX arrives on **G14**. The Core2 reads RX = G14 (`core2_passthrough.ino`; the band firmware: `hubrx=14` or **[A]**).
- Step-by-step breadboard drawings (both breadboards, every wire): `docs/wiring/breadboard/pas1.png` … `pas4.png`, made and checked by `docs/wiring/src/breadboard_render.py`.

## 4. What to buy or find

| Item | Qty | For |
|---|---|---|
| Resistors 10 kΩ | 11 | 4 piezo protection + 4 Rg + 2 VREF + 1 FSR |
| Resistors 1 MΩ | 4 | Piezo bias |
| Resistors 100 kΩ | 4 | Rf (gain) |
| Resistors 1 kΩ | 4 | Amp output to the hub pin |
| Resistor 47 kΩ | 1 | Flex divider |
| Electrolytic capacitors 10 µF | 5 | 4 × Rg + 1 × VREF. The **+ leg goes up**, the − leg to GND |
| Ceramic capacitors 100 nF | 2 | One per LM358, between pins 8 and 4 |
| Ceramic capacitors 10 nF | 4 | Optional, across Rf (low-pass) |
| Mini breadboard (170 points) | 2 | One for the hub (it takes 15 of the 17 columns), one for the 2 LM358s + resistors |
| Male pin header strip | 1 | Ends for the piezo leads (2 pins per piezo) |
| Thin solid wire, 0.4–0.8 mm | a few metres | Breadboard links. Thicker wire does not fit, stranded wire does not stay in. An old **Ethernet cable** has 8 solid wires inside |
| Forearm band | 1 | A **tennis-elbow (epicondylitis) strap** from a pharmacy (velcro, sits below the elbow), a sports sleeve, or 5–6 cm elastic + velcro |

No ADS1115 is needed any more.

## 5. Cables

| Cable | Qty | For |
|---|---|---|
| **Grove → Dupont** (4-pin Grove to separate jumper ends), ~25–30 cm | 1 | Core2 Port C → hub (5V, GND, TX, RX) |
| Dupont jumpers, male–male and male–female | 1 set | Breadboard wiring |
| Heat shrink + solder | — | Extending the piezo leads, the GY-521 headers |
| Micro-USB data cable | 1 | Programming the hub |

**Piezo leads** end in bare stranded wire, which does not stay in a breadboard. For each piezo:
1. Strip 3–4 mm of each wire.
2. Solder each wire to one pin of a 2-pin male header, or to 2 cm of solid-core wire. Cover each joint with heat shrink.
3. Plug the pins into the breadboard.

With no soldering iron, twist the wire round 2 cm of solid-core wire and tape it. This is for tests only, because it comes loose.

![parts to find](wiring/parts_to_find.png)
![piezo ends](wiring/piezo_ends.png)

## 6. Bring-up order (one thing at a time)

1. **Hub alone on USB.** Upload a sketch that prints A0–A7 and check that the values move.
2. **VREF.** Measure 1.6–1.7 V between VREF and GND.
3. **One piezo channel** (piezo 1 → A0).
   - At rest the output sits at ~1.65 V, so A0 reads around mid-scale.
   - Tapping the piezo makes the output swing.
4. **Channels 2–4.**
5. **FSR (A6) and pulse (A7).**
6. **Onboard IMU and flex.** The BMI270 is read by the hub firmware (library `Arduino_BMI270_BMM150`). Wire the flex divider to A4 and set its bit in `CONNECTED`.
7. **Grove cable to the Core2.** Unplug the hub's USB first. Flash `core2_passthrough` on the Core2: its screen should show ~16 200 B/s, and `hub_reader.py` on the Core2's USB port should show 100 frames/s with no CRC errors.

Firmware: `packages/firmware/hub/` (flash first, with `CONNECTED = 0b0000001` for the one-channel test), `packages/firmware/core2_passthrough/`, reader `packages/firmware/tools/hub_reader.py`. Frame format: `HOW_IT_WORKS.md` §3.

## 7. Safety

- Run from the battery or a power bank whenever a sensor touches skin. **Never run from a laptop plugged into the mains.**
- Never connect a piezo straight to a board pin: a hard tap can produce tens of volts.
- Never connect two LiPo batteries in parallel.

## 8. Other boards found in the lab (not used)

| Board | Why not |
|---|---|
| Arduino Nano ESP32 | Good spare hub (wiring v3, same pin names). But A4–A7 are on ADC2, which only works with Wi-Fi/BLE off, and it has no onboard IMU |
| Adafruit Feather HUZZAH ESP8266 | Only 1 analog input (0–1 V) |
| Arduino Nano (ATmega328P) | 5 V logic: needs a divider on its TX to the Core2 |
| Arduino Pro Mini | Voltage version (3.3 V or 5 V) unknown, and needs a USB-serial adapter |
