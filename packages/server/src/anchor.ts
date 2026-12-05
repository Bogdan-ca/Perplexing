// The single Durable Object that writes to the chains, so one wallet sends one transaction at a time.
// Every minute (cron), and at the end of every exam, it takes the queued page digests, builds a Merkle
// tree, stores the batch, and publishes the root to every configured chain.
import { DurableObject } from 'cloudflare:workers';
import * as M from '@perplex/schema/perplex.js';
import { CFG, now, withTimeout, ZERO32, type Env } from './config.ts';
import { db, q, redis, K, anchorRows } from './store.ts';
import { openChains, type ChainLink } from './chain.ts';

const msg = (e: any) => {
  const extra = [e?.status && `status ${e.status}`, e?.details].filter(Boolean).join(', ');
  return String((e?.shortMessage ?? e?.message ?? e) + (extra ? ` (${extra})` : '')).slice(0, 300);
};

export class AnchorDO extends DurableObject<Env> {
  chains: ChainLink[];
  queue: Promise<unknown> = Promise.resolve();

  constructor(ctx: DurableObjectState, env: Env) {
    super(ctx, env);
    this.chains = openChains(env, true);
  }

  private chain(name: string) { return this.chains.find((c) => c.name === name); }

  private serial<T>(fn: () => Promise<T>): Promise<T> {
    const p = this.queue.then(fn, fn);
    this.queue = p.catch(() => {});
    return p;
  }

  /** Batches every queued page and publishes pending roots. With waitMs, waits (that long at most) for them to be mined. */
  async runBatch(waitMs = 0) {
    const waits = await this.serial(() => this.batchAndSend());
    if (waitMs && waits.length) await withTimeout(Promise.all(waits), waitMs).catch(() => {});
    return { pending: waits.length };
  }

  private async batchAndSend(): Promise<Promise<unknown>[]> {
    const d = db(this.env), r = redis(this.env);
    await this.reconcile();

    // 1. the Merkle queue -> one batch
    const raw = await r.lrange<any>(K.queue, 0, CFG.batchMax - 1);
    if (raw.length) {
      const seen = new Set<string>();
      const items = raw.map((x) => (typeof x === 'string' ? JSON.parse(x) : x)).filter((x) => {
        const k = `${x.d}:${x.s}`;
        if (seen.has(k)) return false;
        seen.add(k);
        return true;
      });
      const layers = M.merkleLayers(items.map((x) => M.keccak256(M.fromHex(x.g))));
      const root = M.toHex(M.merkleRoot(layers));
      const sessions = new Map<string, { session_id: string; from_seq: number; to_seq: number; count: number }>();
      for (const x of items) {
        if (!x.sid) continue;
        const s = sessions.get(x.sid) ?? { session_id: x.sid, from_seq: x.s, to_seq: x.s, count: 0 };
        s.from_seq = Math.min(s.from_seq, x.s); s.to_seq = Math.max(s.to_seq, x.s); s.count++;
        sessions.set(x.sid, s);
      }
      const [batch] = await q<any[]>(d.from('batches').insert({
        root, count: items.length, from_ts: Math.min(...items.map((x) => x.t0)), to_ts: Math.max(...items.map((x) => x.t1)),
        created_at: now(), sessions: [...sessions.values()],
      }).select('id'));
      const batchId = Number(batch.id);
      await q(d.rpc('assign_batch', { p_batch: batchId, p_items: items.map((x, i) => ({ d: x.d, s: x.s, i })) }));
      if (this.chains.length)
        await q(d.from('anchors').insert(this.chains.map((c) => ({ batch_id: batchId, network: c.name, chain_id: c.chainId, status: 'pending', tries: 0, updated_at: now() }))));
      await r.ltrim(K.queue, raw.length, -1);
      await this.announce(batchId);
    }

    // 2. publish pending roots
    const waits: Promise<unknown>[] = [];
    const pend = await q<any[]>(d.from('anchors').select('*, batches(root, count, from_ts, to_ts)').in('status', ['pending', 'error']).lt('tries', 5).order('batch_id'));
    for (const a of pend) {
      const c = this.chain(a.network);
      if (!c) continue;
      const b = a.batches;
      const where = (u: any) => d.from('anchors').update({ ...u, updated_at: now() }).eq('batch_id', a.batch_id).eq('network', a.network);
      try {
        const { tx, done } = await c.publishRoot(b.root, b.count, Number(b.from_ts), Number(b.to_ts));
        await q(where({ tx, status: 'sent', tries: a.tries + 1, error: null }));
        await this.announce(a.batch_id);
        waits.push(done.then(async ({ rootId }) => {
          await q(where({ root_id: rootId, status: 'final', error: null }));
          await this.announce(a.batch_id);
        }).catch(async (e) => {
          await q(where({ status: 'error', error: msg(e) })).catch(() => {});
          await this.announce(a.batch_id).catch(() => {});
        }));
      } catch (e) {
        await q(where({ status: 'error', error: msg(e), tries: a.tries + 1 })).catch(() => {});
        console.error(`[anchor] ${a.network} batch ${a.batch_id}: ${msg(e)}`);
      }
    }

    // 3. what failed earlier (often a busy public RPC): band registrations and exam results, a few per run
    await this.retryRegistrations();
    await this.retrySessionRecords();
    return waits;
  }

  private async retrySessionRecords() {
    const d = db(this.env);
    const failed = await q<any[]>(d.from('session_anchors').select('session_id, network').eq('status', 'error').limit(3));
    for (const f of failed) {
      const c = this.chain(f.network);
      if (!c) continue;
      const [s] = await q<any[]>(d.from('sessions').select('summary').eq('id', f.session_id));
      const cl = s?.summary; // the verdict claims, written when the exam finished
      if (!cl?.session_anchor?.key) continue;
      const row = () => d.from('session_anchors');
      try {
        let tx: string | null = null;
        if (!(await c.sessionRecorded(cl.session_anchor.key))) {
          const r = await c.recordSession({
            sessionId: cl.session_anchor.key, deviceId: cl.device?.id ?? ZERO32, head: cl.pages.head, fromSeq: cl.pages.from_seq, toSeq: cl.pages.to_seq,
            humanBps: Math.round(cl.summary.human_ratio * 10000), ownerBps: Math.round(cl.summary.owner_ratio * 10000), pass: !!cl.pass,
          });
          await withTimeout(r.done, 30_000);
          tx = r.tx;
        }
        await q(row().update({ ...(tx ? { tx } : {}), status: 'final', error: null }).eq('session_id', f.session_id).eq('network', f.network));
      } catch (e) {
        await q(row().update({ error: msg(e) }).eq('session_id', f.session_id).eq('network', f.network)).catch(() => {});
      }
    }
  }

  private async retryRegistrations() {
    const d = db(this.env);
    const failed = await q<any[]>(d.from('device_regs').select('device_id, network').eq('status', 'error').limit(5));
    for (const f of failed) {
      const c = this.chain(f.network);
      if (!c) continue;
      const [dev] = await q<any[]>(d.from('devices').select('x, y, fw, status').eq('id', f.device_id));
      if (!dev || dev.status !== 'active') continue;
      try {
        const r = await c.registerDevice(f.device_id as any, dev.x, dev.y, dev.fw ?? ZERO32);
        await q(d.from('device_regs').update({ tx: r.tx, status: r.already ? 'already_registered' : 'registered', error: null })
          .eq('device_id', f.device_id).eq('network', f.network));
      } catch (e) {
        await q(d.from('device_regs').update({ error: msg(e) }).eq('device_id', f.device_id).eq('network', f.network)).catch(() => {});
      }
    }
  }

  /** Roots sent earlier whose receipt we never saw (the object restarted): look them up. */
  private async reconcile() {
    const d = db(this.env);
    const sent = await q<any[]>(d.from('anchors').select('batch_id, network, tx').eq('status', 'sent').lt('updated_at', now() - 20_000));
    for (const a of sent) {
      const c = this.chain(a.network);
      if (!c || !a.tx) continue;
      try {
        const rootId = await c.rootIdIfMined(a.tx);
        if (rootId == null) continue;
        await q(d.from('anchors').update({ root_id: rootId, status: 'final', updated_at: now() }).eq('batch_id', a.batch_id).eq('network', a.network));
        await this.announce(a.batch_id);
      } catch (e) {
        await q(d.from('anchors').update({ status: 'error', error: msg(e), updated_at: now() }).eq('batch_id', a.batch_id).eq('network', a.network)).catch(() => {});
      }
    }
  }

  /** Tells every session with pages in this batch about it (the teacher panel shows the anchors live). */
  private async announce(batchId: number) {
    const [b] = await q<any[]>(db(this.env).from('batches').select('id, root, count, sessions').eq('id', batchId));
    if (!b) return;
    const chains = (await anchorRows(this.env, [batchId])).get(batchId) ?? [];
    for (const s of (b.sessions ?? []) as any[]) {
      const stub = this.env.SESSION.get(this.env.SESSION.idFromName(s.session_id));
      await stub.anchorUpdate({ batch_id: batchId, root: b.root, count: b.count, session_pages: { from_seq: s.from_seq, to_seq: s.to_seq, count: s.count }, chains }).catch(() => {});
    }
  }

  /** Registers a band's public key in DeviceRegistry on every chain. */
  async registerDevice(id: string, x: string, y: string, fw: string) {
    const out = [];
    for (const c of this.chains) {
      try {
        const r = await c.registerDevice(id as any, x as any, y as any, fw as any);
        out.push({ network: c.name, tx: r.tx, status: r.already ? 'already_registered' : 'registered', explorer: c.txUrl(r.tx) });
      } catch (e) {
        out.push({ network: c.name, tx: null, status: 'error', error: msg(e) });
      }
    }
    return out;
  }

  /** Records an exam's result on every chain (written once per session). */
  async recordSession(sessionId: string, a: any, waitMs: number) {
    const d = db(this.env);
    return Promise.all(this.chains.map(async (c) => {
      try {
        const { tx, done } = await c.recordSession(a);
        let status = 'sent';
        try { await withTimeout(done, waitMs); status = 'final'; } catch { /* still pending */ }
        await q(d.from('session_anchors').upsert({ session_id: sessionId, network: c.name, chain_id: c.chainId, tx, status, error: null })).catch(() => {});
        return { network: c.name, chain_id: c.chainId, tx, status, explorer: c.txUrl(tx) };
      } catch (e) {
        await q(d.from('session_anchors').upsert({ session_id: sessionId, network: c.name, chain_id: c.chainId, tx: null, status: 'error', error: msg(e) })).catch(() => {});
        return { network: c.name, chain_id: c.chainId, status: 'error', error: msg(e) };
      }
    }));
  }

  /** Leaves a public PageVerified event on-chain (costs gas, paid by the verifier's wallet). */
  async attestPage(network: string, core: string, r: string, s: string, proof: string[], rootId: number) {
    const c = this.chain(network);
    if (!c) throw new Error(`no chain ${network}`);
    const tx = await c.attestPage(core as any, r as any, s as any, proof as any, rootId, 0);
    return { network, tx, explorer: c.txUrl(tx) };
  }
}
