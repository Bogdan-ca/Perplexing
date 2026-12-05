// K_srv: the verifier's ES256 key for verdict tokens. Published at /.well-known/jwks.json.
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { generateKeyPair, exportJWK, importJWK, calculateJwkThumbprint, SignJWT } from 'jose';

export async function loadSigner(dir: string) {
  const file = join(dir, 'k_srv.jwk.json');
  let priv: any;
  if (existsSync(file)) {
    priv = JSON.parse(readFileSync(file, 'utf8'));
  } else {
    const { privateKey } = await generateKeyPair('ES256', { extractable: true });
    priv = await exportJWK(privateKey);
    writeFileSync(file, JSON.stringify(priv));
  }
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
