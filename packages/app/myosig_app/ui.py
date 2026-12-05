"""The look of the Windows app: the exam page's tokens (packages/exam/public/style.css) drawn with Tk.

Tk draws no anti-aliased curves, so rounded corners, dots and pills are small images computed here (coverage
per pixel, blended onto the colour behind them). Straight edges are plain rectangles. Everything is sized in
CSS-like pixels and multiplied by the screen scale (the process is DPI aware).

    python -m myosig_app.ui ico perplex.ico      the .exe icon (stdlib only: PNGs inside an ICO)
"""
from __future__ import annotations

import base64
import math
import struct
import sys
import tkinter as tk
import tkinter.font as tkfont
import zlib

C = {
    "bg": "#f6f6f4", "surface": "#ffffff", "ink": "#0b0b0b", "ink2": "#3b3b3b", "muted": "#666664",
    "line": "#e6e6e3", "line2": "#d2d2ce", "wash": "#efefec", "hover": "#2a2a2a", "focus": "#1d4ed8",
    "human": "#0aac23", "human_ink": "#006c10", "human_wash": "#e8f6ea",
    "warn": "#d4910a", "warn_ink": "#855400", "warn_wash": "#fdf3dc",
    "bot": "#dc3c3d", "bot_ink": "#b0261f", "bot_wash": "#fcebea",
    "none": "#a3a3a0", "none_ink": "#5f5f5c", "tip": "#1b1b1a",
}


def rgb(h: str) -> tuple:
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def mix(a: str, b: str, t: float) -> str:
    """a -> b by t (0..1)."""
    (r1, g1, b1), (r2, g2, b2) = rgb(a), rgb(b)
    return "#%02x%02x%02x" % (round(r1 + (r2 - r1) * t), round(g1 + (g2 - g1) * t), round(b1 + (b2 - b1) * t))


class Theme:
    def __init__(self, root: tk.Misc):
        self.root = root
        self.s = max(1.0, root.winfo_fpixels("1i") / 96)
        fam = set(tkfont.families(root))
        pick = lambda *names: next((n for n in names if n in fam), names[-1])  # noqa: E731
        self.fam = {
            "sans": pick("Geist", "Segoe UI Variable Text", "Segoe UI"),
            "semi": pick("Geist SemiBold", "Segoe UI Variable Text Semibold", "Segoe UI Semibold"),
            "display": pick("Geist SemiBold", "Segoe UI Variable Display Semib", "Segoe UI Semibold"),
            "mono": pick("Geist Mono", "Cascadia Mono", "Consolas"),
            "mono_med": pick("Geist Mono Medium", "Cascadia Mono SemiBold", "Geist Mono", "Consolas"),
        }

    def px(self, v: float) -> int:
        return int(round(v * self.s))

    def font(self, size: float, kind: str = "sans"):
        return (self.fam[kind], -self.px(size))

    def measure(self, text: str, font) -> int:
        return tkfont.Font(root=self.root, font=font).measure(text)


# ---------------------------------------------------------------- anti-aliased shapes

_cache: dict = {}


def _corner(root, r: int, fill: str, border: str, bg: str, bw: int, west: bool, north: bool):
    key = (r, fill, border, bg, bw, west, north)
    img = _cache.get(key)
    if img is None:
        cx, cy = (r if west else 0), (r if north else 0)
        rows = []
        for y in range(r):
            row = []
            for x in range(r):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                a_out = min(1.0, max(0.0, r - d + 0.5))
                a_in = min(1.0, max(0.0, r - bw - d + 0.5)) if border != fill else a_out
                c = mix(bg, border, a_out)
                row.append(mix(c, fill, a_in) if border != fill else c)
            rows.append("{" + " ".join(row) + "}")
        img = tk.PhotoImage(master=root, width=r, height=r)
        img.put(" ".join(rows))
        _cache[key] = img
    return img


def round_rect(cv: tk.Canvas, x0, y0, x1, y1, r, fill, bg, border=None, bw=1, tags=()):
    """A rounded rectangle on canvas cv over colour bg. Returns nothing; use tags to delete or raise."""
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    border = border or fill
    r = int(max(0, min(r, (x1 - x0) // 2, (y1 - y0) // 2)))
    kw = {"outline": "", "tags": tags}
    if r == 0:
        cv.create_rectangle(x0, y0, x1, y1, fill=fill, **kw)
        if border != fill:
            cv.create_rectangle(x0, y0, x1 - 1, y1 - 1, outline=border, width=bw, tags=tags)
        return
    for west, north, x, y in ((True, True, x0, y0), (False, True, x1 - r, y0), (True, False, x0, y1 - r), (False, False, x1 - r, y1 - r)):
        cv.create_image(x, y, image=_corner(cv, r, fill, border, bg, bw, west, north), anchor="nw", tags=tags)
    if x1 - x0 > 2 * r:
        cv.create_rectangle(x0 + r, y0, x1 - r, y1, fill=fill, **kw)
    if y1 - y0 > 2 * r:
        cv.create_rectangle(x0, y0 + r, x1, y1 - r, fill=fill, **kw)
    if border != fill:
        if x1 - x0 > 2 * r:
            cv.create_rectangle(x0 + r, y0, x1 - r, y0 + bw, fill=border, **kw)
            cv.create_rectangle(x0 + r, y1 - bw, x1 - r, y1, fill=border, **kw)
        if y1 - y0 > 2 * r:
            cv.create_rectangle(x0, y0 + r, x0 + bw, y1 - r, fill=border, **kw)
            cv.create_rectangle(x1 - bw, y0 + r, x1, y1 - r, fill=border, **kw)


def dot(cv: tk.Canvas, cx, cy, d, fill, bg, tags=()):
    d = max(2, int(d)) // 2 * 2
    round_rect(cv, cx - d // 2, cy - d // 2, cx + d // 2, cy + d // 2, d // 2, fill, bg, tags=tags)


def wordmark_mark(cv: tk.Canvas, th: Theme, x, cy, bg):
    """The exam page's wordmark dot: a 10 px dot inside a 1 px ring, 3 px apart."""
    o, ring = th.px(18) // 2 * 2, max(1, th.px(1))
    dot(cv, x + o // 2, cy, o, C["ink"], bg)
    dot(cv, x + o // 2, cy, o - 2 * ring, bg, C["ink"])
    dot(cv, x + o // 2, cy, th.px(10), C["ink"], bg)
    return o


# ---------------------------------------------------------------- widgets

def label(parent, th: Theme, text="", size=15, kind="sans", fg=None, bg=None, wrap=None, **kw):
    return tk.Label(parent, text=text, font=th.font(size, kind), fg=fg or C["ink"], bg=bg or parent["bg"],
                    anchor="w", justify="left", wraplength=th.px(wrap) if wrap else 0, bd=0, padx=0, pady=0, **kw)


class Card(tk.Canvas):
    """A white rounded card; put children in .body."""

    def __init__(self, parent, th: Theme, pad=20, fill=None, border=None, radius=14):
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0, height=1, width=1)
        self.th, self.pad, self.radius = th, th.px(pad), th.px(radius)
        self.fill, self.border = fill or C["surface"], border or C["line"]
        self.body = tk.Frame(self, bg=self.fill, bd=0, highlightthickness=0)
        self.win = self.create_window(self.pad, self.pad, window=self.body, anchor="nw")
        self.bind("<Configure>", lambda e: self._layout())
        self.body.bind("<Configure>", lambda e: self._layout())

    def recolor(self, fill=None, border=None):
        self.fill, self.border = fill or C["surface"], border or C["line"]
        self.body.configure(bg=self.fill)
        for w in self.body.winfo_children():
            _rebg(w, self.fill)
        self._layout(force=True)

    def _layout(self, force=False):
        w = self.winfo_width()
        h = max(getattr(self, "min_h", 0), self.body.winfo_reqheight() + 2 * self.pad)
        if int(self["height"]) != h:
            self.configure(height=h)
        if w > 1:
            self.itemconfigure(self.win, width=w - 2 * self.pad)
        key = (w, h, self.fill, self.border)
        if force or getattr(self, "_key", None) != key:
            self._key = key
            self.delete("bgshape")
            if w > 1:
                round_rect(self, 0, 0, w, h, self.radius, self.fill, self["bg"], self.border, max(1, self.th.px(1)), tags=("bgshape",))
                self.tag_lower("bgshape")


def _rebg(w, color):
    try:
        if isinstance(w, (tk.Frame, tk.Label)):
            w.configure(bg=color)
        elif isinstance(w, tk.Canvas) and hasattr(w, "set_bg"):
            w.set_bg(color)
    except tk.TclError:
        pass
    for c in w.winfo_children():
        _rebg(c, color)


class Button(tk.Canvas):
    """Pill-ish button like .btn: primary (ink) or ghost (outlined). Keyboard: Tab, Enter, Space; focus ring."""

    def __init__(self, parent, th: Theme, text: str, command, kind="primary", small=False):
        self.th, self.text, self.command, self.kind = th, text, command, kind
        self.h = th.px(30 if small else 44)
        self.padx = th.px(12 if small else 20)
        self.r = th.px(8 if small else 10)
        self.m = th.px(4)  # room for the focus ring
        self.fnt = th.font(13 if small else 15, "semi")
        self.disabled = self.hover = self.pressed = self.focused = False
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0, takefocus=1, cursor="hand2")
        self._size()
        for ev, fn in (("<Enter>", lambda e: self._set(hover=True)), ("<Leave>", lambda e: self._set(hover=False, pressed=False)),
                       ("<ButtonPress-1>", lambda e: self._set(pressed=True)), ("<ButtonRelease-1>", self._release),
                       ("<FocusIn>", lambda e: self._set(focused=True)), ("<FocusOut>", lambda e: self._set(focused=False)),
                       ("<Return>", lambda e: self.invoke()), ("<space>", lambda e: self.invoke())):
            self.bind(ev, fn)

    def set_bg(self, color):
        self.configure(bg=color)
        self.draw()

    def _size(self):
        w = self.th.measure(self.text, self.fnt) + 2 * self.padx
        self.configure(width=w + 2 * self.m, height=self.h + 2 * self.m)
        self.w = w
        self.draw()

    def config_text(self, text):
        if text != self.text:
            self.text = text
            self._size()

    def set_disabled(self, v: bool):
        if v != self.disabled:
            self.disabled = v
            self.configure(cursor="arrow" if v else "hand2", takefocus=0 if v else 1)
            self.draw()

    def _set(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)
        self.draw()

    def _release(self, e):
        inside = 0 <= e.x < int(self["width"]) and 0 <= e.y < int(self["height"])
        self._set(pressed=False)
        if inside:
            self.invoke()

    def invoke(self):
        if not self.disabled and self.command:
            self.command()

    def draw(self):
        self.delete("all")
        bg, m = self["bg"], self.m
        if self.kind == "primary":
            fill, border, fg = (C["hover"] if self.hover else C["ink"]), None, "#ffffff"
        else:
            fill, border, fg = (C["wash"] if self.hover else bg), C["line2"], C["ink"]
        if self.disabled:
            fill, fg = mix(fill, bg, 0.55), mix(fg, bg, 0.55)
            border = mix(border, bg, 0.55) if border else None
        inset = self.th.px(1) if self.pressed and not self.disabled else 0
        x0, y0, x1, y1 = m + inset, m + inset, m + self.w - inset, m + self.h - inset
        if self.focused and not self.disabled:
            g = self.th.px(2)
            round_rect(self, x0 - m, y0 - m, x1 + m, y1 + m, self.r + m, C["focus"], bg)
            round_rect(self, x0 - m + g, y0 - m + g, x1 + m - g, y1 + m - g, self.r + m - g, bg, C["focus"])
        round_rect(self, x0, y0, x1, y1, self.r, fill, bg, border, max(1, self.th.px(1)))
        self.create_text((x0 + x1) // 2, (y0 + y1) // 2, text=self.text, font=self.fnt, fill=fg)


class Pill(tk.Canvas):
    """The live pill of the exam page: a dot and a short state."""

    def __init__(self, parent, th: Theme):
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, bd=0)
        self.th, self.state = th, None
        self.fnt = th.font(13)

    def show(self, text: str, color: str, pulse_t: float | None = None):
        state = (text, color, None if pulse_t is None else round(pulse_t * 8))
        if state == self.state:
            return
        self.state = state
        th, h = self.th, self.th.px(30)
        w = th.measure(text, self.fnt) + th.px(12 + 8 + 8 + 12)
        self.configure(width=w, height=h)
        self.delete("all")
        bg = self["bg"]
        round_rect(self, 0, 0, w, h, h // 2, C["surface"], bg, C["line"], max(1, th.px(1)))
        c = color if pulse_t is None else mix(C["surface"], color, 0.35 + 0.65 * (0.5 + 0.5 * math.sin(pulse_t * 5)))
        dot(self, th.px(12 + 4), h // 2, th.px(8), c, C["surface"])
        self.create_text(th.px(12 + 8 + 8), h // 2, text=text, font=self.fnt, fill=C["ink"], anchor="w")


# ---------------------------------------------------------------- icon (window and .exe)

def icon_rgba(n: int) -> bytes:
    """The wordmark in white on an ink rounded square, n x n RGBA."""
    out = bytearray()
    rad, c = 0.22 * n, n / 2
    ring_o, ring_w, core = 0.31 * n, max(1.0, 0.055 * n), 0.16 * n
    ink = rgb(C["ink"])
    for y in range(n):
        for x in range(n):
            px, py = x + 0.5, y + 0.5
            qx, qy = abs(px - c) - (c - rad), abs(py - c) - (c - rad)
            d_sq = math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - rad
            a = min(1.0, max(0.0, 0.5 - d_sq))
            r = math.hypot(px - c, py - c)
            white = max(min(1.0, max(0.0, core - r + 0.5)),
                        min(1.0, max(0.0, ring_o - r + 0.5)) * min(1.0, max(0.0, r - (ring_o - ring_w) + 0.5)))
            col = [round(ink[i] + (255 - ink[i]) * white) for i in range(3)]
            out += bytes(col + [round(255 * a)])
    return bytes(out)


def png(n: int) -> bytes:
    raw = icon_rgba(n)
    rows = b"".join(b"\x00" + raw[y * n * 4:(y + 1) * n * 4] for y in range(n))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)  # noqa: E731
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def window_icon(root: tk.Misc):
    img = tk.PhotoImage(master=root, data=base64.b64encode(png(64)).decode())
    _cache["icon"] = img
    root.iconphoto(True, img)


def write_ico(path: str, sizes=(16, 24, 32, 48, 64, 128, 256)) -> None:
    pngs = [png(n) for n in sizes]
    head = struct.pack("<HHH", 0, 1, len(sizes))
    off, dirs = 6 + 16 * len(sizes), b""
    for n, p in zip(sizes, pngs):
        dirs += struct.pack("<BBBBHHII", n % 256, n % 256, 0, 0, 1, 32, len(p), off)
        off += len(p)
    with open(path, "wb") as f:
        f.write(head + dirs + b"".join(pngs))


if __name__ == "__main__":
    if sys.argv[1:2] == ["ico"]:
        write_ico(sys.argv[2] if len(sys.argv) > 2 else "perplex.ico")
