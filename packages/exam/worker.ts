// The demo exam platform on Cloudflare Workers: the same API as server.ts. It talks to the PERPLEX verifier
// with its API key (service binding), verifies verdict tokens itself (JWKS), keeps attempts in Supabase
// and the page's own input log in Redis for 1 hour. The pages are static assets (build.mjs -> dist/).
import { Hono } from 'hono';
import { createLocalJWKSet, jwtVerify, decodeJwt } from 'jose';
import { createClient, type SupabaseClient } from '@supabase/supabase-js';
import { Redis } from '@upstash/redis/cloudflare';
import { publicQuestions, grade } from './questions.ts';

type Env = {
  VERIFIER: Fetcher;
  ASSETS: Fetcher;
  VERIFIER_PUBLIC_URL: string;
  EXAM_API_KEY: string;
  SUPABASE_URL: string;
  SUPABASE_SECRET_KEY: string;
  UPSTASH_REDIS_REST_URL: string;
  UPSTASH_REDIS_REST_TOKEN: string;
};
type C = { Bindings: Env };

const LOG_TTL = 3600;
const logKey = (id: string) => `exam:log:${id}`;
let dbc: SupabaseClient | null = null, rc: Redis | null = null;
const db = (env: Env) => (dbc ??= createClient(env.SUPABASE_URL, env.SUPABASE_SECRET_KEY, { auth: { persistSession: false, autoRefreshToken: false } }));
const redis = (env: Env) => (rc ??= new Redis({ url: env.UPSTASH_REDIS_REST_URL, token: env.UPSTASH_REDIS_REST_TOKEN }));
async function q<T = any>(p: PromiseLike<{ data: T | null; error: any }>): Promise<T> {
  const { data, error } = await p;
  if (error) throw new Error(`db: ${error.message}`);
  return data as T;
}

async function verifier(env: Env, path: string, body?: unknown) {
  const r = await env.VERIFIER.fetch(new Request('https://verifier' + path, {
    method: body === undefined ? 'GET' : 'POST',
    headers: { 'content-type': 'application/json', 'x-api-key': env.EXAM_API_KEY },
    body: body === undefined ? undefined : JSON.stringify(body),
  }));
  const j: any = await r.json();
  if (j?.error) throw new Error(j.error);
  return j;
}

const pub = (env: Env) => (env.VERIFIER_PUBLIC_URL ?? '').replace(/\/$/, '');
const exam = async (env: Env, id: string) => (await q<any[]>(db(env).from('exam_attempts').select('*').eq('id', id)))[0] ?? null;

const app = new Hono<C>();
app.onError((err, c) => c.json({ error: err.message }, 400));

app.get('/api/config', async (c) => {
  let chains = [];
  try { chains = await verifier(c.env, '/v1/chains'); } catch { /* verifier down */ }
  return c.json({ verifier_url: pub(c.env), chains });
});

app.post('/api/exam/start', async (c) => {
  const { name } = await c.req.json();
  if (!name || String(name).length > 60) throw new Error('scrie un nume');
  const s = await verifier(c.env, '/v1/sessions', { user_ref: String(name).trim().toLowerCase(), policy: 'normal' });
  await q(db(c.env).from('exam_attempts').insert({ id: s.session_id, name: String(name).trim(), started_at: Date.now(),
    client_token: s.client_token, watch_token: s.watch_token, device_id: s.device_id }));
  return c.json({ session_id: s.session_id, client_token: s.client_token, device_id: s.device_id, status: s.status,
    verifier_url: pub(c.env), questions: publicQuestions() });
});

app.post('/api/exam/finish', async (c) => {
  const { session_id, answers, site_log } = await c.req.json();
  const e = await exam(c.env, String(session_id));
  if (!e) throw new Error('examen necunoscut');
  if (e.verdict) return c.json({ grade: Number(e.grade), verdict: e.verdict });
  const log = Array.isArray(site_log) ? site_log.slice(0, 50_000) : [];
  await redis(c.env).set(logKey(e.id), log, { ex: LOG_TTL });
  const g = grade(answers);
  const res = await verifier(c.env, `/v1/sessions/${e.id}/finish`, {});
  // The site trusts the token only after checking the verifier's signature itself.
  let verified = false, claims: any, error: string | undefined;
  try {
    const jwks = createLocalJWKSet(await verifier(c.env, '/.well-known/jwks.json'));
    claims = (await jwtVerify(res.token, jwks, { issuer: 'myosig', audience: 'exam-demo' })).payload;
    verified = claims.sid === e.id;
  } catch (err: any) { error = err.message; claims = decodeJwt(res.token); }
  const verdict = { verified, error, token: res.token, claims };
  await q(db(c.env).from('exam_attempts').update({ answers, grade: g, verdict, finished_at: Date.now() }).eq('id', e.id));
  return c.json({ grade: g, verdict });
});

app.get('/api/teacher/exams', async (c) => {
  const rows = await q<any[]>(db(c.env).from('exam_attempts').select('id, name, started_at, finished_at, device_id, grade, verdict').order('started_at', { ascending: false }).limit(50));
  return c.json(rows.map((e) => ({
    id: e.id, name: e.name, started_at: Number(e.started_at), finished_at: e.finished_at ? Number(e.finished_at) : null, device_id: e.device_id,
    grade: e.grade == null ? null : Number(e.grade), pass: e.verdict?.claims?.pass ?? null, human_ratio: e.verdict?.claims?.summary?.human_ratio ?? null,
  })));
});

app.get('/api/teacher/exams/:id', async (c) => {
  const e = await exam(c.env, c.req.param('id'));
  if (!e) return c.json({ error: 'not found' }, 404);
  if (!e.device_id) {
    try {
      e.device_id = (await verifier(c.env, `/v1/sessions/${e.id}`)).device_id ?? null;
      if (e.device_id) await q(db(c.env).from('exam_attempts').update({ device_id: e.device_id }).eq('id', e.id));
    } catch { /* verifier down */ }
  }
  const log = await redis(c.env).get<any[]>(logKey(e.id));
  const { client_token: _c, ...rest } = e;
  return c.json({ ...rest, started_at: Number(e.started_at), finished_at: e.finished_at ? Number(e.finished_at) : undefined,
    grade: e.grade == null ? undefined : Number(e.grade), site_log_count: log?.length ?? 0, verifier_url: pub(c.env) });
});

app.get('/api/teacher/exams/:id/evidence', async (c) => {
  const e = await exam(c.env, c.req.param('id'));
  if (!e) return c.json({ error: 'not found' }, 404);
  const ev = await verifier(c.env, `/v1/sessions/${e.id}/evidence`);
  return c.json({ evidence: ev, site_log: (await redis(c.env).get<any[]>(logKey(e.id))) ?? [] });
});

app.all('*', (c) => c.env.ASSETS.fetch(c.req.raw));

export default { fetch: app.fetch } satisfies ExportedHandler<Env>;
