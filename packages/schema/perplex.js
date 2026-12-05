// PERPLEX wire formats, shared by the verifier (Node), the browser SDK and the tests.
// No build step: plain ES module. Crypto uses WebCrypto (crypto.subtle), present in Node >= 20 and every browser.
//
//   PageCore    192 bytes, big-endian, signed by the band (ECDSA P-256 over SHA-256, low s)
//   InputEvent   24 bytes, big-endian; a page's events are hashed into PageCore.ev_hash
//   device_id   keccak256(x || y)
//   Merkle      leaf = keccak256(sha256(core)); inner node = keccak256(sorted pair)  (OpenZeppelin MerkleProof)
//
// Full description: packages/schema/README.md
import { keccak_256 } from '@noble/hashes/sha3.js';

export const CORE_LEN = 192;
export const CORE_VER = 1;
export const EVENT_LEN = 24;

export const KINDS = ['move', 'btn_down', 'btn_up', 'key_down', 'key_up', 'wheel'];
export const SRCS = ['unknown', 'mouse', 'touchpad', 'keyboard'];
export const KEY_CLASSES = ['none', 'letter', 'digit', 'space', 'enter', 'backspace', 'modifier', 'other'];
export const BUTTONS = ['none', 'left', 'right', 'middle', 'x1', 'x2'];
/** by_kind groups, in PageCore order */
export const GROUPS = ['move', 'click', 'key', 'wheel'];
export const LIVE = { pulse_ok: 1, contact_ok: 2, consistency_ok: 4, unlocked: 8 };

/** P-256 group order */
export const P256_N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551n;

// PageCore offsets
export const OFF = {
  ver: 0, device_id: 1, seq: 33, t0: 41, t1: 49, utc_off: 57, nonce: 65, prev: 81, ev_hash: 113,
  n_ev: 145, n_bound: 147, n_inj: 149, by_kind: 151, human: 167, owner: 168, live: 169, model: 170, reserved: 174,
};

// ------------------------------------------------------------------ bytes

export function toHex(u8) {
  let s = '0x';
  for (const b of u8) s += b.toString(16).padStart(2, '0');
  return s;
}

export function fromHex(h) {
  if (h instanceof Uint8Array) return h;
  const s = h.startsWith('0x') ? h.slice(2) : h;
  if (s.length % 2) throw new Error('odd hex length');
  const out = new Uint8Array(s.length / 2);
  for (let i = 0; i < out.length; i++) {
    const v = parseInt(s.substr(i * 2, 2), 16);
    if (Number.isNaN(v)) throw new Error('bad hex');
    out[i] = v;
  }
  return out;
}

export function concat(...parts) {
  const n = parts.reduce((a, p) => a + p.length, 0);
  const out = new Uint8Array(n);
  let o = 0;
  for (const p of parts) { out.set(p, o); o += p.length; }
  return out;
}

export function equalBytes(a, b) {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a[i] ^ b[i];
  return d === 0;
}

function fixed(h, n, name) {
  const b = h == null ? new Uint8Array(n) : fromHex(h);
  if (b.length !== n) throw new Error(`${name}: expected ${n} bytes, got ${b.length}`);
  return b;
}

const enumIdx = (list, v, name) => {
  if (typeof v === 'number') return v;
  const i = list.indexOf(v ?? list[0]);
  if (i < 0) throw new Error(`unknown ${name}: ${v}`);
  return i;
};

export const groupOf = (kind) => {
  const k = enumIdx(KINDS, kind, 'kind');
  return k === 0 ? 0 : k <= 2 ? 1 : k <= 4 ? 2 : 3;
};

// ------------------------------------------------------------------ hashes

export async function sha256(bytes) {
  return new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
}

export function keccak256(bytes) {
  return keccak_256(bytes);
}

// ------------------------------------------------------------------ InputEvent (24 bytes)
//  0 id u32 | 4 t u64 (µs, band time) | 12 kind u8 | 13 src u8 | 14 btn u8 | 15 key_class u8
// 16 dx i16 | 18 dy i16 | 20 injected u8 | 21 bound u8 | 22 conf u8 | 23 reserved

export function encodeEvent(e, out = new Uint8Array(EVENT_LEN), at = 0) {
  const v = new DataView(out.buffer, out.byteOffset + at, EVENT_LEN);
  v.setUint32(0, e.id >>> 0);
  v.setBigUint64(4, BigInt(Math.round(Number(e.t))));
  v.setUint8(12, enumIdx(KINDS, e.kind, 'kind'));
  v.setUint8(13, enumIdx(SRCS, e.src, 'src'));
  v.setUint8(14, enumIdx(BUTTONS, e.btn, 'btn'));
  v.setUint8(15, enumIdx(KEY_CLASSES, e.key_class, 'key_class'));
  v.setInt16(16, clamp16(e.dx));
  v.setInt16(18, clamp16(e.dy));
  v.setUint8(20, e.injected ? 1 : 0);
  v.setUint8(21, e.bound ? 1 : 0);
  v.setUint8(22, Math.max(0, Math.min(100, e.conf ?? 0)));
  v.setUint8(23, 0);
  return out;
}

const clamp16 = (x) => Math.max(-32768, Math.min(32767, Math.round(x ?? 0)));

export function encodeEvents(list) {
  const out = new Uint8Array(list.length * EVENT_LEN);
  list.forEach((e, i) => encodeEvent(e, out, i * EVENT_LEN));
  return out;
}

export function decodeEvents(bytes) {
  const b = fromHex(bytes);
  if (b.length % EVENT_LEN) throw new Error('event list length is not a multiple of 24');
  const v = new DataView(b.buffer, b.byteOffset, b.length);
  const out = [];
  for (let o = 0; o < b.length; o += EVENT_LEN) {
    out.push({
      id: v.getUint32(o),
      t: Number(v.getBigUint64(o + 4)),
      kind: KINDS[v.getUint8(o + 12)] ?? 'move',
      src: SRCS[v.getUint8(o + 13)] ?? 'unknown',
      btn: BUTTONS[v.getUint8(o + 14)] ?? 'none',
      key_class: KEY_CLASSES[v.getUint8(o + 15)] ?? 'none',
      dx: v.getInt16(o + 16),
      dy: v.getInt16(o + 18),
      injected: v.getUint8(o + 20) === 1,
      bound: v.getUint8(o + 21) === 1,
      conf: v.getUint8(o + 22),
    });
  }
  return out;
}

/** The counters a page must carry for its events. */
export function countEvents(events) {
  const c = { n_ev: events.length, n_bound: 0, n_inj: 0, by_kind: GROUPS.map(() => ({ n: 0, bound: 0 })) };
  for (const e of events) {
    const g = c.by_kind[groupOf(e.kind)];
    g.n++;
    if (e.bound) { c.n_bound++; g.bound++; }
    if (e.injected) c.n_inj++;
  }
  return c;
}

/** Reference HUMAN score (0-100). The band may use a better one; the verifier does not recompute it. */
export function humanScore(counts, live = 0) {
  if (counts.n_ev > 0) return Math.round((100 * counts.n_bound) / counts.n_ev);
  return live & LIVE.pulse_ok && live & LIVE.contact_ok ? 100 : 0;
}

// ------------------------------------------------------------------ PageCore (192 bytes)

export function encodeCore(p) {
  const out = new Uint8Array(CORE_LEN);
  const v = new DataView(out.buffer);
  v.setUint8(OFF.ver, p.ver ?? CORE_VER);
  out.set(fixed(p.device_id, 32, 'device_id'), OFF.device_id);
  v.setBigUint64(OFF.seq, BigInt(p.seq));
  v.setBigUint64(OFF.t0, BigInt(Math.round(p.t0)));
  v.setBigUint64(OFF.t1, BigInt(Math.round(p.t1)));
  v.setBigInt64(OFF.utc_off, BigInt(Math.round(p.utc_off ?? 0)));
  out.set(fixed(p.nonce, 16, 'nonce'), OFF.nonce);
  out.set(fixed(p.prev, 32, 'prev'), OFF.prev);
  out.set(fixed(p.ev_hash, 32, 'ev_hash'), OFF.ev_hash);
  v.setUint16(OFF.n_ev, p.n_ev);
  v.setUint16(OFF.n_bound, p.n_bound);
  v.setUint16(OFF.n_inj, p.n_inj);
  for (let i = 0; i < 4; i++) {
    v.setUint16(OFF.by_kind + i * 4, p.by_kind[i].n);
    v.setUint16(OFF.by_kind + i * 4 + 2, p.by_kind[i].bound);
  }
  v.setUint8(OFF.human, p.human);
  v.setUint8(OFF.owner, p.owner ?? 0);
  v.setUint8(OFF.live, p.live ?? 0);
  out.set(modelBytes(p.model), OFF.model);
  return out;
}

function modelBytes(m) {
  if (m == null) return new Uint8Array(4);
  if (typeof m === 'string' && !m.startsWith('0x')) {
    const b = new TextEncoder().encode(m.padEnd(4, '\0').slice(0, 4));
    return b.slice(0, 4);
  }
  return fixed(m, 4, 'model');
}

export function decodeCore(bytes) {
  const b = fromHex(bytes);
  if (b.length !== CORE_LEN) throw new Error(`PageCore must be ${CORE_LEN} bytes, got ${b.length}`);
  const v = new DataView(b.buffer, b.byteOffset, b.length);
  const by_kind = [];
  for (let i = 0; i < 4; i++) by_kind.push({ n: v.getUint16(OFF.by_kind + i * 4), bound: v.getUint16(OFF.by_kind + i * 4 + 2) });
  const model = b.slice(OFF.model, OFF.model + 4);
  return {
    ver: v.getUint8(OFF.ver),
    device_id: toHex(b.slice(OFF.device_id, OFF.device_id + 32)),
    seq: Number(v.getBigUint64(OFF.seq)),
    t0: Number(v.getBigUint64(OFF.t0)),
    t1: Number(v.getBigUint64(OFF.t1)),
    utc_off: Number(v.getBigInt64(OFF.utc_off)),
    nonce: toHex(b.slice(OFF.nonce, OFF.nonce + 16)),
    prev: toHex(b.slice(OFF.prev, OFF.prev + 32)),
    ev_hash: toHex(b.slice(OFF.ev_hash, OFF.ev_hash + 32)),
    n_ev: v.getUint16(OFF.n_ev),
    n_bound: v.getUint16(OFF.n_bound),
    n_inj: v.getUint16(OFF.n_inj),
    by_kind,
    human: v.getUint8(OFF.human),
    owner: v.getUint8(OFF.owner),
    live: v.getUint8(OFF.live),
    model: toHex(model),
    model_ascii: new TextDecoder().decode(model).replace(/\0+$/, ''),
    reserved_zero: b.slice(OFF.reserved).every((x) => x === 0),
  };
}

/** Builds a page from its events: fills ev_hash and every counter. */
export async function buildCore({ device_id, seq, t0, t1, utc_off = 0, nonce, prev, events, human, owner = 0, live = 0, model = 'SIM0' }) {
  const counts = countEvents(events);
  const ev_hash = await sha256(encodeEvents(events));
  return encodeCore({
    device_id, seq, t0, t1, utc_off, nonce, prev, ev_hash, ...counts,
    human: human ?? humanScore(counts, live), owner, live, model,
  });
}

export const pageDigest = (core) => sha256(fromHex(core));

// ------------------------------------------------------------------ keys and signatures

export function deviceIdOf(x, y) {
  return toHex(keccak256(concat(fixed(x, 32, 'x'), fixed(y, 32, 'y'))));
}

const bytesToBig = (b) => BigInt(toHex(b));
const bigTo32 = (n) => fromHex(n.toString(16).padStart(64, '0'));

export function isLowS(sig) {
  const s = bytesToBig(fromHex(sig).slice(32, 64));
  return s > 0n && s <= P256_N / 2n;
}

/** Returns r || s with s flipped to the low half (what the contract accepts). */
export function normalizeS(sig) {
  const b = fromHex(sig);
  const s = bytesToBig(b.slice(32, 64));
  if (s <= P256_N / 2n) return b;
  return concat(b.slice(0, 32), bigTo32(P256_N - s));
}

export async function importPublicKey(x, y) {
  const raw = concat(new Uint8Array([4]), fixed(x, 32, 'x'), fixed(y, 32, 'y'));
  return crypto.subtle.importKey('raw', raw, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['verify']);
}

/** ECDSA P-256 / SHA-256 over `message`, signature r || s (64 bytes), low s required. */
export async function verifySig(message, sig, x, y) {
  const s = fromHex(sig);
  if (s.length !== 64 || !isLowS(s)) return false;
  const key = await importPublicKey(x, y);
  return crypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, key, s, fromHex(message));
}

/** For simulators and tests. The real band keeps its key in hardware. */
export async function generateDeviceKey() {
  const kp = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
  return exportDeviceKey(kp.privateKey);
}

export async function exportDeviceKey(privateKey) {
  const jwk = await crypto.subtle.exportKey('jwk', privateKey);
  const x = toHex(b64uToBytes(jwk.x));
  const y = toHex(b64uToBytes(jwk.y));
  return { jwk, x, y, device_id: deviceIdOf(x, y) };
}

export async function importDeviceKey(jwk) {
  return crypto.subtle.importKey('jwk', jwk, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
}

export async function sign(message, privateKey) {
  const raw = new Uint8Array(await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, privateKey, fromHex(message)));
  return normalizeS(raw);
}

function b64uToBytes(s) {
  const b64 = s.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((s.length + 3) % 4);
  const bin = atob(b64);
  return Uint8Array.from(bin, (c) => c.charCodeAt(0));
}

/** The message a band signs to log in to the verifier. */
export const authMessage = (challenge) => new TextEncoder().encode(`MYOSIG/auth/v1:${challenge}`);

// ------------------------------------------------------------------ Merkle (OpenZeppelin-compatible)

export async function merkleLeaf(core) {
  return keccak256(await pageDigest(core));
}

const cmp = (a, b) => {
  for (let i = 0; i < 32; i++) if (a[i] !== b[i]) return a[i] - b[i];
  return 0;
};
export const hashPair = (a, b) => (cmp(a, b) < 0 ? keccak256(concat(a, b)) : keccak256(concat(b, a)));

/** layers[0] = leaves. An odd node at the end of a layer moves up unchanged. */
export function merkleLayers(leaves) {
  if (!leaves.length) throw new Error('empty tree');
  const layers = [leaves.map(fromHex)];
  while (layers.at(-1).length > 1) {
    const l = layers.at(-1);
    const next = [];
    for (let i = 0; i < l.length; i += 2) next.push(i + 1 < l.length ? hashPair(l[i], l[i + 1]) : l[i]);
    layers.push(next);
  }
  return layers;
}

export const merkleRoot = (layers) => layers.at(-1)[0];

export function merkleProof(layers, index) {
  const proof = [];
  let i = index;
  for (let d = 0; d < layers.length - 1; d++) {
    const sib = i ^ 1;
    if (sib < layers[d].length) proof.push(layers[d][sib]);
    i >>= 1;
  }
  return proof;
}

export function merkleVerify(proof, root, leaf) {
  let h = fromHex(leaf);
  for (const p of proof) h = hashPair(h, fromHex(p));
  return equalBytes(h, fromHex(root));
}

// ------------------------------------------------------------------ on-chain call encoding (no library)

/** Calldata for AttestationRegistry.checkPage(bytes,bytes32,bytes32,bytes32[],uint256,uint8). */
export function encodeCheckPage(core, sig, proof, rootId, minHuman = 0) {
  const c = fromHex(core);
  const s = fromHex(sig);
  const sel = keccak256(new TextEncoder().encode('checkPage(bytes,bytes32,bytes32,bytes32[],uint256,uint8)')).slice(0, 4);
  const word = (n) => bigTo32(BigInt(n));
  const pad = (b) => concat(b, new Uint8Array((32 - (b.length % 32)) % 32));
  const headLen = 6 * 32;
  const coreTail = concat(word(c.length), pad(c));
  const proofTail = concat(word(proof.length), ...proof.map((p) => fixed(p, 32, 'proof')));
  return toHex(concat(
    sel,
    word(headLen), s.slice(0, 32), s.slice(32, 64), word(headLen + coreTail.length), word(rootId), word(minHuman),
    coreTail, proofTail,
  ));
}

export const CHECK_NAMES = ['Ok', 'BadLength', 'BadVersion', 'UnknownRoot', 'NotInRoot', 'UnknownDevice', 'DeviceRevoked', 'BadSignature', 'LowHuman'];

/** Asks any JSON-RPC node directly (no server of ours in between). Returns the Check name. */
export async function checkPageOnChain({ rpc, contract, core, sig, proof, rootId, minHuman = 0 }) {
  const data = encodeCheckPage(core, sig, proof, rootId, minHuman);
  const res = await fetch(rpc, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'eth_call', params: [{ to: contract, data }, 'latest'] }),
  });
  const j = await res.json();
  if (j.error) throw new Error(j.error.message || 'eth_call failed');
  const code = Number(BigInt(j.result));
  return { code, name: CHECK_NAMES[code] ?? `Unknown(${code})`, calldata: data };
}

/** DeviceRegistry.deviceKey(id) through a plain eth_call: is this band genuine, and is it still active? */
export async function deviceOnChain({ rpc, registry, id }) {
  const sel = keccak256(new TextEncoder().encode('deviceKey(bytes32)')).slice(0, 4);
  const data = toHex(concat(sel, fixed(id, 32, 'id')));
  const res = await fetch(rpc, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'eth_call', params: [{ to: registry, data }, 'latest'] }),
  });
  const j = await res.json();
  if (j.error) throw new Error(j.error.message || 'eth_call failed');
  const b = fromHex(j.result);
  const status = Number(BigInt(toHex(b.slice(64, 96))));
  return { x: toHex(b.slice(0, 32)), y: toHex(b.slice(32, 64)), status: ['none', 'active', 'revoked'][status] ?? String(status), revokedAt: Number(BigInt(toHex(b.slice(96, 128)))) };
}
