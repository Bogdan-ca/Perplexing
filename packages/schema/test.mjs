// node --test packages/schema/test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { encodeFunctionData, keccak256 as vKeccak, parseAbi } from 'viem';
import * as M from './perplex.js';
import { crossCheck, summarize, bandEventsOf, keyClassOfCode } from './match.js';

const V = JSON.parse(readFileSync(new URL('./vectors.json', import.meta.url), 'utf8'));

test('keccak256 matches viem', () => {
  assert.equal(M.toHex(M.keccak256(new Uint8Array())), '0xc5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470');
  const b = M.fromHex(V.pages[0].core);
  assert.equal(M.toHex(M.keccak256(b)), vKeccak(b));
});

test('device id = keccak(x||y)', () => {
  assert.equal(M.deviceIdOf(V.device.x, V.device.y), V.device.id);
});

test('core and events round-trip', async () => {
  for (const p of V.pages) {
    const d = M.decodeCore(p.core);
    assert.equal(d.ver, 1);
    assert.equal(d.device_id, V.device.id);
    assert.equal(d.model_ascii, 'SIM0');
    assert.ok(d.reserved_zero);
    const evs = M.decodeEvents(p.events_hex);
    assert.equal(evs.length, d.n_ev);
    assert.equal(M.toHex(await M.sha256(M.fromHex(p.events_hex))), d.ev_hash);
    const c = M.countEvents(evs);
    assert.equal(c.n_bound, d.n_bound);
    assert.equal(c.n_inj, d.n_inj);
    assert.deepEqual(c.by_kind, d.by_kind);
    assert.equal(M.toHex(M.encodeCore(d)), p.core);
    assert.equal(M.toHex(M.encodeEvents(evs)), p.events_hex);
  }
});

test('hash chain: prev = sha256(previous core)', () => {
  for (let i = 1; i < V.pages.length; i++) assert.equal(M.decodeCore(V.pages[i].core).prev, V.pages[i - 1].digest);
});

test('signatures verify, low s; tampering fails', async () => {
  for (const p of V.pages) {
    assert.ok(M.isLowS(p.sig));
    assert.ok(await M.verifySig(p.core, p.sig, V.device.x, V.device.y));
    const bad = M.fromHex(p.core);
    bad[M.OFF.human] ^= 1;
    assert.equal(await M.verifySig(bad, p.sig, V.device.x, V.device.y), false);
  }
  assert.ok(await M.verifySig(M.authMessage(V.auth.challenge), V.auth.sig, V.device.x, V.device.y));
});

test('high s is refused even though WebCrypto would accept it', async () => {
  const p = V.pages[0];
  const sig = M.fromHex(p.sig);
  const s = BigInt(M.toHex(sig.slice(32)));
  const high = M.concat(sig.slice(0, 32), M.fromHex((M.P256_N - s).toString(16).padStart(64, '0')));
  assert.equal(await M.verifySig(p.core, high, V.device.x, V.device.y), false);
  assert.equal(M.toHex(M.normalizeS(high)), p.sig);
});

test('merkle proofs', () => {
  for (const p of V.pages) assert.ok(M.merkleVerify(p.proof, V.merkle.root, p.leaf));
  assert.equal(M.merkleVerify(V.pages[0].proof, V.merkle.root, V.pages[1].leaf), false);
  for (const n of [1, 2, 3, 7, 8, 9, 33]) {
    const leaves = Array.from({ length: n }, (_, i) => M.keccak256(new Uint8Array([i])));
    const L = M.merkleLayers(leaves);
    for (let i = 0; i < n; i++) assert.ok(M.merkleVerify(M.merkleProof(L, i), M.merkleRoot(L), leaves[i]), `n=${n} i=${i}`);
  }
});

test('checkPage calldata matches viem', () => {
  const p = V.pages[2];
  const abi = parseAbi(['function checkPage(bytes core, bytes32 r, bytes32 s, bytes32[] proof, uint256 rootId, uint8 minHuman) view returns (uint8)']);
  const want = encodeFunctionData({ abi, functionName: 'checkPage', args: [p.core, p.r, p.s, p.proof, 7n, 50] });
  assert.equal(M.encodeCheckPage(p.core, p.sig, p.proof, 7, 50), want);
});

// ---------------------------------------------------------------- cross-check

const T = 1_765_000_000_000;
const ev = (id, ms, kind, extra = {}) => ({ id, t: ms * 1000, kind, btn: 'left', key_class: 'letter', bound: true, injected: false, ...extra });

test('cross-check: the human case is all green, with a small clock offset', () => {
  const page = { seq: 1, utc_off: 0 };
  const band = bandEventsOf(page, [ev(1, T + 100, 'btn_down'), ev(2, T + 180, 'btn_up'), ev(3, T + 400, 'key_down'), ev(4, T + 470, 'key_up'), ev(5, T + 610, 'move'), ev(6, T + 630, 'move')]);
  const skew = 23; // the page timestamps a bit later than the OS hook
  const site = [
    { t: T + 100 + skew, kind: 'btn_down', btn: 'left' }, { t: T + 180 + skew, kind: 'btn_up', btn: 'left' },
    { t: T + 400 + skew, kind: 'key_down', key_class: 'letter' }, { t: T + 470 + skew, kind: 'key_up', key_class: 'letter' },
    { t: T + 615 + skew, kind: 'move' }, { t: T + 640 + skew, kind: 'move' },
  ];
  const r = crossCheck(band, site);
  assert.equal(Math.round(r.offset), -skew);
  assert.ok(r.items.every((i) => i.status === 'human'), JSON.stringify(r.items));
  assert.equal(summarize(r.items).human_ratio, 1);
});

test('cross-check: browser automation (no OS events) is site_only; injected and no_muscle are reported', () => {
  const page = { seq: 1, utc_off: 0 };
  const band = bandEventsOf(page, [
    ev(1, T + 100, 'btn_down', { injected: true, bound: false }),
    ev(2, T + 300, 'key_down', { bound: false }),
  ]);
  const site = [
    { t: T + 100, kind: 'btn_down', btn: 'left' },
    { t: T + 300, kind: 'key_down', key_class: 'letter' },
    { t: T + 700, kind: 'btn_down', btn: 'left' }, // the AI clicked through the browser: no OS event
    { t: T + 720, kind: 'move' },
  ];
  const r = crossCheck(band, site, { covered: () => true });
  const st = r.items.map((i) => i.status);
  assert.deepEqual(st, ['injected', 'no_muscle', 'site_only', 'site_only']);
  const s = summarize(r.items);
  assert.equal(s.human_ratio, 0);
  assert.equal(s.unbound.length, 4);
});

test('cross-check: a band event is never used twice', () => {
  const band = bandEventsOf({ seq: 1, utc_off: 0 }, [ev(1, T + 100, 'btn_down')]);
  const site = [{ t: T + 100, kind: 'btn_down' }, { t: T + 110, kind: 'btn_down' }];
  const r = crossCheck(band, site, { covered: () => true });
  assert.deepEqual(r.items.map((i) => i.status), ['human', 'site_only']);
});

test('site clock lag: smallest arrival delay, forgotten after two windows', async () => {
  const { SiteLag } = await import('./match.js');
  const l = new SiteLag(10_000);
  assert.equal(l.value, 0);
  l.note(1000, 4500); l.note(1200, 4300); l.note(1300, 4900);
  assert.equal(l.value, 3100);
  l.note(20_000, 20_200); // new window: the clock was corrected
  assert.equal(l.value, 200);
  l.note(31_000, 31_300); l.note(42_000, 42_300);
  assert.equal(l.value, 300); // the old 200 is gone after two windows
});

test('key class from KeyboardEvent.code', () => {
  assert.equal(keyClassOfCode('KeyQ'), 'letter');
  assert.equal(keyClassOfCode('Digit1'), 'digit');
  assert.equal(keyClassOfCode('ShiftLeft'), 'modifier');
  assert.equal(keyClassOfCode('Semicolon'), 'other');
});

test('site events keep only our fields; pass rules', async () => {
  const { cleanSiteEvent, verdictReasons, summarize } = await import('./match.js');
  const T = 1_000_000;
  assert.deepEqual(cleanSiteEvent({ t: T, kind: 'key_down', key_class: 'letter', key: 'a', code: 'KeyA', keyCode: 65 }, T, T), { t: T, kind: 'key_down', key_class: 'letter' });
  assert.deepEqual(cleanSiteEvent({ t: T, kind: 'btn_down', btn: 'evil', x: 5 }, T, T), { t: T, kind: 'btn_down', btn: 'left' });
  assert.equal(cleanSiteEvent({ t: T - 10_000, kind: 'move' }, T, T), null);
  assert.equal(cleanSiteEvent({ t: T, kind: 'paste' }, T, T), null);
  const human = summarize([{ t: 1, group: 'click', status: 'human' }]);
  assert.deepEqual(verdictReasons({ deviceId: '0x1', pageCount: 1, sum: human, rejectedPages: 0 }), []);
  const bot = summarize([{ t: 1, group: 'click', status: 'site_only' }]);
  assert.deepEqual(verdictReasons({ deviceId: '0x1', pageCount: 1, sum: bot, rejectedPages: 1 }), ['low_human_ratio', 'unbound_input', 'rejected_pages']);
});
