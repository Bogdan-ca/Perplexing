"""Shared code for the sensor_probe serial protocol and clock alignment.

Wire format (little endian), produced by packages/firmware/tools/sensor_probe:

    0xA5 0x5A  type:u8  payload  checksum:u8

checksum = XOR of the type byte and every payload byte.

type 0x01 DATA   (24 B): counter:u32, adc[4]:u16 (mV: piezoA, flex, FSR, pulse),
                         gy521[3]:i16 (milli-g), mpu6886[3]:i16 (milli-g)
type 0x02 STATUS (16 B): counter:u32, rate_hz:u16, drops:u32, battery:u8,
                         flags:u8, max_tick_us:u16, imu_rate_hz:u16
type 0x03 MARKER  (5 B): counter:u32, marker_id:u8
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field

import numpy as np

SYNC = b"\xa5\x5a"
T_DATA, T_STATUS, T_MARKER = 0x01, 0x02, 0x03

DATA_FMT = struct.Struct("<I4H3h3h")
STATUS_FMT = struct.Struct("<IHIBBHH")
MARKER_FMT = struct.Struct("<IB")
PAYLOAD = {T_DATA: DATA_FMT, T_STATUS: STATUS_FMT, T_MARKER: MARKER_FMT}

ADC_CHANNELS = ["piezo_a_mv", "flex_mv", "fsr_mv", "pulse_mv"]  # GPIO 35, 33, 32, 36 (pulse powered from GPIO26)
DATA_COLUMNS = (
    ["counter"]
    + ADC_CHANNELS
    + ["gy_x", "gy_y", "gy_z", "imu_x", "imu_y", "imu_z"]
)
STATUS_FLAG_GY521 = 0x01
STATUS_FLAG_IMU = 0x02
STATUS_FLAG_PAUSED = 0x04


def checksum(body: bytes) -> int:
    c = 0
    for b in body:
        c ^= b
    return c


def encode(ftype: int, *values) -> bytes:
    """Build one frame. Used by the fake device and the tests."""
    body = bytes([ftype]) + PAYLOAD[ftype].pack(*values)
    return SYNC + body + bytes([checksum(body)])


@dataclass
class ParseStats:
    frames: int = 0
    bad_checksum: int = 0
    skipped_bytes: int = 0


@dataclass
class FrameParser:
    """Incremental parser. feed() bytes, get (type, values) tuples back.

    Resynchronises on the sync bytes after any corruption.
    """

    buf: bytearray = field(default_factory=bytearray)
    stats: ParseStats = field(default_factory=ParseStats)

    def feed(self, chunk: bytes) -> list[tuple[int, tuple]]:
        self.buf += chunk
        out: list[tuple[int, tuple]] = []
        buf = self.buf
        i = 0
        n = len(buf)
        while True:
            j = buf.find(SYNC, i)
            if j < 0:
                # keep a possible half sync byte at the end
                keep = 1 if n > i and buf[-1] == SYNC[0] else 0
                self.stats.skipped_bytes += n - i - keep
                i = n - keep
                break
            self.stats.skipped_bytes += j - i
            if j + 3 > n:
                i = j
                break
            ftype = buf[j + 2]
            fmt = PAYLOAD.get(ftype)
            if fmt is None:
                self.stats.skipped_bytes += 1
                i = j + 1
                continue
            end = j + 3 + fmt.size + 1
            if end > n:
                i = j
                break
            body = bytes(buf[j + 2 : end - 1])
            if checksum(body) != buf[end - 1]:
                self.stats.bad_checksum += 1
                i = j + 1
                continue
            out.append((ftype, fmt.unpack(body[1:])))
            self.stats.frames += 1
            i = end
        del buf[:i]
        return out


def clean_counters(counter, max_jump: int = 10_000) -> tuple[np.ndarray, dict]:
    """Mask out frames whose counter is implausible, and handle device resets.

    - an isolated frame that jumps more than max_jump away and back (a corrupt
      frame that passed the 8-bit checksum) is dropped;
    - a duplicate or backward step is dropped;
    - a large backward step that is not a uint32 wrap is a device reset: only
      the longest continuous segment is kept.
    Returns (keep_mask, info).
    """
    c = np.asarray(counter, dtype=np.int64)
    n = len(c)
    keep = np.ones(n, dtype=bool)
    info = {"outliers": 0, "non_increasing": 0, "resets": 0, "kept_segment": [0, n]}
    if n < 3:
        return keep, info
    M = 1 << 32
    def step(a, b):  # forward distance a -> b, wrap-aware
        return (b - a) % M
    # isolated outliers: far from both neighbours, while the neighbours agree
    for i in range(1, n - 1):
        if (step(c[i - 1], c[i]) > max_jump and step(c[i], c[i + 1]) > max_jump
                and step(c[i - 1], c[i + 1]) <= max_jump):
            keep[i] = False
            info["outliers"] += 1
    idx = np.flatnonzero(keep)
    seg_start, best = 0, (0, 0)
    prev = None
    good = []
    for k, i in enumerate(idx):
        if prev is not None:
            d = step(c[prev], c[i])
            if d == 0:  # exact duplicate counter
                keep[i] = False
                info["non_increasing"] += 1
                continue
            if d > max_jump:  # backward step (reset) or long gap: start a new segment
                info["resets"] += 1
                if len(good) - seg_start > best[1] - best[0]:
                    best = (seg_start, len(good))
                seg_start = len(good)
        good.append(i)
        prev = i
    if len(good) - seg_start > best[1] - best[0]:
        best = (seg_start, len(good))
    if info["resets"]:
        mask = np.zeros(n, dtype=bool)
        mask[np.asarray(good[best[0]:best[1]], dtype=np.int64)] = True
        keep = mask
        info["kept_segment"] = [int(good[best[0]]), int(good[best[1] - 1]) + 1]
    return keep, info


def unwrap_counter(counter: np.ndarray) -> np.ndarray:
    """uint32 counters wrap after ~49 days at 1 kHz; unwrap anyway."""
    c = np.asarray(counter, dtype=np.int64)
    d = np.diff(c)
    wraps = np.concatenate([[0], np.cumsum(d < -(1 << 31))])
    return c + wraps * (1 << 32)


@dataclass
class ClockFit:
    a: float  # ns per count
    b: float  # ns offset
    jitter_ns: float  # SD of the envelope points around the fit
    latency_p50_ns: float  # median arrival - fitted time over all points
    latency_p99_ns: float
    n_envelope: int

    def to_pc_ns(self, counter) -> np.ndarray:
        return self.a * np.asarray(counter, dtype=np.float64) + self.b

    def as_dict(self) -> dict:
        return {
            "a_ns_per_count": self.a,
            "b_ns": self.b,
            "rate_hz": 1e9 / self.a if self.a else None,
            "jitter_ms": self.jitter_ns / 1e6,
            "latency_p50_ms": self.latency_p50_ns / 1e6,
            "latency_p99_ms": self.latency_p99_ns / 1e6,
            "n_envelope": self.n_envelope,
        }


def fit_clock(counter, arrival_ns, window: int = 1000, nominal_hz: float = 1000.0) -> ClockFit:
    """Map device counter -> PC perf_counter_ns via the lower envelope.

    Arrival time = send time + latency (>= 0). The frames with the smallest
    latency sit on the lower edge of the (counter, arrival) cloud, so the
    minimum of each `window`-sample block is a good estimate of the true line.
    Two passes: a nominal-rate guess, then a refit through the block minima.
    """
    c = unwrap_counter(counter).astype(np.float64)
    t = np.asarray(arrival_ns, dtype=np.float64)
    if len(c) < 2:
        raise ValueError("need at least 2 samples")
    c0, t0 = c[0], t[0]
    x = c - c0
    y = t - t0
    a = 1e9 / nominal_hz
    for _ in range(3):
        r = y - a * x
        blocks = (x // window).astype(np.int64)
        # per-block argmin in O(n log n): sort by (block, residual), take each block's first
        order = np.lexsort((r, blocks))
        first = np.ones(len(order), dtype=bool)
        first[1:] = blocks[order][1:] != blocks[order][:-1]
        idx = order[first]
        if len(idx) >= 2:
            a, b = np.polyfit(x[idx], y[idx], 1)
        else:
            b = float(np.min(r))
    resid_env = y[idx] - (a * x[idx] + b)
    lat = y - (a * x + b)
    # the envelope must lie under every point: shift b down to the lowest point
    shift = float(np.min(lat))
    b += shift
    lat -= shift
    return ClockFit(
        a=float(a),
        b=float(b + t0 - a * c0),
        jitter_ns=float(np.std(resid_env)) if len(idx) > 2 else float("nan"),
        latency_p50_ns=float(np.median(lat)),
        latency_p99_ns=float(np.percentile(lat, 99)),
        n_envelope=int(len(idx)),
    )


KEY_CLASSES = ("letter", "digit", "space", "enter", "backspace", "modifier", "other")


def key_class(key) -> str:
    """Map a pynput key to a coarse class. The key code itself is never returned."""
    try:
        from pynput.keyboard import Key  # local import: tests run without a display
    except Exception:  # pragma: no cover
        Key = None
    ch = getattr(key, "char", None)
    if ch:
        if ch.isalpha():
            return "letter"
        if ch.isdigit():
            return "digit"
        if ch == " ":
            return "space"
        return "other"
    if Key is not None:
        if key == Key.space:
            return "space"
        if key == Key.enter:
            return "enter"
        if key == Key.backspace:
            return "backspace"
        mods = {
            "shift", "shift_l", "shift_r", "ctrl", "ctrl_l", "ctrl_r",
            "alt", "alt_l", "alt_r", "alt_gr", "cmd", "cmd_l", "cmd_r", "caps_lock",
        }
        if getattr(key, "name", None) in mods:
            return "modifier"
    return "other"
