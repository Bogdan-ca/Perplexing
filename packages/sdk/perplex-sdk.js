// PERPLEX browser SDK. Plain ES module, no build step.
//
//   import { PerplexSession, recheck } from '/sdk/perplex-sdk.js';
//   const m = new PerplexSession({ verifierUrl, sessionId, clientToken, onMessage });
//   m.start();                 // streams what this page sees (timing and type only) to the verifier
//   await m.link('123456');    // once per account: the code shown by the PERPLEX app
//   m.stop(); m.log            // the page's own copy of its events, for an independent re-check
//
// Privacy: keys are reduced to a class (letter, digit, space, enter, backspace, modifier, other) right here.
// No key codes, no text, no cursor positions leave the page. Moves are sent as "the pointer moved", nothing more.
//
// The page needs an import map for the one dependency of the shared schema:
//   <script type="importmap">{ "imports": { "@noble/hashes/": "/vendor/noble-hashes/" } }</script>
import * as M from '../schema/perplex.js';
import { crossCheck, summarize, bandEventsOf, keyClassOfCode } from '../schema/match.js';

const BUTTON = ['left', 'middle', 'right', 'x1', 'x2'];

export class PerplexSession {
  constructor({ verifierUrl, sessionId, clientToken, onMessage = () => {}, watch = false }) {
    this.base = verifierUrl.replace(/\/$/, '');
    this.sessionId = sessionId;
    this.token = clientToken;
    this.onMessage = onMessage;
    this.watch = watch;
    this.log = [];
    this.queue = [];
    this.lastMove = 0;
    this.closed = false;
    this.handlers = [];
  }

  start() {
    this.connect();
    if (this.watch) return this;
    const t = (e) => performance.timeOrigin + e.timeStamp;
    const push = (ev) => { this.queue.push(ev); this.log.push(ev); };
    const on = (type, fn) => { window.addEventListener(type, fn, { capture: true, passive: true }); this.handlers.push([type, fn]); };
    on('pointermove', (e) => {
      const at = t(e);
      if (at - this.lastMove < 16) return; // at most one move per frame
      this.lastMove = at;
      push({ t: at, kind: 'move' });
    });
    on('pointerdown', (e) => push({ t: t(e), kind: 'btn_down', btn: BUTTON[e.button] ?? 'left' }));
    on('pointerup', (e) => push({ t: t(e), kind: 'btn_up', btn: BUTTON[e.button] ?? 'left' }));
    on('keydown', (e) => { if (!e.repeat) push({ t: t(e), kind: 'key_down', key_class: keyClassOfCode(e.code) }); }); // a held key repeats in the page, not in the OS hook
    on('keyup', (e) => push({ t: t(e), kind: 'key_up', key_class: keyClassOfCode(e.code) }));
    on('wheel', (e) => push({ t: t(e), kind: 'wheel' }));
    this.flushTimer = setInterval(() => this.flush(), 150);
    return this;
  }

  connect() {
    const url = `${this.base.replace(/^http/, 'ws')}/v1/sessions/${this.sessionId}/${this.watch ? 'watch' : 'site'}?token=${this.token}`;
    this.ws = new WebSocket(url);
    this.ws.onmessage = (e) => this.onMessage(JSON.parse(e.data));
    this.ws.onclose = () => { if (!this.closed) setTimeout(() => this.connect(), 1000); };
  }

  flush() {
    if (!this.queue.length || this.ws?.readyState !== 1) return;
    this.ws.send(JSON.stringify({ type: 'events', events: this.queue.splice(0) }));
  }

  async link(code) {
    const r = await fetch(`${this.base}/v1/link`, {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ client_token: this.token, code }),
    });
    const j = await r.json();
    if (j.error) throw new Error(j.error);
    return j;
  }

  stop() {
    this.flush();
    this.closed = true;
    clearInterval(this.flushTimer);
    for (const [type, fn] of this.handlers) window.removeEventListener(type, fn, { capture: true });
    this.ws?.close();
  }
}

/**
 * Independent re-check, run by the site itself, trusting only the band's signatures (and, optionally, the chain).
 * @param evidence  GET /v1/sessions/:id/evidence from the verifier
 * @param siteLog   the page's own event log (PerplexSession.log)
 * @param chain     optional {rpc, device_registry}: also asks the chain whether the band is genuine
 */
export async function recheck(evidence, siteLog, chain) {
  const out = { device: null, pages: [], items: [], summary: null, problems: [] };
  const d = evidence.device;
  if (!d) { out.problems.push('no band in this session'); out.summary = summarize(crossCheck([], siteLog, { covered: () => false }).items); return out; }
  out.device = { id: d.id, id_matches_key: M.deviceIdOf(d.x, d.y) === d.id };
  if (!out.device.id_matches_key) out.problems.push('device id does not match its public key');
  if (chain?.rpc && chain?.device_registry) {
    try {
      const on = await M.deviceOnChain({ rpc: chain.rpc, registry: chain.device_registry, id: d.id });
      out.device.on_chain = on.status;
      out.device.key_matches_chain = on.x === d.x && on.y === d.y;
      if (on.status !== 'active' || !out.device.key_matches_chain) out.problems.push(`band on-chain: ${on.status}`);
    } catch (e) { out.device.on_chain = `error: ${e.message}`; }
  }
  const nonces = new Set((evidence.nonces ?? []).map((n) => n.nonce));
  const band = [];
  let prev = null;
  for (const p of evidence.pages) {
    const c = M.decodeCore(p.core);
    const r = { seq: c.seq, signature: await M.verifySig(p.core, p.sig, d.x, d.y) };
    const digest = M.toHex(await M.sha256(M.fromHex(p.core)));
    r.digest = digest === p.digest;
    r.chain = prev === null ? 'first' : prev.seq + 1 === c.seq ? (c.prev === prev.digest ? 'ok' : 'BROKEN') : 'gap';
    r.nonce = nonces.has(c.nonce);
    if (p.events) {
      const evs = M.decodeEvents(p.events);
      r.events = M.toHex(await M.sha256(M.fromHex(p.events))) === c.ev_hash;
      const k = M.countEvents(evs);
      r.counts = k.n_ev === c.n_ev && k.n_bound === c.n_bound && k.n_inj === c.n_inj;
      if (r.events) band.push(...bandEventsOf(c, evs));
    } else {
      r.events = 'expired';
    }
    r.human = c.human;
    out.pages.push(r);
    if (!r.signature || !r.digest || r.chain === 'BROKEN' || r.events === false || r.counts === false) out.problems.push(`page ${c.seq} failed`);
    prev = { seq: c.seq, digest };
  }
  const covered = (t) => evidence.pages.some((p) => { const c = M.decodeCore(p.core); return t >= c.t0 + c.utc_off - 250 && t <= c.t1 + c.utc_off + 250; });
  const res = crossCheck(band, siteLog, { ...(evidence.match_options ?? {}), covered });
  out.items = res.items;
  out.offset = res.offset;
  out.summary = summarize(res.items);
  if (evidence.server_items) {
    const server = summarize(evidence.server_items);
    out.server_summary = server;
    out.agrees_with_server = Math.abs(server.human_ratio - out.summary.human_ratio) < 0.05;
  }
  return out;
}

export { checkPageOnChain, deviceOnChain, CHECK_NAMES, decodeCore } from '../schema/perplex.js';
