# Verifier, exam demo and the band protocol

This file describes what the verifier checks, its API, and the protocol the band app (the Tauri app Bogdan is writing) has to speak. How the pieces fit together, which technology does what, and where every piece of data lives: `ARCHITECTURE.md`. The chain: `CHAIN.md`. The byte layouts: `packages/schema/README.md`.

## 1. What runs where

```
 laptop
   hub + Core2 --USB--> band app (Tauri; Python reference today)    browser: exam page + PERPLEX SDK
                         - OS input hooks + "injected" flag            - sees its own clicks, keys, moves
                         - judge: was there muscle activity?           - streams them to the verifier
                         - signs one page per second (K_dev)
                                 | WebSocket (JSON)                         | WebSocket (JSON)
                                 v                                          v
              +------------------------------ verifier ----------------------------------+
              | checks every page, matches page events against band events, verdict     |
              | Merkle root of all pages -> AttestationRegistry; exam result -> chain     |
              +---------------------------------------------------------------------------+
                                 ^ API key                                  ^ watch token
              exam backend (packages/exam)  <-----------------  teacher panel (browser)
```

There are two builds of the verifier. They speak the same API, and the end-to-end test can run against either one (`PERPLEX_URL`).

| Build | Where | Storage | Merkle root |
|---|---|---|---|
| `packages/server` (hosted) | Cloudflare Workers and Durable Objects | Supabase Postgres + Upstash Redis | every minute (cron) and at the end of each exam |
| `packages/verifier` (offline) | One Node process on the laptop | SQLite file + memory | every 30 s (`BATCH_SECONDS`) and at the end of each exam |

| Package | What | Run |
|---|---|---|
| `packages/schema` | PageCore and InputEvent formats, signatures, Merkle, the cross-check. Plain JS, used by both servers and the browser | `node --test packages/schema/test.mjs` |
| `packages/contracts` | `DeviceRegistry`, `AttestationRegistry` (Solidity, Foundry) | `cd packages/contracts && npm i && forge test` |
| `packages/server` | The hosted verifier | `npx wrangler deploy` (section 2b) |
| `packages/verifier` | The offline verifier, also the reference for the end-to-end tests | `npm run verifier` |
| `packages/exam` | Demo exam: student page, teacher panel, a small backend (`server.ts` for Node, `worker.ts` for Cloudflare) | `npm run exam` |
| `packages/sdk` | Browser SDK: event capture, linking, independent re-check, on-chain check | served by the exam |
| `packages/relay` | Reference band app in Python (Windows hooks, sim or hub judge, signing). The Tauri app replaces it | `python packages/relay/perplex_relay.py run` |

## 2. Run the demo locally

Needs Node 24, Python 3.11+, and Foundry for the local chain (`anvil`).

```bash
npm install                      # repo root
npm run dev                      # anvil + deploy (if needed) + verifier :8787 + exam :5173
pip install cryptography websockets
python packages/relay/perplex_relay.py init       # band key in ~/.myosig/band.json
python packages/relay/perplex_relay.py register   # once: DB + DeviceRegistry on-chain
python packages/relay/perplex_relay.py run        # prints a 6-digit link code
```

Then open <http://localhost:5173> (student) and <http://localhost:5173/teacher.html> (teacher). Type the code on the first exam only: the account stays linked.

- With the real band, `run --judge hub --port COM7` reads frame v2 from the hub (or the Core2 pass-through) and applies simple rules: a piezo burst in [t - 250, t - 40] ms before a click or key, arm motion around a move. A trained model is meant to replace these rules.
- Without hardware, `--judge sim` (the default) treats every non-injected OS event as bound. It tests the pipeline only, so a USB robot would pass. These pages carry `SIM0` in their `model` field so nobody mistakes them for real ones.
- In strict mode, `--block-injected` swallows injected input system-wide, so an AI's `SendInput` never reaches the exam.

To use the hosted verifier instead, add `--verifier https://myosig-verifier.bogdan-c-2206.workers.dev` to `register` (needs `ADMIN_SECRET` in `.env`) and to `run`, and open the hosted exam.

Settings live in the repo-root `.env`, which is never committed: `NETWORKS`, `DEPLOYER_KEY`, `ADMIN_SECRET`, `EXAM_API_KEY`, `BATCH_SECONDS`, and for Cloudflare `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN`.

## 2b. The hosted verifier

| What | URL |
|---|---|
| Verifier API and WebSockets (the band app connects here) | <https://myosig-verifier.bogdan-c-2206.workers.dev> |
| Demo exam (student) | <https://myosig-exam.bogdan-c-2206.workers.dev> |
| Teacher panel | <https://myosig-exam.bogdan-c-2206.workers.dev/teacher.html> |

Both Workers are on Bogdan's Cloudflare account (`account_id` in `packages/*/wrangler.toml`). What each part does is in `ARCHITECTURE.md`. To deploy:

```bash
# from the repo root
(cd packages/server && npx wrangler deploy)               # the verifier
npm run deploy -w packages/exam                           # the exam (builds dist/ first)
node scripts/cf.mjs secrets https://myosig-verifier.bogdan-c-2206.workers.dev   # pushes the secrets from .env
PERPLEX_URL=https://myosig-verifier.bogdan-c-2206.workers.dev node --test packages/verifier/test/e2e.test.ts
```

To run it locally: `node scripts/cf.mjs vars` writes the `.dev.vars` files, then `npx wrangler dev` in `packages/server` (port 8787), and `npm run dev -- --port 8788` in `packages/exam`. The hosted verifier anchors only to real chains that have a deployment file (`packages/contracts/deployments/*.json` other than `local.json`). `wrangler dev` can also use the local anvil chain.

## 2c. The demo pages

The student page shows one thing at a time: the name, the link code (first exam only), a large start button, then six short arithmetic questions, some typed and some clicked.

The start button works as the captcha. The page records the exact time of the press, the same way the SDK does, and waits for the verifier to judge that one input, about 3 s later. The button turns green if the band signed the press with muscle activity behind it. It turns red, and says why, if the band saw the press with no muscle activity, if Windows marked it as injected, or if only the browser saw it (an automated browser). With no band linked it says that nothing can prove the press. The student can always continue; the teacher sees the result.

The teacher panel shows, for the selected exam:
- the share of inputs with a muscle behind them, split into four outcomes (human, no muscle, generated by a program, no band), and the pass rule;
- a timeline with two lanes. The top lane has every input the PC received; the bottom lane has the matching muscle activity from the band's signed pages, joined by a line. An input with no muscle behind it gets a cross in the bottom lane. Thin grey segments show the seconds covered by signed pages;
- the inputs without a muscle, each with the reason;
- the band's signed pages, each with a button that checks it on-chain with `checkPage`, sent from the browser straight to the public RPC;
- the Merkle roots and the exam record on-chain, and the signed result;
- "Re-verifică independent", which downloads the evidence and redoes every check in the browser.

The verifier keeps the per-input detail in memory only while the exam runs. For a finished exam, the panel rebuilds it in the browser from the band's signed event lists and the page's own log, both kept for 1 hour. After that it shows the inputs without a muscle that the signed result lists (up to 100).

## 3. What the verifier checks

Every page, in this order. The first failure rejects the page, and if the band is in an exam, raises an alert in the teacher panel.

| Check | Catches |
|---|---|
| The band is registered and active | Fake bands |
| 192 bytes, known version, the band id inside matches the sender | Malformed pages |
| ECDSA P-256 signature over the 192-byte PageCore, with low `s` | Forged or edited pages |
| `seq` is new. If it is exactly the last one + 1, `prev` must be the sha256 of the previous page. A `seq` that skips ahead is accepted but flagged as a gap | Replayed pages, rewritten history, missing pages |
| `nonce` was sent by the verifier in the last 15 s | Recordings played back later |
| sha256(event list) equals `ev_hash`, and the counters match | An app that edits the list after the band signed it |
| `t0` is not after `t1`, and the window is at most 10 s | Nonsense time windows |

Every input the exam page saw is then matched against the band-signed list: same type, within 60 ms once the clock offset between page and band is estimated from the data. The verifier judges an input 3 s after the page saw it, so the band's page for that second has arrived (over Bluetooth a page arrives about 2.1 s after its second). It counts those 3 s on the page's clock: it tracks how far the page's timestamps run behind its own clock, so a PC whose clock is off is still judged correctly.

| Status | Meaning | Typical cause |
|---|---|---|
| `human` | The OS saw it, and the band bound it to a muscle burst or arm motion | A person |
| `no_muscle` | The OS saw it, but nothing moved on the arm | USB robot, the wiggle attack |
| `injected` | The OS saw it with the injected flag | `SendInput`, AutoHotkey, pyautogui, remote control |
| `site_only` | Only the page saw it | Browser automation (Playwright, an AI browser agent), a tampered app, no band |

The verdict under the normal policy is pass when at least 80% of inputs are `human`, at most 2% are `injected` or `site_only`, and no page was rejected. The strict policy needs 90% and 0%. If the exam fails, the token lists the reasons: `no_band_linked`, `no_signed_pages`, `no_input`, `low_human_ratio`, `unbound_input`, `rejected_pages`. The verdict is a JWS (ES256, valid 1 hour) that the site checks against `/.well-known/jwks.json`.

Privacy: the page sends only time and type for each input (a key class such as "letter", never the key itself), and the verifier drops any other field it receives. Event lists are kept for 1 hour (Redis on Cloudflare, memory in the Node build). The database keeps scores, counters and hashes. The full list is in `ARCHITECTURE.md`, section 5.

## 4. Protocol for the band app (what Tauri must implement)

All binary values travel as `0x...` hex strings inside JSON. Byte layouts: `packages/schema/README.md`. Test vectors: `packages/schema/vectors.json`. Your encoder must reproduce `core` and `events_hex` from `fields` and `events`, byte for byte.

1. Key. Generate a P-256 key once. `device_id = keccak256(x || y)`, with 32-byte big-endian coordinates.
2. Register, once, as the manufacturer: `POST /v1/admin/devices {x, y}` with the header `x-admin-secret`. This stores the key in the database and in `DeviceRegistry` on every configured chain.
3. Log in. `POST /v1/devices/:id/challenge` returns `{challenge}`. Sign the UTF-8 string `MYOSIG/auth/v1:<challenge>` (ECDSA P-256 over SHA-256, low `s`, `r || s` as 64 bytes). `POST /v1/devices/:id/auth {challenge, sig}` returns `{token}`, valid 12 hours.
4. Connect to the WebSocket `/v1/devices/:id/app?token=...`. You receive:
   - `hello {last_seq, last_digest}`: continue the chain from here (seq = last_seq + 1, prev = last_digest);
   - `nonce {nonce}` every 5 s: put the latest one in each page;
   - `session_start {session_id}` and `session_end {session_id, pass}`, for the UI only;
   - `page_ack {ok, seq, digest}`, or `page_ack {ok: false, error}`.
5. Every second, for the window [t0, t1) in ms:
   - take the OS events in the window and sum moves per 8 ms;
   - judge each one: `bound` (0 or 1) and `conf` (0 to 100);
   - encode each as a 24-byte InputEvent, concatenate them, and compute `ev_hash = sha256(...)`;
   - build the 192-byte PageCore (counters from the events, `human` 0 to 100, `model` as 4 ASCII bytes);
   - sign it (ECDSA P-256 over SHA-256 of the 192 bytes) and normalize `s` to the low half;
   - send `{"type":"page","core":"0x...","sig":"0x...","events":"0x..."}`;
   - on `page_ack ok`, set `seq += 1` and `prev = digest`, and persist both.

   Send pages even when nothing happens (n_ev = 0). They prove the band is alive.
6. Linking an exam account: `POST /v1/link/code` with `Authorization: Bearer <token>`, or send `{"type":"link_code"}` on the socket. You get a 6-digit code, valid 5 minutes. Show it; the student types it into the exam once.
7. Clock sync (optional): send `{"type":"ping","t":<your ms>}` and get `{"type":"pong","t","server_time"}`.

Times: InputEvent `t` is in microseconds and PageCore `t0`/`t1` in milliseconds, both in band time. `utc_off` converts band ms to UTC ms (0 if the band clock is already UTC).

Rust crates that fit: `p256` (with `ecdsa`), `sha2`, `sha3` (`Keccak256`, not `Sha3_256`), `tokio-tungstenite`, `serde_json`, `hex`. Signing: `let sig: Signature = signing_key.sign(&core);`, then `sig.normalize_s()`, then `sig.to_bytes()` gives `r || s`. OS hooks: `SetWindowsHookExW(WH_MOUSE_LL / WH_KEYBOARD_LL)`. A mouse event is injected when `flags & (LLMHF_INJECTED | LLMHF_LOWER_IL_INJECTED)` is set, and a key event when `flags & (LLKHF_INJECTED | LLKHF_LOWER_IL_INJECTED)` is set. `packages/relay/perplex_relay.py` (about 430 lines) with `perplex_wire.py` (encoding and signing) does all of this in Python; read them as the reference.

## 5. API

| Caller | Endpoint | Auth |
|---|---|---|
| Manufacturer | `POST /v1/admin/devices {x, y, fw?}` | `x-admin-secret` |
| Band app | `POST /v1/devices/:id/challenge`, `POST /v1/devices/:id/auth` | none (the signed challenge is the proof) |
| Band app | `POST /v1/link/code`, `POST /v1/devices/:id/pages` (HTTP fallback), `WS /v1/devices/:id/app` | device token |
| Exam backend | `POST /v1/sessions {user_ref, policy}` returns `{session_id, client_token, watch_token, device_id}`. `GET /v1/sessions/:id`. `POST /v1/sessions/:id/finish` returns `{token, pass, reasons, claims}`. `GET /v1/sessions/:id/evidence`. `POST /v1/pages/:device/:seq/attest` (spends gas from our wallet) | `x-api-key` |
| Exam page (SDK) | `WS /v1/sessions/:id/site?token=<client_token>` (sends `{type:'events', events:[{t, kind, btn?, key_class?}]}`), `POST /v1/link {client_token, code}` | client token |
| Teacher panel | `WS /v1/sessions/:id/watch?token=<watch_token>` (receives `snapshot`, `state`, `items`, `page`, `anchor`, `flag`, `linked`, `finished`) | watch token |
| Anyone | `GET /v1/pages/:device/:seq/proof`, `GET /v1/pages/:device/:seq/onchain`, `GET /v1/chains`, `GET /v1/devices/:id`, `GET /.well-known/jwks.json`, `GET /v1/health` | none |

## 6. Tests

| Command | What it proves |
|---|---|
| `node --test packages/schema/test.mjs` | Formats round-trip; signatures; low `s`; Merkle; calldata identical to viem's; the cross-check; site events reduced to our fields; pass rules |
| `forge test` (in `packages/contracts`) | 21 contract tests, including pages made in JS verified on-chain |
| `python packages/relay/test_wire.py` | The Python encoder is byte-identical to the JS one |
| `node --test packages/verifier/test/e2e.test.ts` | The whole attack ladder against a real verifier and the local chain. With `PERPLEX_URL=<url>` it runs against a deployed verifier instead (the test that reads the verifier's memory is then skipped) |

The end-to-end test plays real-time sessions:
- A human passes, the token verifies, the pages are anchored and `checkPage` returns Ok on-chain. A human whose PC clock is 3 s behind the verifier also passes.
- These fail: an AI through the browser (`site_only`), an AI through `SendInput` (`injected`), the wiggle attack or a USB robot (`no_muscle`), a tampered app that hides two clicks, and no band at all.
- These pages are refused: replay, a stale nonce, a broken chain, a forged signature, an edited event list.

## 7. Limits of this build

- The band key lives on the laptop, in the relay or the Tauri app, because the Core2 only passes data through for now. The laptop could therefore sign a fake page. In the product the watch holds the key and signs (`SOFTWARE.md`).
- `--judge sim` has no sensors. Only `--judge hub`, or a trained model, can catch a USB robot or the wiggle attack.
- OWNER (the muscle key) is not built. Pages carry `owner = 0`.
- The exam and teacher pages have no login. On the hosted demo, anyone with the URL can open the teacher panel and see the names typed into the exam, the grades and the verdicts. Use made-up names.
