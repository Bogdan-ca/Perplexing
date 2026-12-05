"""Band data source: parsers for the two USB formats, serial reader, simulator and clock alignment.

Binary frame v2 (packages/firmware/hub/hub.ino, same values as packages/firmware/tools/hub_reader.py):
162 bytes every 10 ms = sync A5 5A, uint16 seq, uint32 t0 (micros of sample 0),
10 samples x 7 analog channels (uint16), 6 x int16 IMU, CRC-16/CCITT-FALSE over bytes 2..159.

Text lines from the Core2 (docs/DATA_FORMAT.md, section 1): S = analog sample, I = wrist IMU,
B = forearm IMU, # = comment or header. Band picks the format from what arrives on the port.
Both parsers give the same rows, so nothing after this file depends on the format.
"""
import argparse
import binascii
import re
import struct
import threading
import time

import numpy as np

FS = 1000
BAUD = 921600
FRAME = 162
SYNC = b"\xA5\x5A"
NCH, NS = 7, 10
FMT = "<2sHI" + "H" * (NCH * NS) + "h" * 6 + "H"
ANALOG = ["piezo1", "piezo2", "piezo3", "piezo4", "fsr", "pulse", "flex"]
IMU = ["ax_mg", "ay_mg", "az_mg", "gx_ddps", "gy_ddps", "gz_ddps"]  # accel in mg, gyro in 0.1 deg/s
COLUMNS = ["arrival_ns", "seq", "t_us"] + ANALOG + IMU
# Channels in use on the final hardware ("imu" = all six IMU columns). Inactive channels are still
# recorded, but give no features. train.py stores this list in the model; live scoring reads it there.
ACTIVE = ["piezo1", "piezo2", "piezo3", "fsr", "pulse", "imu"]


def crc16(data):
    return binascii.crc_hqx(data, 0xFFFF)  # CRC-16/CCITT-FALSE


def parse_frames(buf):
    """Take every complete frame out of `buf` (a bytearray, edited in place).

    Returns (rows, crc_errors). One row per sample: (seq, t_us, 7 analog values, 6 IMU values).
    As in hub_reader.py, seq is the frame counter and the IMU is set only on the first
    sample of a frame (None on the other nine).
    """
    rows, crc_errors = [], 0
    while True:
        i = buf.find(SYNC)
        if i < 0:
            del buf[:-1]
            break
        if len(buf) - i < FRAME:
            del buf[:i]
            break
        frame = bytes(buf[i:i + FRAME])
        v = struct.unpack(FMT, frame)
        if crc16(frame[2:160]) != v[-1]:
            crc_errors += 1
            del buf[:i + 1]  # false sync or corrupt frame: search again
            continue
        del buf[:i + FRAME]
        seq, t0, analog, imu = v[1], v[2], v[3:3 + NCH * NS], v[3 + NCH * NS:-1]
        for s in range(NS):
            rows.append((seq, (t0 + s * 1000) & 0xFFFFFFFF, *analog[s * NCH:(s + 1) * NCH],
                         *(imu if s == 0 else (None,) * 6)))
    return rows, crc_errors


TEXT_FIELDS = {"S": ["seq", "t_us", "p1", "p2", "p3", "p4", "fsr", "ppg", "flex"],
               "I": ["t_us", "ax", "ay", "az", "gx", "gy", "gz"], "B": ["t_us", "ax", "ay", "az", "gx", "gy", "gz"]}
TEXT_ANALOG = ["p1", "p2", "p3", "p4", "fsr", "ppg", "flex"]  # same order as ANALOG
TEXT_SAMPLE = re.compile(rb"^S,\d+,\d+(,\d+){7}\r?$", re.M)  # how a text stream is recognised


class TextParser:
    """Core2 text lines -> the same rows as parse_frames().

    seq counts samples here (one frame in the binary format), so SEQ_SAMPLES is 1.
    The latest IMU line is put on the next sample, None on the others, like the first sample
    of a binary frame. The wrist IMU (I) is used when the stream has it, else the forearm one (B).
    The header line (# MYOSIG ... S=seq,t_us,...) gives the field order; the default is the documented one.
    """
    SEQ_SAMPLES = 1

    def __init__(self):
        self.fields = {k: list(v) for k, v in TEXT_FIELDS.items()}
        self.imu, self.wrist = None, False

    def __call__(self, buf):
        """Take every complete line out of `buf`. Returns (rows, lines that could not be read)."""
        rows, bad = [], 0
        *lines, rest = bytes(buf).split(b"\n")
        buf[:] = rest
        for line in lines:
            text = line.strip().decode("ascii", "replace")
            if text.startswith("#"):
                if "MYOSIG" in text:  # the header
                    for name, order in re.findall(r" ([SIB])=([\w,]+)", text):
                        self.fields[name] = order.split(",")
                continue
            kind, _, values = text.partition(",")
            if kind not in self.fields:
                bad += kind != "M" and bool(text)  # M = marker, not used
                continue
            try:
                v = dict(zip(self.fields[kind], map(int, values.split(",")), strict=True))
                if kind == "S":
                    rows.append((v["seq"], v["t_us"], *(v[c] for c in TEXT_ANALOG), *(self.imu or (None,) * 6)))
                    self.imu = None
                elif kind == "I" or not self.wrist:
                    self.wrist |= kind == "I"
                    self.imu = tuple(v[c] for c in TEXT_FIELDS["I"][1:])
            except (ValueError, KeyError):
                bad += 1  # cut or garbled line
        return rows, bad


def lost_samples(seq, seq_samples):
    """Samples lost in a recording, from the gaps in seq (seq_samples = samples per seq step: Band.seq_samples)."""
    steps = np.diff(np.asarray(seq, dtype=np.int64)) % (65536 if seq_samples > 1 else 2 ** 32)
    return int(np.clip(steps - 1, 0, None).sum()) * seq_samples


def serial_chunks(port, stop):
    import serial

    with serial.Serial(port, BAUD, timeout=0.05) as ser:
        ser.dtr = True  # the hub only sends on USB while DTR is set
        ser.reset_input_buffer()
        while not stop.is_set():
            data = ser.read(ser.in_waiting or 1)
            if data:
                yield data


class Simulator:
    """Sends the same frames as the hub, in real time.

    piezo1-3, fsr, pulse and the IMU carry a signal; piezo4 and flex are 0, like unwired
    channels on the hub. Noise, a ~70 bpm pulse, and after each on_event() call a piezo
    burst and a small wrist jolt (impact) and an fsr bump that starts ~20 ms later.
    """

    def __init__(self):
        self.events = []  # perf_counter_ns of human key/click presses
        self.rng = np.random.default_rng()

    def on_event(self):
        self.events.append(time.perf_counter_ns())

    def chunks(self, stop):
        t0 = time.perf_counter_ns()
        boot_us = 5_000_000  # the hub clock does not start at laptop time zero
        sent = 0  # frames
        while not stop.is_set():
            time.sleep(0.01)
            due = (time.perf_counter_ns() - t0) // 10_000_000
            out = b""
            for frame in range(sent, due):
                t = (frame * NS + np.arange(NS)) / FS  # seconds since start
                analog = np.zeros((NS, NCH))
                burst, fsr, jolt = np.zeros(NS), 1800 + self.rng.normal(0, 5, NS), 0.0
                phase = (t * 70 / 60) % 1
                pulse = 2400 + 300 * np.exp(-((phase - 0.2) / 0.08) ** 2) + self.rng.normal(0, 6, NS)
                for ev in self.events[-50:]:
                    dt = t - (ev - t0) / 1e9  # seconds since the event
                    burst += (dt >= 0) * np.exp(-np.maximum(dt, 0) / 0.01) * np.sin(2 * np.pi * 150 * dt)
                    fsr += (dt >= 0.02) * 500 * np.exp(-((dt - 0.06) / 0.025) ** 2)
                    jolt += (dt[0] >= 0) * 40 * np.exp(-max(dt[0], 0) / 0.02) * np.sin(2 * np.pi * 30 * dt[0])
                for name, amp in (("piezo1", 600), ("piezo2", 400), ("piezo3", 250)):
                    analog[:, ANALOG.index(name)] = 2048 + amp * burst + self.rng.normal(0, 8, NS)
                analog[:, ANALOG.index("fsr")] = fsr
                analog[:, ANALOG.index("pulse")] = pulse
                imu = np.concatenate([np.array([12, -981, 104 + jolt]) + self.rng.normal(0, 3, 3), self.rng.normal(0, 5, 3)])
                body = struct.pack("<HI" + "H" * (NCH * NS) + "h" * 6, frame & 0xFFFF,
                                   (boot_us + frame * 10_000) & 0xFFFFFFFF,
                                   *np.clip(analog, 0, 4095).astype(int).ravel(), *imu.astype(int))
                out += SYNC + body + struct.pack("<H", crc16(body))
            sent = due
            if out:
                yield out


class Band:
    """Reads chunks in a thread and keeps parsed samples with their arrival time."""

    def __init__(self, port=None):
        self.sim = None if port else Simulator()
        self.port = port
        self.samples = []  # tuples in COLUMNS order
        self.crc_errors = 0  # binary: frames with a bad CRC; text: lines that could not be read
        self.format, self.seq_samples = None, NS  # "binary" or "text", set when the first data arrives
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
        buf, parse = bytearray(), None
        try:
            for data in chunks:
                arrival = time.perf_counter_ns()
                buf += data
                if parse is None:  # text if a sample line is there, binary if a frame with a good CRC is
                    if TEXT_SAMPLE.search(buf):
                        parse, self.format, self.seq_samples = TextParser(), "text", TextParser.SEQ_SAMPLES
                    elif parse_frames(bytearray(buf))[0]:
                        parse, self.format = parse_frames, "binary"
                    else:
                        del buf[:-4096]
                        continue
                rows, crc_errors = parse(buf)
                self.crc_errors += crc_errors
                self.samples.extend((arrival, *row) for row in rows)
        except Exception as exc:  # e.g. cable unplugged
            self.error = str(exc)


def unwrap_us(t_us):
    """The hub clock (binary format) is a uint32 of microseconds: it wraps every ~71.6 minutes.
    The Core2 clock (text format) never wraps, so it passes through unchanged."""
    t_us = np.asarray(t_us, dtype=np.int64)
    return t_us + 2 ** 32 * np.cumsum(np.diff(t_us, prepend=t_us[0]) < -2 ** 31)


def fit_clock(t_us, arrival_ns, window_s=2.0):
    """Map band time to laptop time.

    Latency = arrival - band time. Its minimum in each ~2 s window is the
    least-delayed sample; a line through those minima gives offset and drift.
    Returns (t_ns on the laptop clock, info dict).
    """
    t_us = unwrap_us(t_us)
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
    ap = argparse.ArgumentParser(description="Read the band for a few seconds (quick check).")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--sim", action="store_true")
    src.add_argument("--port")
    ap.add_argument("--seconds", type=float, default=3)
    args = ap.parse_args()
    band = Band(args.port)
    band.start()
    time.sleep(args.seconds)
    band.stop()
    print(",".join(COLUMNS[1:]))
    for s in band.samples[-11:]:
        print(",".join("" if v is None else str(v) for v in s[1:]))
    data = np.array([s[3:3 + NCH] for s in band.samples])
    if len(data):
        print("  ".join(f"{n}:{lo}-{hi}" for n, lo, hi in zip(ANALOG, data.min(0), data.max(0))))
    print(f"{len(band.samples)} samples in {args.seconds:g} s (want {int(args.seconds * FS)}), format {band.format}, "
          f"{lost_samples([s[1] for s in band.samples], band.seq_samples)} lost, "
          f"{band.crc_errors} CRC errors / bad lines, error: {band.error}")
