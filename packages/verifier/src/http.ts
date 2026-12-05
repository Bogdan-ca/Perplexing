// HTTP API (Hono) and WebSockets (ws). The full API is in docs/VERIFIER.md.
import { Hono } from 'hono';
import { cors } from 'hono/cors';
import { WebSocketServer, type WebSocket } from 'ws';
import type { IncomingMessage } from 'node:http';
import { cfg } from './config.ts';
import { Engine, send } from './engine.ts';

export function buildApp(engine: Engine) {
  const app = new Hono();
  app.use('*', cors());
  app.onError((err, c) => c.json({ error: err.message }, 400));

  const site = (c: any) => {
    const key = c.req.header('x-api-key');
    const s = cfg.sites.find((x) => x.apiKey === key);
    if (!s) throw new Error('bad API key');
    return s;
  };
  const admin = (c: any) => { if (c.req.header('x-admin-secret') !== cfg.adminSecret) throw new Error('bad admin secret'); };
  const bearer = (c: any) => (c.req.header('authorization') ?? '').replace(/^Bearer\s+/i, '') || null;

  app.get('/', (c) => c.json({ service: 'myosig-verifier', docs: 'docs/VERIFIER.md', chains: engine.chains.map((x) => x.publicInfo) }));
  app.get('/v1/health', (c) => c.json({ ok: true, time: Date.now(), chains: engine.chains.map((x) => x.name), sessions: engine.sessions.size }));
  app.get('/v1/chains', (c) => c.json(engine.chains.map((x) => x.publicInfo)));
  app.get('/.well-known/jwks.json', (c) => c.json(engine.signer.jwks));

  // ---- admin (manufacturer): register a band's public key, in the DB and on-chain
  app.post('/v1/admin/devices', async (c) => {
    admin(c);
    const b = await c.req.json();
    return c.json(await engine.registerDevice(b.x, b.y, b.fw));
  });

  // ---- devices (the app on the laptop, on behalf of the band)
  app.get('/v1/devices/:id', (c) => {
    const d = engine.publicDevice(c.req.param('id'));
    return d ? c.json(d) : c.json({ error: 'unknown device' }, 404);
  });
  app.post('/v1/devices/:id/challenge', (c) => c.json({ challenge: engine.challenge(c.req.param('id')) }));
  app.post('/v1/devices/:id/auth', async (c) => {
    const b = await c.req.json();
    return c.json(await engine.auth(c.req.param('id'), b.challenge, b.sig));
  });
  app.post('/v1/link/code', (c) => {
    const dev = engine.appFromToken(bearer(c));
    if (!dev) return c.json({ error: 'device login required' }, 401);
    return c.json(engine.linkCode(dev));
  });
  /** HTTP alternative to the WebSocket for sending a page. */
  app.post('/v1/devices/:id/pages', async (c) => {
    const dev = engine.appFromToken(bearer(c));
    if (!dev || dev !== c.req.param('id').toLowerCase()) return c.json({ error: 'device login required' }, 401);
    return c.json(await engine.onPage(dev, await c.req.json()));
  });

  // ---- sites (exam backend, API key)
  app.post('/v1/sessions', async (c) => {
    const s = site(c);
    const b = await c.req.json();
    if (!b.user_ref) throw new Error('user_ref required');
    return c.json(await engine.createSession(s.id, String(b.user_ref), b.policy ?? 'normal'));
  });
  app.get('/v1/sessions/:id', (c) => {
    site(c);
    const s = engine.sessions.get(c.req.param('id'));
    if (s) return c.json(engine.stateOf(s));
    const row: any = engine.db.prepare('SELECT id, status, policy, started_at, ended_at, pass, summary FROM sessions WHERE id = ?').get(c.req.param('id'));
    return row ? c.json({ ...row, summary: row.summary ? JSON.parse(row.summary) : null }) : c.json({ error: 'unknown session' }, 404);
  });
  app.post('/v1/sessions/:id/finish', async (c) => { site(c); return c.json(await engine.finish(c.req.param('id'))); });
  app.get('/v1/sessions/:id/evidence', (c) => { site(c); return c.json(engine.evidence(c.req.param('id'))); });

  // ---- SDK (browser): link the account to a band with the 6-digit code from the app
  app.post('/v1/link', async (c) => {
    const b = await c.req.json();
    return c.json(engine.link(b.client_token, b.code));
  });

  // ---- public: anyone can get a page's proof and check it on-chain themselves
  app.get('/v1/pages/:device/:seq/proof', (c) => c.json(engine.proof(c.req.param('device'), Number(c.req.param('seq')))));
  app.get('/v1/pages/:device/:seq/onchain', async (c) => {
    const p: any = engine.proof(c.req.param('device'), Number(c.req.param('seq')));
    if (p.status !== 'batched') return c.json({ status: p.status });
    const out = [];
    for (const a of p.anchors) {
      const ch = engine.chain(a.network);
      if (!ch || a.status !== 'final') { out.push({ network: a.network, status: a.status }); continue; }
      const code = await ch.checkPage(p.core, p.r, p.s, p.proof, a.root_id, Number(c.req.query('minHuman') ?? 0));
      out.push({ network: a.network, chain_id: a.chain_id, root_id: a.root_id, check: code, ok: code === 0 });
    }
    return c.json({ device_id: p.device_id, seq: p.seq, results: out });
  });
  /** Leaves a public PageVerified event on-chain. It costs gas from the verifier's wallet, so only a site (API key) may ask. */
  app.post('/v1/pages/:device/:seq/attest', async (c) => {
    site(c);
    const p: any = engine.proof(c.req.param('device'), Number(c.req.param('seq')));
    if (p.status !== 'batched') return c.json({ status: p.status }, 409);
    const a = p.anchors.find((x: any) => x.status === 'final' && (!c.req.query('network') || x.network === c.req.query('network')));
    if (!a) return c.json({ error: 'no final anchor yet' }, 409);
    const ch = engine.chain(a.network)!;
    const tx = await ch.attestPage(p.core, p.r, p.s, p.proof, a.root_id, 0);
    return c.json({ network: a.network, tx, explorer: ch.txUrl(tx) });
  });

  return app;
}

/** WebSockets: /v1/devices/:id/app (band app), /v1/sessions/:id/site (SDK), /v1/sessions/:id/watch (teacher). */
export function attachSockets(server: any, engine: Engine) {
  const wss = new WebSocketServer({ noServer: true, maxPayload: 2 * 1024 * 1024 });
  server.on('close', () => { for (const c of wss.clients) c.terminate(); wss.close(); });
  server.on('upgrade', (req: IncomingMessage, socket: any, head: Buffer) => {
    const url = new URL(req.url ?? '/', 'http://x');
    const token = url.searchParams.get('token');
    let m = url.pathname.match(/^\/v1\/devices\/(0x[0-9a-fA-F]{64})\/app$/);
    if (m) {
      const dev = engine.appFromToken(token);
      if (!dev || dev !== m[1].toLowerCase()) return refuse(socket, 401);
      return wss.handleUpgrade(req, socket, head, (ws) => onApp(engine, dev, ws));
    }
    m = url.pathname.match(/^\/v1\/sessions\/([\w-]+)\/(site|watch)$/);
    if (m) {
      const ti = engine.tokenInfo(token);
      if (!ti || ti.session.id !== m[1] || (m[2] === 'site' && ti.role !== 'site')) return refuse(socket, 401);
      return wss.handleUpgrade(req, socket, head, (ws) => onSession(engine, ti.session, m![2], ws));
    }
    refuse(socket, 404);
  });
}

function refuse(socket: any, code: number) {
  socket.write(`HTTP/1.1 ${code} ${code === 401 ? 'Unauthorized' : 'Not Found'}\r\nConnection: close\r\n\r\n`);
  socket.destroy();
}

function onApp(engine: Engine, device_id: string, ws: WebSocket) {
  engine.appConnected(device_id, ws);
  ws.on('message', async (data) => {
    let msg: any;
    try { msg = JSON.parse(String(data)); } catch { return send(ws, { type: 'error', error: 'bad json' }); }
    if (msg.type === 'page') {
      const r = await engine.onPage(device_id, msg);
      send(ws, { type: 'page_ack', seq: r.seq ?? msg.seq ?? null, ...r });
    } else if (msg.type === 'ping') {
      send(ws, { type: 'pong', t: msg.t, server_time: Date.now() });
    } else if (msg.type === 'link_code') {
      send(ws, { type: 'link_code', ...engine.linkCode(device_id) });
    }
  });
  ws.on('close', () => engine.appClosed(device_id, ws));
}

function onSession(engine: Engine, s: any, role: string, ws: WebSocket) {
  if (role === 'site') s.site.add(ws); else s.watchers.add(ws);
  send(ws, engine.snapshot(s));
  ws.on('message', (data) => {
    if (role !== 'site') return;
    let msg: any;
    try { msg = JSON.parse(String(data)); } catch { return; }
    if (msg.type === 'events') engine.siteEvents(s, msg.events);
    else if (msg.type === 'ping') send(ws, { type: 'pong', t: msg.t, server_time: Date.now() });
  });
  ws.on('close', () => { s.site.delete(ws); s.watchers.delete(ws); });
}
