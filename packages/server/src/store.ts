// Storage. Supabase Postgres: bands, sessions, pages (hashes and counters), batches, anchors (schema.sql).
// Upstash Redis: short-lived things (challenges, tokens, link codes, nonces), the Merkle queue, and
// event lists for 1 hour. No raw signals and no key codes are stored anywhere.
import { createClient, type SupabaseClient } from '@supabase/supabase-js';
import { Redis } from '@upstash/redis/cloudflare';
import type { Env } from './config.ts';
import { deployments } from './chain.ts';

const dbs = new WeakMap<object, SupabaseClient>();
const rds = new WeakMap<object, Redis>();

export function db(env: Env): SupabaseClient {
  let c = dbs.get(env);
  if (!c) {
    if (!env.SUPABASE_URL || !env.SUPABASE_SECRET_KEY) throw new Error('SUPABASE_URL / SUPABASE_SECRET_KEY not set');
    c = createClient(env.SUPABASE_URL, env.SUPABASE_SECRET_KEY, { auth: { persistSession: false, autoRefreshToken: false } });
    dbs.set(env, c);
  }
  return c;
}

export function redis(env: Env): Redis {
  let r = rds.get(env);
  if (!r) {
    if (!env.UPSTASH_REDIS_REST_URL || !env.UPSTASH_REDIS_REST_TOKEN) throw new Error('UPSTASH_REDIS_REST_URL / _TOKEN not set');
    r = new Redis({ url: env.UPSTASH_REDIS_REST_URL, token: env.UPSTASH_REDIS_REST_TOKEN });
    rds.set(env, r);
  }
  return r;
}

/** Unwraps a Supabase result, throwing on error. */
export async function q<T = any>(p: PromiseLike<{ data: T | null; error: any }>): Promise<T> {
  const { data, error } = await p;
  if (error) throw new Error(`db: ${error.message}`);
  return data as T;
}

/** Every row of an ordered query. Supabase's API returns at most 1000 rows per request by default. */
export async function all<T = any>(query: () => { range(from: number, to: number): PromiseLike<{ data: T[] | null; error: any }> }, page = 1000): Promise<T[]> {
  const out: T[] = [];
  for (let from = 0; ; from += page) {
    const rows = await q<T[]>(query().range(from, from + page - 1));
    out.push(...rows);
    if (rows.length < page) return out;
  }
}

export const K = {
  challenge: (c: string) => `m:ch:${c}`,
  appToken: (t: string) => `m:at:${t}`,
  siteToken: (t: string) => `m:ct:${t}`,
  linkCode: (c: string) => `m:lc:${c}`,
  nonce: (d: string, n: string) => `m:n:${d}:${n}`,
  evlist: (d: string, seq: number) => `m:ev:${d}:${seq}`,
  queue: 'm:mq',
};

/** The on-chain anchors of some batches, keyed by batch id. */
export async function anchorRows(env: Env, batchIds: number[]) {
  const out = new Map<number, any[]>();
  if (!batchIds.length) return out;
  const deps = deployments(env);
  const rows = await q<any[]>(db(env).from('anchors').select('*').in('batch_id', batchIds));
  for (const a of rows) {
    const d = deps.find((x) => x.network === a.network);
    const row = { batch_id: a.batch_id, network: a.network, chain_id: a.chain_id, root_id: a.root_id, tx: a.tx, status: a.status, error: a.error,
      explorer: a.tx && d?.explorer ? `${d.explorer}/tx/${a.tx}` : null, contract: d?.attestationRegistry ?? null, rpc: d?.publicRpc ?? d?.rpc ?? null };
    out.set(a.batch_id, [...(out.get(a.batch_id) ?? []), row]);
  }
  return out;
}

/** The batches holding a session's pages, with their anchors. */
export async function sessionBatchAnchors(env: Env, sessionId: string) {
  const rows = await q<any[]>(db(env).rpc('session_batches', { p_session: sessionId }));
  const anchors = await anchorRows(env, rows.map((r) => Number(r.batch_id)));
  return rows.map((r) => ({
    batch_id: Number(r.batch_id), root: r.root, count: r.count,
    session_pages: { from_seq: Number(r.from_seq), to_seq: Number(r.to_seq), count: Number(r.n) },
    chains: anchors.get(Number(r.batch_id)) ?? [],
  }));
}

/** A 6-digit code the student types into the exam page once, to link the account to the band. */
export async function newLinkCode(env: Env, deviceId: string, ttl: number) {
  for (let i = 0; i < 20; i++) {
    const code = String(crypto.getRandomValues(new Uint32Array(1))[0] % 1_000_000).padStart(6, '0');
    if (await redis(env).set(K.linkCode(code), deviceId, { nx: true, ex: ttl })) return { code, expires_in: ttl };
  }
  throw new Error('could not make a link code');
}
