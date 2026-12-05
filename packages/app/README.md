# MYOSIG Windows app

The laptop side of the band. It never holds a key and never judges. It hooks every OS input (mouse, keys as classes only, never key codes, and the Windows injected flag), tells the band over Bluetooth when each one happened, and forwards the pages the band judges and signs (one per second) to the verifier. Login to the verifier is a challenge the band signs. Protocol: `docs/VERIFIER.md` §4.

## Run

```
pip install uv                                      # once
cd packages/app
uv run python -m myosig_app.win_app                 # the window, band over Bluetooth
uv run python -m myosig_app.win_app --demo          # no band: fake status, to check the window
uv run python -m myosig_app.page_relay run          # the same relay without a window (--port COMx: USB test path)
uv run --with pyinstaller pyinstaller MYOSIG.spec   # on Windows: dist\MYOSIG.exe
uv run pytest -q
```

The window shows the Bluetooth link, the link code for the exam page, every page (ok / refused, events, bound, injected), the input counts and the cursor. Verifier URL and band name are saved in `%APPDATA%\MYOSIG\settings.json` (default `http://localhost:8787`). First time on a verifier, press **Register** (uses `ADMIN_SECRET`, default `dev-admin-secret`), then **Start**.

The local verifier must run with `MATCH_DELAY_MS=3000`: pages reach it about 2 s after their window. Bluetooth needs the band on `src=hub` (the ESP32 radio dies while the piezo on GPIO26 is read).

## Files

- `myosig_app/win_app.py`: the window (tkinter), settings, DPI awareness.
- `myosig_app/page_relay.py`: the relay: BLE / USB link, input hooks, login, pages to the verifier.
- `myosig_app/move_rule.py`, `judge.py`, `stream.py`: Python twins of the band's move and click judges, used to check the firmware on recordings (`python -m myosig_app.move_rule recordings/MOVE2`).
