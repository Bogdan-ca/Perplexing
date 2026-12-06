"""Record band signals together with keyboard and mouse events, one folder per segment.

    python ml/record.py --sim --participant P00
    python ml/record.py --port COM5 --participant P01 --only typing
"""
import argparse
import ctypes
import json
import random
import time
import tkinter as tk
from pathlib import Path

import pandas as pd
from pynput import keyboard, mouse

from band import COLUMNS, IMU, Band, fit_clock, lost_samples, unwrap_us
from bot import Bot, top_window

DATA_DIR = Path(__file__).parent / "data"
SEGMENTS = {  # name: seconds
    "rest": 60,
    "typing": 120,
    "mouse_click": 90,
    "touchpad": 90,
    "attack_bot_rest": 60,
    "attack_bot_mimic": 60,
    "attack_no_wearer": 30,
}
INSTRUCTIONS = {  # shown to the participant, in Romanian
    "rest": "Tine mana relaxata pe masa. Nu tasta si nu misca mouse-ul.",
    "typing": "Copiaza textul de mai jos in caseta, in ritmul tau normal. Nu conteaza greselile.",
    "mouse_click": "Cu mouse-ul, da click pe cercul rosu de fiecare data cand se muta.",
    "touchpad": "Cu touchpad-ul, atinge (tap) cercul rosu de fiecare data cand se muta.",
    "attack_bot_rest": "Botul tasteaza si da click singur. Tine mana nemiscata pe masa. Nu atinge nimic.",
    "attack_bot_mimic": "Botul tasteaza singur. Misca degetele in aer, aiurea, fara sa atingi tastatura sau mouse-ul.",
    "attack_no_wearer": "Scoate bratara si pune-o pe masa. Botul tasteaza singur. Nu atinge nimic.",
}
TYPING_TEXT = (
    "Un om bun munceste mult in fiecare zi. Joi mergem cu un prieten la munte, unde ninge mult iarna. "
    "Nimeni nu stie cum huruie un tren vechi prin tunel. Mama mea numara nuci, alune si muguri in gradina. "
    "Hai sa mancam ceva bun: un hamburger mic, humus si miere. Johnny, un jucator tanar, joaca hochei luni. "
    "Yvonne face yoga in fiecare joi, iar hobby-ul meu e sa numar minunile unui munte in lumina lunii."
)
EVENT_COLUMNS = ["t_ns", "kind", "key", "button", "x", "y", "injected"]


class Recorder:
    """Owns the band stream; listens to input events only while a segment runs."""

    def __init__(self, band, participant):
        self.band = band
        self.participant = participant
        self.events = []
        self._listeners = []
        self.active = False

    def start_listeners(self):
        """Start the input listeners once, before the window's event loop: on macOS a keyboard listener
        started while Tk's loop runs crashes the process (SIGTRAP). Events count only inside a segment."""
        self._listeners = [
            keyboard.Listener(on_press=self._on_key("key_down"), on_release=self._on_key("key_up")),
            mouse.Listener(on_click=self._on_click, on_move=self._on_move),
        ]
        for listener in self._listeners:  # one at a time: on macOS two listeners starting together race in pyobjc
            listener.start()
            listener.wait()

    def stop_listeners(self):
        for listener in self._listeners:
            listener.stop()

    def _add(self, kind, key="", button="", x="", y="", injected=False):
        if not self.active:
            return
        self.events.append((time.perf_counter_ns(), kind, key, button, x, y, int(injected)))
        if self.band.sim and kind in ("key_down", "click_down") and not injected:
            self.band.sim.on_event()

    def _on_key(self, kind):
        def handler(key, injected=False):
            name = getattr(key, "char", None) or getattr(key, "name", None) or f"vk{getattr(key, 'vk', '')}"
            self._add(kind, key=name, injected=injected)
        return handler

    def _on_click(self, x, y, button, pressed, injected=False):
        self._add("click_down" if pressed else "click_up", button=button.name, x=x, y=y, injected=injected)

    def _on_move(self, x, y, injected=False):
        self._add("move", x=x, y=y, injected=injected)

    def start_segment(self):
        if not self._listeners:  # live.py and the relay judge: no Tk loop, start them here
            self.start_listeners()
        self.events = []
        self.band.samples = []
        self.active = True

    def stop_segment(self, segment):
        """Stop listening, save the segment and return its meta dict."""
        self.active = False
        signals = pd.DataFrame(list(self.band.samples), columns=COLUMNS)  # copy: the band thread keeps appending
        events = pd.DataFrame(self.events, columns=EVENT_COLUMNS)

        out = DATA_DIR / self.participant / segment
        take = 1
        while out.exists():  # never overwrite a recording
            take += 1
            out = DATA_DIR / self.participant / f"{segment}_{take}"
        out.mkdir(parents=True)

        meta = {
            "participant": self.participant,
            "segment": segment,
            "source": "sim" if self.band.sim else self.band.port,
            "recorded_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "n_samples": len(signals),
            "n_events": {k: int(v) for k, v in events["kind"].value_counts().items()},
            "n_injected": int(events["injected"].sum()),
            "crc_errors": self.band.crc_errors,
            "band_error": self.band.error,
        }
        if len(signals) > 1:
            t_ns, clock = fit_clock(signals["t_us"], signals["arrival_ns"])
            signals.insert(0, "t_ns", t_ns)
            signals[IMU] = signals[IMU].ffill().bfill().astype(int)  # the hub sends the IMU once per frame
            t_us = unwrap_us(signals["t_us"])
            meta["rate_hz"] = round(float((len(signals) - 1) / ((t_us[-1] - t_us[0]) / 1e6)), 2)
            meta["dropped_samples"] = lost_samples(signals["seq"], self.band.seq_samples)
            meta.update(clock)
        signals.to_csv(out / "signals.csv", index=False)
        events.to_csv(out / "events.csv", index=False)
        (out / "meta.json").write_text(json.dumps(meta, indent=2))
        meta["folder"] = str(out)
        return meta


class App:
    """Guided protocol window: instructions, countdown, the task, then a summary per segment."""

    def __init__(self, recorder, segments, seconds):
        self.recorder = recorder
        self.segments = segments
        self.seconds = seconds
        self.index = 0
        self.bot = None
        self.points = {}  # screen coords the bot aims at
        self.root = tk.Tk()
        self.root.title(f"Perplex recording: {recorder.participant}")
        self.root.geometry("900x680+80+40")
        self.root.attributes("-topmost", True)
        self.body = tk.Frame(self.root, padx=20, pady=20)
        self.body.pack(fill="both", expand=True)
        self.show_intro()

    def clear(self):
        for widget in self.body.winfo_children():
            widget.destroy()

    def label(self, text, size=14, **kw):
        widget = tk.Label(self.body, text=text, font=("Segoe UI", size), wraplength=840, justify="left", **kw)
        widget.pack(pady=8)
        return widget

    def show_intro(self):
        self.clear()
        if self.index == len(self.segments):
            self.label("Gata. Multumim!", 24)
            tk.Button(self.body, text="Inchide", font=("Segoe UI", 14), command=self.root.destroy).pack(pady=20)
            return
        segment = self.segments[self.index]
        seconds = self.seconds or SEGMENTS[segment]
        self.label(f"{self.index + 1}/{len(self.segments)}  {segment}  ({seconds:g} s)", 20)
        self.label(INSTRUCTIONS[segment], 16)
        tk.Button(self.body, text="Start", font=("Segoe UI", 16), width=12,
                  command=lambda: self.countdown(3)).pack(pady=20)

    def countdown(self, n):
        self.clear()
        if n == 0:
            return self.start_recording()
        self.label(str(n), 72)
        self.root.after(1000, self.countdown, n - 1)

    def start_recording(self):
        segment = self.segments[self.index]
        attack = segment.startswith("attack")
        self.timer = self.label("", 28)
        self.label(INSTRUCTIONS[segment], 13)
        if segment == "typing":
            self.label(TYPING_TEXT, 13, bg="black", fg="white", padx=10, pady=10)
        if segment == "typing" or attack:
            self.text = tk.Text(self.body, height=5, font=("Segoe UI", 13), wrap="word", bg="black", fg="white", insertbackground="white")
            self.text.pack(fill="x", pady=8)
            self.text.focus_set()
        if segment in ("mouse_click", "touchpad") or attack:
            self.canvas = tk.Canvas(self.body, bg="white", height=260, highlightthickness=1)
            self.canvas.pack(fill="both", expand=True)
            self.target = self.canvas.create_oval(0, 0, 56, 56, fill="red", outline="")
            self.canvas.tag_bind(self.target, "<Button-1>", lambda e: self.move_target())
            self.root.update_idletasks()
            self.move_target()
        self.recorder.start_segment()
        if attack:
            self.points["text"] = (self.text.winfo_rootx() + self.text.winfo_width() // 2,
                                   self.text.winfo_rooty() + self.text.winfo_height() // 2)
            self.bot = Bot(self.points, top_window(self.root))  # the bot pauses while another window is in front
            self.bot.start()
        self.deadline = time.monotonic() + (self.seconds or SEGMENTS[segment])
        self.tick()

    def move_target(self):
        x = random.randint(30, max(31, self.canvas.winfo_width() - 30))
        y = random.randint(30, max(31, self.canvas.winfo_height() - 30))
        self.canvas.coords(self.target, x - 28, y - 28, x + 28, y + 28)
        self.points["target"] = (self.canvas.winfo_rootx() + x, self.canvas.winfo_rooty() + y)

    def tick(self):
        left = self.deadline - time.monotonic()
        if left <= 0:
            return self.finish()
        self.timer.config(text=f"{left:.0f} s")
        self.root.after(200, self.tick)

    def finish(self):
        if self.bot:
            self.bot.stop()
            self.bot = None
        meta = self.recorder.stop_segment(self.segments[self.index])
        print(json.dumps(meta, indent=2))
        self.clear()
        ok = (not meta["band_error"] and meta.get("dropped_samples", 1) == 0
              and abs(meta.get("rate_hz", 0) - 1000) < 10)
        self.label(f"{meta['segment']}: " + ("OK" if ok else "VERIFICA!"), 22, fg="green" if ok else "red")
        self.label(
            f"rata: {meta.get('rate_hz', 0)} Hz   pierdute: {meta.get('dropped_samples', '?')}   "
            f"erori CRC: {meta['crc_errors']}   jitter ceas: {meta.get('clock_jitter_ms', 0):.2f} ms\n"
            f"evenimente: {meta['n_events']}\ninjectate: {meta['n_injected']}\n"
            f"eroare banda: {meta['band_error']}\n{meta['folder']}", 12)
        buttons = tk.Frame(self.body)
        buttons.pack(pady=20)
        tk.Button(buttons, text="Continua", font=("Segoe UI", 14), width=12, command=self.next).pack(side="left", padx=10)
        tk.Button(buttons, text="Reia", font=("Segoe UI", 14), width=12, command=self.show_intro).pack(side="left", padx=10)

    def next(self):
        self.index += 1
        self.show_intro()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--sim", action="store_true", help="use the simulator instead of the band")
    src.add_argument("--port", help="serial port of the band, e.g. COM5")
    ap.add_argument("--participant", required=True, help="participant ID, e.g. P01 (no names)")
    ap.add_argument("--only", choices=SEGMENTS, help="record a single segment")
    ap.add_argument("--segments", help="comma-separated segments in this order, e.g. typing,mouse_click,attack_bot_rest")
    ap.add_argument("--seconds", type=float, help="override the segment length (for quick tests)")
    args = ap.parse_args()

    band = Band(args.port)
    band.start()
    time.sleep(1.0)
    if not band.samples:
        raise SystemExit(f"No samples from the band. {band.error or 'Check the port and the firmware.'}")

    recorder = Recorder(band, args.participant)
    app = App(recorder, [args.only] if args.only else args.segments.split(",") if args.segments else list(SEGMENTS), args.seconds)
    recorder.start_listeners()
    app.root.mainloop()
    recorder.stop_listeners()
    band.stop()


if __name__ == "__main__":
    main()
