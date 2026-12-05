// Copies the ABI and bytecode of the two contracts from Foundry's out/ to artifacts/ (committed),
// so the verifier and the deploy script work without Foundry installed.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
const here = new URL('.', import.meta.url);
mkdirSync(new URL('artifacts/', here), { recursive: true });
for (const name of ['DeviceRegistry', 'AttestationRegistry']) {
  const j = JSON.parse(readFileSync(new URL(`out/${name}.sol/${name}.json`, here), 'utf8'));
  writeFileSync(new URL(`artifacts/${name}.json`, here), JSON.stringify({ contractName: name, abi: j.abi, bytecode: j.bytecode.object }, null, 2) + '\n');
  console.log('exported', name);
}
