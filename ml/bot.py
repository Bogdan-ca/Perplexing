"""Attack bot: types and clicks with human-like timing, only inside the protocol window."""
import ctypes
import os
import random
import sys
import threading
import time

import pyautogui

pyautogui.PAUSE = 0  # we do our own timing; FAILSAFE stays on (mouse to a screen corner aborts)
WINDOWS = sys.platform == "win32"


def top_window(tk_root):
    """Handle the bot compares with the window in front: the top-level HWND on Windows, our pid elsewhere."""
    return ctypes.windll.user32.GetAncestor(tk_root.winfo_id(), 2) if WINDOWS else os.getpid()


def in_front(handle):
    if WINDOWS:
        return ctypes.windll.user32.GetForegroundWindow() == handle
    from AppKit import NSWorkspace  # macOS: our process is the frontmost app
    return NSWorkspace.sharedWorkspace().frontmostApplication().processIdentifier() == handle

WORDS = ("un om bun muncim mult in munti joi luni nimeni nu stie cum humus lumina "
         "minune hai mancam ceva bun jucam hochei numar nuci alune yoga hobby").split()


class Bot(threading.Thread):
    """points: dict with screen coords for "text" and "target", kept up to date by the window.
    hwnd: top-level window handle; the bot does nothing while another window is in front."""

    def __init__(self, points, hwnd):
        super().__init__(daemon=True)
        self.points = points
        self.hwnd = hwnd
        self.stop_event = threading.Event()

    def stop(self):
        self.stop_event.set()
        self.join(timeout=3)

    def _wait(self, lo, hi):
        """Sleep a random time; False when the bot must stop or our window lost focus."""
        self.stop_event.wait(random.uniform(lo, hi))
        return not self.stop_event.is_set() and in_front(self.hwnd)

    def _move(self, x, y):
        """Curved path (quadratic Bezier) with slow start and end, like a hand."""
        x0, y0 = pyautogui.position()
        width, height = pyautogui.size()
        cx = (x0 + x) / 2 + random.uniform(-0.3, 0.3) * (y - y0) + random.uniform(-40, 40)
        cy = (y0 + y) / 2 + random.uniform(-0.3, 0.3) * (x0 - x) + random.uniform(-40, 40)
        steps = int(random.uniform(0.35, 0.9) / 0.008)
        for i in range(1, steps + 1):
            u = i / steps
            u = u * u * (3 - 2 * u)  # ease in and out
            px = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u ** 2 * x
            py = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u ** 2 * y
            if WINDOWS:  # mouse_event (not SetCursorPos) so the move reaches input hooks, flagged as injected
                ctypes.windll.user32.mouse_event(0x8001, int((px + random.uniform(-1, 1)) * 65535 / (width - 1)),
                                                 int((py + random.uniform(-1, 1)) * 65535 / (height - 1)), 0, 0)
            else:  # macOS: a posted mouse-moved event, seen by the input listener
                pyautogui.moveTo(px + random.uniform(-1, 1), py + random.uniform(-1, 1), _pause=False)
            time.sleep(0.008)

    def _click(self, name):
        x, y = self.points[name]
        self._move(x + random.uniform(-8, 8), y + random.uniform(-8, 8))
        if not self._wait(0.05, 0.2):
            return False
        pyautogui.mouseDown()
        time.sleep(random.uniform(0.06, 0.12))
        pyautogui.mouseUp()
        return True

    def _type(self, text):
        for ch in text:  # letters and spaces only
            if not self._wait(0.08, 0.3 if ch != " " else 0.6):
                return False
            pyautogui.keyDown(ch)
            time.sleep(random.uniform(0.05, 0.11))
            pyautogui.keyUp(ch)
        return True

    def run(self):
        try:
            while not self.stop_event.is_set():
                if not self._wait(0.3, 0.8) or not self._click("text"):
                    continue
                self._type(" ".join(random.choices(WORDS, k=random.randint(3, 7))) + " ")
                for _ in range(random.randint(2, 4)):
                    if not self._wait(0.8, 2.5) or not self._click("target"):
                        break
        except pyautogui.FailSafeException:
            pass


if __name__ == "__main__":  # stand-alone attack, e.g. against live.py: python ml/bot.py
    import tkinter as tk

    root = tk.Tk()
    root.title("Perplex bot (close the window to stop)")
    root.geometry("640x460+80+40")
    root.attributes("-topmost", True)
    text = tk.Text(root, height=5, font=("Segoe UI", 13), wrap="word")
    text.pack(fill="x", padx=10, pady=10)
    canvas = tk.Canvas(root, bg="white", highlightthickness=1)
    canvas.pack(fill="both", expand=True, padx=10, pady=10)
    target = canvas.create_oval(0, 0, 56, 56, fill="red", outline="")
    points = {}

    def move_target(event=None):
        x = random.randint(30, canvas.winfo_width() - 30)
        y = random.randint(30, canvas.winfo_height() - 30)
        canvas.coords(target, x - 28, y - 28, x + 28, y + 28)
        points["target"] = (canvas.winfo_rootx() + x, canvas.winfo_rooty() + y)

    canvas.tag_bind(target, "<Button-1>", move_target)
    root.update()
    move_target()
    points["text"] = (text.winfo_rootx() + text.winfo_width() // 2, text.winfo_rooty() + text.winfo_height() // 2)
    root.focus_force()
    bot = Bot(points, top_window(root))
    root.after(1500, bot.start)
    root.mainloop()
    bot.stop_event.set()
