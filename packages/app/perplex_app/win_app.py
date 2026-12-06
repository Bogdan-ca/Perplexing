"""Perplex for Windows: one window around page_relay (band over Bluetooth -> signed pages -> verifier).

    uv run python -m perplex_app.win_app                 the real band over Bluetooth
    uv run python -m perplex_app.win_app --demo          no band: fake status, to check the window
    Perplex.exe                                         the same, built with Perplex.spec

The window shows the Bluetooth link, the link code, every page the band signed (ok / refused, events,
bound, injected), the input counts and the cursor. The tray icon (tray.py) says the same at a glance; while the
band relays, closing the window keeps the app in the tray. The relay itself (protocol, BLE, signing) is page_relay.py;
this file only starts it, shows what it reports, and keeps the settings (verifier URL, band name).
"""
from __future__ import annotations

import argparse
import asyncio
import inspect
import json
import math
import os
import queue
import random
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

# the hosted verifier (packages/server on Cloudflare); a local one is http://localhost:8787
DEFAULTS = {"verifier": "https://myosig-verifier.bogdan-c-2206.workers.dev", "band": ""}
SETTINGS = Path(os.environ.get("APPDATA") or Path.home() / ".config") / "Perplex" / "settings.json"
DEV_ADMIN_SECRET = "dev-admin-secret"  # the local verifier's default; a hosted one has its own


def is_local(url: str) -> bool:
    from urllib.parse import urlparse
    return (urlparse(url).hostname or "") in ("localhost", "127.0.0.1", "::1")


def admin_secret(url: str, ask=None) -> str | None:
    """The manufacturer secret that registers a band: ADMIN_SECRET from the environment, the dev default for a
    local verifier, else asked for (never saved). None = cancelled."""
    s = os.environ.get("ADMIN_SECRET")
    if s:
        return s
    if is_local(url):
        return DEV_ADMIN_SECRET
    return ask() if ask else None


def dpi_aware() -> None:
    """Without this, Windows hands a scaled display (125 %, 150 %) scaled cursor coordinates to the hooks,
    and the move rule's px/s thresholds assume real pixels. Must run before any window or hook exists."""
    if sys.platform != "win32":
        return
    import ctypes
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # per-monitor
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def relay_on_path() -> None:
    """page_relay imports myosig_wire from packages/relay; in the .exe it is bundled at the top level."""
    base = getattr(sys, "_MEIPASS", None) or str(Path(__file__).resolve().parents[2] / "relay")
    if base not in sys.path:
        sys.path.insert(0, base)


def load_settings(path: Path = SETTINGS) -> dict:
    try:
        d = json.loads(path.read_text())
    except (OSError, ValueError):
        return dict(DEFAULTS)
    if not isinstance(d, dict):
        return dict(DEFAULTS)
    return {k: d[k] if isinstance(d.get(k), str) else v for k, v in DEFAULTS.items()}


def save_settings(s: dict, path: Path = SETTINGS) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({k: s.get(k, v) for k, v in DEFAULTS.items()}, indent=2))


# ---------------------------------------------------------------- state: what the window shows

def new_state() -> dict:
    return {"ble": "idle", "band": "", "device": "", "code": "", "server": "idle", "retry_at": 0.0,
            "sent": 0, "ok": 0, "refused": 0, "last": None,
            "error": "", "counts": {}, "running": False, "log": [], "log_n": 0,
            "pages": [], "code_at": 0.0, "registered": False, "session": "", "ended": False, "session_pass": None}


def fold(st: dict, m: dict, now: float | None = None) -> dict:
    """Apply one status message from the relay to the window state."""
    t = m.get("type")
    now = time.time() if now is None else now
    if t == "ble":
        st["ble"] = m.get("state", st["ble"])
        st["band"] = m.get("name") or st["band"]
        st["device"] = m.get("device") or st["device"]
    elif t == "link_code":
        st["code"] = str(m.get("code") or "")
        st["server"], st["code_at"] = "logged in", now
    elif t == "reconnecting":  # verifier down or socket dropped: the relay logs in again after in_s
        st["server"], st["retry_at"] = "reconnecting", now + float(m.get("in_s") or 0)
        st["error"] = f"verifier: {m.get('error')}"
    elif t == "page":  # sent to the verifier; its answer is the page_ack
        st["sent"] += 1
        st["last"] = m
        st["pages"] = (st["pages"] + [{"seq": m.get("seq"), "n_ev": m.get("n_ev") or 0, "n_bound": m.get("n_bound") or 0,
                                       "n_inj": m.get("n_inj") or 0, "ok": None}])[-120:]
    elif t == "page_ack":
        if st["server"] == "reconnecting":
            st["error"] = ""
        st["server"] = "connected"
        st["ok" if m.get("ok") else "refused"] += 1
        for p in reversed(st["pages"]):
            if p["seq"] == m.get("seq"):
                p["ok"] = bool(m.get("ok"))
                break
        if not m.get("ok"):
            st["error"] = f"page refused: {m.get('error')}"
    elif t == "counts":
        st["counts"] = {k: v for k, v in m.items() if k != "type"}
    elif t == "running":
        st["running"], st["error"] = True, ""
    elif t == "stopped":
        st["running"], st["server"] = False, "idle"
    elif t == "error":
        st["error"] = str(m.get("text", ""))
    elif t == "registered":
        st["registered"], st["error"] = True, ""
    elif t == "session_start":  # the verifier attached this band to an exam
        st["session"], st["ended"], st["session_pass"] = m.get("session_id") or "?", False, None
    elif t == "session_end":
        st["session"], st["ended"], st["session_pass"] = "", True, m.get("pass")
    elif t == "log":
        st["log"] = (st["log"] + [m.get("text", "")])[-200:]
        st["log_n"] += 1
    return st


# ---------------------------------------------------------------- relay thread

class QueueWriter:
    """stdout/stderr -> log lines in the window (the .exe has no console)."""

    def __init__(self, q: queue.Queue):
        self.q, self.buf, self.lock = q, "", threading.Lock()

    def write(self, s: str) -> int:  # the BLE, relay and hook threads all print
        with self.lock:
            self.buf += s
            while "\n" in self.buf:
                line, self.buf = self.buf.split("\n", 1)
                if line.strip():
                    self.q.put({"type": "log", "text": line})
        return len(s)

    def flush(self) -> None:
        pass


class Relay:
    """Runs page_relay in a background thread. One start per process: the relay installs the input hooks
    and the BLE link for the life of the process."""

    def __init__(self, q: queue.Queue, relay_module=None):
        self.q = q
        self.R = relay_module
        self.band = None
        self.started = False
        self.lock = threading.Lock()  # Start and Register run in separate threads: one band only

    def status(self, m: dict) -> None:  # called from the relay's asyncio thread: the queue is the handoff
        self.q.put(m)

    def start(self, s: dict, cmd: str = "run") -> None:
        if self.started and cmd == "run":
            return
        self.started = self.started or cmd == "run"
        threading.Thread(target=self._go, args=(dict(s), cmd), daemon=True).start()

    def _connect(self, s: dict):
        with self.lock:
            if self.band is None:
                self.status({"type": "ble", "state": "searching", "name": s["band"] or "Perplex"})
                self.band = self.R.BandBLE(s["band"] or None)
                if hasattr(self.band, "on_ble"):
                    self.band.on_ble = self.status  # connected / disconnected, from the BLE thread
        while True:
            try:
                self.band.wait_key(timeout=10.0)
                break
            except RuntimeError:
                self.status({"type": "ble", "state": "searching"})
        self.status({"type": "ble", "state": "connected", "device": self.band.device})
        return self.band

    def _go(self, s: dict, cmd: str) -> None:
        try:
            with self.lock:
                if self.R is None:
                    relay_on_path()
                    from . import page_relay
                    self.R = page_relay
            R = self.R
            band = self._connect(s)
            base = s["verifier"].rstrip("/")
            if cmd == "register":
                x, y = band.key[1:33], band.key[33:]
                r = R.http("POST", f"{base}/v1/admin/devices", {"x": "0x" + x.hex(), "y": "0x" + y.hex()},
                           {"x-admin-secret": s.get("admin") or admin_secret(base) or DEV_ADMIN_SECRET})
                self.status({"type": "log", "text": f"register: {json.dumps(r)}"})
                if "error" in r:
                    self.status({"type": "error", "text": f"register refused ({r.get('status')})"})
                else:
                    self.status({"type": "log", "text": "registered: press Start"})
                    self.status({"type": "registered", "device_id": r.get("device_id")})
                return
            args = SimpleNamespace(verifier=base, no_hooks=False, verbose=False, record=None)
            kw = {"on_status": self.status} if "on_status" in inspect.signature(R.run).parameters else {}
            self.status({"type": "running"})
            asyncio.run(R.run(args, band, **kw))
        except SystemExit as e:  # older page_relay refused a login with SystemExit
            self.status({"type": "error", "text": str(e)})
        except Exception as e:
            if type(e).__name__ == "LoginRefused":  # page_relay.LoginRefused: not retried
                self.status({"type": "error", "text": f"band not registered on this verifier: press Register ({e})"})
            else:
                self.status({"type": "error", "text": f"{type(e).__name__}: {e}"})
        finally:
            if cmd == "run":
                self.started = False
                self.status({"type": "stopped"})


def demo(q: queue.Queue) -> None:
    """Fake relay: lets the window be checked without a band or a verifier."""
    def go():
        q.put({"type": "running"})
        q.put({"type": "ble", "state": "searching", "name": "Perplex"}); time.sleep(2.0)
        q.put({"type": "ble", "state": "connected", "name": "PERPLEX-1A2B", "device": "0x" + "ab" * 32}); time.sleep(1.2)
        q.put({"type": "link_code", "code": "482913"})
        counts, seq = {"move": 0, "btn_down": 0, "btn_up": 0, "key_down": 0, "key_up": 0, "wheel": 0, "late": 0}, 0
        while True:
            time.sleep(1.0)
            seq += 1
            if seq == 8:
                q.put({"type": "session_start", "session_id": "ses_demo"})
            n_ev = random.choice([0, 0, 4, 9, 12, 16, 22])
            inj = random.choice([0] * 14 + [2, 5]) if n_ev else 0
            bound = max(0, round(n_ev * random.uniform(0.55, 1.0)) - inj)
            counts["move"] += n_ev
            counts["btn_down"] += n_ev > 10
            counts["key_down"] += n_ev > 14
            ok = random.random() > 0.04
            q.put({"type": "page", "seq": seq, "n_ev": n_ev, "n_bound": bound, "n_inj": inj})
            q.put({"type": "page_ack", "seq": seq, "ok": ok, "error": None if ok else "stale_nonce"})
            q.put({"type": "counts", **counts})
    threading.Thread(target=go, daemon=True).start()


# ---------------------------------------------------------------- window

def say(err: str) -> tuple:
    """(title, text) in Romanian for an error from the relay."""
    e = err or ""
    if "not registered" in e or "challenge refused" in e or "unknown device" in e:
        return "Brățara nu e înregistrată", "Pe acest verificator brățara se înregistrează o singură dată, cu cheia de producător."
    if e.startswith("register refused"):
        return "Înregistrare refuzată", "Verificatorul nu a acceptat cheia de producător. Verifică cheia și încearcă din nou."
    if e.startswith("verifier:"):
        return "Verificatorul nu răspunde", "Reîncerc singur. Verifică internetul sau adresa verificatorului din Setări."
    if e.startswith("page refused"):
        return "O pagină a fost refuzată", e.split(":", 1)[1].strip()
    return "Aplicația s-a oprit", e


def plural(n: int, one: str, many: str) -> str:
    """Romanian counts: 1 click, 2 click-uri, 20 de click-uri."""
    n = int(n)
    if n == 1:
        return f"1 {one}"
    return f"{n} de {many}" if n % 100 >= 20 or (n >= 100 and n % 100 == 0) else f"{n} {many}"


def hero_of(st: dict) -> str:
    """Which screen the big card shows."""
    if st["session"]:
        return "session"
    if st["running"]:
        if st["ended"]:
            return "ended"
        if st["code"]:
            return "code"
        return "connecting" if st["ble"] == "connected" else "searching"
    if st["error"]:
        return "error"
    return "registered" if st["registered"] else "idle"


def window(args) -> None:
    import tkinter as tk
    from tkinter import messagebox, simpledialog, ttk

    from . import ui
    from .ui import C

    q: queue.Queue = queue.Queue()
    sys.stdout = sys.stderr = QueueWriter(q)
    st = new_state()
    s = load_settings()
    if args.verifier:
        s["verifier"] = args.verifier
    if args.band is not None:
        s["band"] = args.band
    relay = Relay(q)

    root = tk.Tk()
    root.title("Perplex")
    root.configure(bg=C["bg"])
    th = ui.Theme(root)
    px, F = th.px, th.font
    try:
        ui.window_icon(root, th.s)
    except tk.TclError:
        pass
    WIDTH = 460
    root.minsize(px(WIDTH), px(420))

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("P.TEntry", fieldbackground=C["surface"], foreground=C["ink"], bordercolor=C["line2"],
                    lightcolor=C["line2"], darkcolor=C["line2"], insertcolor=C["ink"], padding=(px(10), px(7)))
    style.map("P.TEntry", bordercolor=[("focus", C["focus"])], lightcolor=[("focus", C["focus"])],
              darkcolor=[("focus", C["focus"])], fieldbackground=[("disabled", C["wash"])], foreground=[("disabled", C["muted"])])

    v_url, v_band = tk.StringVar(value=s["verifier"]), tk.StringVar(value=s["band"])
    started = {"demo": False, "band_locked": False}

    def settings_now():
        s.update(verifier=v_url.get().strip() or DEFAULTS["verifier"], band=v_band.get().strip())
        save_settings(s)
        started["band_locked"] = True  # one BLE link per process
        if D.get("e_band") is not None and D["e_band"].winfo_exists():
            D["e_band"].state(["disabled"])
        return s

    def start():
        if args.demo:
            if not started["demo"]:
                started["demo"] = True
                demo(q)
            return
        relay.start(settings_now())

    def register():
        if args.demo:
            return
        cur = settings_now()
        secret = admin_secret(cur["verifier"], lambda: simpledialog.askstring(
            "Înregistrează brățara", "Cheia de producător (ADMIN_SECRET) a acestui verificator.\nSe folosește o dată și nu se salvează.",
            show="*", parent=root))
        if secret:
            st["error"] = ""
            relay.start({**cur, "admin": secret}, "register")

    def link(parent, text, command):
        lb = tk.Label(parent, text=text, font=(th.fam["sans"], -px(13), "underline"), fg=C["muted"], bg=parent["bg"],
                      cursor="hand2", bd=0, padx=0, pady=0)
        lb.bind("<Enter>", lambda e: lb.configure(fg=C["ink"]))
        lb.bind("<Leave>", lambda e: lb.configure(fg=C["muted"]))
        lb.bind("<Button-1>", lambda e: command())
        return lb

    def chip(parent, text, kind):
        wash, ink, mark = {"human": (C["human_wash"], C["human_ink"], C["human"]), "bot": (C["bot_wash"], C["bot_ink"], C["bot"]),
                           "warn": (C["warn_wash"], C["warn_ink"], C["warn"]), "none": (C["wash"], C["none_ink"], C["none"])}[kind]
        fnt = F(13, "semi")
        h, w = px(28), th.measure(text, fnt) + px(12 + 8 + 8 + 12)
        cv = tk.Canvas(parent, width=w, height=h, bg=parent["bg"], highlightthickness=0, bd=0)
        ui.round_rect(cv, 0, 0, w, h, h // 2, wash, parent["bg"])
        ui.dot(cv, px(12 + 4), h // 2, px(8), mark, wash)
        cv.create_text(px(12 + 8 + 8), h // 2, text=text, font=fnt, fill=ink, anchor="w")
        return cv

    main = tk.Frame(root, bg=C["bg"])
    main.pack(fill="both", expand=True, padx=px(24), pady=(px(16), px(18)))

    # ---- header: wordmark and the live pill
    head = tk.Frame(main, bg=C["bg"])
    head.pack(fill="x")
    wm = tk.Canvas(head, width=px(20), height=px(30), bg=C["bg"], highlightthickness=0, bd=0)
    ui.wordmark_mark(wm, th, 1, px(30) // 2, C["bg"])
    wm.pack(side="left")
    ui.label(head, th, "Perplex", 16, "semi").pack(side="left", padx=(px(8), 0))
    ui.label(head, th, "Windows", 13, fg=C["muted"]).pack(side="left", padx=(px(8), 0), pady=(px(2), 0))
    pill = ui.Pill(head, th)
    pill.pack(side="right")

    # ---- the big card: what to do now
    hero = ui.Card(main, th, pad=26, radius=16)
    hero.configure(width=px(WIDTH - 48))
    hero.min_h = px(236)  # every screen the same height: the window does not jump
    hero.pack(fill="x", pady=(px(16), 0))
    H: dict = {"kind": None}

    def build_hero(kind):
        for w in hero.body.winfo_children():
            w.destroy()
        H.clear()
        H["kind"] = kind
        b = hero.body
        wrap = WIDTH - 48 - 52

        def title(text, top=0):
            ui.label(b, th, text, 22, "display", wrap=wrap).pack(anchor="w", pady=(px(top), 0))

        def text(t, top=8, fg=None):
            lb = ui.label(b, th, t, 15, fg=fg or C["muted"], wrap=wrap)
            lb.pack(anchor="w", pady=(px(top), 0))
            return lb

        def buttons(*specs):
            row = tk.Frame(b, bg=b["bg"])
            row.pack(anchor="w", pady=(px(18), 0))
            for i, (t, cmd, kind_) in enumerate(specs):
                ui.Button(row, th, t, cmd, kind_).pack(side="left", padx=(0 if i == 0 else px(6), 0))
            return row

        if kind == "idle":
            title("Leagă brățara de examen")
            text("Pune brățara pe mâna cu care folosești mouse-ul și apasă Pornește. Primești un cod de 6 cifre pentru pagina de examen.")
            buttons(("Pornește", start, "primary"))
        elif kind in ("searching", "connecting"):
            row = tk.Frame(b, bg=b["bg"])
            row.pack(anchor="w")
            H["pulse"] = tk.Canvas(row, width=px(14), height=px(30), bg=b["bg"], highlightthickness=0, bd=0)
            H["pulse"].pack(side="left", padx=(0, px(10)))
            ui.label(row, th, "Caut brățara…" if kind == "searching" else "Mă conectez la verificator…", 22, "display").pack(side="left")
            text("Prin Bluetooth. Ține brățara pornită și aproape de laptop." if kind == "searching" else
                 "Brățara e conectată. Mă loghez cu o semnătură făcută chiar de brățară.")
        elif kind == "code":
            ui.label(b, th, "Codul pentru pagina de examen", 13, fg=C["muted"]).pack(anchor="w")
            ui.label(b, th, st["code"][:3] + " " + st["code"][3:], 46, "mono_med").pack(anchor="w", pady=(px(6), px(2)))
            row = tk.Frame(b, bg=b["bg"])
            row.pack(anchor="w", fill="x")
            H["valid"] = ui.label(row, th, "", 14, fg=C["muted"])
            H["valid"].pack(side="left")
            H["copy"] = link(row, "Copiază", copy)
            H["copy"].pack(side="left", padx=(px(10), 0))
        elif kind == "session":
            chip(b, "Examen în curs", "human").pack(anchor="w")
            title("Brățara e legată de examen", 12)
            text("Fiecare secundă semnată de brățară ajunge la verificator. Lasă aplicația deschisă până termini examenul.")
        elif kind == "ended":
            p = st["session_pass"]
            chip(b, "Om confirmat" if p else "Neconfirmat" if p is False else "Încheiat", "human" if p else "bot" if p is False else "none").pack(anchor="w")
            title("Examen încheiat", 12)
            text("Rezultatul semnat a ajuns la profesor. Aplicația rămâne pornită pentru următorul examen.")
        elif kind == "error":
            t, body = say(st["error"])
            chip(b, "Oprită", "bot").pack(anchor="w")
            title(t, 12)
            text(body)
            if t == say("not registered")[0]:
                buttons(("Înregistrează brățara", register, "primary"), ("Încearcă din nou", start, "ghost"))
            else:
                buttons(("Pornește din nou", start, "primary"))
        elif kind == "registered":
            chip(b, "Înregistrată", "human").pack(anchor="w")
            title("Brățara e înregistrată", 12)
            text("Acum apasă Pornește și scrie codul pe pagina de examen.")
            buttons(("Pornește", start, "primary"))
        if kind in ("code", "session", "ended"):
            H["note"] = ui.label(b, th, "", 14, fg=C["warn_ink"], wrap=wrap)
            H["note"].pack(anchor="w")

    def copy():
        root.clipboard_clear()
        root.clipboard_append(st["code"])
        if "copy" in H:
            H["copy"].configure(text="Copiat")
            root.after(1500, lambda: H.get("copy") and H["copy"].winfo_exists() and H["copy"].configure(text="Copiază"))

    # ---- state rows
    stat = ui.Card(main, th, pad=18)
    stat.pack(fill="x", pady=(px(12), 0))
    rows = {}
    for i, name in enumerate(("Brățara", "Verificator", "Pagini", "Inputuri")):
        ui.label(stat.body, th, name, 13, fg=C["muted"]).grid(row=i, column=0, sticky="w", pady=px(3))
        cell = tk.Frame(stat.body, bg=C["surface"])
        cell.grid(row=i, column=1, sticky="w", padx=(px(16), 0))
        dc = tk.Canvas(cell, width=px(8), height=px(20), bg=C["surface"], highlightthickness=0, bd=0)
        lb = ui.label(cell, th, "", 14)
        rows[name] = (dc, lb, {"v": None})

    def set_row(name, text, color=None, fg=None):
        dc, lb, memo = rows[name]
        if memo["v"] == (text, color, fg):
            return
        memo["v"] = (text, color, fg)
        dc.delete("all")
        lb.configure(text=text, fg=fg or C["ink"])
        lb.pack(side="left")
        if color:
            ui.dot(dc, px(4), px(10), px(8), color, C["surface"])
            dc.pack(side="left", padx=(0, px(8)), before=lb)
        else:
            dc.pack_forget()

    # ---- the last pages the band signed
    strip = ui.Card(main, th, pad=18)
    strip.pack(fill="x", pady=(px(12), 0))
    top = tk.Frame(strip.body, bg=C["surface"])
    top.pack(fill="x")
    ui.label(top, th, "Ultimele pagini semnate", 14, "semi").pack(side="left")
    hover_lb = ui.label(top, th, "una pe secundă", 13, fg=C["muted"])
    hover_lb.pack(side="right")
    SH = 64
    cv = tk.Canvas(strip.body, width=1, height=px(SH), bg=C["surface"], highlightthickness=0, bd=0)
    cv.pack(fill="x", pady=(px(12), px(10)))
    legend = tk.Canvas(strip.body, width=1, height=px(18), bg=C["surface"], highlightthickness=0, bd=0)
    legend.pack(fill="x")
    x = 0
    for text_, col in (("cu mușchi", C["human"]), ("fără mușchi", C["warn"]), ("injectate", C["bot"]), ("refuzată", None)):
        if col:
            ui.dot(legend, x + px(4), px(9), px(8), col, C["surface"])
        else:
            legend.create_rectangle(x, px(5), x + px(8), px(13), outline=C["bot"], width=max(1, px(1)))
        legend.create_text(x + px(14), px(9), text=text_, font=F(12), fill=C["muted"], anchor="w")
        x += px(14) + th.measure(text_, F(12)) + px(16)
    S = {"key": None, "hover": None, "bars": []}

    def draw_strip():
        w = cv.winfo_width()
        bw, gap = px(6), px(2)
        n = max(10, (w + gap) // (bw + gap))
        pages = st["pages"][-n:]
        key = (tuple((p["seq"], p["ok"]) for p in pages), w, S["hover"])
        if key == S["key"] or w < 10:
            return
        S["key"] = key
        cv.delete("all")
        h = px(SH)
        base = h - max(1, px(1))
        cv.create_rectangle(0, base, w, h, fill=C["line"], outline="")
        S["bars"] = []
        if not pages:
            cv.create_text(w // 2, h // 2 - px(4), text="Paginile apar aici, una pe secundă, după Pornește.", font=F(13), fill=C["muted"])
            return
        top_ev = max(12, max(p["n_ev"] for p in pages))
        seg_gap = max(1, px(1))
        for i, p in enumerate(reversed(pages)):
            x1 = w - i * (bw + gap)
            x0 = x1 - bw
            S["bars"].append((x0 - gap // 2, x1 + gap // 2, p))
            if S["hover"] == p["seq"]:
                cv.create_rectangle(x0 - gap, 0, x1 + gap, base, fill=C["wash"], outline="")
            refused = p["ok"] is False
            if not p["n_ev"]:
                cv.create_rectangle(x0, base - px(3), x1, base, fill=C["bot"] if refused else C["line2"], outline="")
                continue
            total = max(px(4), round((base - px(4)) * p["n_ev"] / top_ev))
            inj = p["n_inj"]
            bound = min(p["n_bound"], p["n_ev"] - inj)
            parts = [(bound, C["human"]), (p["n_ev"] - inj - bound, C["warn"]), (inj, C["bot"])]
            y = base
            for k, col in parts:
                if k <= 0:
                    continue
                hh = max(px(2), round(total * k / p["n_ev"]))
                if refused:
                    col = ui.mix(col, C["surface"], 0.65)
                cv.create_rectangle(x0, y - hh, x1, y, fill=col, outline="")
                y -= hh + seg_gap
            if refused:
                cv.create_rectangle(x0, y - px(1) - px(2), x1, y - px(1), fill=C["bot"], outline="")

    def strip_hover(e):
        hit = next((p for a, b_, p in S["bars"] if a <= e.x < b_), None)
        S["hover"] = hit["seq"] if hit else None
        if hit:
            t = f"#{hit['seq']} · {hit['n_ev']} inputuri · {hit['n_bound']} cu mușchi"
            if hit["n_inj"]:
                t += f" · {hit['n_inj']} injectate"
            if hit["ok"] is False:
                t += " · refuzată"
            hover_lb.configure(text=t, fg=C["ink"])
        else:
            hover_lb.configure(text="una pe secundă", fg=C["muted"])
        draw_strip()

    cv.bind("<Motion>", strip_hover)
    cv.bind("<Leave>", lambda e: (S.update(hover=None), hover_lb.configure(text="una pe secundă", fg=C["muted"]), draw_strip()))

    # ---- footer: settings and details live in their own window, so this one stays short
    links = tk.Frame(main, bg=C["bg"])
    links.pack(fill="x", pady=(px(14), 0))
    link(links, "Setări și detalii tehnice", lambda: details()).pack(side="left")

    ui.label(main, th, "Aplicația nu ține nicio cheie și nu judecă: brățara semnează fiecare secundă, aplicația doar o trimite. "
             "Din taste pleacă doar tipul (literă, cifră), niciodată tasta.", 12, fg=C["muted"], wrap=WIDTH - 48).pack(anchor="w", side="bottom", pady=(px(14), 0))

    # ---- technical details, in their own window: device, verifier, cursor map, log
    D: dict = {}

    def details():
        if D.get("win") and D["win"].winfo_exists():
            D["win"].lift()
            return
        win = tk.Toplevel(root, bg=C["bg"])
        win.title("Perplex · setări și detalii")
        D.clear()
        D["win"] = win
        box = tk.Frame(win, bg=C["bg"])
        box.pack(fill="both", expand=True, padx=px(20), pady=px(18))

        sett = ui.Card(box, th, pad=18)
        sett.configure(width=px(420))
        sett.pack(fill="x")
        sb = sett.body
        ui.label(sb, th, "Verificator", 13, fg=C["muted"]).pack(anchor="w")
        ttk.Entry(sb, textvariable=v_url, style="P.TEntry", font=F(14)).pack(fill="x", pady=(px(4), px(10)))
        ui.label(sb, th, "Brățara (nume sau adresă; gol = prima brățară găsită)", 13, fg=C["muted"]).pack(anchor="w")
        D["e_band"] = ttk.Entry(sb, textvariable=v_band, style="P.TEntry", font=F(14))
        D["e_band"].pack(fill="x", pady=(px(4), px(12)))
        if started["band_locked"]:
            D["e_band"].state(["disabled"])
        reg_row = tk.Frame(sb, bg=C["surface"])
        reg_row.pack(fill="x")
        ui.Button(reg_row, th, "Înregistrează brățara", register, "ghost", small=True).pack(side="left")
        ui.label(reg_row, th, "O dată pe brățară și verificator. Cere cheia de producător.", 12, fg=C["muted"],
                 wrap=210).pack(side="left", padx=(px(10), 0))

        card = ui.Card(box, th, pad=16)
        card.configure(width=px(420))
        card.pack(fill="x", pady=(px(12), 0))
        D["kv"] = {}
        for i, k in enumerate(("Brățara (id)", "Verificator", "Ultima pagină", "Cursor")):
            ui.label(card.body, th, k, 13, fg=C["muted"]).grid(row=i, column=0, sticky="nw", pady=px(3))
            v = ui.label(card.body, th, "", 13, "mono", wrap=300)
            v.grid(row=i, column=1, sticky="w", padx=(px(14), 0), pady=px(3))
            D["kv"][k] = v
        CW, CH = px(420), px(200)
        D["cv"] = tk.Canvas(box, width=CW, height=CH, bg=C["bg"], highlightthickness=0, bd=0)
        D["cv"].pack(pady=(px(12), 0))
        D["trail"] = []
        D["log"] = tk.Text(box, height=7, font=F(11, "mono"), bg=C["surface"], fg=C["ink2"], relief="flat", bd=0,
                           highlightthickness=1, highlightbackground=C["line"], padx=px(10), pady=px(8), state="disabled", wrap="none")
        D["log"].pack(fill="both", expand=True, pady=(px(12), 0))
        D["log_n"] = -1
        win.protocol("WM_DELETE_WINDOW", lambda: (win.destroy(), D.clear()))
        cursor()

    def cursor():
        if not (D.get("win") and D["win"].winfo_exists()):
            return
        c = D["cv"]
        CW, CH = int(c["width"]), int(c["height"])
        xx, yy = root.winfo_pointerxy()
        sx = root.winfo_vrootwidth() or root.winfo_screenwidth()
        sy = root.winfo_vrootheight() or root.winfo_screenheight()
        ox, oy = root.winfo_vrootx(), root.winfo_vrooty()  # a monitor left of / above the primary: negative coords
        tr = D["trail"]
        tr.append(((xx - ox) * (CW - 2) / max(sx, 1) + 1, (yy - oy) * (CH - 2) / max(sy, 1) + 1))
        del tr[:-60]
        c.delete("all")
        ui.round_rect(c, 0, 0, CW, CH, px(12), C["surface"], C["bg"], C["line"], max(1, px(1)))
        for i in range(1, len(tr)):
            c.create_line(*tr[i - 1], *tr[i], fill=ui.mix(C["line2"], C["ink"], i / len(tr)), width=max(1, px(2)), capstyle="round")
        if tr:
            ui.dot(c, int(tr[-1][0]), int(tr[-1][1]), px(8), C["human"], C["surface"])
        D["kv"]["Cursor"].configure(text=f"{xx}, {yy}  (ecran {sx}×{sy})")
        root.after(33, cursor)

    # ---- the tray icon mirrors the status pill; while the band relays, closing the window keeps it in the tray
    tray_q: queue.Queue = queue.Queue()
    tr = None
    if sys.platform == "win32":
        try:
            from .tray import Tray
            tr = Tray(ui.tray_icons, ui.app_icon, "Perplex", lambda: tray_q.put("open"), lambda: tray_q.put("quit"))
        except Exception as e:  # no tray (Explorer not running): the window works the same, closing quits
            print(f"tray: {e}")
    life = {"hinted": False, "quit": False}

    def show():
        root.deiconify()
        root.lift()
        root.focus_force()

    def quit_app():
        if st["session"]:
            show()
            if not messagebox.askyesno("Ieși din Perplex?", "Examenul e în curs. Dacă ieși, brățara nu mai trimite pagini "
                                       "și restul examenului rămâne neconfirmat.", icon="warning", parent=root):
                return
        life["quit"] = True
        if tr:
            tr.close()
        root.destroy()

    def close():
        if tr and st["running"]:
            root.withdraw()
            if not life["hinted"]:
                life["hinted"] = True
                tr.notify("Perplex merge în continuare", "Brățara trimite pagini în fundal. "
                          "Deschide aplicația din iconița de lângă ceas.")
        else:
            quit_app()

    root.protocol("WM_DELETE_WINDOW", close)

    # ---- the loop: fold what the relay says, then paint
    def pump():
        while True:
            try:
                cmd = tray_q.get_nowait()
            except queue.Empty:
                break
            if cmd == "open":
                show()
            elif cmd == "quit":
                quit_app()
                if life["quit"]:
                    return
        n = 0
        while n < 200:
            try:
                fold(st, q.get_nowait())
            except queue.Empty:
                break
            n += 1
        now = time.time()
        kind = hero_of(st)
        if kind != H.get("kind"):
            build_hero(kind)
        if "pulse" in H:
            pc = H["pulse"]
            pc.delete("all")
            k = 0.5 + 0.5 * math.sin(now * 5)
            ui.dot(pc, px(7), px(15), px(10), ui.mix(C["surface"], C["warn"], 0.35 + 0.65 * k), C["surface"])
        if "valid" in H:
            left = 300 - (now - st["code_at"])
            if left > 0:
                H["valid"].configure(text=f"Scrie-l pe pagina de examen. Valabil încă {int(left) // 60}:{int(left) % 60:02d}.", fg=C["muted"])
            else:
                H["valid"].configure(text="Codul a expirat. Repornește aplicația pentru unul nou.", fg=C["warn_ink"])
        if "note" in H:
            note = ""
            if st["server"] == "reconnecting":
                note = f"Verificatorul nu răspunde. Reîncerc în {max(0, round(st['retry_at'] - now))} s."
            elif st["error"].startswith("page refused"):
                note = f"Ultima pagină refuzată: {say(st['error'])[1]}."
            H["note"].configure(text=note)
            H["note"].pack_configure(pady=(px(10), 0) if note else 0)

        # header pill, and the tray icon that says the same
        pulse = None
        if st["running"]:
            if st["ble"] == "connected":
                ptxt, pcol, tstate = ("examen în curs" if st["session"] else "brățara conectată"), C["human"], "on"
            else:
                ptxt, pcol, tstate, pulse = "caut brățara", C["warn"], "searching", now
        else:
            ptxt, pcol, tstate = "oprită", C["bot"] if st["error"] else C["none"], "error" if st["error"] else "off"
        pill.show(ptxt, pcol, pulse)
        if tr:
            frame = round((0.5 + 0.5 * math.sin(now * 5)) * (len(ui.PULSE) - 1)) if pulse else 0
            tr.set(tstate, frame, f"Perplex · {ptxt}")

        # rows
        ble = st["ble"]
        set_row("Brățara", {"connected": f"conectată · {st['band'] or 'Perplex'}", "searching": "o caut prin Bluetooth",
                            "disconnected": "deconectată, o caut din nou"}.get(ble, "—"),
                {"connected": C["human"], "searching": C["warn"], "disconnected": C["warn"]}.get(ble))
        srv = st["server"]
        set_row("Verificator", {"connected": "conectat", "logged in": "logat, aștept prima pagină",
                                "reconnecting": f"se reconectează în {max(0, round(st['retry_at'] - now))} s"}.get(srv, "neconectat"),
                {"connected": C["human"], "logged in": C["human"], "reconnecting": C["warn"]}.get(srv, C["none"]))
        set_row("Pagini", f"{plural(st['sent'], 'trimisă', 'trimise')} · {plural(st['ok'], 'acceptată', 'acceptate')} · "
                          f"{plural(st['refused'], 'refuzată', 'refuzate')}",
                fg=C["bot_ink"] if st["refused"] else None)
        c = st["counts"]
        inputs = " · ".join([plural(c.get("move", 0), "mișcare", "mișcări"), plural(c.get("btn_down", 0), "click", "click-uri"),
                             plural(c.get("key_down", 0), "tastă", "taste"), f"{c.get('wheel', 0)} scroll"]) if c else "—"
        if c.get("late"):
            inputs += " · " + plural(c["late"], "întârziat", "întârziate")
        set_row("Inputuri", inputs)
        draw_strip()

        # details window
        if D.get("win") and D["win"].winfo_exists():
            dev = st["device"]
            D["kv"]["Brățara (id)"].configure(text=(dev[:18] + "…" + dev[-8:]) if len(dev) > 30 else dev or "—")
            D["kv"]["Verificator"].configure(text=s["verifier"])
            p = st["last"]
            D["kv"]["Ultima pagină"].configure(text=f"#{p.get('seq')} · {p.get('n_ev')} inputuri · {p.get('n_bound')} cu mușchi · {p.get('n_inj')} injectate" if p else "—")
            if st["log_n"] != D["log_n"]:
                lg = D["log"]
                lg.configure(state="normal"); lg.delete("1.0", "end"); lg.insert("end", "\n".join(st["log"]))
                lg.see("end"); lg.configure(state="disabled")
                D["log_n"] = st["log_n"]
        root.after(100, pump)

    pump()
    if args.autostart:
        start()
    try:
        root.mainloop()
    finally:
        if tr:
            tr.close()


def app_id() -> None:
    """Run from source, Windows would show the window under python.exe's icon; the .exe has its own."""
    if sys.platform == "win32" and not getattr(sys, "frozen", False):
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Perplex.App")
        except (AttributeError, OSError):
            pass


def main() -> None:
    dpi_aware()
    app_id()
    ap = argparse.ArgumentParser(description="Perplex for Windows: band over Bluetooth -> verifier, in one window")
    ap.add_argument("--verifier", help=f"verifier URL (saved; default {DEFAULTS['verifier']})")
    ap.add_argument("--band", help="band name or address (default: the first Perplex band found)")
    ap.add_argument("--demo", action="store_true", help="no band: fake status, to check the window")
    ap.add_argument("--autostart", action="store_true", help="press Start on launch")
    window(ap.parse_args())


if __name__ == "__main__":
    main()
