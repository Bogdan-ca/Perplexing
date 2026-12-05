// Writes vectors.json: a test device, 5 chained pages with their events, signatures and Merkle proofs.
// Every implementation (Rust app, Python relay, Core2 firmware, Solidity) must reproduce / accept these.
// The test key is public on purpose. Never use it for a real band.
//   node packages/schema/gen_vectors.mjs
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import * as M from './perplex.js';

const out = fileURLToPath(new URL('./vectors.json', import.meta.url));
let jwk;
if (existsSync(out)) jwk = JSON.parse(readFileSync(out, 'utf8')).device.jwk_test_only;
const dev = jwk ? { jwk, ...(await M.exportDeviceKey(await crypto.subtle.importKey('jwk', jwk, { name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign']))) } : await M.generateDeviceKey();
const key = await M.importDeviceKey(dev.jwk);

const T0 = 1_765_000_000_000; // ms, band time
const evsFor = (i) => {
  const base = (T0 + i * 1000) * 1000; // µs
  return [
    { id: i * 10 + 1, t: base + 120_000, kind: 'move', src: 'mouse', dx: 12, dy: -3, bound: true, conf: 80 },
    { id: i * 10 + 2, t: base + 250_500, kind: 'btn_down', src: 'mouse', btn: 'left', bound: true, conf: 92 },
    { id: i * 10 + 3, t: base + 330_000, kind: 'btn_up', src: 'mouse', btn: 'left', bound: true, conf: 90 },
    { id: i * 10 + 4, t: base + 600_000, kind: 'key_down', src: 'keyboard', key_class: 'letter', bound: i !== 3, conf: 70 },
    { id: i * 10 + 5, t: base + 700_000, kind: 'key_up', src: 'keyboard', key_class: 'letter', injected: i === 4, bound: false, conf: 0 },
    { id: i * 10 + 6, t: base + 900_000, kind: 'wheel', src: 'mouse', dy: -120, bound: true, conf: 60 },
  ];
};

const pages = [];
let prev = new Uint8Array(32);
for (let i = 0; i < 5; i++) {
  const events = evsFor(i);
  const nonce = M.toHex((await M.sha256(new TextEncoder().encode(`nonce-${i}`))).slice(0, 16));
  const fields = { device_id: dev.device_id, seq: i, t0: T0 + i * 1000, t1: T0 + (i + 1) * 1000, utc_off: 0, nonce, prev: M.toHex(prev), events, owner: i < 3 ? 95 : 0, live: 0x0f, model: 'SIM0' };
  const core = await M.buildCore(fields);
  const digest = await M.pageDigest(core);
  const sig = await M.sign(core, key);
  pages.push({ fields: { ...fields, events: undefined }, events, events_hex: M.toHex(M.encodeEvents(events)), core: M.toHex(core), digest: M.toHex(digest), sig: M.toHex(sig), r: M.toHex(sig.slice(0, 32)), s: M.toHex(sig.slice(32)), decoded: M.decodeCore(core) });
  prev = digest;
}

const leaves = [];
for (const p of pages) leaves.push(await M.merkleLeaf(p.core));
const layers = M.merkleLayers(leaves);
pages.forEach((p, i) => { p.leaf = M.toHex(leaves[i]); p.proof = M.merkleProof(layers, i).map(M.toHex); });

const challenge = M.toHex(await M.sha256(new TextEncoder().encode('challenge')));
const authSig = await M.sign(M.authMessage(challenge), key);

const vectors = {
  note: 'Test vectors for PERPLEX PageCore v1. The device key below is a PUBLIC TEST KEY. Regenerate with: node packages/schema/gen_vectors.mjs',
  device: { x: dev.x, y: dev.y, id: dev.device_id, jwk_test_only: dev.jwk },
  pages,
  merkle: { root: M.toHex(M.merkleRoot(layers)), count: pages.length },
  auth: { challenge, message_utf8: `MYOSIG/auth/v1:${challenge}`, sig: M.toHex(authSig) },
  check_page_calldata_example: M.encodeCheckPage(pages[0].core, pages[0].sig, pages[0].proof, 1, 0),
};
writeFileSync(out, JSON.stringify(vectors, null, 2) + '\n');
console.log('wrote', out, 'root', vectors.merkle.root);
