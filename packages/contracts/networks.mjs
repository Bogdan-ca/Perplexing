// The chains PERPLEX can anchor to. Shared by deploy.mjs and the verifier.
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { baseSepolia, sepolia, foundry } from 'viem/chains';

export const NETWORKS = {
  local: {
    chain: foundry,
    rpc: 'http://127.0.0.1:8545',
    rpcEnv: 'LOCAL_RPC',
    explorer: null,
    // anvil's well-known test accounts #0 and #1 (public, local only)
    devKeys: {
      deployer: '0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80',
      publisher: '0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d',
    },
  },
  'base-sepolia': {
    chain: baseSepolia,
    rpc: 'https://sepolia.base.org',
    rpcEnv: 'BASE_SEPOLIA_RPC',
    publicRpc: 'https://sepolia.base.org',
    explorer: 'https://sepolia.basescan.org',
  },
  sepolia: {
    chain: sepolia,
    rpc: 'https://ethereum-sepolia-rpc.publicnode.com',
    rpcEnv: 'SEPOLIA_RPC',
    publicRpc: 'https://ethereum-sepolia-rpc.publicnode.com',
    explorer: 'https://sepolia.etherscan.io',
  },
};

/** Loads KEY=VALUE lines from the repo-root .env without overriding variables already set. */
export function loadDotEnv(file = fileURLToPath(new URL('../../.env', import.meta.url))) {
  if (!existsSync(file)) return;
  for (const line of readFileSync(file, 'utf8').split(/\r?\n/)) {
    const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$/);
    if (m && process.env[m[1]] === undefined) process.env[m[1]] = m[2].replace(/^["']|["']$/g, '');
  }
}
