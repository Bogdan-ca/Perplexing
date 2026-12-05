// One Durable Object per band. It holds the band app's WebSocket, hands out nonces, and checks every
// signed page, one at a time: signature, hash chain, nonce, event list. Accepted pages go to Supabase,
// their event lists to Redis (1 h) and to the live session, and their digests to the Merkle queue.
import { DurableObject } from 'cloudflare:workers';
import * as M from '@perplex/schema/perplex.js';
import { bandEventsOf } from '@perplex/schema/match.js';
import { CFG, now, type Env } from './config.ts';
import { db, q, redis, K, newLinkCode } from './store.ts';

const rnd = (n: number) => M.toHex(crypto.getRandomValues(new Uint8Array(n)));

export function send(ws: WebSocket | undefined, msg: unknown) {
  try { if (ws && ws.readyState === 1) ws.send(JSON.stringify(msg)); } catch { /* closed */ }
}

type Nonce = { nonce: string; at: number };

export class DeviceDO extends DurableObject<Env> {
  dev: any = null; // the devices row; this object is its only writer
  app?: WebSocket;
  nonces: Nonce[] = [];
  sessionId: string | null = null;
  timer: any = null;
  queue: Promise<unknown> = Promise.resolve();
  lastPageAt = 0;

  constructor(ctx: DurableObjectState, env: Env) {
    super(ctx, env);
    ctx.blockConcurrencyWhile(async () => { this.sessionId = (await ctx.storage.get<string>('session')) ?? null; });
  }

  private async load(id: string) {
    id = id.toLowerCase();
    if (!this.dev || this.dev.id !== id) {
      const rows = await q<any[]>(db(this.env).from('devices').select('*').eq('id', id).limit(1));
      this.dev = rows[0] ?? null;
    }
    return this.dev;
  }

  private session(id = this.sessionId) {
    return id ? this.env.SESSION.get(this.env.SESSION.idFromName(id)) : null;
  }

  // ---------------------------------------------------------------- the band app's WebSocket

  async fetch(req: Request) {
    const dev = await this.load(req.headers.get('x-device-id') ?? '');
    if (!dev) return new Response('unknown device', { status: 404 });
    const pair = new WebSocketPair();
    const [client, server] = Object.values(pair);
    server.accept();
    if (this.app && this.app !== server) { try { this.app.close(4000, 'replaced by a new connection'); } catch { /* gone */ } }
    this.app = server;
    server.addEventListener('message', (ev) => { this.onAppMessage(server, ev.data).catch((e) => send(server, { type: 'error', error: e.message })); });
    const closed = () => { if (this.app === server) { this.app = undefined; this.stopNonces(); } };
    server.addEventListener('close', closed);
    server.addEventListener('error', closed);
    send(server, { type: 'hello', device_id: dev.id, server_time: now(), last_seq: dev.last_seq ?? null, last_digest: dev.last_digest ?? null });
    this.pushNonce().catch(() => {});
    this.startNonces();
    if (this.sessionId) {
      this.session()!.brief().then((b) => {
        if (b?.status === 'live') send(server, { type: 'session_start', session_id: b.id, site_id: b.site_id, policy: b.policy });
      }).catch(() => {});
    }
    return new Response(null, { status: 101, webSocket: client });
  }

  private async onAppMessage(ws: WebSocket, data: unknown) {
    let msg: any;
    try { msg = JSON.parse(String(data)); } catch { return send(ws, { type: 'error', error: 'bad json' }); }
    if (msg.type === 'page') {
      const r = await this.onPage(this.dev.id, msg);
      send(ws, { type: 'page_ack', seq: r.seq ?? msg.seq ?? null, ...r });
    } else if (msg.type === 'ping') {
      send(ws, { type: 'pong', t: msg.t, server_time: now() });
    } else if (msg.type === 'link_code') {
      send(ws, { type: 'link_code', ...(await newLinkCode(this.env, this.dev.id, CFG.linkCodeTtlSec)) });
    }
  }

  private startNonces() {
    this.stopNonces();
    this.timer = setInterval(() => { this.pushNonce().catch(() => {}); }, CFG.nonceEveryMs);
  }

  private stopNonces() {
    if (this.timer) clearInterval(this.timer);
    this.timer = null;
  }

  private async pushNonce() {
    const n = { nonce: rnd(16), at: now() };
    this.nonces.push(n);
    while (this.nonces.length > 6) this.nonces.shift();
    send(this.app, { type: 'nonce', nonce: n.nonce, at: n.at });
    if (this.sessionId) this.session()!.addNonce(n).catch(() => {});
    await redis(this.env).set(K.nonce(this.dev.id, n.nonce), n.at, { ex: 30 });
  }

  // ---------------------------------------------------------------- RPC from the Worker and the session

  /** Checks one page. Pages of one band are checked one at a time, in order. */
  onPage(deviceId: string, msg: any): Promise<any> {
    const p = this.queue.then(() => this.check(deviceId, msg));
    this.queue = p.catch(() => {});
    return p;
  }

  async attach(s: { id: string; site_id: string; policy: string }) {
    const old = this.sessionId;
    if (old && old !== s.id) this.session(old)!.flag('device', 'moved_to_another_session', { to: s.id }).catch(() => {});
    this.sessionId = s.id;
    await this.ctx.storage.put('session', s.id);
    send(this.app, { type: 'session_start', session_id: s.id, site_id: s.site_id, policy: s.policy });
    return { nonces: this.nonces.slice() };
  }

  async detach(sessionId: string) {
    if (this.sessionId !== sessionId) return;
    this.sessionId = null;
    await this.ctx.storage.delete('session');
  }

  notify(msg: unknown) { send(this.app, msg); }

  status() { return { online: !!this.app, last_page_at: this.lastPageAt || null }; }

  // ---------------------------------------------------------------- page checks

  private async reject(reason: string, detail: any = {}) {
    if (this.sessionId) await this.session()!.flag('page_rejected', reason, detail).catch(() => {});
    return { ok: false, error: reason, ...detail };
  }

  private async check(deviceId: string, msg: any) {
    const dev = await this.load(deviceId);
    if (!dev) return this.reject('unknown_device');
    if (dev.status !== 'active') return this.reject('device_revoked');
    let core: Uint8Array, sig: Uint8Array, evBytes: Uint8Array;
    try {
      core = M.fromHex(String(msg.core)); sig = M.fromHex(String(msg.sig)); evBytes = M.fromHex(String(msg.events ?? '0x'));
    } catch { return this.reject('bad_encoding'); }
    if (core.length !== M.CORE_LEN) return this.reject('bad_length');
    const p = M.decodeCore(core);
    if (p.ver !== M.CORE_VER) return this.reject('bad_version');
    if (p.device_id !== dev.id) return this.reject('wrong_device');
    if (!(await M.verifySig(core, sig, dev.x, dev.y))) return this.reject('bad_signature', { seq: p.seq });
    const digest = M.toHex(await M.sha256(core));

    const last = dev.last_seq == null ? -1 : Number(dev.last_seq);
    if (p.seq <= last) return this.reject('replay', { seq: p.seq, last_seq: last });
    let chain = 'ok';
    if (last >= 0) {
      if (p.seq === last + 1) { if (p.prev !== dev.last_digest) return this.reject('chain_break', { seq: p.seq }); }
      else chain = 'gap';
    }
    let at = this.nonces.find((x) => x.nonce === p.nonce)?.at;
    if (at === undefined) at = (await redis(this.env).get<number>(K.nonce(dev.id, p.nonce))) ?? undefined;
    if (at === undefined || now() - Number(at) > CFG.nonceMaxAgeMs) return this.reject('stale_nonce', { seq: p.seq });
    if (evBytes.length % M.EVENT_LEN) return this.reject('bad_events');
    if (M.toHex(await M.sha256(evBytes)) !== p.ev_hash) return this.reject('evlist_mismatch', { seq: p.seq });
    const events = M.decodeEvents(evBytes);
    const c = M.countEvents(events);
    if (c.n_ev !== p.n_ev || c.n_bound !== p.n_bound || c.n_inj !== p.n_inj || JSON.stringify(c.by_kind) !== JSON.stringify(p.by_kind))
      return this.reject('counts_mismatch', { seq: p.seq });
    if (p.t1 < p.t0 || p.t1 - p.t0 > 10_000) return this.reject('bad_window', { seq: p.seq });

    // accepted
    const sid = this.sessionId;
    const t0u = p.t0 + p.utc_off, t1u = p.t1 + p.utc_off;
    const sigOwner = msg.sig_owner ? M.toHex(M.fromHex(String(msg.sig_owner))) : null;
    await q(db(this.env).from('pages').insert({
      device_id: dev.id, seq: p.seq, session_id: sid, t0: t0u, t1: t1u, core: M.toHex(core), sig: M.toHex(sig), sig_owner: sigOwner,
      digest, human: p.human, owner: p.owner, live: p.live, n_ev: p.n_ev, n_bound: p.n_bound, n_inj: p.n_inj, received_at: now(),
    }));
    await q(db(this.env).from('devices').update({ last_seq: p.seq, last_digest: digest }).eq('id', dev.id));
    dev.last_seq = p.seq; dev.last_digest = digest;
    this.lastPageAt = now();
    const r = redis(this.env);
    await Promise.all([
      r.set(K.evlist(dev.id, p.seq), M.toHex(evBytes), { ex: CFG.evlistTtlSec }),
      r.rpush(K.queue, { d: dev.id, s: p.seq, g: digest, t0: t0u, t1: t1u, sid }),
    ]);

    if (sid) {
      const info = { seq: p.seq, t0u, t1u, digest, prev: p.prev, human: p.human, owner: p.owner, live: p.live, n_ev: p.n_ev,
        n_bound: p.n_bound, n_inj: p.n_inj, model: p.model_ascii, chain, received_at: now(), batch_id: null };
      await this.session(sid)!.onPage(info, bandEventsOf(p, events)).catch(() => {});
    }
    return { ok: true, seq: p.seq, chain, digest };
  }
}
