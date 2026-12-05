// End-to-end: a real verifier (and the local anvil chain, if it is running) against simulated bands and pages.
//   npm test        (start `npm run chain` and `npm run deploy:local` first to include the on-chain checks)
//   PERPLEX_URL=https://myosig-verifier.<you>.workers.dev npm test   -> the same tests against a deployed
//   (or `wrangler dev`) verifier; ADMIN_SECRET and EXAM_API_KEY come from the repo-root .env
import test, { before, after } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createLocalJWKSet, jwtVerify } from 'jose';
import * as M from '@perplex/schema/perplex.js';
import { startVerifier } from '../src/main.ts';
import { BandSim, SiteSim, post, get, sleep } from '../src/sim.ts';
import { loadDotEnv } from '../../contracts/networks.mjs';

loadDotEnv();
const REMOTE = process.env.PERPLEX_URL?.replace(/\/$/, '');
const PORT = 18787;
const BASE = REMOTE ?? `http://localhost:${PORT}`;
const ADMIN = REMOTE ? process.env.ADMIN_SECRET! : 'test-admin';
const KEY = REMOTE ? process.env.EXAM_API_KEY! : 'test-exam-key';
let V: Awaited<ReturnType<typeof startVerifier>>;
let onChain = false;
let RPC = 'http://127.0.0.1:8545';

async function anvilUp() {
  try {
    const r = await fetch('http://127.0.0.1:8545', { method: 'POST', headers: { 'content-type': 'application/json' }, body: '{"jsonrpc":"2.0","id":1,"method":"eth_chainId","params":[]}', signal: AbortSignal.timeout(1000) });
    return (await r.json()).result === '0x7a69';
  } catch { return false; }
}

before(async () => {
  if (REMOTE) {
    const chains = await get(BASE + '/v1/chains');
    onChain = chains.length > 0;
    if (onChain) RPC = chains[0].rpc;
    console.log(`remote verifier ${BASE}, chains: ${chains.map((c: any) => c.network).join(', ') || 'none'}`);
    return;
  }
  onChain = await anvilUp();
  V = await startVerifier({
    port: PORT, publicUrl: BASE, dataDir: mkdtempSync(join(tmpdir(), 'perplex-')), adminSecret: ADMIN,
    sites: [{ id: 'exam-demo', name: 'test', apiKey: KEY }], networks: onChain ? ['local'] : [], batchSeconds: 3600,
  } as any);
  if (!onChain) console.log('anvil not running: on-chain checks skipped');
});
const open: { close(): void }[] = [];
after(() => { for (const o of open) { try { o.close(); } catch { /* already closed */ } } V?.close(); });

const api = (path: string, body?: unknown) => body === undefined ? get(BASE + path, { 'x-api-key': KEY }) : post(BASE + path, body, { 'x-api-key': KEY });

type Act = { at: number; kind: string; btn?: string; key_class?: string; os?: boolean; site?: boolean; injected?: boolean; bound?: boolean };

/** A human-looking stream of input over `secs` seconds. */
function humanActs(secs: number): Act[] {
  const a: Act[] = [];
  for (let s = 0; s < secs; s++) {
    const o = s * 1000;
    a.push({ at: o + 80, kind: 'move' }, { at: o + 140, kind: 'move' }, { at: o + 190, kind: 'move' });
    a.push({ at: o + 300, kind: 'btn_down', btn: 'left' }, { at: o + 380, kind: 'btn_up', btn: 'left' });
    a.push({ at: o + 560, kind: 'key_down', key_class: 'letter' }, { at: o + 640, kind: 'key_up', key_class: 'letter' });
    a.push({ at: o + 760, kind: 'key_down', key_class: 'space' }, { at: o + 830, kind: 'key_up', key_class: 'space' });
  }
  return a;
}

/**
 * Plays the actions in real time: the page reports what it saw, the band signs what the OS saw.
 * `clock` shifts the PC's clock (page and band app share it) against the verifier's.
 */
async function play(band: BandSim, site: SiteSim, acts: Act[], secs: number, skew = 14, clock = 0) {
  const T0 = Date.now() + 100 + clock;
  for (let w = 0; w < secs; w++) {
    const t0 = T0 + w * 1000, t1 = t0 + 1000;
    const inWin = acts.filter((x) => x.at >= w * 1000 && x.at < (w + 1) * 1000);
    await sleep(Math.max(0, t1 - clock + 30 - Date.now()));
    site.send(inWin.filter((x) => x.site !== false).map((x) => ({ t: T0 + x.at + skew, kind: x.kind, btn: x.btn, key_class: x.key_class, keyCode: 65 })));
    const r = await band.page(inWin.filter((x) => x.os !== false).map((x) => ({ t: T0 + x.at, kind: x.kind, btn: x.btn, key_class: x.key_class, injected: !!x.injected, bound: x.bound ?? !x.injected })), t0, t1);
    assert.ok(r.ack.ok, `page rejected: ${JSON.stringify(r.ack)}`);
  }
}

// A deployed verifier keeps its links between runs, so every run uses its own user names.
const RUN = Date.now().toString(36);

async function newExam(user: string, band?: BandSim, policy = 'normal') {
  const s = await api('/v1/sessions', { user_ref: `${user}-${RUN}`, policy });
  assert.ok(s.session_id, JSON.stringify(s));
  if (band && !s.device_id) {
    const code = await band.linkCode();
    const l = await post(BASE + '/v1/link', { client_token: s.client_token, code });
    assert.equal(l.device_id, band.id);
  }
  const site = await SiteSim.open(BASE, s.session_id, s.client_token);
  open.push(site);
  return { s, site };
}

async function verifyToken(token: string) {
  const jwks = await get(BASE + '/.well-known/jwks.json');
  const { payload } = await jwtVerify(token, createLocalJWKSet(jwks), { issuer: 'myosig', audience: 'exam-demo' });
  return payload as any;
}

async function newBand() {
  const b = await BandSim.create(BASE, ADMIN);
  await b.login();
  await b.connect();
  open.push(b);
  return b;
}

test('human wearing the band: every input is bound, the exam passes, the token verifies', async () => {
  const band = await newBand();
  const { s, site } = await newExam('alice', band);
  await play(band, site, humanActs(3), 3);
  const res = await api(`/v1/sessions/${s.session_id}/finish`, {});
  const claims = await verifyToken(res.token);
  assert.equal(claims.pass, true, JSON.stringify(claims.reasons));
  assert.equal(claims.summary.human_ratio, 1);
  assert.equal(claims.pages.count, 3);
  assert.equal(claims.device.id, band.id);
  // the next exam of the same user needs no new code: the account stays linked
  const again = await api('/v1/sessions', { user_ref: `alice-${RUN}` });
  assert.equal(again.device_id, band.id);
  if (onChain) {
    assert.ok(claims.anchors.length >= 1);
    assert.ok(claims.anchors.every((a: any) => a.chains.every((c: any) => c.status === 'final')), JSON.stringify(claims.anchors));
    assert.equal(claims.session_anchor.chains[0].status, 'final');
    const oc = await get(`${BASE}/v1/pages/${band.id}/${claims.pages.from_seq}/onchain`);
    assert.equal(oc.results[0].ok, true, JSON.stringify(oc));
    // the browser path: plain eth_call, no server of ours involved
    const pr = await get(`${BASE}/v1/pages/${band.id}/${claims.pages.to_seq}/proof`);
    const a = pr.anchors[0];
    const r = await M.checkPageOnChain({ rpc: RPC, contract: a.contract, core: pr.core, sig: pr.sig, proof: pr.proof, rootId: a.root_id });
    assert.equal(r.name, 'Ok');
  }
  band.close(); site.close();
});

test('the PC clock is 3 s behind the verifier: an honest human still passes', async () => {
  const band = await newBand();
  const { s, site } = await newExam('late-clock', band);
  await play(band, site, humanActs(3), 3, 14, -3000);
  const c = await verifyToken((await api(`/v1/sessions/${s.session_id}/finish`, {})).token);
  assert.equal(c.pass, true, JSON.stringify(c.summary.unbound));
  assert.equal(c.summary.human_ratio, 1);
  band.close(); site.close();
});

test('AI driving the browser (no OS input at all): site_only, exam fails', async () => {
  const band = await newBand();
  const { s, site } = await newExam('bot-browser', band);
  const acts = humanActs(2).map((a) => ({ ...a, os: false })); // the page sees input, the OS never did
  await play(band, site, acts, 2);
  const res = await api(`/v1/sessions/${s.session_id}/finish`, {});
  const c = await verifyToken(res.token);
  assert.equal(c.pass, false);
  assert.equal(c.summary.n_bound, 0);
  assert.equal(c.summary.n_site_only, c.summary.n_ev);
  assert.ok(c.reasons.includes('low_human_ratio'));
  band.close(); site.close();
});

test('AI injecting OS input (SendInput): injected, exam fails', async () => {
  const band = await newBand();
  const { s, site } = await newExam('bot-sendinput', band);
  await play(band, site, humanActs(2).map((a) => ({ ...a, injected: true })), 2);
  const c = await verifyToken((await api(`/v1/sessions/${s.session_id}/finish`, {})).token);
  assert.equal(c.pass, false);
  assert.equal(c.summary.n_inj, c.summary.n_ev);
  band.close(); site.close();
});

test('wiggle attack / USB robot: OS input with no muscle, exam fails', async () => {
  const band = await newBand();
  const { s, site } = await newExam('wiggle', band);
  await play(band, site, humanActs(2).map((a) => ({ ...a, bound: false })), 2);
  const c = await verifyToken((await api(`/v1/sessions/${s.session_id}/finish`, {})).token);
  assert.equal(c.pass, false);
  assert.equal(c.summary.n_no_muscle, c.summary.n_ev, JSON.stringify({ unbound: c.summary.unbound, pages: c.pages }));
  band.close(); site.close();
});

test('tampered app hides the AI clicks from the band: those clicks are site_only', async () => {
  const band = await newBand();
  const { s, site } = await newExam('mixed', band);
  const acts = humanActs(3);
  acts.push({ at: 450, kind: 'btn_down', btn: 'left', os: false }, { at: 1450, kind: 'btn_down', btn: 'left', os: false });
  await play(band, site, acts, 3);
  const c = await verifyToken((await api(`/v1/sessions/${s.session_id}/finish`, {})).token);
  assert.equal(c.summary.n_site_only, 2);
  assert.equal(c.pass, false);
  assert.ok(c.reasons.includes('unbound_input'));
  band.close(); site.close();
});

test('no band at all: everything is site_only (no_band)', async () => {
  const { s, site } = await newExam('nobody');
  const T = Date.now();
  site.send([{ t: T, kind: 'btn_down', btn: 'left' }, { t: T + 50, kind: 'move' }]);
  const c = await verifyToken((await api(`/v1/sessions/${s.session_id}/finish`, {})).token);
  assert.equal(c.pass, false);
  assert.ok(c.reasons.includes('no_band_linked'));
  assert.ok(c.summary.unbound.every((u: any) => u.reason === 'no_band'));
  site.close();
});

test('page attacks are refused: replay, stale nonce, broken chain, forged signature, edited event list', async () => {
  const band = await newBand();
  const T = Date.now();
  const first = await band.page([{ t: T, kind: 'move' }], T - 1000, T);
  assert.ok(first.ack.ok);
  assert.equal((await band.resend(first.msg)).error, 'replay');
  assert.equal((await band.page([], T, T + 1000, { nonce: M.toHex(crypto.getRandomValues(new Uint8Array(16))) })).ack.error, 'stale_nonce');
  assert.equal((await band.page([], T, T + 1000, { prev: '0x' + '11'.repeat(32) })).ack.error, 'chain_break');
  const other = await M.importDeviceKey((await M.generateDeviceKey()).jwk);
  assert.equal((await band.page([], T, T + 1000, { key: other })).ack.error, 'bad_signature');
  const fake = M.toHex(M.encodeEvents([{ id: 1, t: T * 1000, kind: 'btn_down', bound: true }]));
  assert.equal((await band.page([], T, T + 1000, { eventsHexOverride: fake })).ack.error, 'evlist_mismatch');
  // a correct page still goes through after all that
  assert.ok((await band.page([], T, T + 1000)).ack.ok);
  band.close();
});

test('unknown device and wrong login are refused', async () => {
  const dev = await M.generateDeviceKey();
  const r = await post(`${BASE}/v1/devices/${dev.device_id}/challenge`, {});
  assert.match(r.error, /unknown device/);
  const band = await BandSim.create(BASE, ADMIN);
  const { challenge } = await post(`${BASE}/v1/devices/${band.id}/challenge`, {});
  const other = await M.importDeviceKey((await M.generateDeviceKey()).jwk);
  const bad = await post(`${BASE}/v1/devices/${band.id}/auth`, { challenge, sig: M.toHex(await M.sign(M.authMessage(challenge), other)) });
  assert.match(bad.error, /bad signature/);
});

test('site events are reduced to the fields we define (no key codes kept)', { skip: REMOTE ? 'checks internal state; see the schema test of cleanSiteEvent' : false }, async () => {
  const { s, site } = await newExam('privacy');
  site.send([{ t: Date.now(), kind: 'key_down', key_class: 'letter', key: 'a', code: 'KeyA', keyCode: 65 }]);
  await sleep(200);
  const sess = V.engine.sessions.get(s.session_id)!;
  const all = [...sess.pending, ...sess.items];
  assert.ok(all.length >= 1);
  for (const e of sess.pending) assert.deepEqual(Object.keys(e).sort(), ['key_class', 'kind', 't']);
  site.close();
});
