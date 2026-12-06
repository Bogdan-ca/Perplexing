"""Live scorer: band + system input events -> model -> WebSocket for the website.

    python ml/live.py --sim
    python ml/live.py --port COM7

Serves ws://localhost:8765/live. Messages: ml/LIVE_API.md.
Features come from the same code as training (features.Signals); the verdict from
train.session_verdicts. The injected flag is passed on for display only.
"""
import argparse
import asyncio
import collections
import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import websockets

from band import ANALOG, COLUMNS, FS, IMU, Band, fit_clock
from features import POST_MS, PULSE_DEFAULTS, Signals, Wearer, is_judgeable, window_features
from record import Recorder
from train import SESSION_DEFAULTS, WINDOW, session_verdicts

STATE_VERDICT = {"alive": "NEVERIFICAT", "checking": "SE_VERIFICA", "no_pulse": "FARA_PULS"}  # with no events yet


def take(items):
    """Remove and return everything currently in a list that another thread appends to."""
    n = len(items)
    batch = items[:n]
    del items[:n]
    return batch


class Input(Recorder):
    """The recorder's keyboard and mouse listeners. Mouse moves go to `moves` only (cursor features)."""

    moves = collections.deque(maxlen=20000)  # (t_ns, pixels moved)
    _last_xy = None

    def _on_move(self, x, y, injected=False):
        if self._last_xy is not None:
            self.moves.append((time.perf_counter_ns(), float(np.hypot(x - self._last_xy[0], y - self._last_xy[1]))))
        self._last_xy = (x, y)


class Live:
    def __init__(self, args):
        info = joblib.load(args.model)
        self.model, self.features = info["models"][args.model_name], info["features"]
        self.hand, self.channels = args.hand or info["hand"], info["channels"]  # channels: as trained
        self.buffer_s = info["buffer_s"]  # features come from this much signal, as in training
        self.args = args
        self.band = Band(args.port)
        self.input = Input(self.band, "live")
        self.clients = set()
        self.start_ns = time.perf_counter_ns()
        self.buffer = collections.deque(maxlen=int((self.buffer_s + 2) * FS))  # recent samples, COLUMNS order
        self.connected = set()   # analog channels that have shown a non-zero value
        self.pending = []        # presses waiting for their post-event signal
        self.down = set()        # keys held down, to drop auto-repeat
        self.history = []        # (p_human or nan, judged) per event since the last reset
        self.band_ok = False
        self.last_data_ns = self.last_reconnect_ns = self.start_ns
        self.last_signal_ns = self.last_second_ns = 0
        self.gate, self.state, self.bpm = Wearer(args.alive_memory_s), "checking", None
        self.latencies = []
        print(f"Model: {args.model} ({args.model_name}), trained on {info['data']}"
              + (" (SYNTHETIC data)" if info["synthetic"] else ""))

    def ms(self, t_ns):
        return int((t_ns - self.start_ns) / 1e6)

    def send(self, **message):
        websockets.broadcast(self.clients, json.dumps(message))

    # ---- session state

    def wearer(self, now_ns):
        """Pulse gate (features.Wearer, updated once a second). Band lost -> checking."""
        return self.state if self.band_ok else "checking"

    def send_verdict(self, now_ns):
        state = self.wearer(now_ns)
        verdict = STATE_VERDICT[state]
        if self.history:
            p, judged = zip(*self.history)
            verdict = session_verdicts(p, judged, wearer=[state] * len(p), window=self.args.window,
                                       unjudged_window=self.args.unjudged_window,
                                       unjudged_max_share=self.args.unjudged_max_share)[-1]
        votes = [p >= 0.5 for p, judged in self.history if judged][-self.args.window:]
        self.send(type="verdict", t=self.ms(now_ns), verdict=verdict,
                  score=round(float(np.mean(votes)), 2) if votes else None,
                  bpm=round(self.bpm) if state == "alive" else None, n_events=len(self.history))
        return verdict

    def table(self):
        """The buffer as a table on the laptop clock."""
        table = pd.DataFrame(list(self.buffer), columns=COLUMNS)
        table[IMU] = table[IMU].ffill().bfill()
        table.insert(0, "t_ns", fit_clock(table["t_us"], table["arrival_ns"])[0])
        return table

    # ---- one step of the loop, every 10-16 ms

    def tick(self):
        now = time.perf_counter_ns()

        # Band samples; lost after 1 s without any, then reconnect once a second.
        rows = take(self.band.samples)
        if rows:
            self.buffer.extend(rows)
            self.last_data_ns = now
            self.connected |= {name for name in ANALOG if rows[-1][COLUMNS.index(name)]}
            if not self.band_ok:
                self.band_ok = True
                self.send(type="status", band="ok")
                print("band: ok")
        elif now - self.last_data_ns > 1e9:
            if self.band_ok:
                self.band_ok = False
                self.send(type="status", band="lost")
                self.send_verdict(now)
                print(f"band: lost ({self.band.error or 'no frames for 1 s'}), reconnecting")
            if now - self.last_reconnect_ns > 1e9:
                self.last_reconnect_ns = now
                self.band._stop.set()
                self.band = self.input.band = Band(self.args.port)
                self.band.start()
                self.buffer.clear()

        if rows and now - self.last_signal_ns >= 15e6:  # ~50 messages a second, for the graphs
            self.last_signal_ns = now
            self.send(type="signal", t=self.ms(now),
                      channels={name: rows[-1][COLUMNS.index(name)] for name in ANALOG if name in self.connected})

        # New presses (key auto-repeat dropped, as in training).
        for t_ns, kind, key, *_, injected in take(self.input.events):
            if kind == "key_up":
                self.down.discard(key)
            elif kind == "click_down" or (kind == "key_down" and key not in self.down):
                self.down.add(key) if kind == "key_down" else None
                self.pending.append((t_ns, kind.split("_")[0], key, injected))

        # Judge each press once the band signal covers POST_MS after it.
        due = [ev for ev in self.pending if now - ev[0] >= POST_MS * 1e6]
        if due:
            table = self.table() if len(self.buffer) > FS else None
            for ev in due:
                t_ns, kind, key, injected = ev
                covered = table is not None and table["t_ns"].iloc[-1] >= t_ns + POST_MS * 1e6
                if not covered and now - t_ns < 1e9:
                    continue  # the samples are still on their way
                self.pending.remove(ev)
                moves = tuple(np.array(c, float) for c in zip(*list(self.input.moves))) if self.input.moves else None
                features = (window_features(table, t_ns, self.buffer_s, self.channels, moves)
                            if covered and is_judgeable(kind, key, self.hand) else None)
                message = {"type": "event", "t": self.ms(t_ns), "kind": kind, "judged": features is not None,
                           "injected": bool(injected)}
                if features:
                    row = pd.DataFrame([features])[self.features].to_numpy()
                    message["human"] = round(float(self.model.predict_proba(row)[0, 1]), 3)
                self.history.append((message.get("human", np.nan), message["judged"]))
                del self.history[:-200]
                message["latency_ms"] = round((time.perf_counter_ns() - t_ns) / 1e6)
                self.latencies.append(message["latency_ms"])
                self.send(**message)
                verdict = self.send_verdict(now)
                print(f"{message['t'] / 1000:8.2f} s  {kind:5s} " + (f"human {message['human']:.2f}" if features else "not judged")
                      + f"{'  injected' if injected else ''}  -> {verdict}  ({message['latency_ms']} ms after the press)")

        # Once a second: look for a pulse (past data only) and repeat the verdict.
        if now - self.last_second_ns >= 1e9:
            if self.band_ok:
                valid, bpm, quiet = False, np.nan, 0.0
                if len(self.buffer) > 3 * FS and "pulse" in self.channels:
                    sig = Signals(self.table(), self.channels)
                    end = sig.t[-1]
                    valid, bpm = sig.pulse_checker(self.args.pulse_window_s, self.args.pulse_min_intervals)(end)
                    quiet = sig.quiet_s(end - (now - self.last_second_ns) / 1e9, end)
                self.state, self.bpm = self.gate.update(valid, bpm, quiet)
            self.last_second_ns = now
            self.send_verdict(now)

    async def run(self):
        self.band.start()
        self.input.start_segment()
        while True:
            await asyncio.sleep(0.01)
            self.tick()

    async def client(self, ws):
        if ws.request.path != "/live":
            return await ws.close(1008, "use /live")
        self.clients.add(ws)
        try:
            await ws.send(json.dumps({"type": "status", "band": "ok" if self.band_ok else "lost"}))
            async for text in ws:
                try:
                    message = json.loads(text)
                except ValueError:
                    continue
                if isinstance(message, dict) and message.get("type") == "reset":  # new attempt, same wearer
                    self.history.clear()
                    self.send_verdict(time.perf_counter_ns())
                    print("reset")
        except websockets.ConnectionClosed:
            pass
        finally:
            self.clients.discard(ws)


async def serve(live):
    async with websockets.serve(live.client, live.args.host, live.args.ws_port):
        print(f"Serving ws://{live.args.host}:{live.args.ws_port}/live  (Ctrl+C to stop)")
        await live.run()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--sim", action="store_true", help="use the simulator instead of the band")
    src.add_argument("--port", help="serial port of the band, e.g. COM7")
    ap.add_argument("--model", type=Path, default=Path(__file__).parent / "model.joblib")
    ap.add_argument("--model-name", default="hgb", choices=["hgb", "logreg"])
    ap.add_argument("--hand", choices=["right", "left"], help="hand that wears the band (default: as trained)")
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--ws-port", type=int, default=8765)
    ap.add_argument("--window", type=int, default=WINDOW, help="judged events in the session score")
    ap.add_argument("--unjudged-window", type=int, default=SESSION_DEFAULTS["unjudged_window"])
    ap.add_argument("--unjudged-max-share", type=float, default=SESSION_DEFAULTS["unjudged_max_share"])
    ap.add_argument("--alive-memory-s", type=float, default=15, help="wearer stays alive for N s of quiet, measurable time after the last valid pulse")
    ap.add_argument("--pulse-window-s", type=float, default=PULSE_DEFAULTS["pulse_window_s"])
    ap.add_argument("--pulse-min-intervals", type=int, default=PULSE_DEFAULTS["pulse_min_intervals"])
    args = ap.parse_args()
    live = Live(args)
    try:
        asyncio.run(serve(live))
    except KeyboardInterrupt:
        pass
    if live.latencies:
        print(f"Press -> event message: median {np.median(live.latencies):.0f} ms, "
              f"max {max(live.latencies)} ms over {len(live.latencies)} events")


if __name__ == "__main__":
    main()
