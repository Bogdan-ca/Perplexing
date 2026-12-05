// PERPLEX verifier on Cloudflare Workers (Hono). The API is the same as the Node build: docs/VERIFIER.md.
//   DeviceDO  one per band: the app's WebSocket, nonces, page checks
//   SessionDO one per exam: the page's and the teacher's WebSockets, live matching, the verdict
//   AnchorDO  one: Merkle batches and every chain transaction (cron every minute + end of each exam)
import { Hono } from 'hono';
import { cors } from 'hono/cors';
import * as M from '@perplex/schema/perplex.js';
import { CFG, now, sites, ZERO32, type Env } from './config.ts';
import { db, q, all, redis, K, anchorRows, newLinkCode } from './store.ts';
import { deployments, openChains, publicInfo } from './chain.ts';
import { signer } from './token.ts';

export { DeviceDO } from './device.ts';
export { SessionDO } from './session.ts';
export { AnchorDO } from './anchor.ts';

type C = { Bindings: Env };
const app = new Hono<C>();
app.use('*', cors());
app.onError((err, c) => c.json({ error: err.message }, 400));

const rnd = (n: number) => M.toHex(crypto.getRandomValues(new Uint8Array(n)));
const deviceStub = (env: Env, id: string) => env.DEVICE.get(env.DEVICE.idFromName(id.toLowerCase()));
const sessionStub = (env: Env, id: string) => env.SESSION.get(env.SESSION.idFromName(id));
const anchorStub = (env: Env) => env.ANCHOR.get(env.ANCHOR.idFromName('main'));
const publicUrl = (c: any) => (c.env.PUBLIC_URL || new URL(c.req.url).origin).replace(/\/$/, '');
const bearer = (c: any) => (c.req.header('authorization') ?? '').replace(/^Bearer\s+/i, '') || null;
const isWs = (c: any) => (c.req.header('upgrade') ?? '').toLowerCase() === 'websocket';

function site(c: any) {
  const key = c.req.header('x-api-key');
  const s = sites(c.env).find((x) => x.apiKey && x.apiKey === key);
  if (!s) throw new Error('bad API key');
  return s;
}
function admin(c: any) {
  if (!c.env.ADMIN_SECRET || c.req.header('x-admin-secret') !== c.env.ADMIN_SECRET) throw new Error('bad admin secret');
}
async function appFromToken(env: Env, token: string | null) {
  return token ? await redis(env).get<string>(K.appToken(token)) : null;
}
async function siteToken(env: Env, token: string | null) {
  return token ? await redis(env).get<{ sid: string; role: 'site' | 'watch'; site: string; urh: string }>(K.siteToken(token)) : null;
}
async function device(env: Env, id: string) {
  return (await q<any[]>(db(env).from('devices').select('*').eq('id', id.toLowerCase()).limit(1)))[0] ?? null;
}

app.get('/', (c) => c.json({ service: 'myosig-verifier', runtime: 'cloudflare-workers', docs: 'docs/VERIFIER.md', chains: deployments(c.env).map(publicInfo) }));
app.get('/v1/health', (c) => c.json({ ok: true, time: now(), chains: deployments(c.env).map((d) => d.network) }));
app.get('/v1/chains', (c) => c.json(deployments(c.env).map(publicInfo)));
app.get('/.well-known/jwks.json', async (c) => c.json((await signer(c.env)).jwks));

// ---- admin (manufacturer): register a band's public key, in the database and on-chain
app.post('/v1/admin/devices', async (c) => {
  admin(c);
  const b = await c.req.json();
  const X = M.toHex(M.fromHex(b.x)), Y = M.toHex(M.fromHex(b.y));
  if (M.fromHex(X).length !== 32 || M.fromHex(Y).length !== 32) throw new Error('x and y must be 32 bytes');
  await M.importPublicKey(X, Y); // throws if the point is not on P-256
  const id = M.deviceIdOf(X, Y);
  const fw = typeof b.fw === 'string' && b.fw.length === 66 ? b.fw : ZERO32;
  await q(db(c.env).from('devices').upsert({ id, x: X, y: Y, status: 'active', fw, created_at: now() }, { onConflict: 'id', ignoreDuplicates: true }));
  const regs = await anchorStub(c.env).registerDevice(id, X, Y, fw);
  if (regs.length) await q(db(c.env).from('device_regs').upsert(regs.map((r: any) => ({ device_id: id, network: r.network, tx: r.tx, status: r.status, error: r.error ?? null }))));
  return c.json({ device_id: id, x: X, y: Y, chains: regs });
});

// ---- devices (the app on the laptop, on behalf of the band)
app.get('/v1/devices/:id', async (c) => {
  const d = await device(c.env, c.req.param('id'));
  if (!d) return c.json({ error: 'unknown device' }, 404);
  const regs = await q<any[]>(db(c.env).from('device_regs').select('network, tx, status').eq('device_id', d.id));
  const st = await deviceStub(c.env, d.id).status();
  return c.json({ device_id: d.id, x: d.x, y: d.y, status: d.status, last_seq: d.last_seq, online: st.online, chains: regs });
});

app.post('/v1/devices/:id/challenge', async (c) => {
  const d = await device(c.env, c.req.param('id'));
  if (!d) throw new Error('unknown device: register it first');
  const challenge = rnd(32);
  await redis(c.env).set(K.challenge(challenge), d.id, { ex: CFG.challengeTtlSec });
  return c.json({ challenge });
});

app.post('/v1/devices/:id/auth', async (c) => {
  const b = await c.req.json();
  const id = c.req.param('id').toLowerCase();
  const owner = await redis(c.env).getdel<string>(K.challenge(String(b.challenge)));
  if (!owner || owner !== id) throw new Error('unknown or expired challenge');
  const d = await device(c.env, id);
  if (!d || d.status !== 'active') throw new Error('device revoked');
  if (!(await M.verifySig(M.authMessage(b.challenge), b.sig, d.x, d.y))) throw new Error('bad signature');
  const token = rnd(32);
  await redis(c.env).set(K.appToken(token), d.id, { ex: CFG.appTokenTtlSec });
  return c.json({ token, expires_in: CFG.appTokenTtlSec });
});

app.post('/v1/link/code', async (c) => {
  const dev = await appFromToken(c.env, bearer(c));
  if (!dev) return c.json({ error: 'device login required' }, 401);
  return c.json(await newLinkCode(c.env, dev, CFG.linkCodeTtlSec));
});

/** HTTP alternative to the WebSocket for sending a page. */
app.post('/v1/devices/:id/pages', async (c) => {
  const dev = await appFromToken(c.env, bearer(c));
  if (!dev || dev !== c.req.param('id').toLowerCase()) return c.json({ error: 'device login required' }, 401);
  return c.json(await deviceStub(c.env, dev).onPage(dev, await c.req.json()));
});

/** WebSocket of the band app. */
app.get('/v1/devices/:id/app', async (c) => {
  if (!isWs(c)) return c.json({ error: 'WebSocket only' }, 426);
  const id = c.req.param('id').toLowerCase();
  const dev = await appFromToken(c.env, c.req.query('token') ?? null);
  if (!dev || dev !== id) return c.text('Unauthorized', 401);
  const h = new Headers(c.req.raw.headers);
  h.set('x-device-id', id);
  return deviceStub(c.env, id).fetch(new Request(c.req.raw, { headers: h }));
});

// ---- sites (exam backend, API key)
app.post('/v1/sessions', async (c) => {
  const s = site(c);
  const b = await c.req.json();
  if (!b.user_ref) throw new Error('user_ref required');
  const policy = b.policy ?? 'normal';
  if (!CFG.policies[policy]) throw new Error(`unknown policy ${policy}`);
  const urh = M.toHex(await M.sha256(new TextEncoder().encode(`${s.id}:${b.user_ref}`)));
  const link = (await q<any[]>(db(c.env).from('site_links').select('device_id').eq('site_id', s.id).eq('user_ref_hash', urh)))[0];
  const id = 'ses_' + rnd(10).slice(2);
  const meta = { id, site_id: s.id, user_ref_hash: urh, device_id: link?.device_id ?? null, policy, started_at: now() };
  const client_token = rnd(24), watch_token = rnd(24);
  const r = redis(c.env);
  await Promise.all([
    r.set(K.siteToken(client_token), { sid: id, role: 'site', site: s.id, urh }, { ex: CFG.siteTokenTtlSec }),
    r.set(K.siteToken(watch_token), { sid: id, role: 'watch', site: s.id, urh }, { ex: CFG.watchTokenTtlSec }),
    q(db(c.env).from('sessions').insert({ id, site_id: s.id, user_ref_hash: urh, device_id: meta.device_id, policy,
      status: meta.device_id ? 'live' : 'link_required', started_at: meta.started_at })),
  ]);
  await sessionStub(c.env, id).init(meta);
  return c.json({ session_id: id, client_token, watch_token, device_id: meta.device_id, status: meta.device_id ? 'live' : 'link_required', verifier_url: publicUrl(c) });
});

app.get('/v1/sessions/:id', async (c) => {
  site(c);
  const st = await sessionStub(c.env, c.req.param('id')).brief();
  if (st) return c.json((await sessionStub(c.env, c.req.param('id')).stateOf()) as any);
  const row = (await q<any[]>(db(c.env).from('sessions').select('id, status, policy, started_at, ended_at, pass, summary').eq('id', c.req.param('id'))))[0];
  return row ? c.json(row) : c.json({ error: 'unknown session' }, 404);
});
app.post('/v1/sessions/:id/finish', async (c) => { site(c); return c.json((await sessionStub(c.env, c.req.param('id')).finish()) as any); });
app.get('/v1/sessions/:id/evidence', async (c) => { site(c); return c.json((await sessionStub(c.env, c.req.param('id')).evidence()) as any); });

/** WebSockets of the exam page (site) and the teacher panel (watch). */
app.get('/v1/sessions/:id/:role{site|watch}', async (c) => {
  if (!isWs(c)) return c.json({ error: 'WebSocket only' }, 426);
  const ti = await siteToken(c.env, c.req.query('token') ?? null);
  const role = c.req.param('role');
  if (!ti || ti.sid !== c.req.param('id') || (role === 'site' && ti.role !== 'site')) return c.text('Unauthorized', 401);
  const h = new Headers(c.req.raw.headers);
  h.set('x-role', role);
  return sessionStub(c.env, ti.sid).fetch(new Request(c.req.raw, { headers: h }));
});

// ---- SDK (browser): link the account to a band with the 6-digit code from the app
app.post('/v1/link', async (c) => {
  const b = await c.req.json();
  const ti = await siteToken(c.env, b.client_token ?? null);
  if (!ti || ti.role !== 'site') throw new Error('bad client token');
  const dev = await redis(c.env).getdel<string>(K.linkCode(String(b.code ?? '').trim()));
  if (!dev) throw new Error('wrong or expired code');
  await q(db(c.env).from('site_links').upsert({ site_id: ti.site, user_ref_hash: ti.urh, device_id: dev, created_at: now() }));
  await q(db(c.env).from('sessions').update({ device_id: dev, status: 'live' }).eq('id', ti.sid));
  return c.json(await sessionStub(c.env, ti.sid).link(dev));
});

// ---- public: anyone can get a page's proof and check it on-chain themselves
async function proof(env: Env, deviceId: string, seq: number) {
  const row = (await q<any[]>(db(env).from('pages').select('*').eq('device_id', deviceId.toLowerCase()).eq('seq', seq)))[0];
  if (!row) throw new Error('unknown page');
  const sig = M.fromHex(row.sig);
  const base = { device_id: row.device_id, seq, core: row.core, sig: row.sig, r: M.toHex(sig.slice(0, 32)), s: M.toHex(sig.slice(32)), digest: row.digest,
    leaf: M.toHex(M.keccak256(M.fromHex(row.digest))) };
  if (row.batch_id == null) return { ...base, status: 'not_batched_yet' };
  const batchId = Number(row.batch_id);
  const leaves = (await all<any>(() => db(env).from('pages').select('digest').eq('batch_id', batchId).order('leaf_idx'))).map((r) => M.keccak256(M.fromHex(r.digest)));
  const layers = M.merkleLayers(leaves);
  const b = (await q<any[]>(db(env).from('batches').select('root').eq('id', batchId)))[0];
  return { ...base, status: 'batched', batch_id: batchId, leaf_idx: row.leaf_idx, root: b.root, proof: M.merkleProof(layers, row.leaf_idx).map(M.toHex),
    anchors: (await anchorRows(env, [batchId])).get(batchId) ?? [] };
}

app.get('/v1/pages/:device/:seq/proof', async (c) => c.json(await proof(c.env, c.req.param('device'), Number(c.req.param('seq')))));
app.get('/v1/pages/:device/:seq/onchain', async (c) => {
  const p: any = await proof(c.env, c.req.param('device'), Number(c.req.param('seq')));
  if (p.status !== 'batched') return c.json({ status: p.status });
  const chains = openChains(c.env);
  const out = [];
  for (const a of p.anchors) {
    const ch = chains.find((x) => x.name === a.network);
    if (!ch || a.status !== 'final') { out.push({ network: a.network, status: a.status }); continue; }
    const code = await ch.checkPage(p.core, p.r, p.s, p.proof, a.root_id, Number(c.req.query('minHuman') ?? 0));
    out.push({ network: a.network, chain_id: a.chain_id, root_id: a.root_id, check: code, ok: code === 0 });
  }
  return c.json({ device_id: p.device_id, seq: p.seq, results: out });
});
/** Leaves a public PageVerified event on-chain. It costs gas from the verifier's wallet, so only a site (API key) may ask. */
app.post('/v1/pages/:device/:seq/attest', async (c) => {
  site(c);
  const p: any = await proof(c.env, c.req.param('device'), Number(c.req.param('seq')));
  if (p.status !== 'batched') return c.json({ status: p.status }, 409);
  const a = p.anchors.find((x: any) => x.status === 'final' && (!c.req.query('network') || x.network === c.req.query('network')));
  if (!a) return c.json({ error: 'no final anchor yet' }, 409);
  return c.json(await anchorStub(c.env).attestPage(a.network, p.core, p.r, p.s, p.proof, a.root_id));
});

export default {
  fetch: app.fetch,
  async scheduled(_ev: ScheduledController, env: Env, ctx: ExecutionContext) {
    ctx.waitUntil(anchorStub(env).runBatch(50_000));
  },
} satisfies ExportedHandler<Env>;
