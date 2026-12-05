# ml/

Recorder, features, model, live scorer and the judge for the relay. Use the virtual environment `ml/.venv`
(`pip install -r ml/requirements.txt`).

| File | What |
|---|---|
| `band.py` | Hub frame parser, serial reader, simulator, clock alignment. `ACTIVE` = the channels in use |
| `record.py`, `bot.py`, `plot_session.py` | Guided recording protocol, attack bot, plot of one recording |
| `sim_data.py` | Synthetic participants (pipeline tests only) |
| `features.py`, `train.py`, `report.py` | Features, training and evaluation, `results.md` |
| `live.py`, `live_client_test.py`, `LIVE_API.md` | Live scorer over WebSocket |
| `judge.py` | The model as a judge for `packages/relay/perplex_relay.py` |

## The judge in the relay

```
pip install cryptography                                              # in ml/.venv, for the relay
python packages/relay/perplex_relay.py run --judge model --port COM7   # real band
python packages/relay/perplex_relay.py run --judge model               # no --port: simulated band
```

- The judge opens the serial port itself. `ml/live.py` cannot run on the same port at the same time.
- Page field `model`: `ML01` = real band and a model trained on recorded data. `MLS0` = simulated signal
  or a model trained on synthetic data; such pages are not a real judgement.
- Page field `live`: `pulse_ok` = a valid pulse (the pulse gate is "alive"). **`contact_ok` is deduced from
  the pulse and always equals `pulse_ok`: the band has no contact sensor.** `consistency_ok` = most of the
  last 10 presses were judged human. `unlocked` is always 0.
- Key and button presses are scored by the model. A release gets the verdict of its press, and so does the
  auto-repeat of a held key. Moves and wheel use a rule (arm motion or sensor activity around the event),
  not the model.
- The relay gives a key class, not the key, so every key press is scored, also keys of the hand without
  the band. `--key-context-s N` (default 0 = off): a key press the model does not call human is still bound
  if the model called a press human in the N seconds before it. **Risk: with this on, a USB robot passes if
  it types while the wearer is typing too.** Numbers: `results.md`, section 8.
- A press is judged when the signal covers 160 ms after it, so `judge()` can wait up to about 200 ms.
