// A simulated band + app, speaking the exact protocol a real one must speak (docs/VERIFIER.md).
// Used by the end-to-end tests and by `npm run bandsim` for demos without hardware.
import * as M from '@perplex/schema/perplex.js';

export type BandEvent = { t: number; kind: string; btn?: string; key_class?: string; dx?: number; dy?: number; injected?: boolean; bound?: boolean; conf?: number; src?: string };

export class BandSim {
  base: string;
  dev: { jwk: any; x: string; y: string; device_id: string };
  key!: CryptoKey;
  token = '';
  ws: WebSocket | null = null;
  nonce = '';
  seq = 0;
  prev = '0x' + '00'.repeat(32);
  acks: any[] = [];
  messages: any[] = [];
  nextId = 1;
  private waiters: ((m: any) => boolean)[] = [];

  constructor(base: string, dev: any) { this.base = base; this.dev = dev; }

  static async create(base: string, adminSecret: string, dev?: any) {
    const b = new BandSim(base, dev ?? (await M.generateDeviceKey()));
    b.key = await M.importDeviceKey(b.dev.jwk);
    const r = await post(`${base}/v1/admin/devices`, { x: b.dev.x, y: b.dev.y }, { 'x-admin-secret': adminSecret });
    if (r.error) throw new Error(r.error);
    return b;
  }

  get id() { return this.dev.device_id; }

  async login() {
    const { challenge } = await post(`${this.base}/v1/devices/${this.id}/challenge`, {});
    const sig = M.toHex(await M.sign(M.authMessage(challenge), this.key));
    const r = await post(`${this.base}/v1/devices/${this.id}/auth`, { challenge, sig });
    if (!r.token) throw new Error(r.error ?? 'login failed');
    this.token = r.token;
  }

  async connect() {
    const url = this.base.replace(/^http/, 'ws') + `/v1/devices/${this.id}/app?token=${this.token}`;
    const ws = new WebSocket(url);
    this.ws = ws;
    ws.onmessage = (e) => {
      const m = JSON.parse(String(e.data));
      this.messages.push(m);
      if (m.type === 'hello' && m.last_seq != null) { this.seq = m.last_seq + 1; this.prev = m.last_digest; }
      if (m.type === 'nonce') this.nonce = m.nonce;
      if (m.type === 'page_ack') this.acks.push(m);
      this.waiters = this.waiters.filter((w) => !w(m));
    };
    await this.waitFor((m) => m.type === 'nonce');
  }

  waitFor(pred: (m: any) => boolean, ms = 5000): Promise<any> {
    const hit = this.messages.find(pred);
    if (hit) return Promise.resolve(hit);
    return new Promise((res, rej) => {
      const t = setTimeout(() => rej(new Error('timeout waiting for message')), ms);
      this.waiters.push((m) => { if (pred(m)) { clearTimeout(t); res(m); return true; } return false; });
    });
  }

  async linkCode(): Promise<string> {
    const r = await post(`${this.base}/v1/link/code`, {}, { authorization: `Bearer ${this.token}` });
    return r.code;
  }

  /** Builds, signs and sends one page for the window [t0, t1) (ms). Events carry t in ms (epoch). */
  async page(events: BandEvent[], t0: number, t1: number, o: { nonce?: string; prev?: string; seq?: number; key?: CryptoKey; human?: number; eventsHexOverride?: string; owner?: number; live?: number; model?: string } = {}) {
    const evs = events.map((e) => ({ id: this.nextId++, src: e.src ?? (e.kind.startsWith('key') ? 'keyboard' : 'mouse'), bound: true, conf: 80, ...e, t: Math.round(e.t * 1000) }));
    const seq = o.seq ?? this.seq;
    const core = await M.buildCore({ device_id: this.id, seq, t0, t1, utc_off: 0, nonce: o.nonce ?? this.nonce, prev: o.prev ?? this.prev,
      events: evs, human: o.human, owner: o.owner ?? 0, live: o.live ?? 0, model: o.model ?? 'SIM0' });
    const sig = await M.sign(core, o.key ?? this.key);
    const msg = { type: 'page', core: M.toHex(core), sig: M.toHex(sig), events: o.eventsHexOverride ?? M.toHex(M.encodeEvents(evs)) };
    const n = this.acks.length;
    this.ws!.send(JSON.stringify(msg));
    const ack = await this.waitFor(() => this.acks.length > n, 5000).then(() => this.acks[n]);
    if (ack.ok) { this.seq = seq + 1; this.prev = ack.digest; }
    return { ack, msg };
  }

  resend(msg: any) {
    const n = this.acks.length;
    this.ws!.send(JSON.stringify(msg));
    return this.waitFor(() => this.acks.length > n, 5000).then(() => this.acks[n]);
  }

  close() { this.ws?.close(); }
}

export class SiteSim {
  ws!: WebSocket;
  messages: any[] = [];
  static async open(base: string, sessionId: string, token: string, role = 'site') {
    const s = new SiteSim();
    s.ws = new WebSocket(base.replace(/^http/, 'ws') + `/v1/sessions/${sessionId}/${role}?token=${token}`);
    s.ws.onmessage = (e) => s.messages.push(JSON.parse(String(e.data)));
    await new Promise((res, rej) => { s.ws.onopen = res; s.ws.onerror = rej; });
    return s;
  }
  send(events: any[]) { this.ws.send(JSON.stringify({ type: 'events', events })); }
  close() { this.ws.close(); }
}

export async function post(url: string, body: unknown, headers: Record<string, string> = {}) {
  const r = await fetch(url, { method: 'POST', headers: { 'content-type': 'application/json', ...headers }, body: JSON.stringify(body) });
  return r.json() as Promise<any>;
}

export async function get(url: string, headers: Record<string, string> = {}) {
  const r = await fetch(url, { headers });
  return r.json() as Promise<any>;
}

export const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
