# Data format (band → laptop → website)

> Agreed on 5 Dec 2026 so firmware, ML and web can work in parallel.
> Change it only after telling the whole team.

```
[Core2 band] ──USB serial──▶ [ML scorer, Python, laptop] ──WebSocket──▶ [website]
```

## 1. Band → laptop (USB serial)

- USB serial, **921600 baud**, 8N1, ASCII, one line per sample, `\n` at the end.
- **1000 Hz** (one line every 1 ms).
- On boot, the band prints one header line. Lines starting with `#` are comments; parsers skip them.

```
# MYOSIG v1 fs=1000 fields=seq,t_us,piezo,flex,ppg,ax,ay,az
S,<seq>,<t_us>,<piezo>,<flex>,<ppg>,<ax>,<ay>,<az>
```

Example:

```
S,15234,15234117,2051,1873,2410,0.012,-0.981,0.104
```

| Field | Type | Meaning |
|---|---|---|
| `seq` | uint32 | Sample counter, +1 per line. A jump means samples were dropped. |
| `t_us` | uint64 | Band time in µs at the moment of sampling (`esp_timer_get_time()`, does not wrap). |
| `piezo` | int 0–4095 | Raw ADC, piezo disc. |
| `flex` | int 0–4095 | Raw ADC, finger flex band. |
| `ppg` | int 0–4095 | Raw ADC, pulse sensor. |
| `ax`, `ay`, `az` | float, g, 3 decimals | Core2 IMU. May update at 100–200 Hz: repeat the last value in between. Send `0` if not available. |

Rules:
- Analog sensors on **ADC1 pins only** (ADC2 stops working while the radio is on). Pin plan: `HARDWARE.md` §2b.
- Keep lines short (≤ ~60 chars). At 1000 Hz that is ~60 kB/s, inside the ~92 kB/s of 921600 baud.
- Nothing else is printed on this port while streaming (debug goes after `#`).

## 2. ML scorer → website (WebSocket)

- `ws://localhost:8765/live`, JSON text messages.
- `t` = milliseconds since the scorer started.
- Until the scorer is ready, the website uses a mock that sends exactly these messages.

**Signals, for the live graphs** (~50 messages/s, downsampled):

```json
{"type": "signal", "t": 123456, "piezo": 2051, "flex": 1873, "ppg": 2410}
```

**One message per input event** (key press, click, touchpad tap):

```json
{"type": "event", "t": 123460, "kind": "key", "human": 0.97}
```

| Field | Values |
|---|---|
| `kind` | `key`, `click`, `tap` |
| `human` | 0–1, the model's probability that the wearer's body made this input |

**Verdict** (after every event, and at least once per second):

```json
{"type": "verdict", "t": 123470, "score": 0.93, "verdict": "OM", "bpm": 72}
```

| Field | Values |
|---|---|
| `score` | 0–1, share of human events among the last 10 |
| `verdict` | `OM` (human), `BOT`, `FARA_PULS` (no live pulse in the last 15 s) |
| `bpm` | int, or `null` if no valid pulse |
