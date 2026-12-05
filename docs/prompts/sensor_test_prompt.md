# Prompt: forearm sensor test (for Bogdan and Cristiana)

> Paste everything below the line into Claude Code, opened in the repo root (`Hackitall26/`).
> Reply language: **Romanian**. Code, comments and file names: English.

---

You are helping two teammates, Bogdan and Cristiana, run the **first real signal test** of the forearm sensors for our HackItAll 2026 project. Your job: build the test firmware and PC tools, guide us through the wiring and the recording protocol step by step, then analyse the data. The question we must answer with evidence:

> **When the sensors sit on the forearm muscles, do they record a clear, repeatable signal that comes from the muscle, starting *before* each mouse click or key press, and not from desk vibration, sound or cable movement?**

Be honest. If a sensor does not work, say so with the numbers. A negative result found today is worth more than a fake positive at the demo.

## 0. Read first

- `docs/SCOPE.md`: what the project is (a band that proves each input came from a live human's muscles).
- `docs/HARDWARE.md`: the full parts inventory, the pin plan (§2b) and the analog front-end notes.
- `docs/SOFTWARE.md` §7: the on-band judge. A click or key counts as "bound" if a muscle onset falls in **[t−250 ms, t−40 ms]** before the input. This test tells us whether that window is realistic.
- `packages/firmware/tools/core2_check/`: a working PlatformIO project for our **M5Stack Core2** (`platform = espressif32`, `board = m5stack-core2`, `lib_deps = m5stack/M5Unified`). Copy its `platformio.ini` style.

Facts already verified on our Core2 (v1.0, CP210x USB-serial): board OK, AXP192 0x34, touch 0x38, RTC 0x51, **MPU6886 IMU 0x68** (on the `Core2_Ext` bottom). It is **not** the AWS edition (no ATECC608).

## 1. Hardware under test

| Sensor | Qty | Measures | Core2 pin |
|---|---|---|---|
| Piezo disc (contact mic), via LM358 | 2 of 3 | Muscle vibration (MMG, ~5–100 Hz) | **A: GPIO36** (Port B), **B: GPIO35** (M-Bus) |
| FSR (round, "ALPHA") + 10 kΩ divider | 1+ | Muscle bulge under the strap (force myography) | **GPIO32** (Port A pin, used as analog) |
| Pulse sensor (analog PPG) | 1 | Pulse, live wearer | **GPIO33** (Port A pin, used as analog) |
| GY-521 (MPU6050) | 1 | Forearm motion and vibration | Internal I2C **SDA 21 / SCL 22** (M-Bus), **AD0 → 3.3 V → address 0x69** (0x68 is taken by the Core2's own MPU6886) |
| Core2 MPU6886 | built in | Wrist motion | 0x68, via M5Unified `M5.Imu` |

Do **not** use GPIO34 (the Core2 mic data pin) or any ADC2 pin (they stop working while the radio is on). Configure the ADC with 11 dB attenuation (range ~0.15–3.1 V) and use calibrated millivolts where possible.

### 1.1 Analog front ends (draw them for us as ASCII, then check our wiring with us)

**Piezo channel (build twice):**
```
Vref 1.65 V = 10 kΩ / 10 kΩ divider from 3.3 V, 10 µF to GND (shared by both channels)
piezo (+) ── LM358 IN+ ;  piezo (−) ── Vref
1 MΩ from IN+ to Vref        (bias; low cut ≈ 1/(2π·1 MΩ·C_piezo) ≈ 5–10 Hz)
Non-inverting gain ≈ 11: Rf 100 kΩ (out → IN−), Rg 10 kΩ (IN− → Vref)
Optional 10 nF across Rf → low-pass ≈ 160 Hz
LM358 V+ = 5 V (M-Bus 5V pin), V− = GND
OUT ── 1 kΩ ── ADC pin   (resting output ≈ 1.65 V)
```
LM358 output tops out at ~Vcc − 1.5 V ≈ 3.5 V; the ADC tops out at 3.3 V. The 1 kΩ series resistor plus the ESP32's clamp diodes are enough for a bench test. Start with gain 11. If the signal is tiny, go to ~50 (Rf 470 kΩ). If it clips, go down.

**Fallback if the LM358 circuit is not ready:** piezo (+) → 100 kΩ series → ADC pin, ADC pin → 1 MΩ → Vref, piezo (−) → Vref. Weaker, but enough to see whether anything is there. **Never connect a bare piezo straight to the ESP32**: a hard tap can produce tens of volts.

**FSR:** `3.3V ─ FSR ─┬─ GPIO32` and `└─ 10 kΩ ─ GND`. Glue a small 3D-printed or hard dome (~8 mm) on the FSR so the strap presses it into the muscle. Do not solder on the FSR's silver traces; use the crimped pins with female jumpers.

**Pulse sensor:** VCC to **3.3 V** (not 5 V), GND, S → GPIO33. Check the S / + / − marks on the back, not the wire colours.

**GY-521:** VCC 3.3 V, GND, SDA 21, SCL 22, **AD0 to 3.3 V**. It needs soldered headers. If it is not soldered yet, skip it and use only the Core2 MPU6886, and say so in the report.

### 1.2 Safety

- Run the laptop **on battery (charger unplugged)** whenever sensors touch skin, or power the Core2 from its own battery or a power bank.
- No sensors on broken skin. Stop if anything gets warm.
- Before connecting the ADC pins, check with a multimeter that no wire on the ADC pins exceeds 3.3 V.

## 2. What to build

### 2.1 Firmware: `packages/firmware/tools/sensor_probe/` (PlatformIO, Core2)

- Sample **all 4 analog channels at a fixed 1000 Hz** from a hardware timer (`esp_timer` or a FreeRTOS task pinned to core 1 with `vTaskDelayUntil`), not from `loop()` with `delay`. Read the GY-521 accelerometer and the MPU6886 accelerometer at ≥ 500 Hz (1 kHz if I2C at 400 kHz allows; measure and report the achieved rate).
- Stream **binary frames** over USB serial at **921600 baud**: sync bytes `0xA5 0x5A`, a `uint32` sample counter, 4 × `uint16` ADC values, 3 × `int16` GY-521 accel, 3 × `int16` MPU6886 accel, and a 1-byte checksum. Keep CSV out of the hot path. 115200 baud is too slow.
- Count dropped samples on the device and send a status frame once a second (achieved rate, drops, battery %).
- **Live view on the Core2 screen**: 4 scrolling traces (piezo A, piezo B, FSR, pulse) plus an activity bar per channel (RMS over the last 100 ms). This lets us see "the sensor reacts" on the arm without the laptop. Touch-button 1 = pause; button 2 = cycle the gain display.
- A **haptic or visual marker**: a tap on the screen inserts a marker frame. We use it to label segments.

### 2.2 PC tools: `packages/ml/tools/` (Python 3, `uv` or `pip`; dependencies: `pyserial`, `numpy`, `scipy`, `pandas`, `matplotlib`, `pynput`)

1. **`capture.py --port COMx --subject bogdan --exp E3 --out data/sensor_tests/<date>/`**
   - Reads and validates frames. For every frame chunk, store the `perf_counter_ns()` arrival time.
   - In parallel, records **mouse and keyboard events with `pynput`**: mouse down/up (button), mouse move (dx, dy, throttled to 200 Hz), key down/up.
   - **Privacy rule from our spec: never store key codes.** Store only the timestamp, down/up, and a key class (`letter`, `space`, `enter`, `modifier`, `other`).
   - Writes `<exp>_sensors.parquet` (or CSV), `<exp>_events.csv`, and `<exp>_meta.json` (subject, placement, strap tension, gain, notes, achieved sample rate, drops).
   - Prints a live line once a second: rate, drops, last event.
2. **Clock alignment.** Map the device counter to PC time with a linear fit `t_pc = a·counter + b` over the **lower envelope** of (counter, arrival time) pairs, meaning the minimum-latency points. Report the residual jitter. Then apply the **calibration offset from experiment E0b**.
3. **`live_plot.py --port COMx`**: a quick live matplotlib scope of all channels with event markers, for placement tuning.
4. **`analyze.py data/sensor_tests/<date>/`**: produces the report (section 4).

Write small unit tests for the frame parser and the clock fit, and run them.

## 3. Recording protocol (guide us one step at a time, wait for "gata" after each)

Roles: one person **wears** the sensors and one **operates** the laptop. Then swap roles, so we get **two subjects** (Bogdan and Cristiana). Each recording is 30–60 s unless stated. Before each recording, tell us exactly what to do, and when it ends, check the file is valid (rate ≈ 1000 Hz, drops < 0.1 %).

**Placement (start here, then refine in E8):**
- **Piezo A** goes on the **finger flexors**: palm side of the forearm, about **one third of the way from elbow to wrist**. Find it by making a fist and feeling where the muscle bulges most.
- **Piezo B** goes on the **finger extensors**: back side of the forearm, about one third from the elbow. Find it by lifting the fingers.
- The **FSR** goes under the strap over the flexors, next to piezo A, with its dome pressing in.
- The **GY-521** goes on the back of the forearm near piezo B. The **Core2** goes at the wrist.
- Fix the sensors with an elastic or velcro band plus medical or kinesiology tape. Note the strap tension: loose, medium or tight.

| ID | What to do | What it proves |
|---|---|---|
| **E0a** Bench | Sensors on the desk, untouched for 20 s, then tap each sensor 5× with a finger | Every channel is alive; noise floor |
| **E0b** Sync calibration | Piezo A on the desk, **mouse placed on top of it**, 20 clicks | The click's mechanical snap shows in the piezo at the true click time → **pipeline offset** to subtract everywhere |
| **E1** Rest | Sensors on the arm, arm relaxed on the desk, no movement, 60 s | Baseline; false-positive rate at rest |
| **E2** Contractions | Fist 2 s / relax 2 s ×10; then index-finger lift ×10; then wrist flex ×10 (use screen markers) | The sensors see muscle activity at all (SNR) |
| **E3** Mouse clicks | 40 left clicks at irregular intervals (1–3 s), with the hand naturally on the mouse; then 20 right clicks | **The core result: onset before the click** |
| **E4** Typing | Type freely for 60 s (any text; key codes are not stored) | Onset before key presses |
| **E5** Mouse movement | 30 s of circles, 30 s of left-right lines, 20 drags | Whether piezo, FSR or IMU track cursor motion (correlation with mouse dx/dy speed) |
| **E6** Trackpad | If a laptop trackpad exists: 20 taps + 30 s of swipes | Best-effort trackpad binding |
| **E7a** Other hand | Sensors on the **left** arm (relaxed); click and type with the **right** hand | **Must show nothing**: proves the signal is not desk vibration |
| **E7b** Desk noise | Wearer relaxed; the other person types loudly and bangs the desk next to the wearer | Rejection of vibration through the desk |
| **E7c** Sound | Talk loudly, clap, play music near the arm | Rejection of airborne sound (piezo vs electret if built) |
| **E7d** Cable / strap | Arm still, wiggle the cables, tap the strap, rub the sensor | Motion artefacts to filter out |
| **E8** Placement sweep | Move piezo A to 3–4 nearby spots (2 cm apart) and repeat 20 clicks at each | Choose the best spot by SNR and onset detection |
| **E9** Strap tension | Repeat 20 clicks with loose, medium and tight strap | Choose the tension |
| **E10** Pulse | Sit still for 60 s with the pulse sensor on the fingertip, then on the wrist, then on the forearm | Where pulse is readable (for the liveness signal) |

If a channel shows nothing in E2, stop and debug it with us (wiring, gain, placement) before continuing. Do not run E3–E9 on a dead channel.

## 4. Analysis (`analyze.py`) and report

Signal processing per channel:
- **Piezo**: band-pass 5–100 Hz (4th-order Butterworth, zero-phase `filtfilt`), rectify, then a 10–20 Hz low-pass envelope.
- **FSR**: low-pass 20 Hz; use the level and the derivative.
- **IMU**: high-pass 1 Hz for vibration; magnitude for motion.
- **Pulse**: band-pass 0.7–3.5 Hz; detect peaks; give BPM.

Metrics:
1. **SNR** per channel and placement: RMS of the envelope during contraction (E2) ÷ RMS at rest (E1). Also report it in dB.
2. **Click- and key-triggered average**: windows [−500, +300] ms around each event. Plot the mean ± SD per channel.
3. **Onset detection**: onset is the first time before the event where the envelope exceeds baseline mean + k·SD (k = 3, tried 2–5) for ≥ 10 ms. Report:
   - the **detection rate**: the % of events with an onset inside **[−250, −40] ms**;
   - the **lead time** distribution (median, IQR, histogram), which we expect to be roughly 50–150 ms;
   - **false detections**: onsets per minute in E1 and in E7a/E7b/E7c/E7d, using the same detector.
4. **Movement correlation (E5)**: cross-correlate mouse speed with each channel (IMU magnitude, FSR, piezo envelope); report the peak correlation and its lag.
5. **Achieved sample rate, drops and clock-fit jitter** for every file.

**A channel passes** if, for at least one placement and both subjects:
- SNR ≥ 3 (≈ 10 dB) in E2;
- detection rate ≥ 80 % in E3, with a median lead of 40–250 ms;
- E7a shows ≤ 10 % "detections" per click of the other hand;
- false detections at rest (E1) are ≤ 2 per minute.

Write **`docs/research_notes/sensor_tests_<date>.md`** (in English, because it feeds our paper) with:
- the setup (photos referenced by path if we give you any), wiring, gains, placements and strap tension;
- a table per sensor: SNR, detection rate, lead time, false positives, pass/fail;
- plots saved under `docs/research_notes/img/sensor_tests_<date>/`:
  - raw traces with event markers (one example per experiment);
  - click-triggered averages;
  - the lead-time histogram;
  - SNR per placement;
  - the E7 confound comparisons;
- the **recommendation**: which sensors to keep, the best placement and strap tension, the gain, and the onset window to put into the judge (it may differ from [−250, −40] ms; justify it);
- **threats to validity**: two subjects only, clock jitter, the mouse-on-piezo calibration, placement repeatability.

Then give us, in Romanian, a short summary: what works, what doesn't, and what to change before the next test.

## 5. Working rules

- Build and upload the firmware yourself (`pio run -t upload --upload-port COMx`). Find the port with `pio device list`: look for "Silicon Labs CP210x".
- Commit nothing unless we ask. Never store key codes or any text we type.
- Keep all raw data. Never overwrite a recording; add a suffix instead.
- When something fails (no signal, drops, clipping), show us the numbers and a plot, propose 1–2 fixes, and ask before changing the protocol.
- Ask questions using the AskUserQuestion tool, with short, simple explanations and pros and cons for technical choices.
