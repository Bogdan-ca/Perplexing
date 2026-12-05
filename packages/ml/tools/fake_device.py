"""Simulated sensor_probe device, for testing the PC tools without hardware.

Serves the binary stream on a TCP port; point the tools at it with
--port socket://127.0.0.1:7777

  python fake_device.py --port 7777 --seconds 30

The signal is synthetic: piezo noise with muscle bursts every ~2 s, a
70 bpm pulse, an FSR that rises with each burst. Chunks are sent with random
USB-like latency so the clock fit has something real to do.
"""
from __future__ import annotations

import argparse
import random
import socket
import time

import numpy as np

from myoframes import T_DATA, T_MARKER, T_STATUS, encode


def synth(n0: int, n: int, fs: float, rng: np.random.Generator, bursts: set[int]):
    t = (np.arange(n0, n0 + n)) / fs
    env = np.zeros(n)
    for k in range(n):
        idx = n0 + k
        for b in bursts:
            d = idx - b
            if 0 <= d < 300:
                env[k] += np.sin(np.pi * d / 300) ** 2
    piezo_a = 1650 + rng.normal(0, 4, n) + env * rng.normal(0, 60, n)
    piezo_b = 1650 + rng.normal(0, 4, n) + 0.5 * env * rng.normal(0, 60, n)
    fsr = 800 + 400 * env + rng.normal(0, 3, n)
    pulse = 1600 + 300 * np.maximum(0, np.sin(2 * np.pi * 70 / 60 * t)) ** 3 + rng.normal(0, 5, n)
    imu = rng.normal(0, 3, (n, 3)) + np.array([0, 0, 1000]) + env[:, None] * rng.normal(0, 20, (n, 3))
    return piezo_a, piezo_b, fsr, pulse, imu


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=7777)
    ap.add_argument("--seconds", type=float, default=30)
    ap.add_argument("--fs", type=float, default=1000)
    ap.add_argument("--drop-every", type=int, default=0, help="skip one counter every N samples")
    args = ap.parse_args()

    rng = np.random.default_rng(1)
    srv = socket.create_server(("127.0.0.1", args.port))
    print(f"fake device on socket://127.0.0.1:{args.port}, waiting for a client")
    conn, _ = srv.accept()
    conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

    fs = args.fs
    total = int(args.seconds * fs)
    bursts = set(range(1500, total, 2000))
    counter = 0
    sent = 0
    start = time.perf_counter()
    chunk = 20  # samples per write (~USB packet cadence)
    try:
        while counter < total:
            pa, pb, fsr, pulse, imu = synth(counter, chunk, fs, rng, bursts)
            out = bytearray()
            for k in range(chunk):
                c = counter + k
                if args.drop_every and c % args.drop_every == 0:
                    continue
                vals = [int(np.clip(v, 0, 3300)) for v in (pa[k], pb[k], fsr[k], pulse[k])]
                out += encode(T_DATA, c, *vals, 0, 0, 0, *(int(x) for x in imu[k]))
                if c in bursts and (c // 2000) % 3 == 0:
                    out += encode(T_MARKER, c, 1)
                if c % int(fs) == 0 and c:
                    out += encode(T_STATUS, c, int(fs), 0, 87, 0x02, 410, int(fs))
                sent += 1
            counter += chunk
            due = start + counter / fs + random.expovariate(1 / 0.002)
            sleep = due - time.perf_counter()
            if sleep > 0:
                time.sleep(sleep)
            conn.sendall(out)
    except (BrokenPipeError, ConnectionResetError):
        pass
    finally:
        conn.close()
        srv.close()
    print(f"sent {sent} samples")


if __name__ == "__main__":
    main()
