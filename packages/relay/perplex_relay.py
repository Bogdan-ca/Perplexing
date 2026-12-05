"""PERPLEX reference relay: the laptop side of the band, until the Tauri app takes over.

What it does, every second:
  1. Hooks every mouse and keyboard event in Windows (WH_MOUSE_LL / WH_KEYBOARD_LL) and reads the OS
     "injected" flag (set by SendInput, AutoHotkey, pyautogui, remote-control tools...).
  2. Judges each event: was there a muscle burst / arm motion behind it?
       --judge sim   no sensors: every non-injected event counts as bound (for testing the pipeline only)
       --judge hub   reads the hub frames (USB serial) and applies simple rules (piezo onset before a
                     click/key, arm motion around a move). Cristiana's model replaces these rules.
  3. Builds the 1-second page (PageCore, 192 bytes), signs it with the band key (ECDSA P-256) and sends it
     to the verifier with the event list.

Keys are classified (letter, digit, ...) inside the hook and the key code is dropped there: it never
leaves this process. Hackathon note: the band key lives in a file on this laptop. In the product it lives
in the watch and the watch signs.

Usage:
  pip install cryptography websockets          (+ pyserial for --judge hub)
  python perplex_relay.py init                   create the band key (~/.myosig/band.json)
  python perplex_relay.py register               register it with the verifier and on-chain (admin secret)
  python perplex_relay.py code                   print a 6-digit code to link an exam account
  python perplex_relay.py run [--judge hub --port COM7] [--block-injected]
"""
import argparse
import asyncio
import ctypes
import json
import os
import struct
import sys
import threading
import time
import urllib.request
from collections import deque

sys.path.insert(0, os.path.dirname(__file__))
import perplex_wire as W  # noqa: E402

STATE = os.path.join(os.path.expanduser('~'), '.myosig', 'band.json')


def load_dotenv(path=os.path.join(os.path.dirname(__file__), '..', '..', '.env')):
    """Same repo-root .env as the verifier (ADMIN_SECRET, VERIFIER_URL). Never committed."""
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            k, _, v = line.strip().partition('=')
            if k and not k.startswith('#') and k not in os.environ:
                os.environ[k] = v.strip().strip('"\'')


load_dotenv()


# ============================================================== band key and state

class Band:
    def __init__(self, path=STATE):
        self.path = path
        if not os.path.exists(path):
            raise SystemExit(f'no band key at {path}: run "python perplex_relay.py init" first')
        self.d = json.load(open(path, encoding='utf-8'))
        self.key = W.key_from_pem(self.d['private_pem'])
        self.x, self.y = W.public_xy(self.key)
        self.id = W.device_id_of(self.x, self.y)
        self.lock = threading.Lock()

    @staticmethod
    def init(path=STATE):
        if os.path.exists(path):
            print(f'key already exists: {path}')
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            json.dump({'private_pem': W.key_to_pem(W.new_key()), 'seq': 0, 'prev': '0x' + '00' * 32}, open(path, 'w'))
            print(f'new band key: {path}')
        b = Band(path)
        print('device_id', W.hx(b.id))
        print('x        ', W.hx(b.x))
        print('y        ', W.hx(b.y))
        return b

    def save(self):
        with self.lock:
            tmp = self.path + '.tmp'
            json.dump(self.d, open(tmp, 'w'))
            os.replace(tmp, self.path)


def http(method, url, body=None, headers=None):
    req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={'content-type': 'application/json', **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return json.loads(e.read() or b'{}')


def login(band, base):
    c = http('POST', f'{base}/v1/devices/{W.hx(band.id)}/challenge', {})
    if 'challenge' not in c:
        raise SystemExit(f'login failed: {c.get("error")} (register the band first)')
    sig = W.sign(band.key, W.auth_message(c['challenge']))
    r = http('POST', f'{base}/v1/devices/{W.hx(band.id)}/auth', {'challenge': c['challenge'], 'sig': W.hx(sig)})
    if 'token' not in r:
        raise SystemExit(f'login failed: {r.get("error")}')
    return r['token']


# ============================================================== Windows input hooks

VK_LETTER = range(0x41, 0x5B)
VK_DIGIT = list(range(0x30, 0x3A)) + list(range(0x60, 0x6A))
VK_MOD = {0x10, 0x11, 0x12, 0x14, 0x5B, 0x5C, 0xA0, 0xA1, 0xA2, 0xA3, 0xA4, 0xA5}


def key_class(vk):
    if vk in VK_LETTER:
        return 'letter'
    if vk in VK_DIGIT:
        return 'digit'
    return {0x20: 'space', 0x0D: 'enter', 0x08: 'backspace'}.get(vk, 'modifier' if vk in VK_MOD else 'other')


class Hooks(threading.Thread):
    """Global low-level hooks. Each event: {t (epoch ms), kind, btn?, key_class?, dx, dy, injected}."""

    def __init__(self, block_injected=False):
        super().__init__(daemon=True)
        self.events = deque()
        self.block = block_injected
        self.last_pt = None
        self.counts = {'mouse': 0, 'keyboard': 0, 'injected': 0, 'blocked': 0}

    def run(self):
        from ctypes import wintypes as wt
        user32 = ctypes.WinDLL('user32', use_last_error=True)
        kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
        LRESULT = ctypes.c_ssize_t
        HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wt.WPARAM, wt.LPARAM)

        class MSLL(ctypes.Structure):
            _fields_ = [('x', ctypes.c_long), ('y', ctypes.c_long), ('mouseData', wt.DWORD), ('flags', wt.DWORD),
                        ('time', wt.DWORD), ('extra', ctypes.c_size_t)]

        class KBDLL(ctypes.Structure):
            _fields_ = [('vk', wt.DWORD), ('scan', wt.DWORD), ('flags', wt.DWORD), ('time', wt.DWORD), ('extra', ctypes.c_size_t)]

        user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wt.HINSTANCE, wt.DWORD]
        user32.SetWindowsHookExW.restype = ctypes.c_void_p
        user32.CallNextHookEx.argtypes = [ctypes.c_void_p, ctypes.c_int, wt.WPARAM, wt.LPARAM]
        user32.CallNextHookEx.restype = LRESULT
        kernel32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
        kernel32.GetModuleHandleW.restype = wt.HMODULE

        BTN = {0x201: ('btn_down', 'left'), 0x202: ('btn_up', 'left'), 0x204: ('btn_down', 'right'), 0x205: ('btn_up', 'right'),
               0x207: ('btn_down', 'middle'), 0x208: ('btn_up', 'middle')}

        def mouse(n, w, l):
            if n == 0:
                m = ctypes.cast(l, ctypes.POINTER(MSLL)).contents
                inj = bool(m.flags & 0x03)  # LLMHF_INJECTED | LLMHF_LOWER_IL_INJECTED
                t = time.time() * 1000
                ev = None
                if w == 0x200:
                    dx, dy = (0, 0) if self.last_pt is None else (m.x - self.last_pt[0], m.y - self.last_pt[1])
                    self.last_pt = (m.x, m.y)
                    ev = {'t': t, 'kind': 'move', 'dx': dx, 'dy': dy}
                elif w in BTN:
                    ev = {'t': t, 'kind': BTN[w][0], 'btn': BTN[w][1]}
                elif w in (0x20B, 0x20C):
                    ev = {'t': t, 'kind': 'btn_down' if w == 0x20B else 'btn_up', 'btn': 'x1' if (m.mouseData >> 16) == 1 else 'x2'}
                elif w in (0x20A, 0x20E):
                    d = ctypes.c_short(m.mouseData >> 16).value
                    ev = {'t': t, 'kind': 'wheel', 'dx': d if w == 0x20E else 0, 'dy': d if w == 0x20A else 0}
                if ev:
                    ev.update(src='mouse', injected=inj)
                    self.events.append(ev)
                    self.counts['mouse'] += 1
                    self.counts['injected'] += inj
                    if inj and self.block:
                        self.counts['blocked'] += 1
                        return 1
            return user32.CallNextHookEx(None, n, w, l)

        def keyboard(n, w, l):
            if n == 0 and w in (0x100, 0x101, 0x104, 0x105):
                k = ctypes.cast(l, ctypes.POINTER(KBDLL)).contents
                inj = bool(k.flags & 0x12)  # LLKHF_INJECTED | LLKHF_LOWER_IL_INJECTED
                # the key code is reduced to a class here and dropped
                self.events.append({'t': time.time() * 1000, 'kind': 'key_down' if w in (0x100, 0x104) else 'key_up',
                                    'key_class': key_class(k.vk), 'src': 'keyboard', 'injected': inj})
                self.counts['keyboard'] += 1
                self.counts['injected'] += inj
                if inj and self.block:
                    self.counts['blocked'] += 1
                    return 1
            return user32.CallNextHookEx(None, n, w, l)

        self._procs = (HOOKPROC(mouse), HOOKPROC(keyboard))  # keep references alive
        hmod = kernel32.GetModuleHandleW(None)
        if not user32.SetWindowsHookExW(14, self._procs[0], hmod, 0) or not user32.SetWindowsHookExW(13, self._procs[1], hmod, 0):
            print('could not install the input hooks', ctypes.get_last_error())
            return
        msg = wt.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))

    def take(self, until_ms):
        out = []
        while self.events and self.events[0]['t'] < until_ms:
            out.append(self.events.popleft())
        return out


def aggregate_moves(events, bin_ms=8):
    """Moves are summed per 8 ms (as in the spec); everything else passes through."""
    out, cur = [], None
    for e in events:
        if e['kind'] != 'move':
            out.append(e)
            continue
        b = int(e['t'] // bin_ms)
        if cur and cur['_b'] == b and cur['injected'] == e['injected']:
            cur['dx'] += e['dx']
            cur['dy'] += e['dy']
        else:
            cur = {**e, '_b': b}
            out.append(cur)
    for e in out:
        e.pop('_b', None)
    return out


# ============================================================== judges

class SimJudge:
    """No sensors. Every non-injected event counts as bound. Tests the pipeline only: a USB robot would pass."""
    model = b'SIM0'
    live = 0

    def judge(self, ev):
        return (not ev['injected']), (60 if not ev['injected'] else 0)


class HubJudge:
    """Reads hub frames (frame v2, 162 bytes) and applies simple rules until the trained model replaces them."""
    model = b'HUB0'
    FMT = '<2sHI' + 'H' * 70 + 'h' * 6 + 'H'

    def __init__(self, port, baud=921600, connected=0b0000001):
        import serial  # pip install pyserial
        self.ser = serial.Serial(port, baud, timeout=0.05)
        self.ser.dtr = True
        self.connected = [i for i in range(4) if connected >> i & 1] or [0]
        self.samples = deque(maxlen=6000)   # (t_ms, [piezo1..4])
        self.imu = deque(maxlen=600)        # (t_ms, gyro_mag_dps, acc_mg_dev)
        self.frames = 0
        self.live = 0
        threading.Thread(target=self._read, daemon=True).start()

    @staticmethod
    def _crc(data):
        c = 0xFFFF
        for b in data:
            c ^= b << 8
            for _ in range(8):
                c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
        return c

    def _read(self):
        buf = bytearray()
        while True:
            buf += self.ser.read(4096)
            while True:
                i = buf.find(b'\xA5\x5A')
                if i < 0 or len(buf) - i < 162:
                    if i > 0:
                        del buf[:i]
                    break
                f = bytes(buf[i:i + 162])
                v = struct.unpack(self.FMT, f)
                if self._crc(f[2:160]) != v[-1]:
                    del buf[:i + 1]
                    continue
                del buf[:i + 162]
                ta = time.time() * 1000 - 3  # arrival minus ~3 ms transfer
                an = v[3:73]
                for s in range(10):
                    self.samples.append((ta - (9 - s), [an[s * 7 + c] for c in range(4)]))
                ax, ay, az, gx, gy, gz = v[73:79]
                self.imu.append((ta, (gx * gx + gy * gy + gz * gz) ** 0.5 / 10, abs((ax * ax + ay * ay + az * az) ** 0.5 - 1000)))
                self.frames += 1

    def _burst(self, t_from, t_to):
        """Largest piezo deviation in [t_from, t_to] relative to the noise of the 2 s before it, over the wired channels."""
        base = [s for s in self.samples if t_from - 2000 <= s[0] < t_from]
        win = [s for s in self.samples if t_from <= s[0] <= t_to]
        if len(base) < 200 or not win:
            return 0.0
        best = 0.0
        for c in self.connected:
            mean = sum(s[1][c] for s in base) / len(base)
            noise = sum(abs(s[1][c] - mean) for s in base) / len(base) or 1
            peak = max(abs(s[1][c] - mean) for s in win)
            if peak >= 30:  # ignore tiny wiggles in 12-bit counts
                best = max(best, peak / noise)
        return best

    def judge(self, ev):
        t = ev['t']
        if ev['injected']:
            return False, 0
        if ev['kind'] in ('btn_down', 'key_down'):
            score = self._burst(t - 250, t - 40)       # the muscle fires before the press
        elif ev['kind'] in ('btn_up', 'key_up'):
            score = self._burst(t - 250, t + 20)
        else:
            near = [m for m in self.imu if t - 150 <= m[0] <= t + 50]
            moving = any(m[1] > 15 or m[2] > 40 for m in near)
            score = 6.0 if moving else self._burst(t - 200, t + 50)
        return score >= 5.0, int(min(100, score * 10))


# ============================================================== the page loop

async def run(args):
    import websockets
    band = Band(args.state)
    base = args.verifier.rstrip('/')
    token = await asyncio.to_thread(login, band, base)
    hooks = Hooks(block_injected=args.block_injected)
    hooks.start()
    judge = HubJudge(args.port, args.baud, int(args.connected, 0)) if args.judge == 'hub' else SimJudge()
    if args.judge == 'model':  # the trained model from ml/ (ml/judge.py); without --port it runs on a simulated band
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'ml'))
        from judge import ModelJudge
        judge = ModelJudge(args.port, args.key_context_s)
    url = base.replace('http', 'ws', 1) + f'/v1/devices/{W.hx(band.id)}/app?token={token}'
    print(f'band {W.hx(band.id)[:18]}…  judge={args.judge}  block_injected={args.block_injected}')
    code = await asyncio.to_thread(http, 'POST', f'{base}/v1/link/code', {}, {'authorization': f'Bearer {token}'})
    print(f'\n   cod de legare: {code.get("code")}   (valabil 5 minute; python perplex_relay.py code pentru altul)\n')

    async with websockets.connect(url, max_size=2 ** 22) as ws:
        state = {'nonce': None, 'session': None}
        acks = asyncio.Queue()

        async def reader():
            async for raw in ws:
                m = json.loads(raw)
                if m['type'] == 'hello' and m.get('last_seq') is not None and m['last_seq'] + 1 > band.d['seq']:
                    band.d['seq'], band.d['prev'] = m['last_seq'] + 1, m['last_digest']
                elif m['type'] == 'nonce':
                    state['nonce'] = m['nonce']
                elif m['type'] == 'session_start':
                    state['session'] = m['session_id']
                    print(f'>> exam session {m["session_id"]} started')
                elif m['type'] == 'session_end':
                    print(f'>> exam session {m["session_id"]} ended, pass={m.get("pass")}')
                    state['session'] = None
                elif m['type'] == 'page_ack':
                    await acks.put(m)

        rt = asyncio.create_task(reader())
        while state['nonce'] is None:
            await asyncio.sleep(0.05)
        t0 = int(time.time() * 1000) // 1000 * 1000
        try:
            while True:
                t1 = t0 + 1000
                await asyncio.sleep(max(0, (t1 + 60) / 1000 - time.time()))
                raw = aggregate_moves(hooks.take(t1))
                events = []
                for i, e in enumerate(raw):
                    bound, conf = judge.judge(e)
                    band.d['next_id'] = band.d.get('next_id', 0) + 1
                    events.append({**e, 'id': band.d['next_id'], 't': e['t'] * 1000, 'bound': bound, 'conf': conf})
                core, ev_bytes = W.build_core(band.id, band.d['seq'], t0, t1, W.unhex(state['nonce']), W.unhex(band.d['prev']),
                                              events, live=judge.live, model=judge.model)
                sig = W.sign(band.key, core)
                await ws.send(json.dumps({'type': 'page', 'core': W.hx(core), 'sig': W.hx(sig), 'events': W.hx(ev_bytes)}))
                ack = await asyncio.wait_for(acks.get(), 10)
                if ack.get('ok'):
                    band.d['seq'] += 1
                    band.d['prev'] = ack['digest']
                    band.save()
                else:
                    print('page refused:', ack.get('error'))
                if events or args.verbose:
                    c = W.count_events(events)
                    print(f'page {band.d["seq"] - 1:>6}  ev {c["n_ev"]:>3}  bound {c["n_bound"]:>3}  injected {c["n_inj"]:>3}'
                          f'{"  [exam]" if state["session"] else ""}{"  blocked " + str(hooks.counts["blocked"]) if hooks.counts["blocked"] else ""}')
                t0 = t1
        finally:
            rt.cancel()


def main():
    ap = argparse.ArgumentParser(description='PERPLEX reference relay (laptop side of the band)')
    ap.add_argument('cmd', choices=['init', 'register', 'code', 'run'])
    ap.add_argument('--verifier', default=os.environ.get('VERIFIER_URL', 'http://localhost:8787'))
    ap.add_argument('--state', default=STATE)
    ap.add_argument('--admin-secret', default=os.environ.get('ADMIN_SECRET', 'dev-admin-secret'))
    ap.add_argument('--judge', choices=['sim', 'hub', 'model'], default='sim')
    ap.add_argument('--key-context-s', type=float, default=0, help='--judge model: see ml/README.md (0 = off)')
    ap.add_argument('--port', help='hub serial port for --judge hub (e.g. COM7)')
    ap.add_argument('--baud', type=int, default=921600)
    ap.add_argument('--connected', default='0b0000001', help='which piezo channels are wired (bit mask, like CONNECTED in hub.ino)')
    ap.add_argument('--block-injected', action='store_true', help='strict mode: swallow injected input system-wide')
    ap.add_argument('--verbose', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'init':
        Band.init(a.state)
    elif a.cmd == 'register':
        b = Band(a.state)
        r = http('POST', f'{a.verifier.rstrip("/")}/v1/admin/devices', {'x': W.hx(b.x), 'y': W.hx(b.y)}, {'x-admin-secret': a.admin_secret})
        print(json.dumps(r, indent=2))
    elif a.cmd == 'code':
        b = Band(a.state)
        tok = login(b, a.verifier.rstrip('/'))
        print('cod de legare:', http('POST', f'{a.verifier.rstrip("/")}/v1/link/code', {}, {'authorization': f'Bearer {tok}'}).get('code'))
    else:
        if a.judge == 'hub' and not a.port:
            raise SystemExit('--judge hub needs --port COMx')
        try:
            asyncio.run(run(a))
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
