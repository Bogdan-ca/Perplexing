# Data format v2 (band → laptop app → captcha page)

> v1 was agreed on 5 Dec 2026 (branch `data-format`): one piezo, `S,seq,t_us,piezo,flex,ppg,ax,ay,az`.
> **v2 (5 Dec 2026, evening)** keeps the same idea and the same WebSocket messages, and adds:
> - 4 piezo channels from the hub, plus FSR;
> - the Core2 gyro;
> - one line type per sensor;
> - the captcha `validate` exchange.
>
> The app's parser reads v1 lines too. Change this file only after telling the whole team.

```
[hub: Nano 33 BLE Sense]  piezo 1-4, FSR, pulse, flex @ 1 kHz + BMI270 @ 100 Hz
        │  frame v2, 162 B / 10 ms, Grove → Core2 Port C (HOW_IT_WORKS.md §3)
        ▼
[Core2: packages/firmware/band]  + its own MPU6886 (wrist) → one clock → text lines
        │  USB serial, 921600 baud
        ▼
[laptop app: packages/app]  OS mouse/keyboard hooks + the judge
        │  WebSocket ws://localhost:8765/live  (the app also serves the page at http://localhost:8765/)
        ▼
[captcha page: packages/app/web/captcha.html]  "Nu sunt robot" → validate → ok + token
```

## 1. Band → laptop (USB serial)

- 921600 baud, 8N1, ASCII. One record per line, ending in `\n`. All values are integers.
- Every 2 s the band prints a header, so a reader that opens the port mid-stream still learns the fields. Lines starting with `#` are comments.

```
# MYOSIG v2 fs=1000 src=hub S=seq,t_us,p1,p2,p3,p4,fsr,ppg,flex I=t_us,ax,ay,az,gx,gy,gz B=t_us,ax,ay,az,gx,gy,gz M=t_us,id units=adc12,mg,0.1dps
S,15234,15234117,2051,2047,2049,0,0,2410,0
I,15234500,12,-981,104,-53,31,-4
```

| Line | Rate | Fields | Meaning |
|---|---|---|---|
| `S` | 1000/s | `seq, t_us, p1, p2, p3, p4, fsr, ppg, flex` | Analog samples, 12-bit (0–4095 over 0–3.3 V). Unwired channel = 0. **`seq` +1 per sample; a gap means lost samples.** |
| `I` | 200/s | `t_us, ax, ay, az, gx, gy, gz` | **Core2 MPU6886 (wrist)**, mean of 5 readings. Accel in mg, gyro in 0.1 °/s. Used only to judge **cursor movement** ("the cursor moved and so did the wrist") |
| `B` | 100/s | same as `I` | Hub BMI270 (forearm). Only when the source is the hub |
| `M` | on event | `t_us, id` | Marker. `1–199` = a tap on the Core2 screen. `200 + ch` = the firmware reset a bare piezo on channel `ch` (LOCAL mode); the judge masks it |
| `# STAT` | 1/s | `src rate imu hub_fps hub_crc hub_gaps hub_resync hub_off_us drops clamped hub_rx bat` | Health. Want `rate=1000`, `hub_fps=100`, `drops=0` |

- **`t_us` is Core2 time (`esp_timer`, µs since boot, never wraps).**
  - Hub samples are mapped onto it by the Core2: hub `micros()` plus a lower-envelope offset, minus the ~9.2 ms frame transfer.
  - So S, I and B all share one clock.
  - The laptop maps band time to its own clock the same way (lower envelope of arrival − `t_us`).
- **Sources.** Touch button C on the Core2 cycles them, or the laptop sends a line `src=hub|local|fake`:
  - `hub`: the real band.
  - `local`: no hub. A bare piezo goes on the side header `26 ↔ G` (p1) and `36` is p2.
  - `fake`: synthetic noise with a 70 bpm pulse, and a muscle burst while the screen is touched.
- **The hub's RX wire.** The Core2 only listens to the hub. It reads G14 by default. If `hub_fps=0`, press button A, or send `hubrx=13` / `hubrx=14`. It switches between G13 and G14.
- **Bandwidth.** ~50 kB/s measured (1000 S + 200 I lines), about 55% of 921600 baud. The worst case with the hub (+100 B lines) is ~73 kB/s.

## 2. Laptop app → page (WebSocket `ws://localhost:8765/live`, JSON)

`t` = ms since the app started. Who judges what:
- **Clicks and keys** are judged by the **piezos** (hub, 3 channels): a muscle onset 20–250 ms before the input.
- **Cursor movement** is judged by the **Core2 IMU**. OS move events are grouped into episodes; a pause of 150 ms or more ends one, and episodes under 40 px are skipped. An episode is human when the wrist gyro during it rises `k_imu` MADs above its quiet baseline.

**Signals** (live graph, ~40/s):
```json
{"type":"signal","t":24569,"piezo":897,"flex":0,"ppg":0,"p1":897,"p2":176,"p3":0,"p4":0,"fsr":0,
 "act":[230.4,0,0,0],"gyro":8.0,"wired":["p1"]}
```
`piezo` = p1 (v1 name). `act` = piezo activity per channel (the judge's envelope). `gyro` = wrist rotation speed in °/s.

**One message per click, key or cursor-move episode**, once it has been judged (~50–100 ms later):
```json
{"type":"event","t":30120,"id":7,"kind":"click","human":0.93,"bound":true,"lead_ms":118,"z":7.1,
 "channel":"p2","cursor_px":412,"injected":false,"reasons":[]}
{"type":"event","t":29400,"t_end":29980,"id":6,"kind":"move","human":0.88,"bound":true,"px":395,
 "dur_ms":580,"z_imu":6.3,"gyro_dps":41.5,"injected":false,"reasons":[]}
```

| Field | Meaning |
|---|---|
| `human` | 0–1, ≥ 0.5 = the wearer's muscle made it. `null` = could not judge (no piezo wired, no data) |
| `bound`, `lead_ms`, `z`, `channel` | Click/key: a muscle onset was found `lead_ms` before the input, `z` MADs above the quiet baseline, on that piezo |
| `px`, `dur_ms`, `z_imu`, `gyro_dps` | Move: cursor path, duration, and how far the wrist gyro rose above its quiet baseline |
| `cursor_px` | Click/key: cursor path length in the last 1 s |
| `injected` | The OS says software injected it (Windows `LLMHF_INJECTED`, macOS event source). Always `human: 0` |
| `reasons` | `no_muscle`, `cursor_without_arm`, `injected`, `no_piezo`, `no_imu`, `no_data`, `short_baseline` |

**Verdict** (after each event and once a second):
```json
{"type":"verdict","t":30130,"score":0.9,"verdict":"OM","bpm":72,"pulse":"ok","status":{"rate":"1000","drops":"0"}}
```
`verdict` is one of:
- `OM`: ≥ 50% of the last 10 judged inputs are human.
- `BOT`: fewer than that.
- `FARA_PULS`: the pulse is wired but no valid pulse was seen in the last 15 s.
- `NEVERIFICAT`: fewer than 3 judged inputs.

**Captcha check** (new in v2):
```json
page → app  {"type":"validate","id":"k3j9x","t_page":1796497914131}
app → page  {"type":"validation","id":"k3j9x","ok":true,"human":0.93,"reasons":[],"lead_ms":118,
             "move":{"human":0.88,"bound":true,"z_imu":6.3,"px":395},"bpm":72,"injected":false,
             "verdict":"OM","token":"<payload>.<hmac>"}
```
1. On `pointerdown`, the page sends `validate`.
2. The app takes the latest OS click from the 300 ms before the request **arrived**. It ignores any time the page claims, and each OS click can validate only one request. It then waits until that click is judged.
3. It answers with the result. If there is no matching OS click within 2.5 s, the answer is `ok:false` with `no_os_click`. That is how a click synthesised inside the browser (Selenium, Playwright, a JS bot) fails.
4. `ok` requires all of: the click's `human ≥ 0.5`, not injected, and a valid pulse if the pulse sensor was ever seen wired. A sensor that goes flat counts as no pulse.
5. `move` is the cursor episode that brought the pointer to the box. With `move_rule: "require"` (set by calibration when the IMU proves reliable), an episode without wrist motion fails the click with `cursor_without_arm`.
6. Only the app's own page (`http://127.0.0.1:8765`, `http://localhost:8765`, or `--allow-origin`) may connect. Any other website open in the browser is refused.

The `token` is `base64url(JSON {id, ok, human, iat}).base64url(HMAC-SHA256)`, keyed with `MYOSIG_SECRET`. It is a demo-grade stand-in for the band-signed token in `SOFTWARE.md` §3.3.

**Calibration** (the page's "Calibrează" button):
1. The page sends `calib_start`.
2. It runs the protocol (15 s still, then 12 targets at random places) and sends a `cue` per step.
3. It sends `calib_end`.
4. The app replays the recording through the judge for each candidate threshold and picks the one with the best (hit rate − chance rate), with chance ≤ 25%:
   - clicks set the piezo `k_piezo` and the window start (20 or 40 ms);
   - cursor moves to the targets set `k_imu`, and `move_rule` becomes `require` only if at least 70% of moves are caught.
5. It saves `calib.json` and answers `calib_result`.

## 4. The band judges: Bluetooth, signed verdicts (new, 5 Dec 2026 night)

Run with `uv run python -m perplex_app.app --band-judge` (Windows/macOS Bluetooth). The muscle signal **never leaves the band**:
the Core2 runs the same judge (`packages/firmware/band/judge_core.h`, a port of `judge.py`) on its own 100 Hz data.

```
laptop ──EVENT (click/key time, band clock)──▶ band     judges every click and key
laptop ──SIGN (event id + website nonce)─────▶ band     signs the verdict with its own P-256 key
laptop ◀──BEACON 10/s, RESULT, VERDICT──────── band     the laptop relays the VERDICT to the page
```

- Wire format: the header comment of `packages/firmware/band/ble_pages.h` (byte offsets for every packet).
- The laptop keeps the band clock from BEACONs (lower envelope of arrival − band time, as with USB).
- **VERDICT** = event id, band time, human %, bound, injected, pulse flags, lead, z, threshold, bpm, reasons, the 16-byte nonce, and an ECDSA P-256 signature over `SHA256("MYOSIG-VERDICT-1" || bytes 1..43)`.
  - A website (or a contract with the P-256 precompile) checks it with the band's public key: `perplex_app.band.verify_verdict`.
  - The band signs only an event it has judged, at most once, and only within 5 s.
- The band's key is generated on first boot and kept in its flash. The laptop pins it on first connection in `band_key.json`; another band needs `--ble-pair`.
- The captcha answer carries `band_verdict` (hex), `nonce` and `band_key`.
- **Not on the band yet:** calibration (set the threshold with `k=` / `w0=`) and the cursor-move IMU check.
- Test path without Bluetooth: over USB, `ev=id,1,t_us` and `sign=id,<32 hex>` print `# RESULT` / `# VERDICT` lines.

Checked so far:
- C++ judge = Python judge on 2 real recordings × 12 thresholds, plus a synthetic stress run (66 keys, resets, injected clicks).
- On the real board: 16/17 clicks identical. The one differing click is borderline, peak 3.6 MADs against a threshold of 3.0.
- The band's signature verifies, and a wrong nonce is rejected.
- Pulse is now spectral, on both sides: pure noise used to pass as a pulse ~50% of the time; now 0/30, on synthetic signals only.

## 3. Thresholds: what our data says so far

Measured with one bare piezo, no amplifier, on GPIO26, 2 × 10 clicks, one person (`docs/sensor_tests/PZ4_clicks.png`, `PZC2_clicks.png`):

| Threshold chosen on | Tested on | Clicks bound | Random moments called "human" |
|---|---|---|---|
| PZ4 (in-sample) | PZ4 | 9/10 | 22% |
| PZC2 (in-sample) | PZC2 | 7/10 | 25% |
| PZ4 | PZC2 (out-of-sample) | 4/10 | 21% |
| PZC2 | PZ4 (out-of-sample) | 6/10 | 34% |

- The muscle signal is real: well above chance in every row.
- One click alone is not enough evidence with a bare piezo. The amplified piezos (LM358, ×11) and 3 channels are what should close the gap.
- **Calibrate on the actual band before every demo**: one minute, the "Calibrează" button.
