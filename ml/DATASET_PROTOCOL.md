# Dataset protocol (one session per person)

Goal: one full recording per team member with the band in its final position, to train
and test the press model on people it has not seen (train on two, test on the third).

## Hardware

- Band on the right forearm, piezos glued/strapped where they will be in production. Do not
  move them between people more than needed, and note any change in `data/<ID>/NOTES.txt`.
- Arduino Nano 33 hub (2 piezos + hub IMU) -> UART -> M5Stack Core2 (`core2_passthrough`) -> USB.
- A real USB/Bluetooth mouse for steps 3-7 (not the touchpad). Touchpad only in step 8.

## Participants

IDs only, no names in the data: P02, P03, P04, ... Keep the ID-to-person map off the repo.
Right hand unless noted (`--hand left` at training time).

## Segments (record.py order, ~11 min recorded, ~13-14 min with breaks)

| step | segment | s | what the wearer does |
|---|---|---|---|
| 1 | rest | 45 | hand relaxed on the desk |
| 2 | typing | 120 | copy the text at a normal pace |
| 3 | mouse_click | 75 | click the red dot each time it jumps |
| 4 | captcha | 60 | click the green button when it appears (pause between) |
| 5 | drag | 45 | drag the red dot into the blue square |
| 6 | cursor_trace | 60 | keep the cursor on the moving dot, no clicks (arm vs cursor direction) |
| 7 | scroll | 30 | scroll the text up and down with the wheel |
| 8 | touchpad | 60 | tap the red dot with the touchpad |
| 9 | attack_bot_rest | 45 | bot types/clicks, hand still on the desk |
| 10 | attack_bot_mimic | 45 | bot types, fingers wiggle in the air |
| 11 | attack_bot_mouse | 45 | bot clicks, hand fakes mouse moves in the air above the mouse |
| 12 | attack_no_wearer | 30 | band off, on the desk, bot types (last step) |

After each step the window shows OK (green) or VERIFICA (red: dropped samples, rate off 1000 Hz
or band error). On red, press "Reia" to redo that step. A redo saves as `<segment>_2`, nothing is
overwritten.

## Run

    cd ml
    python -m venv .venv && .venv/bin/pip install -r requirements.txt   # Windows: .venv\Scripts\pip
    python band.py --port <PORT> --seconds 3      # check: ~3000 samples, 0 lost, 0 CRC errors
    python record.py --port <PORT> --participant P02

Ports: Windows `COMx` (Device Manager), macOS `/dev/cu.usbserial-*`. macOS needs Accessibility and
Input Monitoring permission for the terminal (pynput, pyautogui). The bot steps move the real mouse:
do not touch anything during steps 9-12; moving the mouse to a screen corner aborts the bot.

## Data

Saved to `ml/data/<ID>/<segment>/` (signals.csv, events.csv, meta.json). `data/` is gitignored:
recordings never go to GitHub. Collect the folders on one machine (zip over a drive/USB) before training:

    python train.py --data data --channels piezo1,piezo2,imu
