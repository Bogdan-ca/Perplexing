# Wiring: MYOSIG forearm band (v2, 5 Dec 2026)

One schematic, used by everyone. **Change it only by editing the scripts in `wiring/src/` and re-rendering.** Never hand-edit the images.

## 1. The two pictures

| Picture | What it shows |
|---|---|
| [`wiring/overview.png`](wiring/overview.png) | Everything that connects to the Core2: pins, the ADS1115, the FSR, the pulse sensor and the GY-521 |
| [`wiring/piezo_channel.png`](wiring/piezo_channel.png) | The shared VREF (build it once) and one piezo amplifier channel (build it 4 times) |
| [`wiring/band_parts_3d.png`](wiring/band_parts_3d.png), [`wiring/band_parts_top.png`](wiring/band_parts_top.png) | 3D render of every part at real size (1 grid square = 10 mm), for designing the 3D-printed sleeve. Source: `wiring/src/band_3d.py`, `wiring/band_parts.blend`. Sizes marked ~ are estimates: measure them before printing |

How to read them: **two tags with the same name are the same wire.** For example, every `3V3` tag connects to the Core2 3V3 pin, and every `SDA` tag connects to Core2 G21.

![overview](wiring/overview.png)
![piezo channel](wiring/piezo_channel.png)

## 2. Pin map

| Signal | Goes to | Core2 pin | Notes |
|---|---|---|---|
| Piezo 1 (top of forearm, A) | LM358 U1 half A → 1 kΩ | **G36** (Port B) | Fast ADC1, 1 kHz |
| Piezo 2 (top of forearm, B) | LM358 U1 half B → 1 kΩ | **G35** (M-Bus) | Fast ADC1 |
| Piezo 3 (palm side, A) | LM358 U2 half A → 1 kΩ | **G32** (Port A) | Port A used as analog: **no I2C on Port A** |
| Piezo 4 (palm side, B) | LM358 U2 half B → 1 kΩ | **G33** (Port A) | Same |
| FSR (10 kΩ divider) | ADS1115 A0 | via I2C | Slow signal |
| Pulse sensor S | ADS1115 A1 | via I2C | Slow signal |
| ADS1115 SDA / SCL | Internal I2C | **G21 / G22** | Address **0x48** (ADDR → GND) |
| GY-521 SDA / SCL | Internal I2C | **G21 / G22** | Address **0x69** (AD0 → 3V3). 0x68 is the Core2's own IMU |
| LM358 power (pin 8 / pin 4) | 5V / GND | 5V, GND | 100 nF between pins 8 and 4 on each chip |
| VREF divider, FSR, pulse +, GY-521 VCC, ADS1115 VDD | 3V3 | 3V3 (M-Bus) | Never feed 5 V to anything that drives an ESP32 pin |

The internal I2C bus already carries: AXP192 0x34, touch 0x38, RTC 0x51 and MPU6886 0x68. No address clashes.

**Do not use:**
- G34: the Core2 mic data pin.
- G25 / G26 (and any other ADC2 pin) for analog: ADC2 does not work while Wi-Fi/BLE is on.

## 3. Why there is no ESP32 hub

The "spare ESP32" turned out to be an **Adafruit Feather HUZZAH ESP8266**. It has a single analog input (0–1 V), so it cannot read 6 sensors. The Core2 has exactly 4 fast analog pins, and those go to the 4 piezos. The two slow signals (FSR and pulse) go through an ADS1115.

**Open (5 Dec 2026):** the FSR + pulse reader may be a 3.3 V board from the lab instead of the ADS1115, for example a Feather M0, a Pico or an ESP32. Not decided yet.

## 4. What to buy or find

| Item | Qty | For |
|---|---|---|
| **ADS1115 module** (I2C, 4 channels) | 1 | FSR + pulse |
| Resistors 10 kΩ | 11 | 4 piezo protection + 4 Rg + 2 VREF + 1 FSR |
| Resistors 1 MΩ | 4 | Piezo bias |
| Resistors 100 kΩ | 4 | Rf (gain) |
| Resistors 1 kΩ | 4 | Output to the Core2 pin |
| Electrolytic capacitors 10 µF | 5 | 4 × Rg + 1 × VREF. The **+ leg goes up**, the − leg to GND |
| Ceramic capacitors 100 nF | 2 | One per LM358, between pins 8 and 4 |
| Ceramic capacitors 10 nF | 4 | Optional, across Rf (low-pass) |
| Mini breadboard (170 points) or a 5×7 cm perfboard | 1 | The LM358s and resistors, on the band |

## 5. Cables

| Cable | Qty | For |
|---|---|---|
| **Grove → Dupont** (4-pin Grove to separate jumper ends) | 2 | Port A (G32, G33, 5V, GND) and Port B (G36) |
| Dupont jumpers, male–male and male–female, 10–20 cm | 1 set | Breadboard, and the M-Bus header for G35, G21, G22 and 3V3 |
| Thin multi-core cable or ribbon, ~25–30 cm, 8–10 wires | 1 | From the forearm band to the Core2 at the wrist: 5V, 3V3, GND, 4 piezo signals, SDA, SCL |
| Heat shrink + solder | — | Extending the piezo leads, the GY-521 headers |

**Still to check on the grey Ext.Port module:** where G35, G21, G22 and 3V3 come out physically (DIP switch ports D/E/F or the M-Bus header). Send a close photo of its labels before soldering anything.

## 6. Bring-up order (one thing at a time)

1. **VREF.** Build it and measure 1.6–1.7 V between VREF and GND.
2. **One piezo channel** (piezo 1 → G36).
   - With the piezo flat on the table, the output should sit at ~1.65 V.
   - Tapping it should make the output swing.
3. **Channels 2–4.** Repeat the same check for each.
4. **I2C devices.** Wire the ADS1115 and the GY-521, then run `packages/firmware/tools/core2_check`. The scan should show **0x48** and **0x69** next to the Core2's own devices.
5. **FSR and pulse.** Press the FSR and watch A0 change. Put a finger on the pulse sensor and watch A1 beat.

## 7. Safety

- Run from the battery or a power bank whenever a sensor touches skin. **Never run from a laptop plugged into the mains.**
- Never connect a piezo straight to a Core2 pin: a hard tap can produce tens of volts.
- Never connect two LiPo batteries in parallel.
