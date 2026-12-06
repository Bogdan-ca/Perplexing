"""Record band signals together with keyboard and mouse events, one folder per segment.

    python ml/record.py --sim --participant P00
    python ml/record.py --port COM5 --participant P01 --only typing
"""
import argparse
import ctypes
import json
import math
import random
import time
import tkinter as tk
from pathlib import Path

import pandas as pd
from pynput import keyboard, mouse

from band import COLUMNS, IMU, Band, fit_clock, lost_samples, unwrap_us
from bot import Bot, top_window

DATA_DIR = Path(__file__).parent / "data"
SEGMENTS = {  # name: seconds, in protocol order (~11 min recorded, ~13-14 min with the breaks)
    "rest": 45,
    "typing": 120,
    "mouse_click": 75,
    "captcha": 60,           # one click at a time, after a pause, like a real captcha
    "drag": 45,
    "cursor_trace": 60,      # cursor only, no clicks: arm direction vs cursor direction (server check)
    "scroll": 30,
    "touchpad": 60,
    "attack_bot_rest": 45,
    "attack_bot_mimic": 45,
    "attack_bot_mouse": 45,  # bot clicks, the wearer fakes mouse moves in the air: the hard case
    "attack_no_wearer": 30,  # last: the band comes off
}
INSTRUCTIONS = {  # shown to the participant, in Romanian
    "rest": "Tine mana relaxata pe masa. Nu tasta si nu misca mouse-ul.",
    "typing": "Copiaza textul de mai jos in caseta, in ritmul tau normal. Nu conteaza greselile.",
    "mouse_click": "Cu mouse-ul, da click pe cercul rosu de fiecare data cand se muta.",
    "touchpad": "Cu touchpad-ul, atinge (tap) cercul rosu de fiecare data cand se muta.",
    "captcha": "Cu mouse-ul: cand apare butonul verde, da click pe el. Asteapta urmatorul, nu te grabi.",
    "drag": "Cu mouse-ul: trage cercul rosu (tii apasat) in patratul albastru, apoi da drumul.",
    "cursor_trace": "Cu mouse-ul: tine cursorul pe cercul care se misca. Nu da click.",
    "scroll": "Cu rotita mouse-ului: deruleaza textul in sus si in jos, in ritmul tau.",
    "attack_bot_mouse": "Botul da click singur. Tine mana deasupra mouse-ului, fara sa-l atingi, si misca-o ca si cum ai muta mouse-ul.",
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
            mouse.Listener(on_click=self._on_click, on_move=self._on_move, on_scroll=self._on_scroll),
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

    def _on_scroll(self, x, y, dx, dy, injected=False):
        self._add("scroll", key=f"{dx},{dy}", x=x, y=y, injected=injected)  # key = wheel steps dx,dy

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
        if segment == "scroll":
            box = tk.Text(self.body, height=14, font=("Segoe UI", 13), wrap="word", bg="black", fg="white")
            box.insert("1.0", "\n\n".join([TYPING_TEXT] * 12))
            box.config(state="disabled")
            box.pack(fill="both", expand=True, pady=8)
        if segment in ("mouse_click", "touchpad", "captcha", "drag", "cursor_trace") or attack:
            self.canvas = tk.Canvas(self.body, bg="white", height=260, highlightthickness=1)
            self.canvas.pack(fill="both", expand=True)
            self.root.update_idletasks()
            if segment == "captcha":
                self.target = self.canvas.create_rectangle(0, 0, 150, 44, fill="green", outline="")
                self.canvas.tag_bind(self.target, "<Button-1>", lambda e: self.captcha_hide())
                self.move_target(150, 44)
            elif segment == "drag":
                self.goal = self.canvas.create_rectangle(0, 0, 90, 90, fill="", outline="blue", width=4)
                self.target = self.canvas.create_oval(0, 0, 56, 56, fill="red", outline="")
                self.canvas.tag_bind(self.target, "<B1-Motion>", self.drag_move)
                self.canvas.tag_bind(self.target, "<ButtonRelease-1>", self.drag_drop)
                self.drag_reset()
            elif segment == "cursor_trace":
                self.target = self.canvas.create_oval(0, 0, 40, 40, fill="red", outline="")
                self.trace_t0 = time.monotonic()
                self.trace_phase = [random.uniform(0, 6.3) for _ in range(4)]
                self.root.after(20, self.trace_step)  # after start_segment below
            else:
                self.target = self.canvas.create_oval(0, 0, 56, 56, fill="red", outline="")
                self.canvas.tag_bind(self.target, "<Button-1>", lambda e: self.move_target())
                self.move_target()
        self.recorder.start_segment()
        if attack:
            self.points["text"] = (self.text.winfo_rootx() + self.text.winfo_width() // 2,
                                   self.text.winfo_rooty() + self.text.winfo_height() // 2)
            self.bot = Bot(self.points, top_window(self.root))  # the bot pauses while another window is in front
            self.bot.start()
        self.deadline = time.monotonic() + (self.seconds or SEGMENTS[segment])
        self.tick()

    def move_target(self, w=56, h=56):
        x = random.randint(w // 2 + 2, max(w // 2 + 3, self.canvas.winfo_width() - w // 2 - 2))
        y = random.randint(h // 2 + 2, max(h // 2 + 3, self.canvas.winfo_height() - h // 2 - 2))
        self.canvas.coords(self.target, x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        self.points["target"] = (self.canvas.winfo_rootx() + x, self.canvas.winfo_rooty() + y)

    def captcha_hide(self):
        """Hide the button and show it again somewhere else after a pause, so each click comes after a move."""
        self.canvas.itemconfigure(self.target, state="hidden")
        self.root.after(random.randint(800, 2500), self.captcha_show)

    def captcha_show(self):
        if self.recorder.active:
            self.move_target(150, 44)
            self.canvas.itemconfigure(self.target, state="normal")

    def drag_reset(self):
        """Ball and goal at random spots at least 200 px apart."""
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        while True:
            bx, by = random.randint(40, w - 40), random.randint(40, h - 40)
            gx, gy = random.randint(55, w - 55), random.randint(55, h - 55)
            if (bx - gx) ** 2 + (by - gy) ** 2 > 200 ** 2:
                break
        self.canvas.coords(self.target, bx - 28, by - 28, bx + 28, by + 28)
        self.canvas.coords(self.goal, gx - 45, gy - 45, gx + 45, gy + 45)

    def drag_move(self, e):
        self.canvas.coords(self.target, e.x - 28, e.y - 28, e.x + 28, e.y + 28)

    def drag_drop(self, e):
        gx0, gy0, gx1, gy1 = self.canvas.coords(self.goal)
        if gx0 <= e.x <= gx1 and gy0 <= e.y <= gy1:
            self.drag_reset()

    def trace_step(self):
        """Smooth, changing path (sum of slow sines) the cursor has to follow, 50 frames/s."""
        if not self.recorder.active or not self.canvas.winfo_exists():
            return
        t, (a, b, c, d) = time.monotonic() - self.trace_t0, self.trace_phase
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        u = 0.5 + 0.3 * math.sin(0.9 * t + a) + 0.15 * math.sin(2.3 * t + b)
        v = 0.5 + 0.3 * math.sin(0.7 * t + c) + 0.15 * math.sin(1.9 * t + d)
        x, y = 25 + u * (w - 50), 25 + v * (h - 50)
        self.canvas.coords(self.target, x - 20, y - 20, x + 20, y + 20)
        self.root.after(20, self.trace_step)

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
