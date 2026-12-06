"""The trained model as a judge for packages/relay/perplex_relay.py (--judge model).

Same interface as HubJudge: judge(ev) -> (bound, conf), plus the `live` and `model` fields of the page.
Reads the band itself (band.Band), gets its features from the same code as training
(features.Signals) and uses the model saved by train.py. The injected flag is not looked at:
the model judges the body only; the verifier marks injected events on its own.

The relay gives a key class, not the key, so the "not judgeable" rule of training cannot be
applied here: every key press gets the model's score. See --key-context-s for the option.
"""
import collections
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from band import COLUMNS, FS, IMU, Band, fit_clock
from features import IMU_AXES, POST_MS, PULSE_DEFAULTS, Signals, Wearer, window_features
from record import Recorder
from train import WINDOW

MOVE_POST_MS = 50  # moves and wheel: arm motion in [t - 150, t + 50] ms, the rule of HubJudge
PULSE_OK, CONTACT_OK, CONSISTENCY_OK = 1, 2, 4  # bits of the page's `live` field


class SimPresses(Recorder):
    """Simulator only: tell it about real presses when they happen. Nothing is kept."""

    def _add(self, kind, key="", button="", x="", y="", injected=False):
        if kind in ("key_down", "click_down") and not injected:
            self.band.sim.on_event()


class ModelJudge:
    def __init__(self, port=None, key_context_s=0.0, model_path=Path(__file__).parent / "model.joblib",
                 model_name="hgb", alive_memory_s=15):
        info = joblib.load(model_path)
        self.clf, self.features, self.channels = info["models"][model_name], info["features"], info["channels"]
        self.buffer_s = info["buffer_s"]  # features come from this much signal, as in training
        # MLS0 = simulated signal or a model trained on synthetic data: not a real judgement.
        self.model = b"ML01" if port and not info["synthetic"] else b"MLS0"
        self.key_context_s, self.port = key_context_s, port
        self.band = Band(port)
        self.band.start()
        if self.band.sim:
            SimPresses(self.band, "sim").start_segment()
        self.buffer = collections.deque(maxlen=int((self.buffer_s + 2) * FS))  # recent samples, COLUMNS order
        self.sig = self.table = None        # filtered signals of the buffer, rebuilt when an event needs newer data
        self.gate, self.state = Wearer(alive_memory_s), "checking"
        self.votes = collections.deque(maxlen=WINDOW)  # model verdicts of the last presses
        self.open = collections.defaultdict(list)      # presses not released yet, per button / key class
        self.last = {}                                 # last press verdict per button / key class
        self.last_human_ns = -float("inf")             # last press the model called human
        self.moves = collections.deque(maxlen=20000)   # (t_ns, pixels) of recent cursor moves, for the cursor features
        self.last_data_ns = self.last_pulse_ns = self.last_reconnect_ns = time.perf_counter_ns()
        print(f"model judge: {model_path.name} ({model_name}), channels {', '.join(self.channels)}, "
              f"{'simulator' if self.band.sim else port}, page model tag {self.model.decode()}")

    # ---- band signal

    def _drain(self):
        """Move new band samples into the buffer. Band silent for 1 s: reconnect once a second."""
        now = time.perf_counter_ns()
        n = len(self.band.samples)
        if n:
            self.buffer.extend(self.band.samples[:n])
            del self.band.samples[:n]
            self.last_data_ns = now
        elif now - self.last_data_ns > 1e9 and now - self.last_reconnect_ns > 1e9:
            self.last_reconnect_ns = now
            self.band._stop.set()
            self.band = Band(self.port)
            self.band.start()
            self.buffer.clear()
            self.sig = None

    def _build(self):
        table = pd.DataFrame(list(self.buffer), columns=COLUMNS)
        table[IMU] = table[IMU].ffill().bfill()
        table.insert(0, "t_ns", fit_clock(table["t_us"], table["arrival_ns"])[0])
        self.table, self.sig = table, Signals(table, self.channels)

    def _signals(self, until_ns):
        """Signals that reach `until_ns` on the laptop clock, waiting up to 300 ms for the samples. None: band lost."""
        deadline = time.perf_counter_ns() + 300e6
        while self.sig is None or self.sig.t_ns[-1] < until_ns:
            self._drain()
            if len(self.buffer) > FS and self.buffer[-1][0] - 15e6 >= until_ns:  # arrived ~15 ms ago: likely enough
                self._build()
                continue
            if time.perf_counter_ns() > deadline or time.perf_counter_ns() - self.last_data_ns > 1e9:
                return None
            time.sleep(0.005)
        return self.sig

    # ---- judging

    def _press(self, t_ns, is_key):
        moves = tuple(np.array(c, float) for c in zip(*self.moves)) if self.moves else None
        features = (window_features(self.table, t_ns, self.buffer_s, self.channels, moves)
                    if self._signals(t_ns + POST_MS * 1e6) else None)
        if features is None:
            return False, 0
        p = float(self.clf.predict_proba(pd.DataFrame([features])[self.features].to_numpy())[0, 1])
        self.votes.append(p >= 0.5)
        if p >= 0.5:
            self.last_human_ns = t_ns
        elif is_key and t_ns - self.last_human_ns <= self.key_context_s * 1e9:
            return True, 30  # no signal of its own, but the wearer was pressing just before (option, off by default)
        return p >= 0.5, round(100 * p)

    def _motion(self, t_ns):
        """Moves and wheel: the arm moved (IMU) or a sensor was busy around the event. A rule, not the model."""
        sig = self._signals(t_ns + MOVE_POST_MS * 1e6)
        if sig is None:
            return False, 0
        a, b = np.searchsorted(sig.t_ns, [t_ns - 150e6, t_ns + MOVE_POST_MS * 1e6])
        moving = bool(sig.busy[max(a - int(0.05 * FS), 0):b].any())
        if "imu" in self.channels:
            imu = self.table.iloc[a:b]
            gyro_dps = np.linalg.norm(imu[IMU_AXES["gyro"]].to_numpy(float), axis=1) / 10
            acc_dev_mg = np.abs(np.linalg.norm(imu[IMU_AXES["acc"]].to_numpy(float), axis=1) - 1000)
            moving |= bool(((gyro_dps > 15) | (acc_dev_mg > 40)).any())
        return moving, 60 if moving else 0

    def judge(self, ev):
        """ev: an event of the relay, t in epoch ms. Returns (bound, conf 0-100)."""
        kind = ev["kind"]
        t_ns = int(ev["t"] * 1e6) - (time.time_ns() - time.perf_counter_ns())  # epoch -> the clock of the band samples
        slot = (kind[:3], ev.get("btn") or ev.get("key_class"))
        if kind in ("key_down", "btn_down"):
            held = self.open[slot]
            verdict = self._press(t_ns, kind == "key_down")
            if kind == "key_down" and not verdict[0] and held and t_ns - held[0][0] > 200e6:
                return held[0][1]  # auto-repeat of a held key: the verdict of its first press
            held.append((t_ns, verdict))
            self.last[slot] = verdict
            return verdict
        if kind in ("key_up", "btn_up"):  # a release gets the verdict of its press
            return self.open[slot].pop(0)[1] if self.open[slot] else self.last.get(slot, (False, 0))
        if kind == "move":
            self.moves.append((t_ns, float(np.hypot(ev.get("dx", 0), ev.get("dy", 0)))))
        return self._motion(t_ns)

    # ---- the page's `live` field, read by the relay once a second

    @property
    def live(self):
        now = time.perf_counter_ns()
        if now - self.last_pulse_ns >= 1e9 and "pulse" in self.channels:
            valid, bpm, quiet = False, np.nan, 0.0
            self._drain()
            if len(self.buffer) > 3 * FS:
                self._build()
                sig = self.sig
                end = sig.t[-1]
                valid, bpm = sig.pulse_checker(PULSE_DEFAULTS["pulse_window_s"], PULSE_DEFAULTS["pulse_min_intervals"])(end)
                quiet = sig.quiet_s(end - (now - self.last_pulse_ns) / 1e9, end)
            self.state = self.gate.update(valid, bpm, quiet)[0] if now - self.last_data_ns < 1e9 else "checking"
            self.last_pulse_ns = now
        # contact_ok is deduced from the pulse: there is no contact sensor on the band.
        alive = (PULSE_OK | CONTACT_OK) if self.state == "alive" else 0
        return alive | (CONSISTENCY_OK if self.votes and np.mean(self.votes) >= 0.5 else 0)
