"""Live scope of all channels with click/key markers, for placement tuning.

  python live_plot.py --port COM11
  python live_plot.py --port socket://127.0.0.1:7777 --no-input   (fake device)

Shows the last --seconds of: piezo A, flex, FSR, pulse, and the Core2 IMU
(band-passed vibration magnitude). Vertical lines: black = mouse down,
blue = key down, green = screen marker. Nothing is saved; use capture.py
to record. Close the window to stop.
"""
from __future__ import annotations

import argparse
import threading
import time
from collections import deque

import numpy as np

from myoframes import ADC_CHANNELS, T_DATA, T_MARKER, FrameParser


class Live:
    def __init__(self, seconds: float):
        n = int(seconds * 1000)
        self.counter = deque(maxlen=n)
        self.cols = {c: deque(maxlen=n) for c in ADC_CHANNELS + ["imu"]}
        self.arrival = deque(maxlen=n)
        self.marks = deque(maxlen=200)  # (pc_ns, kind)
        self.lock = threading.Lock()
        self.parser = FrameParser()

    def on_bytes(self, chunk: bytes, t_ns: int) -> None:
        for ftype, v in self.parser.feed(chunk):
            with self.lock:
                if ftype == T_DATA:
                    self.counter.append(v[0])
                    self.arrival.append(t_ns)
                    for c, x in zip(ADC_CHANNELS, v[1:5]):
                        self.cols[c].append(x)
                    self.cols["imu"].append(float(np.sqrt(v[8] ** 2 + v[9] ** 2 + v[10] ** 2)))
                elif ftype == T_MARKER:
                    self.marks.append((t_ns, "marker"))

    def mark(self, kind: str) -> None:
        with self.lock:
            self.marks.append((time.perf_counter_ns(), kind))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", required=True)
    ap.add_argument("--baud", type=int, default=921600)
    ap.add_argument("--seconds", type=float, default=5)
    ap.add_argument("--no-input", action="store_true")
    args = ap.parse_args()

    import matplotlib.pyplot as plt
    import serial
    from matplotlib.animation import FuncAnimation
    from scipy import signal

    live = Live(args.seconds)
    ser = serial.serial_for_url(args.port, baudrate=args.baud, timeout=0.02)
    stop = threading.Event()

    def reader():
        while not stop.is_set():
            try:
                chunk = ser.read(4096)
            except (serial.SerialException, OSError):
                if stop.is_set():
                    return  # port closed on exit
                raise
            if chunk:
                live.on_bytes(chunk, time.perf_counter_ns())

    threading.Thread(target=reader, daemon=True).start()
    listeners = []
    if not args.no_input:
        from pynput import keyboard, mouse
        listeners = [
            mouse.Listener(on_click=lambda x, y, b, p: p and live.mark("click")),
            keyboard.Listener(on_press=lambda k: live.mark("key")),  # the key itself is ignored
        ]
        for li in listeners:
            li.start()

    names = ["piezo A (mV)", "flex (mV)", "FSR (mV)", "pulse (mV)", "IMU vib (mg)"]
    fig, axs = plt.subplots(len(names), 1, figsize=(11, 8), sharex=True)
    lines = [ax.plot([], [], lw=0.7)[0] for ax in axs]
    for ax, n in zip(axs, names):
        ax.set_ylabel(n, fontsize=8)
    axs[-1].set_xlabel("seconds (0 = now)")
    title = fig.suptitle("")
    vl: list = []
    hp = signal.butter(2, 5, btype="highpass", fs=1000, output="sos")

    def update(_):
        with live.lock:
            if len(live.counter) < 50:
                return lines
            c = np.array(live.counter, dtype=np.float64)
            data = [np.array(live.cols[k], dtype=np.float64) for k in ADC_CHANNELS + ["imu"]]
            arr = np.array(live.arrival, dtype=np.float64)
            marks = list(live.marks)
        t = (c - c[-1]) / 1000.0
        data[-1] = np.abs(signal.sosfilt(hp, data[-1] - data[-1][0]))
        for ln, ax, y in zip(lines, axs, data):
            ln.set_data(t, y)
            ax.set_xlim(t[0], 0)
            lo, hi = np.percentile(y, [0.5, 99.5])
            pad = max(1.0, (hi - lo) * 0.1)
            ax.set_ylim(lo - pad, hi + pad)
        for v in vl:
            v.remove()
        vl.clear()
        now_ns = arr[-1]
        for t_ns, kind in marks:
            x = (t_ns - now_ns) / 1e9
            if x >= t[0]:
                col = {"click": "k", "key": "tab:blue", "marker": "tab:green"}[kind]
                vl.extend(ax.axvline(x, color=col, lw=0.8, alpha=0.7) for ax in axs)
        title.set_text(f"{len(c)} samples, bad frames {live.parser.stats.bad_checksum}")
        return lines

    anim = FuncAnimation(fig, update, interval=100, cache_frame_data=False)  # noqa: F841
    try:
        plt.show()
    finally:
        stop.set()
        for li in listeners:
            li.stop()
        ser.close()


if __name__ == "__main__":
    main()
