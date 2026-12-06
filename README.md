# PERPLEX

HackItAll 2026, theme "Ești uman?" (Hackathon 2080).

PERPLEX is a forearm band that checks every mouse move, click and key press on a PC against the muscles of the person wearing it. An AI agent can drive a browser or inject input into the OS, but it has no forearm, so its input shows up with no matching muscle activity. A website, for example an online exam, gets a signed verdict at the end, and anyone can check the signed record on a public blockchain.

## What works today

| Part | State |
|---|---|
| Band hardware (4 piezos, FSR, pulse, IMU, Arduino hub, M5Stack Core2) | Designed, firmware written (hub sampling, Core2 pass-through, laptop reader). The first signal test is still open: `docs/HOW_IT_WORKS.md`, section 9 |
| Judge (which input had muscle activity behind it) | Simple rules in the reference relay (`--judge hub`). A trained model is meant to replace them |
| Band app | Python reference app (`packages/relay`). The Tauri app is being written by Bogdan |
| Verifier server | Running on Cloudflare: <https://myosig-verifier.bogdan-c-2206.workers.dev> |
| Demo exam and teacher panel | Running on Cloudflare: <https://myosig-exam.bogdan-c-2206.workers.dev> |
| Smart contracts | Tested (21 tests). Deployed on Base Sepolia, where the hosted verifier anchors every page, and on a local chain for offline demos |
| OWNER check (muscle key) | Not built |

The hosted verifier and exam work end to end, and the attack tests pass against them, including the on-chain check on Base Sepolia (`docs/CHAIN.md`).

## Paper and ML results

| What | Where |
|---|---|
| Paper, compiled PDF | `paper/perplex.pdf` |
| Paper, LaTeX source and figures | `paper/main.tex`, `paper/sections/`, `paper/figures/` |
| Recording protocol (12 segments per person) | `ml/DATASET_PROTOCOL.md` |
| ML code: recorder, features, training, report, live scorer | `ml/`, start with `ml/README.md` |
| Results on the 5 recorded people (P02-P06): firmware rule against the trained models, per person, and the threshold calibration | `ml/results.md` on branch `ml-experiments` (the copy on `main` is older) |
| Recordings | Not in the repository. Kept by the team; participants appear as codes only |

The numbers in the paper come from `ml/results.md` at commit `08fe774` on `ml-experiments`.

## Where to read

| File | Covers |
|---|---|
| `docs/ARCHITECTURE.md` | Start here. Every technology we use, where each step runs, what data exists, where it is stored and for how long |
| `docs/VERIFIER.md` | The verifier's checks, the API, and the protocol the band app must speak |
| `docs/CHAIN.md` | The two smart contracts, what goes on-chain, gas, deployment status |
| `packages/schema/README.md` | Byte layouts of a signed page and an input event |
| `docs/HOW_IT_WORKS.md` | The hardware: sensors, hub firmware, frame format, one click step by step |
| `docs/WIRING.md`, `docs/HARDWARE.md` | Pins, schematics, parts inventory |
| `docs/SCOPE.md` | What we decided to build and why |
| `docs/SOFTWARE.md` | The full product design, including parts not built yet |
| `docs/THEME.md` | The hackathon brief and judging criteria |
| `docs/Proof of humanity beyond CAPTCHA.md`, `docs/research_notes/` | Background research |
| `docs/archive/puls/` | Our first idea (a pulse ring), dropped on 5 Dec 2026 |

## Repository

| Folder | What |
|---|---|
| `packages/schema` | Shared formats: page and event encoding, signatures, Merkle trees, the input cross-check. Plain JS used by the server, the browser and the tests |
| `packages/server` | The verifier on Cloudflare Workers (the hosted one) |
| `packages/verifier` | The same verifier as a single Node process, for offline demos and the end-to-end tests |
| `packages/exam` | Demo exam site: student page, teacher panel, small backend |
| `packages/sdk` | Browser SDK the exam page uses |
| `packages/contracts` | Solidity contracts (Foundry) |
| `packages/relay` | Reference band app in Python, plus attack scripts |
| `packages/firmware` | Hub and Core2 firmware, serial reader |
| `scripts` | `dev.mjs` (local demo), `cf.mjs` (Cloudflare secrets) |

Local demo: `npm install`, then `npm run dev` (needs Node 24 and Foundry). Details in `docs/VERIFIER.md`, section 2.
