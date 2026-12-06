# Experiments

Run from `ml/` with the recordings in `ml/data/` (not in git). Each prints its numbers.

| Script | Question |
|---|---|
| `attack_sim.py <thr> [--hard]` | How often smarter bots pass the press model (random, on muscle peaks, cursor copied from the arm, replay +80 ms). Trains on P01, tests on P01b. |
| `hard_negatives.py` | Builds those bot presses from P01 as extra training negatives (`experiments/hard_P01.csv`). |
| `server_speed_match.py` | What the server sees with cursor speed only vs the band's 50 ms arm trace. |
| `server_direction_match.py` | Cursor direction (dx, dy) vs arm direction, with a per-session linear map; click time vs the arm's stop. |

Results on P01 / P01b (one person):

- Speed only, 10 windows of 2 s, threshold 0.3: human 65-100%, bot 2-6%.
- Direction, 10 windows, threshold 0.15: human 96-100%, bot 0-2%. Cursor and arm go the same way 69-87% of the time, bot 50%.
- Click time vs the arm's stop, per click: 36-45% within 100 ms, random moments 28-35%. Too weak alone.
- A bot that reads the raw band stream and copies the arm into the cursor passes the press model 98-100%: the raw stream must not reach the laptop live.
