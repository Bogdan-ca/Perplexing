"""Band-signed pages for Marius's verifier (docs/VERIFIER.md §4): the laptop only relays.

Same job as packages/relay/perplex_relay.py, with one difference: the laptop never holds a key and never
judges. It tells the band WHEN each OS input happened (in band time); the band judges it with its own
sensors, builds the 192-byte PageCore once a second, signs it with the key that never leaves it, and the
laptop forwards the page to the verifier. Login is a challenge the band signs too.

    uv run python -m perplex_app.page_relay register      # once per verifier
    uv run python -m perplex_app.page_relay run           # prints a link code

Bluetooth by default (--ble [NAME]); --port uses the USB cable instead (test path).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import struct
import sys
import threading
import time
import urllib.request
from collections import deque

import serial

MOVE_NS = 16_000_000   # cursor motion summed per 16 ms (VERIFIER.md says 8; the verifier bins per 100 ms, and BLE halves)
KINDS = {"move": 0, "btn_down": 1, "btn_up": 2, "key_down": 3, "key_up": 4, "wheel": 5}
SRC = {"mouse": 1, "keyboard": 3}
BTN = {"left": 1, "right": 2, "middle": 3, "x1": 4, "x2": 5}
KC = {"none": 0, "letter": 1, "digit": 2, "space": 3, "enter": 4, "backspace": 5, "modifier": 6, "other": 7}


WHEEL_NS = 50_000_000  # scroll summed per 50 ms: smooth scrolling must not hit the band's 60 presses/s cap
                       # (the verifier matches wheel per 100 ms bin, so one event per 50 ms is enough)

_WIN_MOD = {0x10, 0x11, 0x12, 0x14, 0x5B, 0x5C, 0xA0, 0xA1, 0xA2, 0xA3, 0xA4, 0xA5}
_MAC_LETTER = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 31, 32, 34, 35, 37, 38, 40, 45, 46}
_MAC_DIGIT = {18, 19, 20, 21, 22, 23, 25, 26, 28, 29, 82, 83, 84, 85, 86, 87, 88, 89, 91, 92}


def _vk(key):
    vk = getattr(key, "vk", None)
    return vk if vk is not None else getattr(getattr(key, "value", None), "vk", None)


def key_class(key) -> str:
    """The class only (letter, digit, ...). The key itself is never kept or sent.

    From the physical key, like the SDK (schema/match.js keyClassOfCode / keyClassOfVk): Shift+1 is a digit,
    Ctrl+C a letter, a diacritic key 'other', whatever character the layout makes of it."""
    vk = _vk(key)
    if vk is not None and sys.platform == "win32":
        return ("letter" if 0x41 <= vk <= 0x5A else "digit" if 0x30 <= vk <= 0x39 or 0x60 <= vk <= 0x69
                else "space" if vk == 0x20 else "enter" if vk == 0x0D else "backspace" if vk == 0x08
                else "modifier" if vk in _WIN_MOD else "other")
    if vk is not None and sys.platform == "darwin":  # macOS virtual key codes (kVK_*), by position like e.code
        return ("letter" if vk in _MAC_LETTER else "digit" if vk in _MAC_DIGIT else "space" if vk == 49
                else "enter" if vk in (36, 76) else "backspace" if vk == 51
                else "modifier" if 54 <= vk <= 62 else "other")
    ch = getattr(key, "char", None)
    if ch:
        return "letter" if ch.isalpha() else "digit" if ch.isdigit() else "space" if ch == " " else "other"
    name = getattr(key, "name", "") or ""
    if name in ("space", "enter", "backspace"):
        return name
    if name.split("_")[0] in ("shift", "ctrl", "alt", "cmd", "caps"):
        return "modifier"
    return "other"


class BandUSB:
    """The band over USB: its clock (from the sample lines), its key, and the pages and signatures it prints."""

    def __init__(self, port: str, baud: int = 921600, record: str | None = None):
        self.s = serial.Serial(port, baud, timeout=0.05)
        self.rec = None
        if record:  # band.log as the app writes it: "<arrival perf ns> <line>", for later analysis
            os.makedirs(record, exist_ok=False)
            self.rec = open(os.path.join(record, "band.log"), "w")
            self.evlog = open(os.path.join(record, "events.jsonl"), "w")
        self.lock = threading.Lock()
        self.offs: deque = deque()          # (arrival µs, arrival µs - band µs) over the last 5 s
        self.key: bytes | None = None
        self.device: str | None = None
        self.pages: asyncio.Queue | None = None
        self.loop: asyncio.AbstractEventLoop | None = None
        self.auth: deque = deque()
        self.stat = ""
        self.on_link = lambda: None   # set by run(): resend HELLO and the nonce when the band reboots
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        buf = b""
        while True:
            buf += self.s.read(65536)
            *lines, buf = buf.split(b"\n")
            now_ns = time.perf_counter_ns()
            now = now_ns // 1000
            if self.rec and lines:
                self.rec.write("".join(f"{now_ns} {l.decode(errors='replace')}\n" for l in lines if not l.startswith(b"# PAGE")))
            for raw in lines:
                if raw.startswith(b"S,"):
                    p = raw.split(b",", 3)
                    try:
                        self._clock(now, int(p[2]))
                    except (ValueError, IndexError):
                        pass
                elif raw.startswith(b"# PAGE ") and self.pages is not None:
                    _, _, core, sig, *ev = raw.decode().split(" ")
                    _queue_page(self, (core, sig, ev[0] if ev else ""))
                elif raw.startswith(b"# AUTH "):
                    self.auth.append(raw.decode().split(" ")[2])
                elif raw.startswith(b"# KEY "):
                    t = raw.decode()
                    self.key = bytes.fromhex(re.search(r"p256=(\w+)", t).group(1))
                    m = re.search(r"device=(0x\w+)", t)
                    self.device = m.group(1) if m else None
                elif raw.startswith(b"# STAT "):
                    self.stat = raw.decode()

    def _clock(self, now_us: int, t_us: int):
        with self.lock:
            back = bool(self.offs) and now_us - self.offs[-1][1] - t_us > 3_000_000  # band clock went back: rebooted
            if back:
                self.offs.clear()
            self.offs.append((now_us, now_us - t_us))
        if back:
            self.on_link()  # HELLO + nonce again, or the rebooted band makes no pages
            while self.offs and now_us - self.offs[0][0] > 5_000_000:
                self.offs.popleft()

    def band_us(self, perf_ns: int) -> int | None:
        """Band time of a laptop moment: lower envelope of (arrival - band time), so USB delay does not add."""
        with self.lock:
            if not self.offs:
                return None
            off = min(o for _, o in self.offs)
        return perf_ns // 1000 - off

    def send(self, b: bytes):
        with self.lock:
            self.s.write(b"x=" + b.hex().encode() + b"\n")

    def sign_auth(self, challenge: str, timeout=3.0) -> str:
        self.auth.clear()
        self.send(b"\x15" + challenge.encode())
        t = time.time()
        while not self.auth and time.time() - t < timeout:
            time.sleep(0.02)
        if not self.auth:
            raise RuntimeError("the band did not sign the login challenge")
        return "0x" + self.auth.popleft()

    def wait_key(self, timeout=6.0):
        t = time.time()
        while (self.key is None or self.device is None) and time.time() - t < timeout:
            time.sleep(0.05)
        if self.key is None or self.device is None:
            raise RuntimeError("no '# KEY ... device=' line from the band: is the band firmware flashed?")


class BandBLE:
    """The band over Bluetooth: the real path. Same interface as BandUSB. Inputs go in batches of up to 8 (EVENTS),
    the clock comes from the band's BEACONs, pages arrive in PART fragments. With --record, the USB cable (if
    plugged) is only read, for later analysis; nothing is sent over it."""

    SVC, DATA, KEY, CMD = (f"6d796f73-6967-4c1a-9c3e-5b2f0a7e1d0{i}" for i in (1, 2, 3, 4))

    def __init__(self, name: str | None = None, record: str | None = None, usb: str | None = None):
        self.want = name
        self.lock = threading.Lock()
        self.offs: deque = deque()
        self.key: bytes | None = None
        self.device: str | None = None
        self.pages: asyncio.Queue | None = None
        self.loop: asyncio.AbstractEventLoop | None = None
        self.auth: deque = deque()
        self.stat = ""
        self.out: deque = deque()          # commands waiting for the BLE writer
        self.parts: dict = {}
        self.rec = None
        self.connected = threading.Event()
        self.on_ble = lambda m: None  # set by a UI: {"type": "ble", "state": ..., "name": ...}
        self.on_link = lambda: None   # set by run(): resend HELLO and the nonce on every (re)connect
        if record:
            os.makedirs(record, exist_ok=False)
            self.evlog = open(os.path.join(record, "events.jsonl"), "w")
            self.rec = True
            if usb:  # read-only copy of the band's USB stream for the analysis (raw samples never go over BLE)
                self.usb = BandUSB.__new__(BandUSB)
                self.usb.s = serial.Serial(usb, 921600, timeout=0.05)
                self.usb.rec = open(os.path.join(record, "band.log"), "w")
                self.usb.lock, self.usb.offs, self.usb.pages, self.usb.auth = threading.Lock(), deque(), None, deque()
                self.usb.key = self.usb.device = None
                self.usb.on_link = lambda: None
                self.usb.stat = ""
                threading.Thread(target=self.usb._read, daemon=True).start()
        threading.Thread(target=lambda: asyncio.run(self._main()), daemon=True).start()

    # -- clock and commands (same as BandUSB)
    def band_us(self, perf_ns: int) -> int | None:
        with self.lock:
            if not self.offs:
                return None
            off = min(o for _, o in self.offs)
        return perf_ns // 1000 - off

    def send(self, b: bytes):
        with self.lock:
            if len(self.out) < 4000:  # the writer is stuck: drop rather than grow
                self.out.append(b)

    sign_auth = BandUSB.sign_auth

    def wait_key(self, timeout=30.0):
        if not self.connected.wait(timeout):
            raise RuntimeError("no Perplex band found over Bluetooth")

    # -- BLE
    def _on_data(self, _s, data: bytearray):
        now = time.perf_counter_ns() // 1000
        b = bytes(data)
        if b[0] == 0x04 and len(b) == 17:          # BEACON: band clock
            t = struct.unpack_from("<Q", b, 1)[0]
            with self.lock:
                self.offs.append((now, now - t))
                while self.offs and now - self.offs[0][0] > 5_000_000:
                    self.offs.popleft()
        elif b[0] == 0x07 and len(b) > 9:           # PART of a PAGE
            seq, total, off = struct.unpack_from("<IHH", b, 1)
            # keyed on (seq, total) and dropped after 3 s: after a rewind (HELLO, reboot) the same seq comes
            # again, and an old half page must never be merged into the new one
            first, buf, got = self.parts.setdefault((seq, total), (now, bytearray(total), set()))
            buf[off:off + len(b) - 9] = b[9:]
            got.add(off)
            if sum(min(170, total - o) for o in got) >= total:
                del self.parts[(seq, total)]
                page = bytes(buf)
                _queue_page(self, (page[:192].hex(), page[192:256].hex(), page[256:].hex()))
            for k in [k for k, v in self.parts.items() if now - v[0] > 3_000_000]:
                del self.parts[k]
        elif b[0] == 0x08 and len(b) == 65:         # AUTH signature
            self.auth.append(b[1:].hex())

    async def _main(self):
        from bleak import BleakClient, BleakScanner
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "relay"))
        try:
            import perplex_wire as W  # main renamed MYOSIG to Perplex
        except ImportError:
            import myosig_wire as W
        while True:
            try:
                dev = await BleakScanner.find_device_by_filter(
                    lambda d, ad: (self.SVC in [u.lower() for u in ad.service_uuids] or (d.name or "").startswith(("PERPLEX", "MYOSIG")))  # MYOSIG: firmware older than the rename
                    and (self.want is None or self.want in (d.name, d.address)), timeout=10.0)
                if dev is None:
                    continue
                async with BleakClient(dev) as c:
                    self.key = bytes(await c.read_gatt_char(self.KEY))
                    self.device = "0x" + W.device_id_of(self.key[1:33], self.key[33:]).hex()
                    self._reset_link()  # the band may have rebooted: old clock, commands and half pages are void
                    await c.start_notify(self.DATA, self._on_data)
                    await c.write_gatt_char(self.CMD, b"raw=0", response=True)
                    self.on_link()  # run(): HELLO + nonce, so the band carries on the verifier's chain
                    self.connected.set()
                    print(f"bluetooth: {dev.name} connected")
                    self.on_ble({"type": "ble", "state": "connected", "name": dev.name})
                    while c.is_connected:
                        with self.lock:
                            batch, self.out = list(self.out), deque()
                        evs = [b[1:] for b in batch if b[0] == 0x16]
                        for b in batch:
                            if b[0] != 0x16:
                                await c.write_gatt_char(self.CMD, b, response=True)
                        for i in range(0, len(evs), 8):  # 8 inputs per write (2 + 8 x 21 = 170 B)
                            chunk = evs[i:i + 8]
                            await c.write_gatt_char(self.CMD, bytes([0x17, len(chunk)]) + b"".join(chunk), response=False)
                        if not batch:
                            await asyncio.sleep(0.005)
            except Exception as exc:
                print("bluetooth:", exc)
                await asyncio.sleep(2.0)
            finally:
                if self.connected.is_set():
                    self.connected.clear()
                    print("bluetooth: disconnected, searching again")
                    self.on_ble({"type": "ble", "state": "disconnected"})
                self._reset_link()  # no clock while down: inputs are counted as late, not queued without bound

    def _reset_link(self):
        with self.lock:
            self.offs.clear()
            self.out.clear()
        self.parts.clear()


class Inputs:
    """OS input hooks -> EVENT2 to the band, immediately (the band refuses anything older than 400 ms)."""

    def __init__(self, band: BandUSB):
        self.band = band
        self.next_id = int.from_bytes(os.urandom(3), "big") + 1  # a restarted relay must not reuse recent ids
        self.mv = None             # [t_first_ns, dx, dy, injected]
        self.wh = None             # same, for the wheel
        self.last_xy = None
        self.pos = (0.0, 0.0)         # cursor position, summed from the moves (for the recording)
        self.lock = threading.Lock()
        self.counts = {"move": 0, "btn_down": 0, "btn_up": 0, "key_down": 0, "key_up": 0, "wheel": 0, "late": 0}

    def _emit(self, perf_ns, kind, src="mouse", btn="none", kc="none", dx=0, dy=0, injected=False):
        t = self.band.band_us(perf_ns)
        if t is None:  # no band clock (Bluetooth down): the input cannot be judged, so count it
            self.counts["late"] += 1
            return
        with self.lock:
            i = self.next_id
            self.next_id += 1
        clamp = lambda v: max(-32768, min(32767, int(round(v))))
        self.band.send(struct.pack("<BIQBBBBhhB", 0x16, i, t, KINDS[kind], SRC.get(src, 0), BTN.get(btn, 0), KC[kc],
                                   clamp(dx), clamp(dy), 1 if injected else 0))
        self.counts[kind] += 1
        if getattr(self.band, "rec", None):  # classes and times only, never the key
            d = {"t_ns": perf_ns, "id": i, "kind": {"btn_down": "click"}.get(kind, kind), "button": btn, "key_class": kc,
                 "dx": dx, "dy": dy, "injected": bool(injected), "band_us": t}
            if kind == "move":
                d.update(x=self.pos[0], y=self.pos[1])
            self.band.evlog.write(json.dumps(d) + "\n")
            self.band.evlog.flush()

    def flush_moves(self, force=False):
        now = time.perf_counter_ns()
        with self.lock:
            m = self.mv
            if m is None or (not force and now - m[0] < MOVE_NS):
                return
            self.mv = None
        self.pos = (self.pos[0] + m[1], self.pos[1] + m[2])
        self._emit(m[0] + MOVE_NS if not force else now, "move", dx=m[1], dy=m[2], injected=m[3])

    def on_move(self, x, y, injected=False):
        now = time.perf_counter_ns()
        if self.last_xy is None:
            self.last_xy = (x, y)
            return
        dx, dy = x - self.last_xy[0], y - self.last_xy[1]
        self.last_xy = (x, y)
        self.flush_moves()
        with self.lock:
            if self.mv is None:
                self.mv = [now, 0.0, 0.0, False]
            self.mv[1] += dx
            self.mv[2] += dy
            self.mv[3] = self.mv[3] or bool(injected)

    def on_click(self, x, y, button, pressed, injected=False):
        now = time.perf_counter_ns()
        self.flush_moves(force=True)
        self._emit(now, "btn_down" if pressed else "btn_up", btn=getattr(button, "name", "left"), injected=injected)

    def on_scroll(self, x, y, dx, dy, injected=False):
        now = time.perf_counter_ns()
        self.flush_wheel()
        with self.lock:
            if self.wh is None:
                self.wh = [now, 0.0, 0.0, False]
            self.wh[1] += dx * 120
            self.wh[2] += dy * 120
            self.wh[3] = self.wh[3] or bool(injected)

    def flush_wheel(self, force=False):
        now = time.perf_counter_ns()
        with self.lock:
            w = self.wh
            if w is None or (not force and now - w[0] < WHEEL_NS):
                return
            self.wh = None
        self._emit(w[0], "wheel", dx=w[1], dy=w[2], injected=w[3])  # at the first tick: that is when the finger moved

    def start(self):
        from pynput import keyboard, mouse
        held = set()  # physical keys (vk): Shift+a then release Shift then a must not leave 'A' stuck

        def press(key, injected=False):
            k = _vk(key) if _vk(key) is not None else key
            if k in held:  # auto-repeat
                return
            held.add(k)
            self._emit(time.perf_counter_ns(), "key_down", src="keyboard", kc=key_class(key), injected=injected)

        def release(key, injected=False):
            held.discard(_vk(key) if _vk(key) is not None else key)
            self._emit(time.perf_counter_ns(), "key_up", src="keyboard", kc=key_class(key), injected=injected)

        ls = [mouse.Listener(on_move=self.on_move, on_click=self.on_click, on_scroll=self.on_scroll),
              keyboard.Listener(on_press=press, on_release=release)]
        for li in ls:
            li.start()

        def ticker():
            while True:
                time.sleep(0.004)
                self.flush_moves()
                self.flush_wheel()
        threading.Thread(target=ticker, daemon=True).start()
        return ls


# Cloudflare refuses Python's default client names (error 1010, "browser signature banned"): say who we are
UA = "Perplex-App/0.1 (+https://github.com/Bogdan-ca/Hackitall2026)"


def http(method, url, body=None, headers=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"content-type": "application/json", "user-agent": UA, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return {"error": e.read().decode(errors="replace"), "status": e.code}


class LoginRefused(RuntimeError):
    """The verifier answered and said no (unknown band, bad signature): retrying will not help."""


def login(band: BandUSB, base: str) -> str:
    c = http("POST", f"{base}/v1/devices/{band.device}/challenge", {})
    if "challenge" not in c:
        raise LoginRefused(f"challenge refused: {c}  (run 'register' first?)")
    sig = band.sign_auth(c["challenge"])
    r = http("POST", f"{base}/v1/devices/{band.device}/auth", {"challenge": c["challenge"], "sig": sig})
    if "token" not in r:
        raise LoginRefused(f"login refused: {r}")
    return r["token"]


def _queue_page(band, item):
    q, loop = band.pages, band.loop  # read once: run() may clear them from another thread
    if q is None or loop is None or loop.is_closed():
        return
    try:
        loop.call_soon_threadsafe(q.put_nowait, item)
    except RuntimeError:  # loop closed between the check and the call
        pass


class Chain:
    """Where the verifier's chain stands, so a dropped link (verifier or Bluetooth) never breaks it.

    sent: pages sent but not yet acked, in order; on a new verifier connection the ones it lacks go again.
    last: the newest page the band gave us (seq, sha256 of its core); on a Bluetooth reconnect the band gets
    HELLO last+1, so pages signed while the link was down (lost) or a reboot (seq back at 0) leave no gap."""

    def __init__(self, band):
        self.band = band
        self.lock = threading.Lock()
        self.sent: dict[int, tuple] = {}
        self.ack: tuple[int, bytes] | None = None   # verifier: last_seq, last_digest
        self.last: tuple[int, bytes] | None = None  # band: newest page received
        self.nonce: bytes | None = None
        self.rewound_at = 0.0

    def hello_band(self, seq: int, digest: bytes):
        self.band.send(b"\x13" + struct.pack("<Q", seq + 1) + digest)
        if self.nonce:
            self.band.send(b"\x12" + self.nonce)

    def on_band_link(self):  # Bluetooth (re)connected
        with self.lock:
            at = self.last or self.ack
        if at:
            self.hello_band(*at)

    def on_page(self, core_hex: str):
        import hashlib
        core = bytes.fromhex(core_hex)
        with self.lock:
            self.last = (int.from_bytes(core[33:41], "big"), hashlib.sha256(core).digest())

    def on_verifier_hello(self, last_seq, last_digest) -> list:
        """Returns the pages to send again; rewinds the band when they cannot continue the chain."""
        seq = -1 if last_seq is None else int(last_seq)
        dg = bytes.fromhex((last_digest or "0x" + "00" * 32)[2:])
        with self.lock:
            self.ack = (seq, dg)
            self.sent = {k: v for k, v in self.sent.items() if k > seq}
            keep = sorted(self.sent)
            if keep and keep[0] == seq + 1:
                return [self.sent[k] for k in keep]
            self.sent.clear()
            self.last = (seq, dg)
        self.rewind(seq, dg)
        return []

    def rewind(self, seq, dg):
        q = self.band.pages
        while q is not None and not q.empty():  # built on the old chain: void
            q.get_nowait()
        self.rewound_at = time.time()
        self.hello_band(seq, dg)

    def on_ack(self, m):
        seq = m.get("seq")
        with self.lock:
            item = self.sent.pop(seq, None) if seq is not None else None
            if m.get("ok") and item is not None:
                self.ack = (seq, item[3])
            at = self.ack
        # a reboot of the band restarts its seq at 0: put it back on the chain (once, not for every queued page)
        if not m.get("ok") and m.get("error") == "replay" and at and time.time() - self.rewound_at > 3:
            with self.lock:
                self.sent.clear()
                self.last = at
            self.rewind(*at)


async def run(args, band, on_status=None):
    """Relay until cancelled. A lost verifier connection is retried with a fresh login (backoff 1-15 s);
    status {"type": "reconnecting", "error": str, "in_s": int} says so."""
    base = args.verifier.rstrip("/")
    status = on_status or (lambda m: None)
    band.loop = asyncio.get_running_loop()
    band.pages = asyncio.Queue()
    chain = Chain(band)
    band.on_link = chain.on_band_link
    inputs = Inputs(band)
    listeners = [] if args.no_hooks else inputs.start()
    try:  # whatever happens, stop the hooks, or the next run() doubles every input
        coded, delay = False, 1
        while True:
            try:
                token = await asyncio.to_thread(login, band, base)
                if not coded:
                    code = await asyncio.to_thread(http, "POST", f"{base}/v1/link/code", {}, {"authorization": f"Bearer {token}"})
                    print(f"band {band.device[:18]}…  (pages signed on the band)\n\n   cod de legare: {code.get('code')}   (valabil 5 minute)\n")
                    status({"type": "link_code", "code": code.get("code")})
                    coded = True
                url = base.replace("http", "ws", 1) + f"/v1/devices/{band.device}/app?token={token}"
                await _serve(args, band, inputs, chain, url, status)
            except (asyncio.CancelledError, LoginRefused):
                raise
            except Exception as exc:  # verifier down or restarted, socket dropped: log in again and carry on
                msg = f"{type(exc).__name__}: {exc}"[:200]
                print(f"verifier: {msg}; again in {delay} s")
                status({"type": "reconnecting", "error": msg, "in_s": delay})
                await asyncio.sleep(delay)
                delay = min(delay * 2, 15)
                continue
            delay = 1
    finally:
        for li in listeners:
            li.stop()
        band.on_link = lambda: None
        band.pages = None  # band threads stop queueing into this (soon closed) loop
        band.loop = None


async def _serve(args, band, inputs, chain, url, status):
    import hashlib
    import websockets
    async with websockets.connect(url, max_size=2 ** 22, user_agent_header=UA) as ws:
        ready = asyncio.Event()
        resend: list = []

        async def reader():
            async for raw in ws:
                m = json.loads(raw)
                if m["type"] == "hello":
                    resend[:] = chain.on_verifier_hello(m.get("last_seq"), m.get("last_digest"))
                    ready.set()
                elif m["type"] == "nonce":
                    chain.nonce = bytes.fromhex(m["nonce"][2:])
                    band.send(b"\x12" + chain.nonce)
                elif m["type"] == "page_ack":
                    chain.on_ack(m)
                    status({"type": "page_ack", "ok": bool(m.get("ok")), "seq": m.get("seq"), "error": m.get("error")})
                    if not m.get("ok"):
                        print("page refused:", m.get("error"), m.get("seq"))
                    elif args.verbose:
                        print("page ok", m.get("seq"))
                elif m["type"] in ("session_start", "session_end"):
                    print(">>", m)
                    status({"type": m["type"], "session_id": m.get("session_id"), "pass": m.get("pass")})
            raise ConnectionError("the verifier closed the connection")

        async def clock():
            while True:  # band ms -> UTC ms, for the verifier (every second: a reconnected band needs it soon)
                t = band.band_us(time.perf_counter_ns())
                if t is not None:
                    band.send(b"\x14" + struct.pack("<q", int(time.time() * 1000) - t // 1000))
                await asyncio.sleep(1)

        async def send(item):
            core, sig, ev, _ = item
            await ws.send(json.dumps({"type": "page", "core": "0x" + core, "sig": "0x" + sig, "events": "0x" + ev}))

        async def sender():
            await ready.wait()
            for item in resend:  # pages the verifier never acked, before anything new
                await send(item)
            while True:
                core, sig, ev = await band.pages.get()
                chain.on_page(core)
                seq = int(core[66:82], 16)
                item = (core, sig, ev, hashlib.sha256(bytes.fromhex(core)).digest())
                with chain.lock:
                    chain.sent[seq] = item
                await send(item)
                n_ev, n_b, n_i = struct.unpack(">HHH", bytes.fromhex(core[290:302]))
                status({"type": "page", "seq": seq, "n_ev": n_ev, "n_bound": n_b, "n_inj": n_i})
                status({"type": "counts", **inputs.counts})
                if n_ev or args.verbose:
                    print(f"page {seq:>6}  ev {n_ev:>3}  bound {n_b:>3}  injected {n_i:>3}  {dict((k, v) for k, v in inputs.counts.items() if v)}")

        tasks = [asyncio.create_task(f()) for f in (reader, clock, sender)]
        try:
            done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for d in done:
                d.result()  # raises what ended it
        finally:
            for t in tasks:
                t.cancel()


def main():
    ap = argparse.ArgumentParser(description="Perplex relay: band-signed pages to the verifier")
    ap.add_argument("cmd", choices=["register", "code", "run"])
    ap.add_argument("--port", help="USB port of the band (test path; without it the relay uses Bluetooth)")
    ap.add_argument("--ble", nargs="?", const="", help="Bluetooth (default when no --port); optional band name")
    ap.add_argument("--usb-record", help="with Bluetooth and --record: also save the band's USB stream (read only)")
    ap.add_argument("--verifier", default=os.environ.get("VERIFIER_URL", "http://localhost:8787"))
    ap.add_argument("--admin-secret", default=os.environ.get("ADMIN_SECRET", "dev-admin-secret"))
    ap.add_argument("--no-hooks", action="store_true", help="no OS input (pages carry no events): pipeline test")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--record", help="folder for band.log + events.jsonl (classes and times only)")
    a = ap.parse_args()
    if a.port and a.ble is None:
        band = BandUSB(a.port, record=a.record)
    else:
        band = BandBLE(a.ble or None, record=a.record, usb=a.usb_record)
    band.wait_key()
    base = a.verifier.rstrip("/")
    if a.cmd == "register":
        x, y = band.key[1:33], band.key[33:]
        print(json.dumps(http("POST", f"{base}/v1/admin/devices", {"x": "0x" + x.hex(), "y": "0x" + y.hex()},
                              {"x-admin-secret": a.admin_secret}), indent=2))
    elif a.cmd == "code":
        tok = login(band, base)
        print("cod de legare:", http("POST", f"{base}/v1/link/code", {}, {"authorization": f"Bearer {tok}"}).get("code"))
    else:
        try:
            asyncio.run(run(a, band))
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    sys.exit(main())
