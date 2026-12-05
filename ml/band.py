"""Band data source: line parser, serial reader, simulator and clock alignment.

Line format (docs/DATA_FORMAT.md): S,<seq>,<t_us>,<piezo>,<flex>,<ppg>,<ax>,<ay>,<az>
"""
import argparse
import threading
import time

import numpy as np

FS = 1000
BAUD = 921600
COLUMNS = ["arrival_ns", "seq", "t_us", "piezo", "flex", "ppg", "ax", "ay", "az"]


def parse_line(line):
    """Return (seq, t_us, piezo, flex, ppg, ax, ay, az) or None for comments and garbage."""
    parts = line.strip().split(",")
    if len(parts) != 9 or parts[0] != "S":
        return None
    try:
        return (*map(int, parts[1:6]), *map(float, parts[6:9]))
    except ValueError:
        return None


def serial_chunks(port, stop):
    import serial

    with serial.Serial(port, BAUD, timeout=0.05) as ser:
        ser.reset_input_buffer()
        while not stop.is_set():
            data = ser.read(ser.in_waiting or 1)
            if data:
                yield data


class Simulator:
    """Generates the same lines as the band, in real time.

    Noise on all channels, a ~70 bpm pulse on ppg, and after each on_event()
    call a piezo burst (impact) and a flex bump that starts ~20 ms later.
    """

    def __init__(self):
        self.events = []  # perf_counter_ns of human key/click presses
        self.rng = np.random.default_rng()

    def on_event(self):
        self.events.append(time.perf_counter_ns())

    def chunks(self, stop):
        yield b"# MYOSIG v1 fs=1000 fields=seq,t_us,piezo,flex,ppg,ax,ay,az (simulator)\n"
        t0 = time.perf_counter_ns()
        boot_us = 5_000_000  # the band clock does not start at laptop time zero
        seq = 0
        while not stop.is_set():
            time.sleep(0.01)
            n = (time.perf_counter_ns() - t0) // 1_000_000 - seq
            if n <= 0:
                continue
            t = (seq + np.arange(n)) / FS  # seconds since start
            piezo = 2048 + self.rng.normal(0, 8, n)
            flex = 1800 + self.rng.normal(0, 5, n)
            phase = (t * 70 / 60) % 1
            ppg = 2400 + 300 * np.exp(-((phase - 0.2) / 0.08) ** 2) + self.rng.normal(0, 6, n)
            for ev in self.events[-50:]:
                dt = t - (ev - t0) / 1e9  # seconds since the event
                hit = dt >= 0
                piezo += hit * 600 * np.exp(-np.maximum(dt, 0) / 0.01) * np.sin(2 * np.pi * 150 * dt)
                flex += (dt >= 0.02) * 500 * np.exp(-((dt - 0.06) / 0.025) ** 2)
            acc = np.array([0.012, -0.981, 0.104]) + self.rng.normal(0, 0.003, (n, 3))
            lines = [
                f"S,{seq + i},{boot_us + (seq + i) * 1000},{int(piezo[i])},{int(flex[i])},{int(ppg[i])},"
                f"{acc[i, 0]:.3f},{acc[i, 1]:.3f},{acc[i, 2]:.3f}\n"
                for i in range(n)
            ]
            seq += n
            yield "".join(lines).encode()


class Band:
    """Reads chunks in a thread and keeps parsed samples with their arrival time."""

    def __init__(self, port=None):
        self.sim = None if port else Simulator()
        self.port = port
        self.samples = []  # tuples in COLUMNS order
        self.bad_lines = 0
        self.error = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop.set()
        self._thread.join(timeout=2)

    def _run(self):
        chunks = self.sim.chunks(self._stop) if self.sim else serial_chunks(self.port, self._stop)
        tail = b""
        try:
            for data in chunks:
                arrival = time.perf_counter_ns()
                *lines, tail = (tail + data).split(b"\n")
                for raw in lines:
                    text = raw.decode("ascii", errors="replace")
                    sample = parse_line(text)
                    if sample:
                        self.samples.append((arrival, *sample))
                    elif not text.startswith("#"):
                        self.bad_lines += 1
        except Exception as exc:  # e.g. cable unplugged
            self.error = str(exc)


def fit_clock(t_us, arrival_ns, window_s=2.0):
    """Map band time to laptop time.

    Latency = arrival - band time. Its minimum in each ~2 s window is the
    least-delayed sample; a line through those minima gives offset and drift.
    Returns (t_ns on the laptop clock, info dict).
    """
    t_us = np.asarray(t_us, dtype=np.int64)
    arrival_ns = np.asarray(arrival_ns, dtype=np.int64)
    latency = arrival_ns - t_us * 1000
    base = latency.min()
    rel_t = (t_us - t_us[0]) / 1e6  # seconds
    windows = (rel_t // window_s).astype(int)
    idx = np.array([np.flatnonzero(windows == w)[np.argmin(latency[windows == w])] for w in np.unique(windows)])
    x, y = rel_t[idx], (latency[idx] - base).astype(float)
    slope, intercept = np.polyfit(x, y, 1) if len(idx) >= 3 else (0.0, y.min())
    t_ns = t_us * 1000 + base + np.round(slope * rel_t + intercept).astype(np.int64)
    info = {
        "clock_offset_ns": int(base + intercept),
        "clock_drift_ppm": float(slope / 1e3),
        "clock_jitter_ms": float(np.std(y - (slope * x + intercept)) / 1e6),
        "median_latency_ms": float(np.median(arrival_ns - t_ns) / 1e6),
    }
    return t_ns, info


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Print the band stream (quick check).")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--sim", action="store_true")
    src.add_argument("--port")
    ap.add_argument("--seconds", type=float, default=3)
    args = ap.parse_args()
    band = Band(args.port)
    band.start()
    time.sleep(args.seconds)
    band.stop()
    for s in band.samples[-5:]:
        print("S," + ",".join(map(str, s[1:])))
    print(f"{len(band.samples)} samples in {args.seconds:g} s, {band.bad_lines} bad lines, error: {band.error}")
