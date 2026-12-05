// Builds the static site for the Cloudflare Worker: the pages, the SDK, the shared schema and its one dependency.
import { cpSync, mkdirSync, rmSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const here = (p) => fileURLToPath(new URL(p, import.meta.url));
const out = here('./dist/');
rmSync(out, { recursive: true, force: true });
cpSync(here('./public/'), out, { recursive: true });
mkdirSync(out + 'sdk', { recursive: true });
cpSync(here('../sdk/perplex-sdk.js'), out + 'sdk/perplex-sdk.js');
mkdirSync(out + 'schema', { recursive: true });
for (const f of ['perplex.js', 'match.js']) cpSync(here(`../schema/${f}`), out + `schema/${f}`);
const noble = here('../../node_modules/@noble/hashes/');
mkdirSync(out + 'vendor/noble-hashes', { recursive: true });
for (const f of readdirSync(noble)) if (f.endsWith('.js')) cpSync(noble + f, out + `vendor/noble-hashes/${f}`);
console.log('[exam] built dist/');
