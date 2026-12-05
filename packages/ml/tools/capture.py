"""Record sensor_probe frames plus mouse/keyboard events on the same PC clock.

  python capture.py --port COM11 --subject s1 --exp E3 --out data/sensor_tests/2026-12-05/
  python capture.py --port socket://127.0.0.1:7777 --exp T0 --no-input --duration 10   (fake device)

Stops after --duration seconds, or on Ctrl+C. Writes, without overwriting
anything (a _2, _3 ... suffix is added instead):
  <exp>_sensors.parquet (or .csv if pyarrow is missing)
  <exp>_events.csv
  <exp>_meta.json

Privacy: key codes and typed text are never stored. A key event keeps only
its time, down/up, a coarse class (letter, digit, space, ...) and whether it
is an auto-repeat.
"""
from __future__ import annotations

import argparse
import json
import re
import signal
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from myoframes import (
    DATA_COLUMNS, T_DATA, T_MARKER, T_STATUS, FrameParser, clean_counters, fit_clock,
    key_class, unwrap_counter,
)

EVENT_COLUMNS = ["t_ns", "kind", "button", "key_class", "repeat", "dx", "dy", "counter", "marker_id"]
MOVE_MIN_INTERVAL_NS = 5_000_000  # 200 Hz
BEEP_ON_CLICK = False  # --beep: audible confirmation that a click was recorded


def guide_schedule(name: str, seed: int = 0, n_clicks: int = 15) -> list[tuple[float, str, str]]:
    """Spoken cues: (seconds from start, label stored in events.csv, text spoken).

    The label goes into events.csv as kind="cue" (label in the `button` column),
    so the analysis knows what the wearer was told to do and when.
    """
    import random
    rnd = random.Random(seed)
    out: list[tuple[float, str, str]] = [(0.0, "settle", "Stai nemișcat. Începem.")]
    t = 5.0
    if name in ("basic", "rest"):
        out.append((t, "rest", "Repaus. Brațul relaxat."))
        t += 20.0
    if name in ("basic", "fist"):
        for i in range(10):
            out.append((t, "fist", "Strânge"))
            out.append((t + 2.0, "relax", "Relaxează"))
            t += 4.0
    if name == "tap":  # wiring check: light finger taps on the sensor
        out.append((t, "rest", "Nu atinge nimic."))
        t += 6.0
        for i in range(5):
            out.append((t, "tap", "Atinge"))
            t += 3.0
        out.append((t, "rest", "Apasă ușor și ține."))
        t += 4.0
        out.append((t, "relax", "Ia degetul."))
        t += 4.0
    if name == "move":  # E5: does the arm motion match the cursor? (captcha-like)
        for label, text, dur in (
            ("still", "Mâna pe mouse, nemișcată.", 8.0),
            ("circles", "Cercuri mari cu mouse-ul.", 20.0),
            ("still", "Stop. Nemișcat.", 5.0),
            ("lines", "Linii stânga dreapta.", 20.0),
            ("still", "Stop. Nemișcat.", 5.0),
        ):
            out.append((t, label, text))
            t += dur
        for i in range(10):
            out.append((t, "drag", "Trage"))
            t += rnd.uniform(3.0, 4.0)
        out.append((t, "still", "Stop. Nemișcat."))
        t += 6.0
    if name in ("basic", "click"):
        out.append((t, "mouse", "Pune mâna pe mouse. Nu apăsa încă."))
        t += 6.0
        for i in range(n_clicks):
            out.append((t, "click", "Click"))
            t += rnd.uniform(2.5, 3.5)
    out.append((t, "done", "Gata. Mulțumesc."))
    return out


def run_guide(rec: "Recorder", schedule, t0: float, stop: threading.Event) -> None:
    """Speak each cue at its time (macOS `say`; elsewhere print only) and log it."""
    import shutil
    import subprocess
    say = shutil.which("say")
    for at, label, text in schedule:
        while not stop.is_set() and time.perf_counter() - t0 < at:
            time.sleep(0.002)
        if stop.is_set():
            return
        t_ns = time.perf_counter_ns()
        with rec.lock:
            rec.events.append((t_ns, "cue", label, "", False, 0, 0, -1, -1))
            rec.last_event = f"cue {label}"
        print(f"\n>>> {text.upper()}", flush=True)
        if say:
            subprocess.Popen([say, "-v", "Ioana", "-r", "190", text],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def reserve_stem(out: Path, exp: str) -> str:
    """Pick the first free stem in exp, exp_2, exp_3 ... and reserve it at once.

    Case-insensitive (macOS and Windows file systems are), and the reservation
    is an exclusive create of <stem>_meta.json, so two captures started with
    the same --exp cannot pick the same stem.
    """
    exp = re.sub(r"[^A-Za-z0-9_-]", "_", exp) or "exp"
    out.mkdir(parents=True, exist_ok=True)
    k = 1
    while True:
        stem = exp if k == 1 else f"{exp}_{k}"
        k += 1
        taken = {p.name.lower() for p in out.iterdir()}
        if any(n.startswith(stem.lower() + "_") for n in taken):
            continue
        try:
            with open(out / f"{stem}_meta.json", "x") as f:
                f.write("{}")
            return stem
        except FileExistsError:
            continue


@dataclass
class Recorder:
    """Thread-safe store for frames and input events. No I/O in here."""

    rows: list = field(default_factory=list)  # (arrival_ns, *data values)
    events: list = field(default_factory=list)
    statuses: list = field(default_factory=list)
    lock: threading.Lock = field(default_factory=threading.Lock)
    parser: FrameParser = field(default_factory=FrameParser)
    _pressed: dict = field(default_factory=dict, repr=False)  # key id -> t_ns; memory only
    _last_move_ns: int = 0
    _last_xy: tuple | None = None
    _resets: "collections.deque" = field(default_factory=lambda: __import__("collections").deque(), repr=False)
    _last_warn: int = 0
    _acc: list = field(default_factory=lambda: [0, 0])
    last_event: str = "-"
    counter_issues: dict = field(default_factory=dict)

    # serial side -------------------------------------------------------
    def on_bytes(self, chunk: bytes, arrival_ns: int) -> None:
        frames = self.parser.feed(chunk)
        with self.lock:
            for ftype, v in frames:
                if ftype == T_DATA:
                    self.rows.append((arrival_ns, *v))
                elif ftype == T_STATUS:
                    self.statuses.append((arrival_ns, *v))
                elif ftype == T_MARKER:
                    self.events.append((arrival_ns, "marker", "", "", False, 0, 0, v[0], v[1]))
                    self.last_event = f"marker {v[1]}"
                    if v[1] == 200:  # firmware piezo reset; dozens per second = piezo unplugged
                        self._resets.append(arrival_ns)
                        while self._resets and arrival_ns - self._resets[0] > 1_000_000_000:
                            self._resets.popleft()
                        if len(self._resets) >= 20 and arrival_ns - self._last_warn > 3_000_000_000:
                            self._last_warn = arrival_ns
                            print("\n!!! PIEZO DECONECTAT (verifica firele 26 / G)", flush=True)
                            if BEEP_ON_CLICK:
                                import subprocess
                                subprocess.Popen(["afplay", "/System/Library/Sounds/Basso.aiff"],
                                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # input side --------------------------------------------------------
    def _add(self, t, kind, button="", kclass="", repeat=False, dx=0, dy=0):
        with self.lock:
            self.events.append((t, kind, button, kclass, repeat, dx, dy, -1, -1))
            self.last_event = f"{kind} {button or kclass}".strip()

    def on_click(self, x, y, button, pressed, t=None):
        t = t or time.perf_counter_ns()
        self._add(t, "mouse_down" if pressed else "mouse_up", button=getattr(button, "name", str(button)))
        if pressed and BEEP_ON_CLICK:
            import subprocess
            subprocess.Popen(["afplay", "/System/Library/Sounds/Tink.aiff"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def on_move(self, x, y, t=None):
        t = t or time.perf_counter_ns()
        if self._last_xy is not None:
            self._acc[0] += x - self._last_xy[0]
            self._acc[1] += y - self._last_xy[1]
        self._last_xy = (x, y)
        if t - self._last_move_ns >= MOVE_MIN_INTERVAL_NS:
            dx, dy = self._acc
            self._acc = [0, 0]
            self._last_move_ns = t
            with self.lock:
                self.events.append((t, "move", "", "", False, dx, dy, -1, -1))

    def on_scroll(self, x, y, dx, dy, t=None):
        self._add(t or time.perf_counter_ns(), "scroll", dx=dx, dy=dy)

    @staticmethod
    def _key_id(key):
        """Physical key id for repeat detection (vk code, not the shifted char)."""
        vk = getattr(key, "vk", None)
        if vk is None:
            vk = getattr(getattr(key, "value", None), "vk", None)
        return vk if vk is not None else key

    def on_press(self, key, t=None):
        t = t or time.perf_counter_ns()
        kid = self._key_id(key)
        last = self._pressed.get(kid)
        repeat = last is not None and t - last < 2_000_000_000  # stale entries expire
        self._pressed[kid] = t
        self._add(t, "key_down", kclass=key_class(key), repeat=repeat)

    def on_release(self, key, t=None):
        t = t or time.perf_counter_ns()
        self._pressed.pop(self._key_id(key), None)
        self._add(t, "key_up", kclass=key_class(key))

    # results -----------------------------------------------------------
    def sensors_frame(self) -> pd.DataFrame:
        with self.lock:
            rows = list(self.rows)
        df = pd.DataFrame(rows, columns=["arrival_ns"] + DATA_COLUMNS)
        if len(df):
            keep, self.counter_issues = clean_counters(df["counter"].to_numpy())
            df = df[keep].reset_index(drop=True)
            df["counter"] = unwrap_counter(df["counter"].to_numpy())
        return df

    def events_frame(self) -> pd.DataFrame:
        with self.lock:
            ev = list(self.events)
        return pd.DataFrame(ev, columns=EVENT_COLUMNS)


def summarize(df: pd.DataFrame, statuses: list, parser_stats) -> dict:
    """Rate, drops and clock fit for one recording."""
    out: dict = {"samples": int(len(df))}
    if len(df) < 2:
        return out
    c = df["counter"].to_numpy()
    span = int(c[-1] - c[0]) + 1
    gaps = span - len(np.unique(c))
    fit = fit_clock(c, df["arrival_ns"].to_numpy())
    dur_s = (c[-1] - c[0]) * fit.a / 1e9
    out.update(
        counter_span=span,
        pc_missing_samples=int(gaps),
        pc_drop_pct=100.0 * gaps / span,
        achieved_rate_hz=(len(df) - 1) / dur_s if dur_s > 0 else None,
        duration_s=dur_s,
        clock_fit=fit.as_dict(),
        parse=vars(parser_stats).copy(),
    )
    if statuses:
        last = statuses[-1]
        # (arrival, counter, rate_hz, drops, battery, flags, max_tick_us, imu_rate_hz)
        out["device"] = {
            "rate_hz_last": last[2],
            "drops_total": last[3],
            "battery_pct": last[4],
            "flags": last[5],
            "max_tick_us": max(s[6] for s in statuses),
            "imu_rate_hz_last": last[7],
        }
    return out


def write_outputs(rec: Recorder, out: Path, stem: str, meta: dict) -> dict:
    """Write raw data first (exclusive create, never replaces a file), then meta."""
    out.mkdir(parents=True, exist_ok=True)
    df = rec.sensors_frame()
    ev = rec.events_frame()
    paths = {}
    try:
        import pyarrow  # noqa: F401
        p = out / f"{stem}_sensors.parquet"
        with open(p, "xb") as f:
            df.to_parquet(f, index=False)
    except ImportError:
        p = out / f"{stem}_sensors.csv"
        with open(p, "x", newline="") as f:
            df.to_csv(f, index=False)
    paths["sensors"] = p.name
    meta = {**meta, "files": paths, "counter_issues": rec.counter_issues}
    try:
        summary = summarize(df, rec.statuses, rec.parser.stats)
    except Exception as e:  # keep the raw data even if the fit fails
        summary = {"summary_error": repr(e), "samples": int(len(df))}
    if "clock_fit" in summary:
        cf = summary["clock_fit"]
        is_marker = ev["kind"] == "marker"
        ev.loc[is_marker, "t_ns"] = (
            cf["a_ns_per_count"] * ev.loc[is_marker, "counter"].astype("float64") + cf["b_ns"]
        ).round().astype("int64")
    ev = ev.sort_values("t_ns", kind="stable")
    p = out / f"{stem}_events.csv"
    with open(p, "x", newline="") as f:
        ev.to_csv(f, index=False)
    paths["events"] = p.name
    meta = {**meta, **summary, "files": paths}
    # the meta file was reserved (created empty) by reserve_stem, so replacing it is ours
    (out / f"{stem}_meta.json").write_text(json.dumps(meta, indent=2, default=str))
    return meta


def start_input_listeners(rec: Recorder):
    from pynput import keyboard, mouse

    ml = mouse.Listener(on_click=rec.on_click, on_move=rec.on_move, on_scroll=rec.on_scroll)
    kl = keyboard.Listener(on_press=rec.on_press, on_release=rec.on_release)
    ml.start()
    kl.start()
    ml.wait()
    kl.wait()
    trusted = all(getattr(li, "IS_TRUSTED", True) for li in (ml, kl))
    if not trusted:
        print("WARNING: input hooks not trusted (macOS: allow Input Monitoring / "
              "Accessibility for this terminal). Mouse/keyboard events will be missing.")
    return [ml, kl], trusted


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", required=True, help="COMx, /dev/cu.*, or socket://host:port")
    ap.add_argument("--baud", type=int, default=921600)
    ap.add_argument("--subject", default="unknown")
    ap.add_argument("--exp", required=True, help="experiment id, e.g. E3")
    ap.add_argument("--out", default=f"data/sensor_tests/{time.strftime('%Y-%m-%d')}")
    ap.add_argument("--placement", default="")
    ap.add_argument("--tension", default="", choices=["", "loose", "medium", "tight"])
    ap.add_argument("--gain", default="11")
    ap.add_argument("--notes", default="")
    ap.add_argument("--duration", type=float, default=0, help="seconds; 0 = until Ctrl+C")
    ap.add_argument("--no-input", action="store_true", help="do not hook mouse/keyboard")
    ap.add_argument("--clicks", type=int, default=15, help="number of Click cues in the guide")
    ap.add_argument("--beep", action="store_true", help="play a short sound for every recorded click")
    ap.add_argument("--guide", default="", choices=["", "basic", "rest", "fist", "click", "move", "tap"],
                    help="speak timed instructions (rest / fist / click) and log them as cues")
    args = ap.parse_args()

    import serial

    out = Path(args.out)
    stem = reserve_stem(out, args.exp)
    rec = Recorder()
    ser = serial.serial_for_url(args.port, baudrate=args.baud, timeout=0.02)
    ser.reset_input_buffer()
    global BEEP_ON_CLICK
    BEEP_ON_CLICK = args.beep
    listeners, trusted = ([], False) if args.no_input else start_input_listeners(rec)
    stop = threading.Event()

    def reader():
        while not stop.is_set():
            chunk = ser.read(max(1, ser.in_waiting or 1) if hasattr(ser, "in_waiting") else 4096)
            if chunk:
                rec.on_bytes(chunk, time.perf_counter_ns())

    th = threading.Thread(target=reader, daemon=True)
    th.start()
    t_start = time.time()
    if args.guide:
        sched = guide_schedule(args.guide, n_clicks=args.clicks)
        if not args.duration:
            args.duration = sched[-1][0] + 3
        threading.Thread(target=run_guide, args=(rec, sched, time.perf_counter(), stop), daemon=True).start()
    print(f"recording {stem} -> {out}  (Ctrl+C to stop)")
    last_n, last_counter = 0, None
    try:
        while True:
            time.sleep(1.0)
            with rec.lock:
                n = len(rec.rows)
                cur = rec.rows[-1][1] if rec.rows else None
                st = rec.statuses[-1] if rec.statuses else None
                le = rec.last_event
            rate = n - last_n
            missing = (cur - last_counter) - rate if (cur is not None and last_counter is not None) else 0
            last_n, last_counter = n, cur
            dev = f" dev_rate={st[2]} dev_drops={st[3]} bat={st[4]}%" if st else ""
            print(
                f"\r{time.time() - t_start:6.1f}s rate={rate:5d}/s gap={max(missing, 0):3d}{dev}"
                f" bad={rec.parser.stats.bad_checksum} last={le:<16}",
                end="",
                flush=True,
            )
            if args.duration and time.time() - t_start >= args.duration:
                break
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        th.join(timeout=1)
        for li in listeners:
            li.stop()
        ser.close()
    print("\nsaving, please wait...")
    signal.signal(signal.SIGINT, signal.SIG_IGN)  # a second Ctrl+C must not lose the data
    meta = {
        "exp": args.exp,
        "stem": stem,
        "subject": args.subject,
        "placement": args.placement,
        "strap_tension": args.tension,
        "gain": args.gain,
        "notes": args.notes,
        "port": args.port,
        "input_hooks": not args.no_input,
        "input_hooks_trusted": trusted,
        "guide": args.guide,
        "guide_clicks": args.clicks,
        "started_unix": t_start,
        "host": sys.platform,
    }
    meta = write_outputs(rec, out, stem, meta)
    cf = meta.get("clock_fit", {})
    ok = bool(meta.get("achieved_rate_hz")) and abs(meta["achieved_rate_hz"] - 1000) < 20 and meta.get("pc_drop_pct", 100) < 0.1
    print(
        f"{'OK' if ok else 'CHECK'}: {meta['samples']} samples, rate={meta.get('achieved_rate_hz') or 0:.1f} Hz, "
        f"drops={meta['pc_drop_pct'] if meta.get('pc_drop_pct') is not None else float('nan'):.3f}%, clock jitter={cf.get('jitter_ms', float('nan')):.2f} ms, "
        f"latency p50={cf.get('latency_p50_ms', float('nan')):.2f} ms, events={sum(1 for _ in rec.events)}"
    )


if __name__ == "__main__":
    main()
