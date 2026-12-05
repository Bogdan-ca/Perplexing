// Cloudflare configuration from the repo-root .env (never printed, never committed).
//   node scripts/cf.mjs vars                  -> .dev.vars for `wrangler dev` (local chain included if NETWORKS has it)
//   node scripts/cf.mjs secrets <verifierUrl> -> pushes the secrets to the deployed Workers (real chains only)
import { existsSync, mkdirSync, readFileSync, writeFileSync, unlinkSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { generateKeyPair, exportJWK } from 'jose';
import { NETWORKS } from '../packages/contracts/networks.mjs';

const root = fileURLToPath(new URL('../', import.meta.url));
const envFile = join(root, '.env');
if (!existsSync(envFile)) throw new Error('no .env in the repo root');
const E = {};
for (const line of readFileSync(envFile, 'utf8').split(/\r?\n/)) {
  const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$/);
  if (m) E[m[1]] = m[2].replace(/^["']|["']$/g, '');
}
const need = ['SUPABASE_URL', 'SUPABASE_SECRET_KEY', 'UPSTASH_REDIS_REST_URL', 'UPSTASH_REDIS_REST_TOKEN', 'ADMIN_SECRET', 'EXAM_API_KEY'];
const missing = need.filter((k) => !E[k]);
if (missing.length) { console.error(`missing in .env: ${missing.join(', ')}`); process.exit(1); }

// K_srv (verdict-token key) for the Cloudflare build, kept next to the Node build's key
const keyFile = join(root, '.data', 'k_srv.cf.jwk.json');
if (!existsSync(keyFile)) {
  mkdirSync(join(root, '.data'), { recursive: true });
  const { privateKey } = await generateKeyPair('ES256', { extractable: true });
  writeFileSync(keyFile, JSON.stringify(await exportJWK(privateKey)));
}
const SIGNER_JWK = readFileSync(keyFile, 'utf8').trim();

const depDir = join(root, 'packages/contracts/deployments');
function deployment(name) {
  const f = join(depDir, `${name}.json`);
  if (!existsSync(f)) return null;
  const d = JSON.parse(readFileSync(f, 'utf8'));
  const net = NETWORKS[name];
  return { network: name, chainId: d.chainId, rpc: E[net.rpcEnv] || net.rpc, publicRpc: net.publicRpc ?? net.rpc, explorer: d.explorer,
    deviceRegistry: d.deviceRegistry, attestationRegistry: d.attestationRegistry, manufacturer: d.manufacturer, publisher: d.publisher,
    ...(net.devKeys ? { devKeys: net.devKeys } : {}) };
}

const cmd = process.argv[2];
if (cmd === 'vars') {
  const names = (E.NETWORKS ?? 'local').split(',').map((s) => s.trim()).filter(Boolean);
  const chains = names.map(deployment).filter(Boolean);
  const server = { ...pick(need.filter((k) => k !== 'EXAM_API_KEY')), EXAM_API_KEY: E.EXAM_API_KEY, SIGNER_JWK, CHAINS: JSON.stringify(chains),
    ...(E.DEPLOYER_KEY ? { CHAIN_KEY: E.DEPLOYER_KEY } : {}), PUBLIC_URL: 'http://localhost:8787' };
  const exam = { ...pick(['SUPABASE_URL', 'SUPABASE_SECRET_KEY', 'UPSTASH_REDIS_REST_URL', 'UPSTASH_REDIS_REST_TOKEN', 'EXAM_API_KEY']), VERIFIER_PUBLIC_URL: 'http://localhost:8787' };
  writeDevVars('packages/server/.dev.vars', server);
  writeDevVars('packages/exam/.dev.vars', exam);
  console.log(`wrote .dev.vars (chains: ${chains.map((c) => c.network).join(', ') || 'none'})`);
} else if (cmd === 'secrets') {
  const verifierUrl = process.argv[3];
  if (!verifierUrl) throw new Error('usage: node scripts/cf.mjs secrets <verifier public url>');
  const real = readdirSync(depDir).filter((f) => f.endsWith('.json') && f !== 'local.json').map((f) => deployment(f.replace(/\.json$/, ''))).filter(Boolean);
  push('myosig-verifier', 'packages/server', { ...pick(need), SIGNER_JWK, CHAINS: JSON.stringify(real), PUBLIC_URL: verifierUrl.replace(/\/$/, ''),
    ...(E.DEPLOYER_KEY ? { CHAIN_KEY: E.DEPLOYER_KEY } : {}) });
  push('myosig-exam', 'packages/exam', { ...pick(['SUPABASE_URL', 'SUPABASE_SECRET_KEY', 'UPSTASH_REDIS_REST_URL', 'UPSTASH_REDIS_REST_TOKEN', 'EXAM_API_KEY']),
    VERIFIER_PUBLIC_URL: verifierUrl.replace(/\/$/, '') });
  console.log(`secrets pushed (chains: ${real.map((c) => c.network).join(', ') || 'none yet'})`);
} else {
  console.log('usage: node scripts/cf.mjs vars | secrets <verifier public url>');
}

function pick(keys) { return Object.fromEntries(keys.map((k) => [k, E[k]])); }

function writeDevVars(rel, vars) {
  const body = Object.entries(vars).map(([k, v]) => `${k}='${String(v).replace(/'/g, '')}'`).join('\n') + '\n';
  writeFileSync(join(root, rel), body);
}

function push(worker, cwd, vars) {
  const f = join(tmpdir(), `perplex-${worker}-${Date.now()}.json`);
  writeFileSync(f, JSON.stringify(vars), { mode: 0o600 });
  try {
    const r = spawnSync(process.platform === 'win32' ? 'npx.cmd' : 'npx', ['wrangler', 'secret', 'bulk', f, '--name', worker],
      { cwd: join(root, cwd), encoding: 'utf8', shell: process.platform === 'win32' });
    const out = (r.stdout + r.stderr).split('\n').filter((l) => /success|error|fail|✨|uploaded/i.test(l)).join('\n');
    console.log(`[${worker}] ${out || 'done'}`);
    if (r.status !== 0) throw new Error(`wrangler secret bulk failed for ${worker}`);
  } finally { unlinkSync(f); }
}
