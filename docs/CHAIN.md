# Blockchain part (hackathon build, 5 Dec 2026)

**Why a chain at all: "not even we can cheat."**
1. We cannot secretly add fake bands. The list of genuine bands is public and append-only.
2. We cannot rewrite an exam later. Every page is sealed in a Merkle root on-chain within ~30 s.
3. Anyone can check one page without trusting our server. The browser sends one `eth_call` to a public RPC, and the contract checks the band's signature itself.

**What never goes on-chain:** raw signals, key codes, names, payments. Only public keys, hashes, counters and pass/fail.

## Contracts (`packages/contracts`, Solidity 0.8, OpenZeppelin 5.6)

| Contract | Holds | Who writes |
|---|---|---|
| `DeviceRegistry` | One P-256 public key per band, `device_id = keccak256(x‖y)`, its status, and when it was revoked | The manufacturer registers; the band revokes itself (signed with its own key), or the manufacturer revokes it |
| `AttestationRegistry` | Merkle roots of signed pages (one every ~30 s), plus one record per exam session | The verifier's publisher wallet |

**`checkPage(core, r, s, proof, rootId, minHuman)`**, a free view call. It returns the first check that fails:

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

The page's digest is `sha256(core)`, and the band signs exactly that. The P-256 check uses the precompile at `0x100`: RIP-7212 on Base, EIP-7951 on Ethereum since Fusaka. Where the precompile is missing, the contract falls back to OpenZeppelin's Solidity P-256 implementation.

The page's leaf is `keccak256(digest)`. Inner nodes hash the sorted pair, as OpenZeppelin `MerkleProof` does. An odd node at the end of a layer moves up unchanged.

Other calls:
- `attestPage(...)` runs the same checks and leaves a public `PageVerified` event.
- `recordSession(sessionKey, deviceId, head, fromSeq, toSeq, humanBps, ownerBps, pass)` writes once per exam. `sessionKey = keccak256(session_id)`.
- **Revocation does not erase the past.** A page sealed before its band was revoked stays valid; roots sealed after the revocation fail.

## Deploy

```bash
cd packages/contracts && npm install && forge test        # 21 tests
npm run deploy:local                                      # anvil (npm run chain)
npm run deploy:base-sepolia                               # needs Base Sepolia ETH on DEPLOYER_KEY
npm run deploy:sepolia                                    # same contracts on Ethereum Sepolia
```

- **Keys** come from the repo-root `.env`, which is never committed:
  - `DEPLOYER_KEY` deploys the contracts and becomes the manufacturer;
  - `PUBLISHER_KEY` is optional and defaults to the deployer.
- **Deployments** are written to `packages/contracts/deployments/<network>.json`.
- **Anchoring** goes to the chains listed in `NETWORKS`, for example `NETWORKS=base-sepolia,sepolia`.
- **ABI and bytecode** are in `artifacts/`, so the verifier works without Foundry installed. After changing the contracts, run `npm run build` in `packages/contracts`.

**Gas.**
- `publishRoot` costs about 100k gas once every 30 s, whatever the number of pages.
- `recordSession` costs about 100k gas once per exam.
- `checkPage` is a view call, so it is free.

On Base Sepolia that is a fraction of a cent per hour of exam.

## Status

| Chain | Status |
|---|---|
| Local (anvil, Osaka: P-256 precompile on) | ✅ Deployed and used live: anchors, session records and `checkPage` from the browser all return Ok |
| Base Sepolia (84532) | ⏳ Ready. The deployer wallet `0x5Dbc7FBc57776898eC1ddCEcCB530633c09cD537` needs ~0.01 test ETH, then run `npm run deploy:base-sepolia` |
| Ethereum Sepolia (11155111) | ⏳ Same wallet, same command (`deploy:sepolia`) |
