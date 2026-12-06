"""Band data sources: parser for the DATA_FORMAT v1/v2 text lines, serial reader, simulator, replay.

Every source yields batches of `Sample`, `Imu` and `Marker` records with the laptop arrival time
(perf_counter_ns) of the chunk they came in. Times inside the records are band microseconds.
"""
from __future__ import annotations

import json
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ANALOG = ["p1", "p2", "p3", "p4", "fsr", "ppg", "flex"]
V2_DEFAULT = {
    "S": ["seq", "t_us"] + ANALOG,
    "I": ["t_us", "ax", "ay", "az", "gx", "gy", "gz"],
    "B": ["t_us", "ax", "ay", "az", "gx", "gy", "gz"],
    "M": ["t_us", "id"],
}
V1_FIELDS = ["seq", "t_us", "piezo", "flex", "ppg", "ax", "ay", "az"]  # Cristiana's v1 line


@dataclass
class Sample:  # one 1 kHz analog sample
    seq: int
    t_us: int
    v: tuple  # 7 values in ANALOG order


@dataclass
class Imu:  # one IMU reading. accel mg, gyro 0.1 deg/s. src "I" = Core2 wrist, "B" = hub forearm
    src: str
    t_us: int
    a: tuple
    g: tuple


@dataclass
class Marker:
    t_us: int
    id: int


@dataclass
class Batch:
    arrival_ns: int
    items: list = field(default_factory=list)


class LineParser:
    """Header-driven: a '# MYOSIG v2 ... S=a,b,c I=...' header sets the field order per line type."""

    def __init__(self):
        self.fields = {k: list(v) for k, v in V2_DEFAULT.items()}
        self.version = 2
        self.source = ""
        self.bad = 0
        self.status: dict[str, str] = {}

    def header(self, text: str) -> None:
        for tok in text.split():
            if tok == "v1":
                self.version = 1
            elif tok == "v2":
                self.version = 2
            elif "=" in tok:
                k, v = tok.split("=", 1)
                if k in self.fields:
                    self.fields[k] = v.split(",")
                elif k == "src":
                    self.source = v

    def parse(self, line: str):
        line = line.strip()
        if not line:
            return None
        if line.startswith("#"):
            if line.startswith("# MYOSIG"):
                self.header(line)
            elif line.startswith("# STAT"):
                self.status = dict(t.split("=", 1) for t in line.split()[2:] if "=" in t)
            return None
        parts = line.split(",")
        kind = parts[0]
        try:
            if kind == "S" and self.version == 1 and len(parts) == 9:  # v1: piezo,flex,ppg,ax,ay,az(g)
                seq, t, pz, fl, pp = (int(x) for x in parts[1:6])
                a = tuple(int(float(x) * 1000) for x in parts[6:9])
                return [Sample(seq, t, (pz, 0, 0, 0, 0, pp, fl)), Imu("I", t, a, (0, 0, 0))]
            names = self.fields.get(kind)
            if names is None or len(parts) != len(names) + 1:
                self.bad += 1
                return None
            vals = dict(zip(names, (int(x) for x in parts[1:])))
            if kind == "S":
                return [Sample(vals["seq"], vals["t_us"], tuple(vals.get(c, 0) for c in ANALOG))]
            if kind in ("I", "B"):
                return [Imu(kind, vals["t_us"], (vals["ax"], vals["ay"], vals["az"]),
                            (vals.get("gx", 0), vals.get("gy", 0), vals.get("gz", 0)))]
            if kind == "M":
                return [Marker(vals["t_us"], vals["id"])]
        except (ValueError, KeyError):
            self.bad += 1
        return None


class Source:
    """Base: a thread that reads, parses and queues batches. Optionally records raw lines."""

    def __init__(self, record: Path | None = None):
        self.parser = LineParser()
        self.batches: deque[Batch] = deque()
        self.error: str | None = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._rec = None
        self._rec_lock = threading.Lock()
        if record:
            self.set_record(record)

    def start(self):
        self._thread.start()
        return self

    def stop(self):
        self._stop.set()
        self._thread.join(timeout=2)
        self.set_record(None)

    def set_record(self, path: Path | None) -> None:
        """Start (path) or stop (None) writing every raw line, prefixed with its arrival ns."""
        with self._rec_lock:
            if self._rec:
                self._rec.close()
            self._rec = open(path, "a", encoding="ascii", errors="replace") if path else None

    def feed_text(self, text: str, arrival_ns: int) -> None:
        b = Batch(arrival_ns)
        lines = text.split("\n")
        with self._rec_lock:
            if self._rec:
                self._rec.write("".join(f"{arrival_ns} {x}\n" for x in lines if x))
        for line in lines:
            r = self.parser.parse(line)
            if r:
                b.items.extend(r)
        if b.items:
            self.batches.append(b)

    def send(self, line: str) -> None:  # commands to the band, e.g. "src=local"
        pass

    def _run(self):
        raise NotImplementedError


class SerialSource(Source):
    def __init__(self, port: str, baud: int = 921600, record: Path | None = None):
        super().__init__(record)
        import serial

        self.ser = serial.Serial(port, baud, timeout=0.02)

    def send(self, line: str) -> None:
        self.ser.write((line.strip() + "\n").encode())

    def _run(self):
        tail = b""
        try:
            while not self._stop.is_set():
                data = self.ser.read(self.ser.in_waiting or 1)
                if not data:
                    continue
                now = time.perf_counter_ns()
                *lines, tail = (tail + data).split(b"\n")
                if lines:
                    self.feed_text(b"\n".join(lines).decode("ascii", "replace"), now)
                if len(tail) > 4096:
                    tail = b""
        except Exception as exc:  # cable unplugged
            self.error = str(exc)
        finally:
            self.ser.close()


class SimSource(Source):
    """Synthetic band in real time. mode 'human': a flexor burst 90-200 ms BEFORE each input the app
    reports through on_input(), and wrist motion while the cursor moves. 'bot': no bursts, no motion.
    'nopulse': like human, with a flat pulse channel. Output is delayed by DELAY_S so a burst can be
    placed before an input the simulator only learns about when it happens."""

    DELAY_S = 0.35

    def __init__(self, mode: str = "human", seed: int = 0, record: Path | None = None):
        super().__init__(record)
        self.mode = mode
        self.rng = np.random.default_rng(seed)
        self.bursts: list[float] = []   # band seconds of burst starts
        self.moves: list[float] = []    # band seconds of cursor motion
        self.t0 = time.perf_counter_ns()

    def band_s(self, perf_ns: int) -> float:
        return (perf_ns - self.t0) / 1e9

    def on_input(self, perf_ns: int, kind: str) -> None:
        if self.mode == "bot":
            return
        if kind in ("click", "key"):
            self.bursts.append(self.band_s(perf_ns) - self.rng.uniform(0.09, 0.20))
        elif kind == "move":
            self.moves.append(self.band_s(perf_ns))

    def _run(self):
        fs, n_done = 1000, 0
        self.feed_text("# MYOSIG v2 fs=1000 src=sim-" + self.mode, time.perf_counter_ns())
        while not self._stop.is_set():
            time.sleep(0.01)
            now = time.perf_counter_ns()
            upto = int((self.band_s(now) - self.DELAY_S) * fs)
            if upto <= n_done:
                continue
            t = np.arange(n_done, upto) / fs
            n = len(t)
            p = 2048 + self.rng.normal(0, 6, (3, n))
            for b in self.bursts[-30:]:
                dt = t - b
                env = (dt >= 0) * np.exp(-np.clip(dt, 0, None) / 0.06) * (dt < 0.4)
                p[0] += 220 * env * self.rng.normal(0, 1, n)
                p[1] += 140 * env * self.rng.normal(0, 1, n)
                p[2] += 30 * env * self.rng.normal(0, 1, n)
            ph = (t * 72 / 60) % 1
            ppg = 2400 + (0 if self.mode == "nopulse" else 300) * np.exp(-((ph - 0.2) / 0.08) ** 2)
            ppg = ppg + self.rng.normal(0, 5, n)
            lines = [f"S,{n_done + i},{int(t[i] * 1e6)},{int(p[0, i])},{int(p[1, i])},{int(p[2, i])},0,0,{int(ppg[i])},0"
                     for i in range(n)]
            moving = np.zeros(n)
            for m in self.moves[-200:]:
                moving = np.maximum(moving, (np.abs(t - m) < 0.15).astype(float))
            for i in range(0, n, 5):
                g = self.rng.normal(0, 15, 3) + moving[i] * self.rng.normal(0, 600, 3)
                lines.append(f"I,{int(t[i] * 1e6)},0,0,1000,{int(g[0])},{int(g[1])},{int(g[2])}")
            n_done = upto
            # stamp the batch as a real band would deliver it (~2 ms after sampling), not with the
            # deliberate output delay, so the app's clock fit maps band time to laptop time correctly
            self.feed_text("\n".join(lines), self.t0 + int(upto * 1e6) + 2_000_000)


class ReplaySource(Source):
    """Replays a recording made with `app.py --record DIR` (band.log + events.jsonl) at real speed.
    The recorded input events are replayed too, through `on_event(perf_ns, event_dict)`."""

    def __init__(self, folder: Path, on_event=None, loop: bool = False):
        super().__init__(None)
        self.folder = Path(folder)
        self.on_event = on_event
        self.loop = loop

    def _run(self):
        lines = []
        for raw in open(self.folder / "band.log", encoding="ascii", errors="replace"):
            a, _, rest = raw.rstrip("\n").partition(" ")
            lines.append((int(a), rest))
        events = []
        ev_path = self.folder / "events.jsonl"
        if ev_path.exists():
            events = [json.loads(x) for x in open(ev_path, encoding="utf-8") if x.strip()]
        if not lines:
            self.error = "empty recording"
            return
        while not self._stop.is_set():
            t_rec0 = lines[0][0]
            t_now0 = time.perf_counter_ns()
            shift = t_now0 - t_rec0
            ei = 0
            i = 0
            while i < len(lines) and not self._stop.is_set():
                a = lines[i][0]
                target = a + shift
                wait = (target - time.perf_counter_ns()) / 1e9
                if wait > 0:
                    time.sleep(min(wait, 0.05))
                    continue
                chunk = []
                while i < len(lines) and lines[i][0] == a:
                    chunk.append(lines[i][1])
                    i += 1
                while ei < len(events) and events[ei]["t_ns"] <= a:
                    if self.on_event:
                        self.on_event(int(events[ei]["t_ns"] + shift), events[ei])
                    ei += 1
                self.feed_text("\n".join(chunk), int(a + shift))
            if not self.loop:
                break
