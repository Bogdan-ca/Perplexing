# Reference band app (Python, Windows)

The laptop side of the band until the Tauri app takes over. Protocol and API: `docs/VERIFIER.md`. Formats: `packages/schema/README.md`.

```bash
pip install cryptography websockets         # + pyserial for --judge hub
python perplex_relay.py init                  # band key -> ~/.myosig/band.json
python perplex_relay.py register              # once (uses ADMIN_SECRET from the repo-root .env)
python perplex_relay.py run                   # sim judge, prints a link code
python perplex_relay.py run --judge hub --port COM7 [--connected 0b0001]   # real band
python perplex_relay.py run --judge model [--port COM7]                    # the trained model, see ml/README.md
python perplex_relay.py run --block-injected  # strict: swallow SendInput system-wide
python perplex_relay.py code                  # a new 6-digit link code
python test_wire.py                          # byte-identical to the JS schema
```

## Attack ladder helpers (`attacks.py`)

Each one waits 3 s first, so you can put the focus where the AI should act.

| Command | What it does | What PERPLEX shows |
|---|---|---|
| `python attacks.py type "text"` | Types the text with `SendInput` | `injected` |
| `python attacks.py click 5` | Clicks 5 times where the cursor is | `injected` |
| `python attacks.py move` | Moves the cursor in a circle | `injected` |

An AI that drives the browser (Playwright, an AI browser agent) never reaches the OS: the verifier marks its input `site_only`.

## Hackathon limits

- The band key sits in a file on the laptop. In the product it lives in the watch.
- The `hub` rules (piezo burst before a press, arm motion around a move) are a placeholder for Cristiana's model.
