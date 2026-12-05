// Settings and bindings of the Cloudflare build of the verifier. Protocol: docs/VERIFIER.md.
import { DEFAULTS, POLICIES } from '@perplex/schema/match.js';
import type { DeviceDO } from './device.ts';
import type { SessionDO } from './session.ts';
import type { AnchorDO } from './anchor.ts';

export interface Env {
  DEVICE: DurableObjectNamespace<DeviceDO>;
  SESSION: DurableObjectNamespace<SessionDO>;
  ANCHOR: DurableObjectNamespace<AnchorDO>;
  SUPABASE_URL: string;
  SUPABASE_SECRET_KEY: string;
  UPSTASH_REDIS_REST_URL: string;
  UPSTASH_REDIS_REST_TOKEN: string;
  /** Manufacturer secret: registers bands. */
  ADMIN_SECRET: string;
  /** API key of the demo exam site. */
  EXAM_API_KEY: string;
  /** K_srv, the ES256 key that signs verdict tokens (private JWK, JSON). */
  SIGNER_JWK: string;
  /** Wallet for real chains (manufacturer + publisher). The local chain uses anvil's public test keys. */
  CHAIN_KEY?: string;
  /** JSON array of deployments (packages/contracts/deployments/*.json) to anchor to. */
  CHAINS?: string;
  /** Public URL of this Worker (falls back to the request's origin). */
  PUBLIC_URL?: string;
}

export const CFG = {
  nonceEveryMs: 5000,
  nonceMaxAgeMs: 15000,
  /** How long to wait for band pages before judging what the page saw. Over Bluetooth a page arrives
   *  about 2.1 s after its second (the band signs 1.1 s after the window), so 3 s. */
  matchDelayMs: 3000,
  match: { ...DEFAULTS },
  policies: POLICIES as Record<string, { minHumanRatio: number; maxBadRatio: number }>,
  /** Event lists are a behavioural biometric: Redis only, 1 hour. */
  evlistTtlSec: 3600,
  challengeTtlSec: 60,
  appTokenTtlSec: 12 * 3600,
  siteTokenTtlSec: 6 * 3600,
  watchTokenTtlSec: 24 * 3600,
  linkCodeTtlSec: 300,
  batchMax: 4000,
};

/** The sites allowed to open sessions. */
export const sites = (env: Env) => [{ id: 'exam-demo', name: 'PERPLEX demo exam', apiKey: env.EXAM_API_KEY }];

export const now = () => Date.now();
export const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
export const withTimeout = <T>(p: Promise<T>, ms: number) =>
  Promise.race([p, sleep(ms).then(() => { throw new Error('timeout'); })]) as Promise<T>;
export const ZERO32 = '0x' + '00'.repeat(32);
