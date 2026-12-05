// One Durable Object per exam session. It holds the page's and the teacher's WebSockets, matches every input
// the page saw against the band-signed events (live), and at the end seals the result: anchors the pages,
// records the session on-chain and signs the verdict token. Event lists stay in memory only.
import { DurableObject } from 'cloudflare:workers';
import * as M from '@perplex/schema/perplex.js';
import { crossCheck, summarize, cleanSiteEvent, verdictReasons, SiteLag } from '@perplex/schema/match.js';
import { CFG, now, sleep, ZERO32, type Env } from './config.ts';
import { db, q, all, redis, K, sessionBatchAnchors } from './store.ts';
import { signer } from './token.ts';
import { send } from './device.ts';

type Meta = { id: string; site_id: string; user_ref_hash: string; device_id: string | null; policy: string; started_at: number };
type Status = 'link_required' | 'live' | 'finishing' | 'finished';
type SiteEv = { t: number; kind: string; btn?: string; key_class?: string };

const round3 = (x: number) => Math.round(x * 1000) / 1000;
const slimItem = (i: any) => ({ t: Math.round(i.t), kind: i.kind, group: i.group, status: i.status, reason: i.reason, n: i.n, dt: i.dt });

export class SessionDO extends DurableObject<Env> {
  meta: Meta | null = null;
  status: Status = 'link_required';
  ended_at: number | null = null;
  site = new Set<WebSocket>();
  watchers = new Set<WebSocket>();
  pending: SiteEv[] = [];
  siteLag = new SiteLag();
  judgedUntil = 0;
  items: any[] = [];
  pages: any[] = [];
  band: any[] = [];
  used = new Set<string>();
  offset = 0;
  flags: any[] = [];
  nonces: { nonce: string; at: number }[] = [];
  siteEventCount = 0;
  result: any = null;
  finishing: Promise<any> | null = null;
  timers: any[] = [];

  constructor(ctx: DurableObjectState, env: Env) {
    super(ctx, env);
    ctx.blockConcurrencyWhile(async () => {
      this.meta = (await ctx.storage.get<Meta>('meta')) ?? null;
      if (!this.meta) return;
      this.status = (await ctx.storage.get<Status>('status')) ?? 'live';
      this.result = (await ctx.storage.get('result')) ?? null;
      this.judgedUntil = this.meta.started_at;
      if (this.status === 'finishing') this.status = 'live'; // restarted mid-finish: finish again
      if (this.status !== 'finished') this.startTimers();
    });
  }

  private device() {
    const d = this.meta?.device_id;
    return d ? this.env.DEVICE.get(this.env.DEVICE.idFromName(d)) : null;
  }

  private async setStatus(s: Status) {
    this.status = s;
    await this.ctx.storage.put('status', s);
  }

  private startTimers() {
    this.stopTimers();
    this.timers.push(setInterval(() => this.tickMatch(), 250));
    this.timers.push(setInterval(() => this.broadcast(this.stateOf()), 1000));
  }

  private stopTimers() {
    for (const t of this.timers) clearInterval(t);
    this.timers = [];
  }

  // ---------------------------------------------------------------- RPC

  async init(meta: Meta) {
    if (this.meta) return;
    this.meta = meta;
    this.judgedUntil = meta.started_at;
    await this.ctx.storage.put('meta', meta);
    await this.setStatus(meta.device_id ? 'live' : 'link_required');
    this.startTimers();
    if (meta.device_id) await this.attachDevice();
  }

  brief() {
    return this.meta ? { id: this.meta.id, site_id: this.meta.site_id, policy: this.meta.policy, status: this.status } : null;
  }

  async link(deviceId: string) {
    if (!this.meta) throw new Error('unknown session');
    if (this.status === 'finishing' || this.status === 'finished') throw new Error('session already finished');
    this.meta.device_id = deviceId;
    await this.ctx.storage.put('meta', this.meta);
    await this.setStatus('live');
    await this.attachDevice();
    this.broadcast({ type: 'linked', device_id: deviceId });
    return { device_id: deviceId };
  }

  private async attachDevice() {
    const r = await this.device()!.attach({ id: this.meta!.id, site_id: this.meta!.site_id, policy: this.meta!.policy });
    this.nonces.push(...r.nonces);
  }

  addNonce(n: { nonce: string; at: number }) {
    if (this.status !== 'live') return;
    this.nonces.push(n);
    if (this.nonces.length > 5000) this.nonces.shift();
  }

  /** A page the band's object accepted. Returns false if this session no longer takes pages. */
  onPage(info: any, band: any[]) {
    if ((this.status !== 'live' && this.status !== 'finishing') || this.ended_at) return false;
    this.pages.push(info);
    this.band.push(...band);
    if (info.chain === 'gap') this.flag('page_gap', 'pages_missing', { seq: info.seq });
    this.broadcast({ type: 'page', ...info, checks: { signature: true, chain: info.chain, nonce: true, ev_hash: true, counts: true } });
    return true;
  }

  flag(kind: string, reason: string, detail: any = {}) {
    if (!this.meta || this.status === 'finished') return;
    const f = { t: now(), kind, reason, detail };
    this.flags.push(f);
    this.ctx.waitUntil(q(db(this.env).from('flags').insert({ session_id: this.meta.id, device_id: this.meta.device_id, t: f.t, kind, reason, detail })).catch(() => {}));
    this.broadcast({ type: 'flag', ...f });
  }

  /** From the anchoring object: a batch holding some of this session's pages was created or changed state. */
  anchorUpdate(msg: any) {
    const sp = msg.session_pages;
    for (const p of this.pages) if (p.batch_id == null && p.seq >= sp.from_seq && p.seq <= sp.to_seq) p.batch_id = msg.batch_id;
    this.broadcast({ type: 'anchor', ...msg });
  }

  // ---------------------------------------------------------------- WebSockets: the exam page (site) and the teacher (watch)

  async fetch(req: Request) {
    if (!this.meta) return new Response('unknown session', { status: 404 });
    const role = req.headers.get('x-role') === 'site' ? 'site' : 'watch';
    const pair = new WebSocketPair();
    const [client, server] = Object.values(pair);
    server.accept();
    (role === 'site' ? this.site : this.watchers).add(server);
    server.addEventListener('message', (ev) => {
      if (role !== 'site') return;
      let msg: any;
      try { msg = JSON.parse(String(ev.data)); } catch { return; }
      if (msg.type === 'events') this.siteEvents(msg.events);
      else if (msg.type === 'ping') send(server, { type: 'pong', t: msg.t, server_time: now() });
    });
    const gone = () => { this.site.delete(server); this.watchers.delete(server); };
    server.addEventListener('close', gone);
    server.addEventListener('error', gone);
    this.snapshot().then((s) => send(server, s)).catch(() => {});
    return new Response(null, { status: 101, webSocket: client });
  }

  private siteEvents(events: any[]) {
    if (!Array.isArray(events) || this.status === 'finished' || !this.meta) return;
    const t = now();
    for (const e of events.slice(0, 5000)) {
      // Keep only the fields we define. Whatever else a page might send (e.g. key codes) is dropped here.
      const ev = cleanSiteEvent(e, this.meta.started_at, t);
      if (!ev) continue;
      this.siteLag.note(ev.t, t);
      this.pending.push(ev);
      this.siteEventCount++;
    }
  }

  // ---------------------------------------------------------------- live matching

  private judge(horizon: number) {
    const chunk = this.pending.filter((e) => e.t < horizon);
    if (!chunk.length) { this.judgedUntil = Math.max(this.judgedUntil, Math.min(horizon, now())); return; }
    this.pending = this.pending.filter((e) => e.t >= horizon);
    const lo = Math.min(...chunk.map((e) => e.t)) - 2000, hi = Math.min(horizon, now()) + 2000;
    const band = this.band.filter((b) => b.utc >= lo && b.utc <= hi);
    const covered = (t: number) => this.pages.some((p) => t >= p.t0u - 250 && t <= p.t1u + 250);
    const r = crossCheck(band, chunk, { ...CFG.match, offset: this.offset, used: this.used, covered });
    if (r.pairs >= 3) this.offset = this.items.length ? 0.7 * this.offset + 0.3 * r.offset : r.offset;
    this.items.push(...r.items);
    this.judgedUntil = Math.max(this.judgedUntil, Math.min(horizon, now()));
    const keep = this.judgedUntil - 5000; // band events older than this can no longer match anything
    if (this.band.length > 5000) this.band = this.band.filter((b) => b.utc >= keep);
    if (r.items.length) this.broadcast({ type: 'items', items: r.items.map(slimItem) });
  }

  private tickMatch() {
    if (this.status !== 'live' && this.status !== 'link_required') return;
    // in the page's clock: wait matchDelay after the page saw the input, whatever the page's clock says
    const horizon = Math.floor((now() - this.siteLag.value - CFG.matchDelayMs) / CFG.match.bin) * CFG.match.bin;
    if (horizon > this.judgedUntil || this.pending.some((e) => e.t < horizon)) this.judge(horizon);
  }

  stateOf() {
    const t = now();
    const recent = this.items.filter((i) => i.t > t - 10_000 - CFG.matchDelayMs);
    const lastPage = this.pages.at(-1);
    const { unbound: _u, ...sum } = summarize(this.items);
    return {
      type: 'state', session_id: this.meta?.id, status: this.status, policy: this.meta?.policy, device_id: this.meta?.device_id ?? null,
      band_online: !!lastPage && t - lastPage.received_at < 3000,
      human_live: recent.length ? recent.filter((i) => i.status === 'human').length / recent.length : null,
      page_human: lastPage?.human ?? null, owner: lastPage?.owner ?? null, live_flags: lastPage?.live ?? null,
      model: lastPage?.model ?? null, pages: this.pages.length, site_events: this.siteEventCount,
      offset_ms: Math.round(this.offset), summary: sum, started_at: this.meta?.started_at, server_time: t,
    };
  }

  private async snapshot() {
    const anchors = this.meta ? await sessionBatchAnchors(this.env, this.meta.id).catch(() => []) : [];
    return { type: 'snapshot', state: this.stateOf(), items: this.items.map(slimItem), pages: this.pages, flags: this.flags, anchors, result: this.result };
  }

  private broadcast(msg: unknown) {
    const j = JSON.stringify(msg);
    for (const ws of [...this.site, ...this.watchers]) { try { if (ws.readyState === 1) ws.send(j); } catch { /* closed */ } }
  }

  // ---------------------------------------------------------------- the end of the exam

  finish() {
    if (!this.meta) throw new Error('unknown or expired session');
    if (this.result) return this.result;
    this.finishing ??= this.doFinish().catch((e) => { this.finishing = null; throw e; });
    return this.finishing;
  }

  private async doFinish() {
    const m = this.meta!;
    await this.setStatus('finishing');
    await sleep(CFG.matchDelayMs + 300); // let the last pages arrive
    this.judge(Infinity);
    this.ended_at = now();
    this.stopTimers();
    if (m.device_id) await this.device()!.detach(m.id).catch(() => {});
    const sum = summarize(this.items);
    const pages = this.pages;
    const owner_ratio = pages.length ? pages.filter((p) => p.owner >= 50).length / pages.length : 0;
    const rejected = this.flags.filter((f) => f.kind === 'page_rejected').length;
    const reasons: string[] = verdictReasons({ deviceId: m.device_id, pageCount: pages.length, sum, rejectedPages: rejected, policy: m.policy });
    const pass = reasons.length === 0;

    // seal: anchor this session's pages now, then record the result on-chain
    const anchor = this.env.ANCHOR.get(this.env.ANCHOR.idFromName('main'));
    await anchor.runBatch(20_000).catch((e: any) => console.error('[finish batch]', e.message));
    const head = pages.at(-1)?.digest ?? ZERO32;
    const fromSeq = pages[0]?.seq ?? 0, toSeq = pages.at(-1)?.seq ?? 0;
    const sessionKey = M.toHex(M.keccak256(new TextEncoder().encode(m.id)));
    const sessionAnchors = await anchor.recordSession(m.id, {
      sessionId: sessionKey, deviceId: m.device_id ?? ZERO32, head, fromSeq, toSeq,
      humanBps: Math.round(sum.human_ratio * 10000), ownerBps: Math.round(owner_ratio * 10000), pass,
    }, 25_000).catch((e: any) => [{ status: 'error', error: e.message }]);
    const anchors = await sessionBatchAnchors(this.env, m.id).catch(() => []);
    const dev = m.device_id ? (await q<any[]>(db(this.env).from('devices').select('status').eq('id', m.device_id)))[0] : null;
    const claims = {
      sub: m.user_ref_hash, sid: m.id, policy: m.policy, pass, reasons,
      device: m.device_id ? { id: m.device_id, status: dev?.status } : null,
      summary: {
        n_ev: sum.total, n_bound: sum.human, n_inj: sum.injected, n_site_only: sum.site_only, n_no_muscle: sum.no_muscle,
        human_ratio: round3(sum.human_ratio), owner_ratio: round3(owner_ratio), groups: sum.groups,
        unbound: sum.unbound.slice(0, 100), unbound_total: sum.unbound.length,
      },
      pages: { count: pages.length, from_seq: fromSeq, to_seq: toSeq, head, rejected },
      anchors, session_anchor: { key: sessionKey, chains: sessionAnchors },
    };
    const token = await (await signer(this.env)).sign(claims, m.site_id);
    this.result = { token, pass, reasons, claims };
    await this.ctx.storage.put('result', this.result);
    await this.setStatus('finished');
    await q(db(this.env).from('sessions').update({ status: 'finished', ended_at: this.ended_at, summary: claims, token, pass }).eq('id', m.id));
    if (m.device_id) this.device()!.notify({ type: 'session_end', session_id: m.id, pass }).catch(() => {});
    this.broadcast(this.stateOf());
    this.broadcast({ type: 'finished', ...this.result });
    return this.result;
  }

  async evidence() {
    if (!this.meta) throw new Error('unknown session');
    const m = this.meta;
    const dev = m.device_id ? (await q<any[]>(db(this.env).from('devices').select('id, x, y').eq('id', m.device_id)))[0] : null;
    const rows = await all<any>(() => db(this.env).from('pages').select('seq, core, sig, digest, batch_id').eq('session_id', m.id).order('seq'));
    const r = redis(this.env);
    const events: (string | null)[] = [];
    for (let i = 0; i < rows.length; i += 100) {
      const keys = rows.slice(i, i + 100).map((p) => K.evlist(m.device_id!, p.seq));
      events.push(...(keys.length ? await r.mget<(string | null)[]>(...keys) : []));
    }
    return {
      session_id: m.id, site_id: m.site_id, policy: m.policy, started_at: m.started_at, ended_at: this.ended_at,
      device: dev ? { id: dev.id, x: dev.x, y: dev.y } : null,
      pages: rows.map((p, i) => ({ ...p, events: events[i] ?? null })),
      nonces: this.nonces, server_offset_ms: Math.round(this.offset),
      server_items: this.items.map(slimItem), match_options: CFG.match,
      anchors: await sessionBatchAnchors(this.env, m.id),
      note: 'Event lists are kept for 1 hour only. Fetch the evidence at the end of the session if you want to re-check it.',
    };
  }
}
