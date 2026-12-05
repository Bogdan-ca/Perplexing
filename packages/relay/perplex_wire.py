"""PERPLEX wire formats in Python (PageCore, InputEvent, device id, signatures).

Byte-for-byte the same as packages/schema/perplex.js; test_wire.py checks it against packages/schema/vectors.json.
Needs: pip install cryptography
"""
import hashlib
import struct

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature, encode_dss_signature
from cryptography.exceptions import InvalidSignature

CORE_LEN, CORE_VER, EVENT_LEN = 192, 1, 24
KINDS = ['move', 'btn_down', 'btn_up', 'key_down', 'key_up', 'wheel']
SRCS = ['unknown', 'mouse', 'touchpad', 'keyboard']
KEY_CLASSES = ['none', 'letter', 'digit', 'space', 'enter', 'backspace', 'modifier', 'other']
BUTTONS = ['none', 'left', 'right', 'middle', 'x1', 'x2']
LIVE = {'pulse_ok': 1, 'contact_ok': 2, 'consistency_ok': 4, 'unlocked': 8}
P256_N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551

# ---------------------------------------------------------------- keccak-256 (Ethereum's, not SHA3-256)

_RC = [0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000, 0x000000000000808B,
       0x0000000080000001, 0x8000000080008081, 0x8000000000008009, 0x000000000000008A, 0x0000000000000088,
       0x0000000080008009, 0x000000008000000A, 0x000000008000808B, 0x800000000000008B, 0x8000000000008089,
       0x8000000000008003, 0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
       0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008]
_ROT = [[0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61], [28, 55, 25, 21, 56], [27, 20, 39, 8, 14]]
_M = (1 << 64) - 1


def _rol(v, n):
    return ((v << n) | (v >> (64 - n))) & _M if n else v


def _keccak_f(a):
    for rc in _RC:
        c = [a[x][0] ^ a[x][1] ^ a[x][2] ^ a[x][3] ^ a[x][4] for x in range(5)]
        d = [c[(x - 1) % 5] ^ _rol(c[(x + 1) % 5], 1) for x in range(5)]
        a = [[a[x][y] ^ d[x] for y in range(5)] for x in range(5)]
        b = [[0] * 5 for _ in range(5)]
        for x in range(5):
            for y in range(5):
                b[y][(2 * x + 3 * y) % 5] = _rol(a[x][y], _ROT[x][y])
        a = [[b[x][y] ^ ((~b[(x + 1) % 5][y]) & b[(x + 2) % 5][y]) for y in range(5)] for x in range(5)]
        a[0][0] ^= rc
    return a


def keccak256(data: bytes) -> bytes:
    rate = 136
    msg = bytearray(data) + b'\x01'
    while len(msg) % rate:
        msg.append(0)
    msg[-1] |= 0x80
    a = [[0] * 5 for _ in range(5)]
    for off in range(0, len(msg), rate):
        for i in range(rate // 8):
            a[i % 5][i // 5] ^= int.from_bytes(msg[off + 8 * i:off + 8 * i + 8], 'little')
        a = _keccak_f(a)
    return b''.join(a[i % 5][i // 5].to_bytes(8, 'little') for i in range(4))


# ---------------------------------------------------------------- helpers

def hx(b: bytes) -> str:
    return '0x' + b.hex()


def unhex(s: str) -> bytes:
    return bytes.fromhex(s[2:] if s.startswith('0x') else s)


def sha256(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()


def group_of(kind: str) -> int:
    k = KINDS.index(kind)
    return 0 if k == 0 else 1 if k <= 2 else 2 if k <= 4 else 3


def _clamp16(v):
    return max(-32768, min(32767, int(round(v or 0))))


# ---------------------------------------------------------------- InputEvent (24 bytes, big-endian)

def encode_event(e: dict) -> bytes:
    return struct.pack(
        '>IQBBBBhhBBBB',
        e['id'] & 0xFFFFFFFF, int(round(e['t'])),
        KINDS.index(e['kind']), SRCS.index(e.get('src', 'unknown')), BUTTONS.index(e.get('btn', 'none')),
        KEY_CLASSES.index(e.get('key_class', 'none')), _clamp16(e.get('dx')), _clamp16(e.get('dy')),
        1 if e.get('injected') else 0, 1 if e.get('bound') else 0, max(0, min(100, int(e.get('conf', 0)))), 0)


def encode_events(events) -> bytes:
    return b''.join(encode_event(e) for e in events)


def count_events(events):
    c = {'n_ev': len(events), 'n_bound': 0, 'n_inj': 0, 'by_kind': [[0, 0] for _ in range(4)]}
    for e in events:
        g = c['by_kind'][group_of(e['kind'])]
        g[0] += 1
        if e.get('bound'):
            c['n_bound'] += 1
            g[1] += 1
        if e.get('injected'):
            c['n_inj'] += 1
    return c


def human_score(c, live=0):
    if c['n_ev']:
        return round(100 * c['n_bound'] / c['n_ev'])
    return 100 if (live & 1 and live & 2) else 0


# ---------------------------------------------------------------- PageCore (192 bytes, big-endian)

def encode_core(device_id: bytes, seq: int, t0: int, t1: int, utc_off: int, nonce: bytes, prev: bytes, ev_hash: bytes,
                counts: dict, human: int, owner: int = 0, live: int = 0, model: bytes = b'SIM0') -> bytes:
    assert len(device_id) == 32 and len(nonce) == 16 and len(prev) == 32 and len(ev_hash) == 32
    by = [v for g in counts['by_kind'] for v in g]
    core = (struct.pack('>B', CORE_VER) + device_id + struct.pack('>QQQq', seq, int(t0), int(t1), int(utc_off))
            + nonce + prev + ev_hash + struct.pack('>HHH', counts['n_ev'], counts['n_bound'], counts['n_inj'])
            + struct.pack('>8H', *by) + struct.pack('>BBB', human, owner, live) + model.ljust(4, b'\0')[:4])
    core += b'\0' * (CORE_LEN - len(core))
    assert len(core) == CORE_LEN
    return core


def build_core(device_id, seq, t0, t1, nonce, prev, events, owner=0, live=0, model=b'SIM0', utc_off=0, human=None):
    counts = count_events(events)
    ev_bytes = encode_events(events)
    core = encode_core(device_id, seq, t0, t1, utc_off, nonce, prev, sha256(ev_bytes), counts,
                       human_score(counts, live) if human is None else human, owner, live, model)
    return core, ev_bytes


# ---------------------------------------------------------------- keys and signatures

def device_id_of(x: bytes, y: bytes) -> bytes:
    return keccak256(x + y)


def public_xy(key) -> tuple:
    n = key.public_key().public_numbers()
    return n.x.to_bytes(32, 'big'), n.y.to_bytes(32, 'big')


def sign(key, message: bytes) -> bytes:
    """ECDSA P-256 over SHA-256(message), returned as r || s with s in the low half (what the contract wants)."""
    r, s = decode_dss_signature(key.sign(message, ec.ECDSA(hashes.SHA256())))
    if s > P256_N // 2:
        s = P256_N - s
    return r.to_bytes(32, 'big') + s.to_bytes(32, 'big')


def verify(x: bytes, y: bytes, message: bytes, sig: bytes) -> bool:
    r, s = int.from_bytes(sig[:32], 'big'), int.from_bytes(sig[32:], 'big')
    if not (0 < s <= P256_N // 2):
        return False
    pub = ec.EllipticCurvePublicNumbers(int.from_bytes(x, 'big'), int.from_bytes(y, 'big'), ec.SECP256R1()).public_key()
    try:
        pub.verify(encode_dss_signature(r, s), message, ec.ECDSA(hashes.SHA256()))
        return True
    except InvalidSignature:
        return False


def auth_message(challenge_hex: str) -> bytes:
    return f'MYOSIG/auth/v1:{challenge_hex}'.encode()


def new_key():
    return ec.generate_private_key(ec.SECP256R1())


def key_to_pem(key) -> str:
    return key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                             serialization.NoEncryption()).decode()


def key_from_pem(pem: str):
    return serialization.load_pem_private_key(pem.encode(), password=None)


def key_from_jwk(jwk: dict):
    import base64
    d = int.from_bytes(base64.urlsafe_b64decode(jwk['d'] + '=='), 'big')
    return ec.derive_private_key(d, ec.SECP256R1())
