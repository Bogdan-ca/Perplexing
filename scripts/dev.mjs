// npm run dev: everything for a local demo in one terminal.
//   anvil (local chain, if NETWORKS includes "local" and nothing listens on 8545) -> deploy if needed -> verifier -> exam
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { loadDotEnv } from '../packages/contracts/networks.mjs';

loadDotEnv();
const networks = (process.env.NETWORKS ?? 'local').split(',').map((s) => s.trim());
const kids = [];
const run = (name, cmd, args, color) => {
  const p = spawn(cmd, args, { stdio: ['ignore', 'pipe', 'pipe'] });
  const tag = `\x1b[${color}m[${name}]\x1b[0m `;
  const out = (d) => process.stdout.write(String(d).split('\n').filter(Boolean).map((l) => tag + l).join('\n') + '\n');
  p.stdout.on('data', out); p.stderr.on('data', out);
  kids.push(p);
  return p;
};
process.on('SIGINT', () => { for (const k of kids) k.kill(); process.exit(0); });

const rpcUp = async (url) => {
  try {
    const r = await fetch(url, { method: 'POST', headers: { 'content-type': 'application/json' }, body: '{"jsonrpc":"2.0","id":1,"method":"eth_chainId","params":[]}', signal: AbortSignal.timeout(800) });
    return !!(await r.json()).result;
  } catch { return false; }
};
const codeAt = async (url, addr) => {
  const r = await fetch(url, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'eth_getCode', params: [addr, 'latest'] }) });
  return (await r.json()).result !== '0x';
};

if (networks.includes('local')) {
  const rpc = process.env.LOCAL_RPC ?? 'http://127.0.0.1:8545';
  if (!(await rpcUp(rpc))) {
    const anvil = [join(homedir(), '.foundry', 'bin', process.platform === 'win32' ? 'anvil.exe' : 'anvil'), 'anvil'].find((p) => p === 'anvil' || existsSync(p));
    run('anvil', anvil, ['--hardfork', 'osaka', '--block-time', '1', '--silent'], 90);
    for (let i = 0; i < 40 && !(await rpcUp(rpc)); i++) await new Promise((r) => setTimeout(r, 250));
  }
  const dep = new URL('../packages/contracts/deployments/local.json', import.meta.url);
  const fresh = !existsSync(dep) || !(await codeAt(rpc, JSON.parse(readFileSync(dep, 'utf8')).attestationRegistry));
  if (fresh) spawnSync(process.execPath, ['packages/contracts/deploy.mjs', 'local'], { stdio: 'inherit' });
}
run('verifier', process.execPath, ['packages/verifier/src/main.ts'], 36);
await new Promise((r) => setTimeout(r, 1500));
run('exam', process.execPath, ['packages/exam/server.ts'], 35);
