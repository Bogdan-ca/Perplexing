// PERPLEX verifier.  npm run verifier   (see docs/VERIFIER.md)
import { serve } from '@hono/node-server';
import { cfg } from './config.ts';
import { openDb } from './db.ts';
import { openChains } from './chain.ts';
import { loadSigner } from './token.ts';
import { Engine } from './engine.ts';
import { buildApp, attachSockets } from './http.ts';

export async function startVerifier(overrides: Partial<typeof cfg> = {}) {
  Object.assign(cfg, overrides);
  const db = openDb(cfg.dataDir);
  const chains = openChains(cfg.networks);
  const signer = await loadSigner(cfg.dataDir);
  const engine = new Engine(db, chains, signer);
  engine.start();
  const app = buildApp(engine);
  const server = serve({ fetch: app.fetch, port: cfg.port });
  attachSockets(server, engine);
  await new Promise((r) => server.once('listening', r));
  console.log(`[verifier] ${cfg.publicUrl}  data ${cfg.dataDir}`);
  for (const c of chains) console.log(`[verifier] anchoring to ${c.name} (chain ${c.chainId}) ${c.dep.attestationRegistry}`);
  if (!chains.length) console.log('[verifier] no chain configured: pages are checked and batched, but not anchored');
  return { engine, server, close: () => { engine.stop(); server.close(); server.closeAllConnections?.(); db.close(); } };
}

if (import.meta.main) await startVerifier();
