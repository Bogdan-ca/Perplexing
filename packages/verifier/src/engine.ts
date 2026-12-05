// The verifier's state machine: bands (devices), signed pages, exam sessions, the live cross-check,
// Merkle batches and on-chain anchors. HTTP and WebSocket plumbing lives in http.ts.
import * as M from '@perplex/schema/perplex.js';
import { crossCheck, summarize, bandEventsOf, cleanSiteEvent, verdictReasons, STATUSES, SiteLag } from '@perplex/schema/match.js';
import type { WebSocket } from 'ws';
import type { Db } from './db.ts';
import type { ChainLink } from './chain.ts';
import { cfg } from './config.ts';

const now = () => Date.now();
const rnd = (n: number) => M.toHex(crypto.getRandomValues(new Uint8Array(n)));
const ZERO32 = '0x' + '00'.repeat(32);
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
const withTimeout = <T>(p: Promise<T>, ms: number) =>
  Promise.race([p, sleep(ms).then(() => { throw new Error('timeout'); })]) as Promise<T>;

export function send(ws: WebSocket | undefined, msg: unknown) {
  if (ws && ws.readyState === 1) ws.send(JSON.stringify(msg));
}

type Nonce = { nonce: string; at: number };
type DevRt = { app?: WebSocket; nonces: Nonce[]; sessionId?: string; lastPageAt?: number; queue: Promise<unknown> };
type SiteEv = { t: number; kind: string; btn?: string; key_class?: string; dx?: number; dy?: number };
type PageInfo = {
  seq: number; t0u: number; t1u: number; digest: string; prev: string; human: number; owner: number; live: number;
  n_ev: number; n_bound: number; n_inj: number; model: string; chain: string; received_at: number; batch_id: number | null;
};


export class Session {
  id: string; site_id: string; user_ref_hash: string; device_id: string | null; policy: string;
  status: 'link_required' | 'live' | 'finishing' | 'finished';
  started_at: number; ended_at: number | null = null;
  site = new Set<WebSocket>();
  watchers = new Set<WebSocket>();
  pending: SiteEv[] = [];
  siteLag = new SiteLag();
  judgedUntil: number;
  items: any[] = [];
  pages: PageInfo[] = [];
  band: any[] = [];
  used = new Set<string>();
  offset = 0;
  flags: any[] = [];
  nonces: Nonce[] = [];
  siteEventCount = 0;
  result: any = null;

  constructor(o: { id: string; site_id: string; user_ref_hash: string; device_id: string | null; policy: string }) {
    this.id = o.id; this.site_id = o.site_id; this.user_ref_hash = o.user_ref_hash; this.device_id = o.device_id; this.policy = o.policy;
    this.status = o.device_id ? 'live' : 'link_required';
    this.started_at = now();
    this.judgedUntil = this.started_at;
  }
}

export class Engine {
  db: Db; chains: ChainLink[]; signer: any;
  rts = new Map<string, DevRt>();
  sessions = new Map<string, Session>();
  challenges = new Map<string, { device_id: string; exp: number }>();
  appTokens = new Map<string, { device_id: string; exp: number }>();
  clientTokens = new Map<string, { session_id: string; role: 'site' | 'watch'; exp: number }>();
  linkCodes = new Map<string, { device_id: string; exp: number }>();
  evlists = new Map<string, { events: any[]; hex: string; exp: number }>();
  anchorWaits = new Map<string, Promise<unknown>>();
  batching = false;
  timers: any[] = [];

  constructor(db: Db, chains: ChainLink[], signer: any) {
    this.db = db; this.chains = chains; this.signer = signer;
  }

  start() {
    this.timers.push(setInterval(() => this.tickNonces(), cfg.nonceEveryMs));
    this.timers.push(setInterval(() => this.tickMatch(), 250));
    this.timers.push(setInterval(() => this.tickState(), 1000));
    this.timers.push(setInterval(() => this.runBatch().catch((e) => console.error('[batch]', e.message)), cfg.batchSeconds * 1000));
    this.timers.push(setInterval(() => this.cleanup(), 60_000));
  }

  stop() { for (const t of this.timers) clearInterval(t); }

  rt(device_id: string): DevRt {
    let r = this.rts.get(device_id);
    if (!r) { r = { nonces: [], queue: Promise.resolve() }; this.rts.set(device_id, r); }
    return r;
  }

  device(id: string): any {
    return this.db.prepare('SELECT * FROM devices WHERE id = ?').get(id.toLowerCase());
  }

  chain(name: string) { return this.chains.find((c) => c.name === name); }

  // ================================================================ devices

  async registerDevice(x: string, y: string, fw = ZERO32) {
    const X = M.toHex(M.fromHex(x)), Y = M.toHex(M.fromHex(y));
    if (M.fromHex(X).length !== 32 || M.fromHex(Y).length !== 32) throw new Error('x and y must be 32 bytes');
    await M.importPublicKey(X, Y); // throws if the point is not on P-256
    const id = M.deviceIdOf(X, Y);
    this.db.prepare('INSERT OR IGNORE INTO devices (id, x, y, status, fw, created_at) VALUES (?, ?, ?, ?, ?, ?)').run(id, X, Y, 'active', fw, now());
    const regs = [];
    for (const c of this.chains) {
      try {
        const r = await c.registerDevice(id as any, X as any, Y as any, (fw.length === 66 ? fw : ZERO32) as any);
        this.db.prepare('INSERT OR REPLACE INTO device_regs VALUES (?, ?, ?, ?, ?)').run(id, c.name, r.tx, r.already ? 'already' : 'final', null);
        regs.push({ network: c.name, tx: r.tx, status: r.already ? 'already_registered' : 'registered', explorer: c.txUrl(r.tx) });
      } catch (e: any) {
        this.db.prepare('INSERT OR REPLACE INTO device_regs VALUES (?, ?, ?, ?, ?)').run(id, c.name, null, 'error', e.shortMessage ?? e.message);
        regs.push({ network: c.name, status: 'error', error: e.shortMessage ?? e.message });
      }
    }
    return { device_id: id, x: X, y: Y, chains: regs };
  }

  publicDevice(id: string) {
    const d = this.device(id);
    if (!d) return null;
    const regs = this.db.prepare('SELECT network, tx, status FROM device_regs WHERE device_id = ?').all(d.id);
    const r = this.rts.get(d.id);
    return { device_id: d.id, x: d.x, y: d.y, status: d.status, last_seq: d.last_seq, online: !!r?.app, chains: regs };
  }

  challenge(device_id: string) {
    if (!this.device(device_id)) throw new Error('unknown device: register it first');
    const c = rnd(32);
    this.challenges.set(c, { device_id: device_id.toLowerCase(), exp: now() + 60_000 });
    return c;
  }

  async auth(device_id: string, challenge: string, sig: string) {
    const ch = this.challenges.get(challenge);
    this.challenges.delete(challenge);
    if (!ch || ch.device_id !== device_id.toLowerCase() || ch.exp < now()) throw new Error('unknown or expired challenge');
    const d = this.device(device_id);
    if (d.status !== 'active') throw new Error('device revoked');
    if (!(await M.verifySig(M.authMessage(challenge), sig, d.x, d.y))) throw new Error('bad signature');
    const token = rnd(32);
    this.appTokens.set(token, { device_id: d.id, exp: now() + 12 * 3600_000 });
    return { token, expires_in: 12 * 3600 };
  }

  appFromToken(token: string | null) {
    const t = token ? this.appTokens.get(token) : undefined;
    return t && t.exp > now() ? t.device_id : null;
  }

  linkCode(device_id: string) {
    let code = '';
    do code = String(crypto.getRandomValues(new Uint32Array(1))[0] % 1_000_000).padStart(6, '0');
    while (this.linkCodes.has(code));
    this.linkCodes.set(code, { device_id, exp: now() + 5 * 60_000 });
    return { code, expires_in: 300 };
  }

  appConnected(device_id: string, ws: WebSocket) {
    const r = this.rt(device_id);
    if (r.app && r.app !== ws) r.app.close(4000, 'replaced by a new connection');
    r.app = ws;
    send(ws, { type: 'hello', device_id, server_time: now(), last_seq: this.device(device_id)?.last_seq ?? null, last_digest: this.device(device_id)?.last_digest ?? null });
    this.pushNonce(device_id);
    const s = r.sessionId ? this.sessions.get(r.sessionId) : undefined;
    if (s && s.status === 'live') send(ws, { type: 'session_start', session_id: s.id, site_id: s.site_id, policy: s.policy });
  }

  appClosed(device_id: string, ws: WebSocket) {
    const r = this.rt(device_id);
    if (r.app === ws) r.app = undefined;
  }

  pushNonce(device_id: string) {
    const r = this.rt(device_id);
    const n = { nonce: rnd(16), at: now() };
    r.nonces.push(n);
    while (r.nonces.length > 6) r.nonces.shift();
    const s = r.sessionId ? this.sessions.get(r.sessionId) : undefined;
    if (s && s.status === 'live') s.nonces.push(n);
    send(r.app, { type: 'nonce', nonce: n.nonce, at: n.at });
  }

  tickNonces() {
    for (const [id, r] of this.rts) if (r.app) this.pushNonce(id);
  }

  // ================================================================ pages

  /** Runs the page checks one page at a time per band. */
  onPage(device_id: string, msg: any) {
    const r = this.rt(device_id);
    const p = r.queue.then(() => this.checkAndStorePage(device_id, msg));
    r.queue = p.catch(() => {});
    return p;
  }

  private reject(device_id: string, reason: string, detail: any = {}) {
    const r = this.rts.get(device_id);
    const s = r?.sessionId ? this.sessions.get(r.sessionId) : undefined;
    if (s && s.status === 'live') this.flag(s, 'page_rejected', reason, detail);
    return { ok: false, error: reason, ...detail };
  }

  private async checkAndStorePage(device_id: string, msg: any) {
    const dev = this.device(device_id);
    if (!dev) return this.reject(device_id, 'unknown_device');
    if (dev.status !== 'active') return this.reject(device_id, 'device_revoked');
    let core: Uint8Array, sig: Uint8Array, evBytes: Uint8Array;
    try {
      core = M.fromHex(String(msg.core)); sig = M.fromHex(String(msg.sig)); evBytes = M.fromHex(String(msg.events ?? '0x'));
    } catch { return this.reject(device_id, 'bad_encoding'); }
    if (core.length !== M.CORE_LEN) return this.reject(device_id, 'bad_length');
    const p = M.decodeCore(core);
    if (p.ver !== M.CORE_VER) return this.reject(device_id, 'bad_version');
    if (p.device_id !== dev.id) return this.reject(device_id, 'wrong_device');
    if (!(await M.verifySig(core, sig, dev.x, dev.y))) return this.reject(device_id, 'bad_signature', { seq: p.seq });
    const digest = M.toHex(await M.sha256(core));

    const last = dev.last_seq ?? -1;
    if (p.seq <= last) return this.reject(device_id, 'replay', { seq: p.seq, last_seq: last });
    let chain = 'ok';
    if (last >= 0) {
      if (p.seq === last + 1) { if (p.prev !== dev.last_digest) return this.reject(device_id, 'chain_break', { seq: p.seq }); }
      else chain = 'gap';
    }
    const r = this.rt(device_id);
    const n = r.nonces.find((x) => x.nonce === p.nonce);
    if (!n || now() - n.at > cfg.nonceMaxAgeMs) return this.reject(device_id, 'stale_nonce', { seq: p.seq });
    if (evBytes.length % M.EVENT_LEN) return this.reject(device_id, 'bad_events');
    if (M.toHex(await M.sha256(evBytes)) !== p.ev_hash) return this.reject(device_id, 'evlist_mismatch', { seq: p.seq });
    const events = M.decodeEvents(evBytes);
    const c = M.countEvents(events);
    if (c.n_ev !== p.n_ev || c.n_bound !== p.n_bound || c.n_inj !== p.n_inj || JSON.stringify(c.by_kind) !== JSON.stringify(p.by_kind))
      return this.reject(device_id, 'counts_mismatch', { seq: p.seq });
    if (p.t1 < p.t0 || p.t1 - p.t0 > 10_000) return this.reject(device_id, 'bad_window', { seq: p.seq });

    const s = r.sessionId ? this.sessions.get(r.sessionId) : undefined;
    const inSession = s && (s.status === 'live' || s.status === 'finishing') && !s.ended_at ? s : undefined;
    const t0u = p.t0 + p.utc_off, t1u = p.t1 + p.utc_off;
    const sigOwner = msg.sig_owner ? M.toHex(M.fromHex(String(msg.sig_owner))) : null;
    this.db.prepare(`INSERT INTO pages (device_id, seq, session_id, t0, t1, core, sig, sig_owner, digest, human, owner, live, n_ev, n_bound, n_inj, received_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`).run(
      dev.id, p.seq, inSession?.id ?? null, t0u, t1u, M.toHex(core), M.toHex(sig), sigOwner, digest, p.human, p.owner, p.live, p.n_ev, p.n_bound, p.n_inj, now());
    this.db.prepare('UPDATE devices SET last_seq = ?, last_digest = ? WHERE id = ?').run(p.seq, digest, dev.id);
    this.evlists.set(`${dev.id}:${p.seq}`, { events, hex: M.toHex(evBytes), exp: now() + cfg.evlistTtlMs });
    r.lastPageAt = now();

    const info: PageInfo = { seq: p.seq, t0u, t1u, digest, prev: p.prev, human: p.human, owner: p.owner, live: p.live, n_ev: p.n_ev,
      n_bound: p.n_bound, n_inj: p.n_inj, model: p.model_ascii, chain, received_at: now(), batch_id: null };
    if (inSession) {
      inSession.pages.push(info);
      inSession.band.push(...bandEventsOf(p, events));
      if (chain === 'gap') this.flag(inSession, 'page_gap', 'pages_missing', { seq: p.seq });
      this.broadcast(inSession, { type: 'page', ...info, checks: { signature: true, chain, nonce: true, ev_hash: true, counts: true } });
    }
    return { ok: true, seq: p.seq, chain, digest };
  }

  // ================================================================ sessions

  async createSession(site_id: string, user_ref: string, policy = 'normal') {
    if (!cfg.policies[policy]) throw new Error(`unknown policy ${policy}`);
    const user_ref_hash = M.toHex(await M.sha256(new TextEncoder().encode(`${site_id}:${user_ref}`)));
    const link: any = this.db.prepare('SELECT device_id FROM site_links WHERE site_id = ? AND user_ref_hash = ?').get(site_id, user_ref_hash);
    const id = 'ses_' + rnd(10).slice(2);
    const s = new Session({ id, site_id, user_ref_hash, device_id: link?.device_id ?? null, policy });
    this.sessions.set(id, s);
    const client_token = rnd(24), watch_token = rnd(24);
    this.clientTokens.set(client_token, { session_id: id, role: 'site', exp: now() + 6 * 3600_000 });
    this.clientTokens.set(watch_token, { session_id: id, role: 'watch', exp: now() + 24 * 3600_000 });
    this.db.prepare('INSERT INTO sessions (id, site_id, user_ref_hash, device_id, policy, status, started_at) VALUES (?, ?, ?, ?, ?, ?, ?)')
      .run(id, site_id, user_ref_hash, s.device_id, policy, s.status, s.started_at);
    if (s.device_id) this.attach(s);
    return { session_id: id, client_token, watch_token, device_id: s.device_id, status: s.status, verifier_url: cfg.publicUrl };
  }

  private attach(s: Session) {
    const r = this.rt(s.device_id!);
    const old = r.sessionId ? this.sessions.get(r.sessionId) : undefined;
    if (old && old !== s && old.status === 'live') this.flag(old, 'device', 'moved_to_another_session', { to: s.id });
    r.sessionId = s.id;
    s.nonces.push(...r.nonces);
    send(r.app, { type: 'session_start', session_id: s.id, site_id: s.site_id, policy: s.policy });
  }

  tokenInfo(token: string | null) {
    const t = token ? this.clientTokens.get(token) : undefined;
    if (!t || t.exp < now()) return null;
    const s = this.sessions.get(t.session_id);
    return s ? { session: s, role: t.role } : null;
  }

  link(client_token: string, code: string) {
    const ti = this.tokenInfo(client_token);
    if (!ti || ti.role !== 'site') throw new Error('bad client token');
    const lc = this.linkCodes.get(String(code).trim());
    if (!lc || lc.exp < now()) throw new Error('wrong or expired code');
    this.linkCodes.delete(String(code).trim());
    const s = ti.session;
    this.db.prepare('INSERT OR REPLACE INTO site_links VALUES (?, ?, ?, ?)').run(s.site_id, s.user_ref_hash, lc.device_id, now());
    s.device_id = lc.device_id;
    s.status = 'live';
    this.db.prepare('UPDATE sessions SET device_id = ?, status = ? WHERE id = ?').run(s.device_id, s.status, s.id);
    this.attach(s);
    this.broadcast(s, { type: 'linked', device_id: s.device_id });
    return { device_id: s.device_id };
  }

  siteEvents(s: Session, events: any[]) {
    if (!Array.isArray(events) || s.status === 'finished') return;
    const t = now();
    for (const e of events.slice(0, 5000)) {
      // Keep only the fields we define. Whatever else a page might send (e.g. key codes) is dropped here.
      const ev = cleanSiteEvent(e, s.started_at, t);
      if (!ev) continue;
      s.siteLag.note(ev.t, t);
      s.pending.push(ev);
      s.siteEventCount++;
    }
  }

  private judge(s: Session, horizon: number) {
    const chunk = s.pending.filter((e) => e.t < horizon);
    if (!chunk.length) { s.judgedUntil = Math.max(s.judgedUntil, Math.min(horizon, now())); return; }
    s.pending = s.pending.filter((e) => e.t >= horizon);
    const lo = Math.min(...chunk.map((e) => e.t)) - 2000, hi = Math.min(horizon, now()) + 2000;
    const band = s.band.filter((b) => b.utc >= lo && b.utc <= hi);
    const covered = (t: number) => s.pages.some((p) => t >= p.t0u - 250 && t <= p.t1u + 250);
    const r = crossCheck(band, chunk, { ...cfg.match, offset: s.offset, used: s.used, covered });
    if (r.pairs >= 3) s.offset = s.items.length ? 0.7 * s.offset + 0.3 * r.offset : r.offset;
    s.items.push(...r.items);
    s.judgedUntil = Math.max(s.judgedUntil, Math.min(horizon, now()));
    // band events older than this can no longer match anything
    const keep = s.judgedUntil - 5000;
    if (s.band.length > 5000) s.band = s.band.filter((b) => b.utc >= keep);
    if (r.items.length) this.broadcast(s, { type: 'items', items: r.items.map(slimItem) });
  }

  tickMatch() {
    const t = now();
    for (const s of this.sessions.values()) {
      if (s.status !== 'live' && s.status !== 'link_required') continue;
      // in the page's clock: wait matchDelay after the page saw the input, whatever the page's clock says
      const horizon = Math.floor((t - s.siteLag.value - cfg.matchDelayMs) / cfg.match.bin) * cfg.match.bin;
      if (horizon > s.judgedUntil || s.pending.some((e) => e.t < horizon)) this.judge(s, horizon);
    }
  }

  stateOf(s: Session) {
    const t = now();
    const recent = s.items.filter((i) => i.t > t - 10_000 - cfg.matchDelayMs);
    const lastPage = s.pages.at(-1);
    const r = s.device_id ? this.rts.get(s.device_id) : undefined;
    const { unbound: _u, ...sum } = summarize(s.items);
    return {
      type: 'state', session_id: s.id, status: s.status, policy: s.policy, device_id: s.device_id,
      band_online: !!r?.app && !!r.lastPageAt && t - r.lastPageAt < 3000,
      human_live: recent.length ? recent.filter((i) => i.status === 'human').length / recent.length : null,
      page_human: lastPage?.human ?? null, owner: lastPage?.owner ?? null, live_flags: lastPage?.live ?? null,
      model: lastPage?.model ?? null, pages: s.pages.length, site_events: s.siteEventCount,
      offset_ms: Math.round(s.offset), summary: sum, started_at: s.started_at, server_time: t,
    };
  }

  tickState() {
    for (const s of this.sessions.values()) if (s.status !== 'finished') this.broadcast(s, this.stateOf(s));
  }

  snapshot(s: Session) {
    const anchors = this.sessionBatchAnchors(s.id);
    return { type: 'snapshot', state: this.stateOf(s), items: s.items.map(slimItem), pages: s.pages, flags: s.flags, anchors, result: s.result };
  }

  flag(s: Session, kind: string, reason: string, detail: any = {}) {
    const f = { t: now(), kind, reason, detail };
    s.flags.push(f);
    this.db.prepare('INSERT INTO flags (session_id, device_id, t, kind, reason, detail) VALUES (?, ?, ?, ?, ?, ?)')
      .run(s.id, s.device_id, f.t, kind, reason, JSON.stringify(detail));
    this.broadcast(s, { type: 'flag', ...f });
  }

  broadcast(s: Session, msg: unknown) {
    const j = JSON.stringify(msg);
    for (const ws of [...s.site, ...s.watchers]) if (ws.readyState === 1) ws.send(j);
  }

  async finish(session_id: string) {
    const s = this.sessions.get(session_id);
    if (!s) throw new Error('unknown or expired session');
    if (s.result) return s.result;
    if (s.status === 'finishing') { while (!s.result) await sleep(200); return s.result; }
    s.status = 'finishing';
    await sleep(cfg.matchDelayMs + 300); // let the last pages arrive
    this.judge(s, Infinity);
    s.ended_at = now();
    const sum = summarize(s.items);
    const pages = s.pages;
    const owner_ratio = pages.length ? pages.filter((p) => p.owner >= 50).length / pages.length : 0;
    const reasons: string[] = verdictReasons({ deviceId: s.device_id, pageCount: pages.length, sum, policy: s.policy,
      rejectedPages: s.flags.filter((f) => f.kind === 'page_rejected').length });
    const pass = reasons.length === 0;

    // seal: anchor this session's pages now, then record the result on-chain
    await this.runBatch(20_000).catch((e) => console.error('[finish batch]', e.message));
    const head = pages.at(-1)?.digest ?? ZERO32;
    const fromSeq = pages[0]?.seq ?? 0, toSeq = pages.at(-1)?.seq ?? 0;
    const sessionKey = M.toHex(M.keccak256(new TextEncoder().encode(s.id)));
    const sessionAnchors = await Promise.all(this.chains.map(async (c) => {
      try {
        const { tx, done } = await c.recordSession({ sessionId: sessionKey as any, deviceId: (s.device_id ?? ZERO32) as any, head: head as any,
          fromSeq, toSeq, humanBps: Math.round(sum.human_ratio * 10000), ownerBps: Math.round(owner_ratio * 10000), pass });
        let status = 'sent';
        try { await withTimeout(done, 25_000); status = 'final'; } catch { /* still pending */ }
        this.db.prepare('INSERT OR REPLACE INTO session_anchors VALUES (?, ?, ?, ?, ?, ?)').run(s.id, c.name, c.chainId, tx, status, null);
        return { network: c.name, chain_id: c.chainId, tx, status, explorer: c.txUrl(tx) };
      } catch (e: any) {
        this.db.prepare('INSERT OR REPLACE INTO session_anchors VALUES (?, ?, ?, ?, ?, ?)').run(s.id, c.name, c.chainId, null, 'error', e.shortMessage ?? e.message);
        return { network: c.name, chain_id: c.chainId, status: 'error', error: e.shortMessage ?? e.message };
      }
    }));
    const anchors = this.sessionBatchAnchors(s.id);
    const dev = s.device_id ? this.device(s.device_id) : null;
    const claims = {
      sub: s.user_ref_hash, sid: s.id, policy: s.policy, pass, reasons,
      device: s.device_id ? { id: s.device_id, status: dev?.status } : null,
      summary: {
        n_ev: sum.total, n_bound: sum.human, n_inj: sum.injected, n_site_only: sum.site_only, n_no_muscle: sum.no_muscle,
        human_ratio: round3(sum.human_ratio), owner_ratio: round3(owner_ratio), groups: sum.groups,
        unbound: sum.unbound.slice(0, 100), unbound_total: sum.unbound.length,
      },
      pages: { count: pages.length, from_seq: fromSeq, to_seq: toSeq, head, rejected: s.flags.filter((f) => f.kind === 'page_rejected').length },
      anchors, session_anchor: { key: sessionKey, chains: sessionAnchors },
    };
    const token = await this.signer.sign(claims, s.site_id);
    s.status = 'finished';
    s.result = { token, pass, reasons, claims };
    this.db.prepare('UPDATE sessions SET status = ?, ended_at = ?, summary = ?, token = ?, pass = ? WHERE id = ?')
      .run('finished', s.ended_at, JSON.stringify(claims), token, pass ? 1 : 0, s.id);
    const r = s.device_id ? this.rts.get(s.device_id) : undefined;
    if (r?.sessionId === s.id) { send(r.app, { type: 'session_end', session_id: s.id, pass }); r.sessionId = undefined; }
    this.broadcast(s, this.stateOf(s));
    this.broadcast(s, { type: 'finished', ...s.result });
    return s.result;
  }

  evidence(session_id: string) {
    const s = this.sessions.get(session_id);
    const row: any = this.db.prepare('SELECT * FROM sessions WHERE id = ?').get(session_id);
    if (!row) throw new Error('unknown session');
    const dev = row.device_id ? this.device(row.device_id) : null;
    const pages = (this.db.prepare('SELECT seq, core, sig, digest, batch_id FROM pages WHERE session_id = ? ORDER BY seq').all(session_id) as any[])
      .map((p) => ({ ...p, events: this.evlists.get(`${row.device_id}:${p.seq}`)?.hex ?? null }));
    return {
      session_id, site_id: row.site_id, policy: row.policy, started_at: row.started_at, ended_at: row.ended_at,
      device: dev ? { id: dev.id, x: dev.x, y: dev.y } : null,
      pages, nonces: s?.nonces ?? [], server_offset_ms: s ? Math.round(s.offset) : null,
      server_items: s ? s.items.map(slimItem) : null, match_options: cfg.match,
      anchors: this.sessionBatchAnchors(session_id),
      note: 'Event lists are kept for 1 hour only. Fetch the evidence at the end of the session if you want to re-check it.',
    };
  }

  // ================================================================ Merkle batches and anchors

  /** Batches every page not yet in a root, then publishes pending roots. With waitMs, waits for them. */
  async runBatch(waitMs = 0) {
    if (this.batching) { while (this.batching) await sleep(100); }
    this.batching = true;
    const waits: Promise<unknown>[] = [];
    try {
      const rows = this.db.prepare('SELECT device_id, seq, digest, t0, t1, session_id FROM pages WHERE batch_id IS NULL ORDER BY received_at LIMIT 4000').all() as any[];
      if (rows.length) {
        const leaves = rows.map((r) => M.keccak256(M.fromHex(r.digest)));
        const layers = M.merkleLayers(leaves);
        const root = M.toHex(M.merkleRoot(layers));
        const from = Math.min(...rows.map((r) => r.t0)), to = Math.max(...rows.map((r) => r.t1));
        const res = this.db.prepare('INSERT INTO batches (root, count, from_ts, to_ts, created_at) VALUES (?, ?, ?, ?, ?)').run(root, rows.length, from, to, now());
        const batchId = Number(res.lastInsertRowid);
        const upd = this.db.prepare('UPDATE pages SET batch_id = ?, leaf_idx = ? WHERE device_id = ? AND seq = ?');
        rows.forEach((r, i) => upd.run(batchId, i, r.device_id, r.seq));
        for (const c of this.chains) this.db.prepare('INSERT OR IGNORE INTO anchors (batch_id, network, chain_id, status, updated_at) VALUES (?, ?, ?, ?, ?)').run(batchId, c.name, c.chainId, 'pending', now());
        for (const s of this.sessions.values()) for (const p of s.pages) if (p.batch_id == null && rows.some((r) => r.device_id === s.device_id && r.seq === p.seq)) p.batch_id = batchId;
        this.announce(batchId);
      }
      const pend = this.db.prepare("SELECT a.*, b.root, b.count, b.from_ts, b.to_ts FROM anchors a JOIN batches b ON b.id = a.batch_id WHERE a.status IN ('pending', 'error') AND a.tries < 5 ORDER BY a.batch_id").all() as any[];
      for (const a of pend) {
        const c = this.chain(a.network);
        if (!c) continue;
        try {
          const { tx, done } = await c.publishRoot(a.root, a.count, a.from_ts, a.to_ts);
          this.db.prepare("UPDATE anchors SET tx = ?, status = 'sent', tries = tries + 1, updated_at = ? WHERE batch_id = ? AND network = ?").run(tx, now(), a.batch_id, a.network);
          this.announce(a.batch_id);
          const w = done.then(({ rootId }) => {
            this.db.prepare("UPDATE anchors SET root_id = ?, status = 'final', error = NULL, updated_at = ? WHERE batch_id = ? AND network = ?").run(rootId, now(), a.batch_id, a.network);
            this.announce(a.batch_id);
          }).catch((e) => {
            this.db.prepare("UPDATE anchors SET status = 'error', error = ?, updated_at = ? WHERE batch_id = ? AND network = ?").run(String(e.message).slice(0, 300), now(), a.batch_id, a.network);
            this.announce(a.batch_id);
          });
          waits.push(w);
        } catch (e: any) {
          this.db.prepare("UPDATE anchors SET status = 'error', error = ?, tries = tries + 1, updated_at = ? WHERE batch_id = ? AND network = ?").run(String(e.shortMessage ?? e.message).slice(0, 300), now(), a.batch_id, a.network);
          console.error(`[anchor] ${a.network} batch ${a.batch_id}: ${e.shortMessage ?? e.message}`);
        }
      }
      // bands whose registration on a chain failed (often a busy public RPC): try again, a few per run
      const failed = this.db.prepare("SELECT r.device_id, r.network, d.x, d.y, d.fw FROM device_regs r JOIN devices d ON d.id = r.device_id WHERE r.status = 'error' AND d.status = 'active' LIMIT 5").all() as any[];
      for (const f of failed) {
        const c = this.chain(f.network);
        if (!c) continue;
        try {
          const r = await c.registerDevice(f.device_id, f.x, f.y, f.fw ?? ZERO32);
          this.db.prepare('UPDATE device_regs SET tx = ?, status = ?, error = NULL WHERE device_id = ? AND network = ?').run(r.tx, r.already ? 'already' : 'final', f.device_id, f.network);
        } catch (e: any) {
          this.db.prepare('UPDATE device_regs SET error = ? WHERE device_id = ? AND network = ?').run(String(e.shortMessage ?? e.message).slice(0, 300), f.device_id, f.network);
        }
      }
    } finally {
      this.batching = false;
    }
    if (waitMs && waits.length) await withTimeout(Promise.all(waits), waitMs).catch(() => {});
  }

  anchorRows(batchId: number) {
    return (this.db.prepare('SELECT * FROM anchors WHERE batch_id = ?').all(batchId) as any[]).map((a) => {
      const c = this.chain(a.network);
      return { batch_id: a.batch_id, network: a.network, chain_id: a.chain_id, root_id: a.root_id, tx: a.tx, status: a.status, error: a.error,
        explorer: c?.txUrl(a.tx) ?? null, contract: c?.dep.attestationRegistry ?? null };
    });
  }

  sessionBatchAnchors(session_id: string) {
    const ids = (this.db.prepare('SELECT DISTINCT batch_id FROM pages WHERE session_id = ? AND batch_id IS NOT NULL ORDER BY batch_id').all(session_id) as any[]).map((r) => r.batch_id);
    return ids.map((id) => {
      const b: any = this.db.prepare('SELECT * FROM batches WHERE id = ?').get(id);
      const seqs = (this.db.prepare('SELECT MIN(seq) a, MAX(seq) b, COUNT(*) n FROM pages WHERE session_id = ? AND batch_id = ?').get(session_id, id)) as any;
      return { batch_id: id, root: b.root, count: b.count, session_pages: { from_seq: seqs.a, to_seq: seqs.b, count: seqs.n }, chains: this.anchorRows(id) };
    });
  }

  private announce(batchId: number) {
    const b: any = this.db.prepare('SELECT * FROM batches WHERE id = ?').get(batchId);
    const chains = this.anchorRows(batchId);
    for (const s of this.sessions.values()) {
      const n: any = this.db.prepare('SELECT MIN(seq) a, MAX(seq) b, COUNT(*) n FROM pages WHERE session_id = ? AND batch_id = ?').get(s.id, batchId);
      if (!n?.n) continue;
      this.broadcast(s, { type: 'anchor', batch_id: batchId, root: b.root, count: b.count, session_pages: { from_seq: n.a, to_seq: n.b, count: n.n }, chains });
    }
  }

  proof(device_id: string, seq: number) {
    const row: any = this.db.prepare('SELECT * FROM pages WHERE device_id = ? AND seq = ?').get(device_id.toLowerCase(), seq);
    if (!row) throw new Error('unknown page');
    const sig = M.fromHex(row.sig);
    const base = { device_id: row.device_id, seq, core: row.core, sig: row.sig, r: M.toHex(sig.slice(0, 32)), s: M.toHex(sig.slice(32)), digest: row.digest,
      leaf: M.toHex(M.keccak256(M.fromHex(row.digest))) };
    if (row.batch_id == null) return { ...base, status: 'not_batched_yet' };
    const leaves = (this.db.prepare('SELECT digest FROM pages WHERE batch_id = ? ORDER BY leaf_idx').all(row.batch_id) as any[]).map((r) => M.keccak256(M.fromHex(r.digest)));
    const layers = M.merkleLayers(leaves);
    const b: any = this.db.prepare('SELECT * FROM batches WHERE id = ?').get(row.batch_id);
    return { ...base, status: 'batched', batch_id: row.batch_id, leaf_idx: row.leaf_idx, root: b.root, proof: M.merkleProof(layers, row.leaf_idx).map(M.toHex),
      anchors: this.anchorRows(row.batch_id).map((a) => ({ ...a, rpc: this.chain(a.network)?.dep.rpc ?? null })) };
  }

  cleanup() {
    const t = now();
    for (const [k, v] of this.evlists) if (v.exp < t) this.evlists.delete(k);
    for (const m of [this.challenges, this.appTokens, this.clientTokens, this.linkCodes] as Map<string, { exp: number }>[])
      for (const [k, v] of m) if (v.exp < t) m.delete(k);
    for (const [id, s] of this.sessions) if (s.status === 'finished' && s.ended_at && t - s.ended_at > 3 * 3600_000) this.sessions.delete(id);
  }
}

const round3 = (x: number) => Math.round(x * 1000) / 1000;
const slimItem = (i: any) => ({ t: Math.round(i.t), kind: i.kind, group: i.group, status: i.status, reason: i.reason, n: i.n, dt: i.dt });
export { STATUSES };
