// Deploys DeviceRegistry + AttestationRegistry and writes deployments/<network>.json.
//   node packages/contracts/deploy.mjs local|base-sepolia|sepolia
// Keys come from the environment or from the repo-root .env (never committed):
//   DEPLOYER_KEY   pays for the deployment and becomes the manufacturer (registers bands)
//   PUBLISHER_KEY  the verifier's wallet that anchors Merkle roots and session results (defaults to DEPLOYER_KEY)
// For "local" (anvil) the well-known anvil test keys are used when nothing is set.
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { createPublicClient, createWalletClient, http, formatEther } from 'viem';
import { privateKeyToAccount } from 'viem/accounts';
import { NETWORKS, loadDotEnv } from './networks.mjs';

loadDotEnv();
const netName = process.argv[2] ?? 'local';
const net = NETWORKS[netName];
if (!net) throw new Error(`unknown network ${netName}; use one of ${Object.keys(NETWORKS).join(', ')}`);
const rpc = process.env[net.rpcEnv] ?? net.rpc;
// the local chain always uses anvil's public test keys; real chains use the keys from .env
const deployerKey = net.devKeys ? net.devKeys.deployer : process.env.DEPLOYER_KEY;
const publisherKey = net.devKeys ? net.devKeys.publisher : process.env.PUBLISHER_KEY ?? deployerKey;
if (!deployerKey) throw new Error('set DEPLOYER_KEY (in .env at the repo root)');

const art = (n) => JSON.parse(readFileSync(new URL(`./artifacts/${n}.json`, import.meta.url), 'utf8'));
const deployer = privateKeyToAccount(deployerKey);
const publisher = privateKeyToAccount(publisherKey);
const pc = createPublicClient({ chain: net.chain, transport: http(rpc) });
const wc = createWalletClient({ account: deployer, chain: net.chain, transport: http(rpc) });

const chainId = await pc.getChainId();
if (chainId !== net.chain.id) throw new Error(`RPC is chain ${chainId}, expected ${net.chain.id}`);
const bal = await pc.getBalance({ address: deployer.address });
console.log(`${netName} (chain ${chainId}) deployer ${deployer.address} balance ${formatEther(bal)} ETH`);
if (bal === 0n) throw new Error(`deployer ${deployer.address} has no ETH on ${netName}; fund it from a faucet first`);

async function deploy(name, args) {
  const a = art(name);
  const hash = await wc.deployContract({ abi: a.abi, bytecode: a.bytecode, args });
  const rc = await pc.waitForTransactionReceipt({ hash });
  if (rc.status !== 'success') throw new Error(`${name} deployment failed: ${hash}`);
  console.log(`  ${name} ${rc.contractAddress}  tx ${hash}`);
  return { address: rc.contractAddress, tx: hash, block: Number(rc.blockNumber) };
}

const reg = await deploy('DeviceRegistry', [deployer.address]);
const att = await deploy('AttestationRegistry', [reg.address, publisher.address]);
const out = {
  network: netName,
  chainId,
  rpc: net.publicRpc ?? rpc,
  explorer: net.explorer ?? null,
  deviceRegistry: reg.address,
  attestationRegistry: att.address,
  manufacturer: deployer.address,
  publisher: publisher.address,
  deployedAt: new Date().toISOString(),
  block: reg.block,
  txs: { deviceRegistry: reg.tx, attestationRegistry: att.tx },
};
mkdirSync(new URL('./deployments/', import.meta.url), { recursive: true });
writeFileSync(new URL(`./deployments/${netName}.json`, import.meta.url), JSON.stringify(out, null, 2) + '\n');
console.log(`wrote deployments/${netName}.json`);
if (net.explorer) console.log(`  ${net.explorer}/address/${att.address}`);
