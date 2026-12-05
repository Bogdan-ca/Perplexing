"""Perplex for Windows: one window around page_relay (band over Bluetooth -> signed pages -> verifier).

    uv run python -m myosig_app.win_app                 the real band over Bluetooth
    uv run python -m myosig_app.win_app --demo          no band: fake status, to check the window
    Perplex.exe                                         the same, built with MYOSIG.spec

The window shows the Bluetooth link, the link code, every page the band signed (ok / refused, events,
bound, injected), the input counts and the cursor. The relay itself (protocol, BLE, signing) is page_relay.py;
this file only starts it, shows what it reports, and keeps the settings (verifier URL, band name).
"""
from __future__ import annotations

import argparse
import asyncio
import inspect
import json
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
            "error": "", "counts": {}, "running": False, "log": [], "log_n": 0}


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
        st["server"] = "logged in"
    elif t == "reconnecting":  # verifier down or socket dropped: the relay logs in again after in_s
        st["server"], st["retry_at"] = "reconnecting", now + float(m.get("in_s") or 0)
        st["error"] = f"verifier: {m.get('error')}"
    elif t == "page":  # sent to the verifier; its answer is the page_ack
        st["sent"] += 1
        st["last"] = m
    elif t == "page_ack":
        if st["server"] == "reconnecting":
            st["error"] = ""
        st["server"] = "connected"
        st["ok" if m.get("ok") else "refused"] += 1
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
                self.status({"type": "ble", "state": "searching", "name": s["band"] or "MYOSIG"})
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
        q.put({"type": "ble", "state": "searching", "name": "MYOSIG"}); time.sleep(1.5)
        q.put({"type": "ble", "state": "connected", "device": "0x" + "ab" * 32}); q.put({"type": "running"})
        q.put({"type": "link_code", "code": "482 913"})
        counts, seq = {"move": 0, "btn_down": 0, "btn_up": 0, "key_down": 0, "key_up": 0, "wheel": 0, "late": 0}, 0
        while True:
            time.sleep(1.0)
            seq += 1
            n_ev = random.choice([0, 0, 3, 12, 30])
            counts["move"] += n_ev
            counts["btn_down"] += n_ev > 10
            ok = random.random() > 0.05
            q.put({"type": "page", "seq": seq, "n_ev": n_ev, "n_bound": int(n_ev * 0.7), "n_inj": int(seq % 17 == 0)})
            q.put({"type": "page_ack", "seq": seq, "ok": ok, "error": None if ok else "stale nonce"})
            q.put({"type": "counts", **counts})
    threading.Thread(target=go, daemon=True).start()


# ---------------------------------------------------------------- window

def window(args) -> None:
    import tkinter as tk
    from tkinter import ttk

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
    root.minsize(520, 560)
    pad = {"padx": 8, "pady": 3}

    top = ttk.Frame(root); top.pack(fill="x", **pad)
    ttk.Label(top, text="Verifier").grid(row=0, column=0, sticky="w")
    v_url = tk.StringVar(value=s["verifier"]); ttk.Entry(top, textvariable=v_url, width=40).grid(row=0, column=1, sticky="we")
    ttk.Label(top, text="Band").grid(row=1, column=0, sticky="w")
    v_band = tk.StringVar(value=s["band"]); e_band = ttk.Entry(top, textvariable=v_band, width=40)
    e_band.grid(row=1, column=1, sticky="we")
    top.columnconfigure(1, weight=1)

    def settings_now():
        s.update(verifier=v_url.get().strip() or DEFAULTS["verifier"], band=v_band.get().strip())
        save_settings(s)
        e_band.state(["disabled"])  # one BLE link per process
        return s

    btns = ttk.Frame(root); btns.pack(fill="x", **pad)
    b_start = ttk.Button(btns, text="Start", command=lambda: demo(q) if args.demo else relay.start(settings_now()))
    b_start.pack(side="left")

    def register():
        if args.demo:
            return
        cur = settings_now()
        from tkinter import simpledialog
        secret = admin_secret(cur["verifier"], lambda: simpledialog.askstring(
            "Register band", "Manufacturer secret (ADMIN_SECRET) of this verifier.\nUsed once, never saved.",
            show="*", parent=root))
        if secret:
            relay.start({**cur, "admin": secret}, "register")

    ttk.Button(btns, text="Register", command=register).pack(side="left", padx=6)

    grid = ttk.Frame(root); grid.pack(fill="x", **pad)
    rows = ["Bluetooth", "Device", "Server", "Pages", "Last page", "Inputs"]
    vals = {}
    for i, name in enumerate(rows):
        ttk.Label(grid, text=name, width=11).grid(row=i, column=0, sticky="w")
        vals[name] = tk.StringVar(value="-")
        ttk.Label(grid, textvariable=vals[name]).grid(row=i, column=1, sticky="w")

    ttk.Label(root, text="Link code").pack(anchor="w", padx=8)
    v_code = tk.StringVar(value="-")
    tk.Label(root, textvariable=v_code, font=("Segoe UI", 28, "bold")).pack(anchor="w", padx=8)
    v_err = tk.StringVar(value="")
    tk.Label(root, textvariable=v_err, fg="#c0392b", wraplength=500, justify="left").pack(anchor="w", padx=8)

    # cursor map: the whole virtual screen, last ~2 s of the pointer
    ttk.Label(root, text="Cursor").pack(anchor="w", padx=8)
    CW, CH = 320, 180
    cv = tk.Canvas(root, width=CW, height=CH, bg="#111", highlightthickness=0); cv.pack(anchor="w", padx=8)
    v_xy = tk.StringVar(value=""); ttk.Label(root, textvariable=v_xy).pack(anchor="w", padx=8)
    trail: list = []

    log = tk.Text(root, height=7, state="disabled", font=("Consolas", 9)); log.pack(fill="both", expand=True, **pad)
    shown = [0]

    def cursor():
        x, y = root.winfo_pointerxy()
        sx = root.winfo_vrootwidth() or root.winfo_screenwidth()
        sy = root.winfo_vrootheight() or root.winfo_screenheight()
        ox, oy = root.winfo_vrootx(), root.winfo_vrooty()  # a monitor left of / above the primary: negative coords
        trail.append(((x - ox) * CW / max(sx, 1), (y - oy) * CH / max(sy, 1)))
        del trail[:-60]
        cv.delete("all")
        for i in range(1, len(trail)):
            c = int(60 + 195 * i / len(trail))
            cv.create_line(*trail[i - 1], *trail[i], fill=f"#{c // 4:02x}{c:02x}{c:02x}", width=2)
        if trail:
            px, py = trail[-1]
            cv.create_oval(px - 3, py - 3, px + 3, py + 3, fill="#2ecc71", outline="")
        v_xy.set(f"{x}, {y}  ({sx}x{sy})")
        root.after(33, cursor)

    def pump():
        n = 0
        while n < 200:
            try:
                fold(st, q.get_nowait())
            except queue.Empty:
                break
            n += 1
        dev = st["device"]
        vals["Bluetooth"].set(f"{st['ble']}  {st['band']}".strip())
        vals["Device"].set(dev[:10] + "…" + dev[-6:] if len(dev) > 20 else dev or "-")
        left = max(0, round(st["retry_at"] - time.time()))
        vals["Server"].set(f"reconnecting in {left} s" if st["server"] == "reconnecting" else st["server"])
        vals["Pages"].set(f"sent {st['sent']}   ok {st['ok']}   refused {st['refused']}")
        p = st["last"]
        vals["Last page"].set(f"#{p.get('seq')}  ev {p.get('n_ev')}  bound {p.get('n_bound')}  injected {p.get('n_inj')}" if p else "-")
        c = st["counts"]
        vals["Inputs"].set(f"move {c.get('move', 0)}  click {c.get('btn_down', 0)}  key {c.get('key_down', 0)}  "
                           f"wheel {c.get('wheel', 0)}  late {c.get('late', 0)}" if c else "-")
        v_code.set(st["code"] or "-")
        v_err.set(st["error"])
        b_start.state(["disabled"] if st["running"] else ["!disabled"])
        if st["log_n"] != shown[0]:
            log.configure(state="normal"); log.delete("1.0", "end"); log.insert("end", "\n".join(st["log"]))
            log.see("end"); log.configure(state="disabled")
            shown[0] = st["log_n"]
        root.after(100, pump)

    cursor(); pump()
    if args.autostart:
        b_start.invoke()
    root.mainloop()


def main() -> None:
    dpi_aware()
    ap = argparse.ArgumentParser(description="Perplex for Windows: band over Bluetooth -> verifier, in one window")
    ap.add_argument("--verifier", help=f"verifier URL (saved; default {DEFAULTS['verifier']})")
    ap.add_argument("--band", help="band name or address (default: the first MYOSIG band found)")
    ap.add_argument("--demo", action="store_true", help="no band: fake status, to check the window")
    ap.add_argument("--autostart", action="store_true", help="press Start on launch")
    window(ap.parse_args())


if __name__ == "__main__":
    main()
