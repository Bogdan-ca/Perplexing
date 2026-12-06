# Perplex Windows app

The laptop side of the band. It never holds a key and never judges. It hooks every OS input (mouse, keys as classes only, never key codes, and the Windows injected flag), tells the band over Bluetooth when each one happened, and forwards the pages the band judges and signs (one per second) to the verifier. Login to the verifier is a challenge the band signs. Protocol: `docs/VERIFIER.md` §4.

## Run

```
pip install uv                                      # once
cd packages/app
uv run python -m perplex_app.win_app                 # the window, band over Bluetooth
uv run python -m perplex_app.win_app --demo          # no band: fake status, to check the window
uv run python -m perplex_app.page_relay run          # the same relay without a window (--port COMx: USB test path)
uv run --with pyinstaller pyinstaller Perplex.spec   # on Windows: dist\Perplex.exe
uv run pytest -q
```

The window shows the Bluetooth link, the link code for the exam page, every page (ok / refused, events, bound, injected), the input counts and the cursor. Verifier URL and band name are saved in `%APPDATA%\Perplex\settings.json`. The default verifier is the hosted one, `https://myosig-verifier.bogdan-c-2206.workers.dev`, the same one the demo exam (`https://myosig-exam.bogdan-c-2206.workers.dev`) uses; for a local one type `http://localhost:8787`.

Using it with the exam:

1. **Once per band and verifier: Register.** It sends the band's public key to the verifier, which records it in the database and in DeviceRegistry on Base Sepolia. This is the manufacturer's step: it needs the verifier's `ADMIN_SECRET` (from the environment, or the app asks for it and does not save it; a local verifier uses `dev-admin-secret`).
2. **Start.** The app finds the band over Bluetooth, logs in with a challenge the band signs, and shows a 6-digit link code (valid 5 minutes).
3. On the exam page, type the code. From then on every page the band signs reaches the exam's session, and the start button (the captcha) is judged against it.

The app also sits in the tray, next to the clock: a ring whose core shows the state (grey off, amber pulsing while it looks for the band, green connected or in an exam, red on an error), with the same words as a tooltip. Click it to open the window; right click for Open and Quit. While the band is relaying, closing the window keeps the app running in the tray (a notification says so the first time); Quit during an exam asks first, because the rest of the exam would go unconfirmed. Windows 11 puts new tray icons under the ^ arrow: drag it next to the clock to keep it in view.

Both verifiers wait 3 s before judging an input (`MATCH_DELAY_MS`, default 3000): pages reach them about 2.1 s after their window. Bluetooth needs the band on `src=hub` (the ESP32 radio dies while the piezo on GPIO26 is read).

## Files

- `perplex_app/win_app.py`: the window (tkinter), settings, DPI awareness. In Romanian, like the exam pages.
- `perplex_app/ui.py`: the exam page's look in Tk (colours, cards, buttons, anti-aliased corners) and the icons, drawn in code: the app icon (black tile, the band's ring, a green muscle burst; a green core under 48 px) and the tray frames. `python -m perplex_app.ui ico perplex.ico` writes the .exe icon.
- `perplex_app/tray.py`: the tray icon, with ctypes only (Shell_NotifyIcon on a hidden window with its own message loop). It follows the taskbar's light or dark theme.
- `perplex_app/page_relay.py`: the relay: BLE / USB link, input hooks, login, pages to the verifier.
- `perplex_app/move_rule.py`, `judge.py`, `stream.py`: Python twins of the band's move and click judges, used to check the firmware on recordings (`python -m perplex_app.move_rule recordings/MOVE2`).
