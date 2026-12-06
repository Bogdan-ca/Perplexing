# Band tests: wiring, Bluetooth, how to run, results (6 Dec 2026)

What we built and measured on the bench with the real M5Stack Core2, and how to repeat it. The full hub schematic is in `WIRING.md`. This page covers what is actually wired and tested, the Bluetooth link, and the numbers. Status labels: **verified** means measured on the hardware; **inferred** means from analysis or simulation only.

## 1. Status

| Part | Status |
|---|---|
| Band firmware (`packages/firmware/band`) builds, signs the verifier's 192-byte page every second | verified, byte-identical to `packages/schema/vectors.json` (214/214) |
| Band-signed login and pages accepted by the verifier (`packages/verifier`) | verified, over USB and over Bluetooth |
| Bluetooth link band ↔ laptop, band on battery | verified: 1300 inputs in 12 s, 0 late, 0 lost |
| Relay survives a verifier restart and a band reboot | verified: logs in again, the chain continues, 1 page refused (stale nonce) |
| Click rule (piezo burst before the click) | verified on 2 sessions, 1 wearer: 5/10 and 3/10 clicks bound, chance 14-15% |
| Move rule (wrist IMU vs cursor), 8 s window, r ≥ 0.35 | verified on 1 session (MOVE2): 66% of real pages bound, shifted fakes 6%; band C++ = Python on 68/68 pages |
| Security fixes from the review (§8.4), built | compiles; **not yet run on the board** |
| Arduino hub → Core2 Port C | **not working yet**: 0 frames received (hub not flashed, or wiring) |
| Verifier pass rule (80% human pooled) | **fails honest users** (inferred, simulation): see §7 |

## 2. Wiring

### 2.1 The real band: Arduino hub → Core2 (see `WIRING.md` for the full schematic)

| From | To | Notes |
|---|---|---|
| Piezo 1, 2, 3 (via LM358 + 1 kΩ) | hub **A0, A1, A2** | `hub.ino`: `CONNECTED = 0b0100111` |
| Pulse sensor S | hub **A7** | pulse + to hub 3.3V, − to GND |
| Hub **TX1 (D1)**, white wire | Core2 **Port C, G14** (RX) | 460800 baud. Verified 5 Dec 2026: the hub's TX arrives on G14, which the band firmware reads by default (`hubrx=13` or **[A]** switches to G13) |
| Hub **RX0 (D0)**, yellow wire | Core2 **Port C, G13** | not used yet |
| Hub **VIN** | Port C **5V** (red) | |
| Hub **GND** | Port C **GND** (black) | common ground is required |

**Never power the hub from two places.** When the hub is on its own USB cable (for flashing or from another laptop), **unplug the red 5V wire** from Port C. Two 5V supplies fight, and the Core2 rebooted when we plugged the hub in.

How to check the hub: the Core2 screen shows `hub NNN fps (want 100)`. 100 = working. 0 = nothing arrives: check TX→G14 (`hubrx=14`), GND, and that `hub.ino` is flashed.

### 2.2 Bench without the hub (LOCAL source, USB only)

What we used to test the piezo before the hub existed. Core2 side header `[36 | 26 | G]`:

| From | To | Notes |
|---|---|---|
| Bare piezo, red | **GPIO26** | the band firmware biases it with the DAC (1.29 V) and resets it, so no resistor is needed |
| Bare piezo, black | **G** | |
| (optional) second piezo | **GPIO36** | needs ≥1 MΩ from 36 to 26 for the bias. 100 kΩ cuts the muscle signal (high-pass at ~80 Hz) |

**GPIO26 is an ADC2 pin. Reading it kills Bluetooth and drops USB commands** (verified: 36/60 commands received in LOCAL vs 500/500 in HUB mode, and BLE disconnects on every read). So LOCAL works only over the USB cable. With Bluetooth the piezos must come from the hub (or GPIO36 + 1 MΩ, not tested).

### 2.3 Sensor probe (first tests, `packages/firmware/tools/sensor_probe`)

1 kHz, 4 channels, binary over USB. Pins: piezo **GPIO26**, flex **GPIO33** (Port A), FSR **GPIO32** (Port A, to GND), pulse signal **GPIO36** with the pulse sensor powered from **GPIO26** set HIGH. GPIO32/33 read 3.15 V with nothing on them (pulled up on the board).

## 3. Firmware

```
# band (Core2), from packages/firmware/band
pio run -t upload --upload-port <port>        # Mac: /dev/cu.usbserial-*, Windows: COMx
# hub (Arduino Nano 33 BLE Sense Rev2), from packages/firmware/hub
pio run -t upload                              # or Arduino IDE, board "Arduino Nano 33 BLE", lib Arduino_BMI270_BMM150
```

Core2 touch buttons: **[A]** hub RX pin (G13/G14), **[C]** source (hub / local / fake). The source is saved and survives a reboot; the hub pin starts at G14 at every boot.

USB serial commands (921600 baud, one per line): `src=hub`, `src=local`, `src=fake`, `hubrx=13`, `hubrx=14`, `k=3` (judge threshold, 3 to 12), `w0=40` (earliest lead in ms), `raw=0|1`.

USB output lines (`DATA_FORMAT.md` v2): `S,seq,t_us,p1,p2,p3,p4,fsr,ppg,flex` 1000/s, `I,...` Core2 IMU 200/s, `B,...` hub IMU 100/s, `M,t_us,id` markers, `# STAT ...` every second (hub_fps, ble, pages, seq, ev_late, ...), `# KEY p256=... device=0x...`, `# PAGE core sig events`.

## 4. Bluetooth

The band advertises as `PERPLEX-XXXX` (the last 4 hex digits of its address). Find it by service UUID, not by name: macOS caches old names.

| Characteristic | UUID | Properties |
|---|---|---|
| Service | `6d796f73-6967-4c1a-9c3e-5b2f0a7e1d01` | |
| DATA (band → laptop) | `...1d02` | Read, Notify |
| KEY (public key, 65 B) | `...1d03` | Read |
| CMD (laptop → band) | `...1d04` | Write, Write without response |

MTU 185 (at most 182 B per write), connection interval 15-30 ms.

Messages (little endian, full list at the top of `ble_pages.h`):

| Direction | Type | Content |
|---|---|---|
| laptop → band | `0x17` EVENTS | up to 8 inputs per write: id, band time µs, kind (move, button down/up, key down/up, wheel), button, key class, dx, dy, injected |
| laptop → band | `0x12` NONCE | the verifier's nonce, every 5 s |
| laptop → band | `0x13` HELLO | next seq + previous page digest (where to continue the chain) |
| laptop → band | `0x14` TIME | UTC offset in ms |
| laptop → band | `0x15` AUTH | login challenge, the band signs `MYOSIG/auth/v1:<challenge>` |
| band → laptop | `0x04` BEACON | band clock, 4/s. The laptop maps its input times onto it |
| band → laptop | `0x07` PART | page fragments: core (192) + signature (64) + events (24 each) |
| band → laptop | `0x08` AUTH | 64-byte login signature |

The laptop never gets the muscle signal over Bluetooth, only the signed pages. The band accepts an input only if its time is within [-1 s, +50 ms] of when it arrives, so the laptop cannot search the past for a muscle burst to attach a fake click to.

## 5. Data flow, end to end

1. Laptop hooks every OS input (mouse, key classes only, never the key itself, the Windows injected flag) and sends it to the band within ~16 ms.
2. Band judges each input with its own sensors: a click or key press is **bound** if a piezo burst starts 20-300 ms before it (one burst binds one press; a release takes the verdict of its own press); cursor moves are bound if the wrist IMU moved with the cursor over the last 8 s (r ≥ 0.35).
3. Band builds and signs one page per second (1.1 s after the window, signing takes ~0.4 s). No pages before the relay sends HELLO (where the verifier's chain stands), and none once the nonce is 12 s old.
4. Laptop forwards the page to the verifier over WebSocket. The verifier checks signature, chain, nonce, counts, and matches the page's inputs with what the exam page saw.
5. **The verifier must wait 3 s before judging** (`MATCH_DELAY_MS=3000`), because pages arrive ~2.1 s after their window.

## 6. How to run the tests

```
# local verifier (repo root) and the demo exam
NETWORKS= MATCH_DELAY_MS=3000 node packages/verifier/src/main.ts      # :8787
node packages/exam/server.ts                                          # :5173

# relay, band over Bluetooth (packages/app)
uv run python -m perplex_app.page_relay register     # once per verifier
uv run python -m perplex_app.page_relay run          # prints the link code for the exam page
uv run python -m perplex_app.win_app                 # the same with a window (Windows)
#   --port COMx: USB instead of Bluetooth;  --record DIR: save band.log + events.jsonl for analysis

# sensor recordings with spoken cues (packages/ml/tools)
uv run python capture.py --port <port> --exp PZ5 --guide click --clicks 10 --beep
#   guides: basic, rest, fist, click, move, tap;  --no-input: no mouse/keyboard hooks
uv run python analyze.py <data folder>              # plots and numbers per recording
uv run python live_plot.py --port <port>            # live view

# checks without hardware
cd packages/app && uv run pytest -q                 # relay, move rule, Windows app
cd packages/ml && uv run pytest -q                  # capture, frame parser, analysis
cd packages/firmware/band && clang++ -std=c++17 -O2 -o /tmp/page_host tools/page_host.cpp \
  && uv run --project ../../app python tools/check_page.py /tmp/page_host   # page format vs vectors
```

On macOS the input hooks need **Input Monitoring** and **Accessibility** for the terminal (System Settings → Privacy & Security).

## 7. Results

| Test | Plot | Result |
|---|---|---|
| Piezo taps, bare piezo on GPIO26 | `sensor_tests/TAP2_piezo.png` | every tap visible |
| Piezo on the forearm, guided fist/click | `sensor_tests/PZ1..PZ4_piezo.png` | bursts visible on fist and clicks |
| 10 clicks, finger resting on the trackpad | `sensor_tests/PZ4_clicks.png`, `PZC2_clicks.png` | 100 Hz judge, k=3, 40-250 ms: **5/10 and 3/10 bound**, chance 14-15%. With 20-300 ms: 8/10 and 3/10, chance 18-19% |
| Cursor vs wrist (Core2 IMU), free mouse use | `sensor_tests/MOVE2_cursor_vs_gyro.png` | 68 pages: **65% of real pages bound**; cursor shifted in time 4%, reversed 18%, look-alike 6% |
| Free use: clicks, keys, moves vs IMU | `sensor_tests/FREE1_map.png` | IMU sees the hand going to the mouse |
| Bluetooth load | n/a | 1300 inputs in 12 s, 0 late |

What this proves: on one wearer, inputs bind well above chance. What it does not prove: other people, how tight the band is, typing (no piezo typing recording yet), a bot clicking while the wearer keeps the arm busy, the exact thresholds.

## 8. Open issues

1. **Verifier pass rule.** 80% human pooled over all inputs: an honest user scores ~62% (key and click releases count twice, one second of mouse movement counts ~7 times). Proposed: separate gates per input type (for example clicks ≥35% bound with ≥10 clicks), releases not counted, moves counted per page. Owner: verifier (`packages/schema/match.js`).
2. ~~Hosted verifier waits 1.5 s~~ **done**: both verifiers wait 3 s by default (`packages/server/src/config.ts`, `packages/verifier/src/config.ts`), hosted one redeployed.
3. ~~SDK sends key autorepeat~~ **done**: `packages/sdk/perplex-sdk.js` skips `keydown` with `e.repeat`.
4. **Band firmware, from the security review: fixed, built, not yet run on the board.**
   - A press's verdict now needs the same id, time and kind, and a duplicate id is refused.
   - The UTC offset is taken as the laptop sends it: a clamp on the band only lagged real clock steps and could still be walked. **The verifier must reject pages whose `t1 + utc_off` is far from their arrival time** (item 4 for Marius).
   - Pages never carry a bound event while the source is fake, or for 45 s after it was.
   - A duplicate id within 30 s is refused (the relay starts its ids at a random number).
   - One muscle burst binds at most 6 scroll events.
   - A release takes the verdict of its own press (FIFO per button or key class); a release with no press is unbound.
   - The legacy EVENT/SIGN commands and live RESULTs are off while pages run, so they no longer give the laptop an onset detector.
   - Pages need a HELLO and a TIME since boot, and they stop at a 12 s-old nonce. The relay resends HELLO when the band reboots (Bluetooth reconnect, or the USB clock going back).
   - Still open: move verdicts are per 8 s window and use speed only, with no per-bin direction. A human jiggling the mouse while a bot drives the page would bind.
5. **Tuning from the rule review: done.** Click window 20-300 ms (was 40-250); move rule over 8 s with r ≥ 0.35 (was 5 s, 0.45); a scroll never uses up a piezo onset. The click numbers in §7 were measured at 40-250 ms.
6. **Hub not flashed / not wired yet**: nothing arrives on Port C.
