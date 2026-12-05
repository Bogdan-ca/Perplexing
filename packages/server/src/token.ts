// K_srv: the verifier's ES256 key for verdict tokens (secret SIGNER_JWK). Published at /.well-known/jwks.json.
import { importJWK, calculateJwkThumbprint, SignJWT } from 'jose';
import type { Env } from './config.ts';

let cached: { src: string; signer: Awaited<ReturnType<typeof build>> } | null = null;

async function build(src: string) {
  const priv = JSON.parse(src);
  const kid = await calculateJwkThumbprint(priv);
  const { d: _d, ...pub } = priv;
  const key = await importJWK(priv, 'ES256');
  return {
    jwks: { keys: [{ ...pub, kid, alg: 'ES256', use: 'sig' }] },
    async sign(claims: Record<string, unknown>, aud: string, ttlSec = 3600) {
      return new SignJWT(claims)
        .setProtectedHeader({ alg: 'ES256', kid, typ: 'myosig-verdict+jwt' })
        .setIssuer('myosig')
        .setAudience(aud)
        .setIssuedAt()
        .setExpirationTime(`${ttlSec}s`)
        .setJti(crypto.randomUUID())
        .sign(key);
    },
  };
}

export async function signer(env: Env) {
  if (!env.SIGNER_JWK) throw new Error('SIGNER_JWK not set');
  if (cached?.src !== env.SIGNER_JWK) cached = { src: env.SIGNER_JWK, signer: await build(env.SIGNER_JWK) };
  return cached.signer;
}
