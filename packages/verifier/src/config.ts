// Verifier settings. Everything can be overridden from the environment or the repo-root .env.
import { mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
import { loadDotEnv } from '../../contracts/networks.mjs';
import { POLICIES } from '@perplex/schema/match.js';

loadDotEnv();

export const repoRoot = fileURLToPath(new URL('../../../', import.meta.url));
const env = process.env;
const port = Number(env.VERIFIER_PORT ?? 8787);

export const cfg = {
  port,
  publicUrl: env.VERIFIER_PUBLIC_URL ?? `http://localhost:${port}`,
  dataDir: resolve(env.VERIFIER_DATA_DIR ?? resolve(repoRoot, '.data/verifier')),
  adminSecret: env.ADMIN_SECRET ?? 'dev-admin-secret',
  /** The sites allowed to open sessions (each with its API key). */
  sites: [{ id: 'exam-demo', name: 'PERPLEX demo exam', apiKey: env.EXAM_API_KEY ?? 'dev-exam-key' }],
  /** Chains to anchor to, comma separated: local, base-sepolia, sepolia. Empty = no chain. */
  networks: (env.NETWORKS ?? 'local').split(',').map((s) => s.trim()).filter(Boolean),
  batchSeconds: Number(env.BATCH_SECONDS ?? 30),
  nonceEveryMs: 5000,
  nonceMaxAgeMs: 15000,
  /** How long to wait for band pages before judging what the page saw (Bluetooth pages arrive ~2.1 s after their second). */
  matchDelayMs: Number(env.MATCH_DELAY_MS ?? 3000),
  match: { tol: Number(env.MATCH_TOL_MS ?? 60), maxSkew: 500, bin: 100 },
  /** Pass rules per policy. */
  policies: POLICIES as Record<string, { minHumanRatio: number; maxBadRatio: number }>,
  evlistTtlMs: 60 * 60 * 1000,
};

mkdirSync(cfg.dataDir, { recursive: true });
