// The demo exam platform: a tiny backend that talks to the MYOSIG verifier with its API key,
// verifies verdict tokens locally (JWKS), and serves the student page and the teacher panel.
//   npm run exam      -> http://localhost:5173 (student)   http://localhost:5173/teacher.html (teacher)
import { Hono } from 'hono';
import { serve } from '@hono/node-server';
import { serveStatic } from '@hono/node-server/serve-static';
import { createRemoteJWKSet, jwtVerify, decodeJwt } from 'jose';
import { fileURLToPath } from 'node:url';
import { relative } from 'node:path';
import { loadDotEnv } from '../contracts/networks.mjs';

loadDotEnv();
const PORT = Number(process.env.EXAM_PORT ?? 5173);
const VERIFIER = (process.env.VERIFIER_URL ?? 'http://localhost:8787').replace(/\/$/, '');
const VERIFIER_PUBLIC = (process.env.VERIFIER_PUBLIC_URL ?? VERIFIER).replace(/\/$/, '');
const API_KEY = process.env.EXAM_API_KEY ?? 'dev-exam-key';
const jwks = createRemoteJWKSet(new URL(`${VERIFIER}/.well-known/jwks.json`));

const QUESTIONS = [
  { id: 'q1', text: 'Ce senzor al brățării simte vibrația mușchiului?', options: ['Piezo', 'Senzorul de puls', 'Accelerometrul', 'Bluetooth-ul'], answer: 0 },
  { id: 'q2', text: 'Ce dovedește MYOSIG la fiecare click?', options: ['Cine ești din buletin', 'Că inputul a venit dintr-un mușchi viu', 'Ce gândești', 'Că ai internet bun'], answer: 1 },
  { id: 'q3', text: 'Ce se scrie pe blockchain?', options: ['Semnalele brute ale mușchilor', 'Tastele apăsate', 'Rădăcina Merkle a paginilor semnate', 'Parola ta'], answer: 2 },
  { id: 'q4', text: 'Cât face 7 × 8?', options: ['54', '56', '58', '64'], answer: 1 },
  { id: 'q5', text: 'Scrie o propoziție despre ce te face om:', free: true },
];

type Exam = { id: string; name: string; started_at: number; finished_at?: number; client_token: string; watch_token: string;
  device_id: string | null; answers?: any; grade?: number; verdict?: any; site_log?: any[] };
const exams = new Map<string, Exam>();

async function verifier(path: string, body?: unknown) {
  const r = await fetch(VERIFIER + path, {
    method: body === undefined ? 'GET' : 'POST',
    headers: { 'content-type': 'application/json', 'x-api-key': API_KEY },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const j: any = await r.json();
  if (j.error) throw new Error(j.error);
  return j;
}

const app = new Hono();
app.onError((err, c) => c.json({ error: err.message }, 400));

app.get('/api/config', async (c) => {
  let chains = [];
  try { chains = await (await fetch(`${VERIFIER}/v1/chains`)).json(); } catch { /* verifier down */ }
  return c.json({ verifier_url: VERIFIER_PUBLIC, chains });
});

app.post('/api/exam/start', async (c) => {
  const { name } = await c.req.json();
  if (!name || String(name).length > 60) throw new Error('scrie un nume');
  const s = await verifier('/v1/sessions', { user_ref: String(name).trim().toLowerCase(), policy: 'normal' });
  exams.set(s.session_id, { id: s.session_id, name: String(name).trim(), started_at: Date.now(), client_token: s.client_token,
    watch_token: s.watch_token, device_id: s.device_id });
  return c.json({ session_id: s.session_id, client_token: s.client_token, device_id: s.device_id, status: s.status,
    verifier_url: VERIFIER_PUBLIC, questions: QUESTIONS.map(({ answer: _a, ...q }) => q) });
});

app.post('/api/exam/finish', async (c) => {
  const { session_id, answers, site_log } = await c.req.json();
  const e = exams.get(session_id);
  if (!e) throw new Error('examen necunoscut');
  if (e.verdict) return c.json({ grade: e.grade, verdict: e.verdict });
  e.answers = answers;
  e.site_log = Array.isArray(site_log) ? site_log.slice(0, 200_000) : [];
  const correct = QUESTIONS.filter((q) => !q.free && Number(answers?.[q.id]) === q.answer).length;
  const wrote = String(answers?.q5 ?? '').trim().length >= 10 ? 1 : 0;
  e.grade = Math.round(((correct + wrote) / QUESTIONS.length) * 100) / 10; // out of 10
  const res = await verifier(`/v1/sessions/${session_id}/finish`, {});
  // The site trusts the token only after checking the verifier's signature itself.
  let verified = false, claims: any, error: string | undefined;
  try {
    claims = (await jwtVerify(res.token, jwks, { issuer: 'myosig', audience: 'exam-demo' })).payload;
    verified = claims.sid === session_id;
  } catch (err: any) { error = err.message; claims = decodeJwt(res.token); }
  e.finished_at = Date.now();
  e.verdict = { verified, error, token: res.token, claims };
  return c.json({ grade: e.grade, verdict: e.verdict });
});

app.get('/api/teacher/exams', (c) => c.json([...exams.values()].sort((a, b) => b.started_at - a.started_at).map((e) => ({
  id: e.id, name: e.name, started_at: e.started_at, finished_at: e.finished_at ?? null, device_id: e.device_id, grade: e.grade ?? null,
  pass: e.verdict?.claims?.pass ?? null, human_ratio: e.verdict?.claims?.summary?.human_ratio ?? null,
}))));

app.get('/api/teacher/exams/:id', async (c) => {
  const e = exams.get(c.req.param('id'));
  if (!e) return c.json({ error: 'not found' }, 404);
  if (!e.device_id) { try { e.device_id = (await verifier(`/v1/sessions/${e.id}`)).device_id ?? null; } catch { /* verifier down */ } }
  const { client_token: _c, site_log, ...rest } = e;
  return c.json({ ...rest, site_log_count: site_log?.length ?? 0, verifier_url: VERIFIER_PUBLIC });
});

app.get('/api/teacher/exams/:id/evidence', async (c) => {
  const e = exams.get(c.req.param('id'));
  if (!e) return c.json({ error: 'not found' }, 404);
  const ev = await verifier(`/v1/sessions/${e.id}/evidence`);
  return c.json({ evidence: ev, site_log: e.site_log ?? [] });
});

// static: the pages, the SDK and the shared schema (+ its one dependency)
const root = (p: string) => relative(process.cwd(), fileURLToPath(new URL(p, import.meta.url))).replace(/\\/g, '/') || '.';
const noble = root('../../node_modules/@noble/hashes/');
app.use('/sdk/*', serveStatic({ root: root('../sdk/'), rewriteRequestPath: (p) => p.replace(/^\/sdk/, '') }));
app.use('/schema/*', serveStatic({ root: root('../schema/'), rewriteRequestPath: (p) => p.replace(/^\/schema/, '') }));
app.use('/vendor/noble-hashes/*', serveStatic({ root: noble, rewriteRequestPath: (p) => p.replace(/^\/vendor\/noble-hashes/, '') }));
app.use('/*', serveStatic({ root: root('./public/') }));

serve({ fetch: app.fetch, port: PORT });
console.log(`[exam] http://localhost:${PORT}  (teacher: /teacher.html)  verifier ${VERIFIER}`);
