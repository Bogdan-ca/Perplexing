# Blockchain part

The chain is there so that we, the people running the verifier, cannot cheat:
1. We cannot secretly add fake bands. The list of genuine bands is public, and entries can be revoked but never deleted.
2. We cannot rewrite an exam later. Every signed page ends up in a Merkle root on-chain, at most about a minute after it arrives (30 s in the offline build), and the whole exam is sealed when it finishes.
3. Anyone can check one page without trusting our server. The browser sends one `eth_call` to a public RPC, and the contract checks the band's signature itself.

What never goes on-chain: raw signals, key codes, names, payments. Only public keys, hashes, counters and pass/fail.

## Contracts (`packages/contracts`, Solidity 0.8, OpenZeppelin 5.6)

| Contract | Holds | Who writes |
|---|---|---|
| `DeviceRegistry` | One P-256 public key per band, `device_id = keccak256(x || y)`, its status, and when it was revoked | The manufacturer registers. The band revokes itself with a signature from its own key, or the manufacturer revokes it |
| `AttestationRegistry` | Merkle roots of signed pages (one per batch), plus one record per exam session | The verifier's publisher wallet |

`checkPage(core, r, s, proof, rootId, minHuman)` is a free view call. It returns the first check that fails:

| Code | Name | Meaning |
|---|---|---|
| 0 | `Ok` | All good |
| 1 | `BadLength` | `core` is not 192 bytes |
| 2 | `BadVersion` | Unknown format version |
| 3 | `UnknownRoot` | No such root id |
| 4 | `NotInRoot` | The page was not sealed in that root, or it was edited |
| 5 | `UnknownDevice` | The band was never registered |
| 6 | `DeviceRevoked` | The band was revoked before this root was sealed |
| 7 | `BadSignature` | The band did not sign this page, or `s` is high |
| 8 | `LowHuman` | The page's HUMAN score is under `minHuman` |

The page's digest is `sha256(core)`, and the band signs exactly that. The P-256 check uses OpenZeppelin's `P256` library, which calls the precompile at `0x100` where the chain has one (RIP-7212 on Base, EIP-7951 on Ethereum since Fusaka) and falls back to a Solidity implementation where it does not.

The page's Merkle leaf is `keccak256(digest)`. Inner nodes hash the sorted pair, as OpenZeppelin `MerkleProof` does. An odd node at the end of a layer moves up unchanged.

Other calls:
- `attestPage(...)` runs the same checks and leaves a public `PageVerified` event. The verifier only sends it when a site asks with its API key, because our wallet pays the gas.
- `recordSession(sessionKey, deviceId, head, fromSeq, toSeq, humanBps, ownerBps, pass)` writes once per exam, with `sessionKey = keccak256(session_id)`.
- Revocation does not erase the past. A page sealed before its band was revoked stays valid; roots sealed after the revocation fail.

## Deploy

```bash
cd packages/contracts && npm install && forge test && cd ../..   # 21 tests
npm run chain                                             # anvil, in another terminal (repo root)
npm run deploy:local                                      # repo root
npm run deploy:base-sepolia                               # needs Base Sepolia ETH on DEPLOYER_KEY
npm run deploy:sepolia                                    # same contracts on Ethereum Sepolia
```

- Keys come from the repo-root `.env`, which is never committed. `DEPLOYER_KEY` deploys the contracts and becomes the manufacturer. `PUBLISHER_KEY` is optional and defaults to the deployer. On Cloudflare, `CHAIN_KEY` is always `DEPLOYER_KEY` and signs both band registrations and roots, so leave `PUBLISHER_KEY` unset for any chain the hosted verifier uses, or its roots will be refused.
- Deployments are written to `packages/contracts/deployments/<network>.json`.
- The offline verifier anchors to the chains listed in `NETWORKS` (for example `NETWORKS=base-sepolia,sepolia`). The hosted verifier anchors to every deployment file except `local.json`; after a new deployment, run `node scripts/cf.mjs secrets <verifier url>` to send it the new list.
- ABI and bytecode are in `artifacts/`, so the verifiers work without Foundry installed. After changing the contracts, run `npm run build` in `packages/contracts`.

## Gas

Measured with `forge test --gas-report`. The tests run without the P-256 precompile (`evm_version = "cancun"`), so the calls that check a signature (`attestPage`, `checkPage`, `revoke`) show the cost of the Solidity fallback. With the precompile they cost less.

| Call | Gas | How often |
|---|---|---|
| `publishRoot` | about 94,000 | once per batch: at most once a minute on the hosted verifier, plus once at the end of each exam |
| `recordSession` | about 97,000 | once per exam |
| `register` | about 164,000 | once per band |
| `attestPage` | about 300,000 | only when a site asks for it |
| `revoke` | about 290,000 to 310,000 | rarely |
| `checkPage` | free (view call) | whenever anyone checks a page |

Test ETH on Base Sepolia and Sepolia has no value and comes from faucets. An hour of continuous use on the hosted verifier costs at most 60 roots from the cron, about 5.6 million gas, plus per exam one more root (about 94,000) and one `recordSession` (about 97,000). At the Base Sepolia gas price on 5 Dec 2026 (0.006 gwei), deploying both contracts cost 0.0000174 ETH and that hour costs about 0.00004 ETH, so one faucet claim of 0.0001 ETH covers the deployment and about two hours of continuous use. The verifier spends nothing while no pages arrive.

## Status

| Chain | Status |
|---|---|
| Local (anvil, Osaka hardfork, so the P-256 precompile is on) | Deployed and used live by the offline build: anchors, session records and `checkPage` from the browser all return Ok |
| Base Sepolia (84532) | Deployed on 5 Dec 2026: `DeviceRegistry` [`0x607b83b16997a481f01fbbedc8254e7e0e7bd6d4`](https://sepolia.basescan.org/address/0x607b83b16997a481f01fbbedc8254e7e0e7bd6d4), `AttestationRegistry` [`0x0100122fca7322671ee3913e9fc4ee4aa50e2ce3`](https://sepolia.basescan.org/address/0x0100122fca7322671ee3913e9fc4ee4aa50e2ce3). Manufacturer and publisher: `0x5Dbc7FBc57776898eC1ddCEcCB530633c09cD537`. The hosted verifier anchors here, and `checkPage` on a band's page returns Ok |
| Ethereum Sepolia (11155111) | Not deployed yet. Same wallet, `npm run deploy:sepolia` |

The hosted verifier anchors to Base Sepolia (`GET /v1/chains`). Notes:
- Calls to the public RPC fail now and then. The verifier retries each call, and every minute retries the band registrations and exam records that still failed. A verdict token shows the anchoring state at the moment it was signed; `getSession(keccak256(session_id))` on `AttestationRegistry` shows whether the exam record arrived later.
- To use a provider instead of the public RPC, set `BASE_SEPOLIA_RPC` in `.env` and run `node scripts/cf.mjs secrets <verifier url>`. Browsers keep using the public RPC for their read-only checks.
- When the wallet runs low, claim more test ETH for `0x5Dbc7FBc57776898eC1ddCEcCB530633c09cD537` from the Coinbase Developer Platform faucet (<https://portal.cdp.coinbase.com/onchain-tools/faucet>, Base Sepolia, ETH).
