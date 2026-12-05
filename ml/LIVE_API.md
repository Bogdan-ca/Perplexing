# Live scorer API (for the website)

```
python ml/live.py --sim          # simulator, no band needed
python ml/live.py --port COM7    # real band
python ml/live_client_test.py    # prints every message; Enter sends a reset
```

WebSocket: `ws://localhost:8765/live`. JSON text messages. `t` = milliseconds since the scorer started.
The scorer watches the keyboard and mouse of the whole laptop, so the website does not send it any events.

## Scorer → website

**signal**, about 50–60 per second, for the live graphs. Only channels that are wired (non-zero) appear. Raw ADC, 0–4095.

```json
{"type": "signal", "t": 7042, "channels": {"piezo1": 2054, "pulse": 2614, "flex": 1799}}
```

**event**, one per key press or click, about 0.2–0.25 s after it happened.

```json
{"type": "event", "t": 11020, "kind": "key", "judged": true, "human": 0.97, "injected": false, "latency_ms": 215}
```

| Field | Meaning |
|---|---|
| `t` | when the press happened |
| `kind` | `key` or `click` |
| `judged` | `false` for keys the band cannot see (the other hand, space) or when there was no signal. Then `human` is absent. |
| `human` | 0–1, the model's probability that the wearer's body made this press |
| `injected` | the operating system's "software input" flag. **For display only.** It does not affect `human` or the verdict. |
| `latency_ms` | time from the press to this message |

**verdict**, after every event and at least once per second.

```json
{"type": "verdict", "t": 11186, "verdict": "OM", "score": 1.0, "bpm": 70, "n_events": 12}
```

| `verdict` | Meaning |
|---|---|
| `OM` | the wearer is making the input |
| `BOT` | the input does not come from the wearer's body |
| `NEVERIFICAT` | nothing to judge yet, or more than 60 % of the last 20 events could not be judged. Never treat as OM. |
| `SE_VERIFICA` | no pulse found yet (start-up), or the band is disconnected |
| `FARA_PULS` | no pulse: 15 s since start-up without one, or, after a pulse was seen, 15 s of motion-free signal without one. While motion hides the pulse the previous state is kept. |

- `score`: share of human presses among the last 10 judged ones, or `null` if none.
- `bpm`: heart rate, or `null` when there is no valid pulse.
- `n_events`: presses since the last reset.

**status**, on connect and whenever the band state changes. `lost` = no data for 1 s; the scorer reconnects by itself.

```json
{"type": "status", "band": "ok"}
{"type": "status", "band": "lost"}
```

## Website → scorer

```json
{"type": "reset"}
```

Clears the event history and starts a new attempt (`n_events` goes back to 0). The pulse is kept: the wearer is the same.

## Options

`python ml/live.py --help`: `--window` (10), `--unjudged-window` (20), `--unjudged-max-share` (0.6),
`--alive-memory-s` (15), `--pulse-window-s` (15), `--pulse-min-intervals` (3), `--hand`, `--ws-port`, `--model`.
