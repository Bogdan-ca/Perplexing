# Verifier, exam demo and the band protocol (hackathon build, 5 Dec 2026)

This is what runs today, and what the Tauri app (Bogdan) has to speak. The design behind it is in `SOFTWARE.md`. The chain part is in `CHAIN.md`.

## 1. What runs where

```
 laptop ────────────────────────────────────────────────────────────────────────────────────────
  hub/Core2 ──USB──►  band app (Tauri, Bogdan)          browser: exam page + MYOSIG SDK
                       · OS input hooks + "injected" flag   · sees its own clicks/keys/moves
                       · judge (Cristiana's model)          · streams them to the verifier
                       · signs 1 page / second (K_dev)
                              │ WebSocket (JSON)                    │ WebSocket (JSON)
                              ▼                                     ▼
                    ┌─────────────────── verifier (Node, packages/verifier) ───────────────────┐
                    │ checks every page · cross-checks page events vs band events · verdict     │
                    │ Merkle root every 30 s ──► AttestationRegistry · exam result ──► chain    │
                    └───────────────────────────────────────────────────────────────────────────┘
                              ▲ API key                             ▲ watch token
                    exam backend (packages/exam)  ◄────────  teacher panel (browser)
```

| Package | What | Run |
|---|---|---|
| `packages/schema` | PageCore / InputEvent formats, signatures, Merkle, the cross-check. Plain JS, used by the server **and** the browser | `node --test packages/schema/test.mjs` |
| `packages/contracts` | `DeviceRegistry`, `AttestationRegistry` (Solidity, Foundry) | `cd packages/contracts && npm i && forge test` |
| `packages/verifier` | The verifier (Hono + ws + SQLite + viem) | `npm run verifier` |
| `packages/exam` | Demo exam: student page, teacher panel, a tiny backend | `npm run exam` |
| `packages/sdk` | Browser SDK: event capture, linking, independent re-check, on-chain check | served by the exam |
| `packages/relay` | **Reference band app in Python** (Windows hooks, sim or hub judge, signing). The Tauri app replaces it | `python packages/relay/myosig_relay.py run` |

## 2. Run the demo (local chain)

Needs Node 24, Python 3.11+, and Foundry for the local chain (`anvil`).

```bash
npm install                      # repo root
npm run dev                      # anvil + deploy (if needed) + verifier :8787 + exam :5173
pip install cryptography websockets
python packages/relay/myosig_relay.py init       # band key in ~/.myosig/band.json
python packages/relay/myosig_relay.py register   # once: DB + DeviceRegistry on-chain
python packages/relay/myosig_relay.py run        # prints a 6-digit link code
```

Then open <http://localhost:5173> (student) and <http://localhost:5173/teacher.html> (teacher). Type the code on the first exam only: the account stays linked.

- **With the real band:** `run --judge hub --port COM7` reads frame v2 from the hub (or the Core2 pass-through) and applies simple rules: a piezo burst in [t − 250, t − 40] ms before a click or key, arm motion around a move. Cristiana's model replaces these rules.
- **Without hardware:** `--judge sim` (the default) treats every non-injected OS event as bound. It tests the pipeline only: a USB robot would pass. The pages say `SIM0` in their `model` field, so nobody can mistake them for real.
- **Strict mode:** `--block-injected` swallows injected input system-wide, so an AI's `SendInput` never reaches the exam.

Settings live in the repo-root `.env` (never committed): `NETWORKS`, `DEPLOYER_KEY`, `ADMIN_SECRET`, `EXAM_API_KEY`, `BATCH_SECONDS`.

## 3. What the verifier checks

**Every page** (in this order; the first failure rejects the page and raises an alert in the teacher panel):

| Check | Catches |
|---|---|
| The band is registered and active | Fake bands |
| ECDSA P-256 signature over the 192-byte PageCore, **low s** | Forged or edited pages |
| `seq` is new, and `prev` = sha256 of the previous page | Replayed pages, rewritten history |
| `nonce` was sent by the verifier in the last 15 s | Recordings played back later |
| sha256(event list) = `ev_hash`, and the counters match | An app that edits the list after the band signed it |

**Every input the exam page saw** is matched to the band-signed list (same type, within ±60 ms after the clock offset is estimated from the data):

| Status | Meaning | Who does this |
|---|---|---|
| `human` | The OS saw it, and the band bound it to a muscle burst or arm motion | A person |
| `no_muscle` | The OS saw it, but nothing moved on the arm | USB robot, the wiggle attack |
| `injected` | The OS saw it with the injected flag | `SendInput`, AutoHotkey, pyautogui, remote control |
| `site_only` | Only the page saw it | Browser automation (Playwright, an AI browser agent), a tampered app, no band |

**Verdict** (normal policy): pass if ≥ 80% of inputs are `human`, ≤ 2% are `injected` or `site_only`, and no page was rejected. Strict policy: ≥ 90% and 0. The verdict is a JWS (ES256) the site checks with `/.well-known/jwks.json`.

**Privacy.** The page sends only time and type (key *class*, never the key). The verifier drops any other field. Event lists stay in memory for 1 hour; the database keeps scores, counters and hashes only.

## 4. Protocol for the band app (what Tauri must implement)

All binary values travel as `0x…` hex strings inside JSON. Byte layouts: `packages/schema/README.md`. Test vectors: `packages/schema/vectors.json` (your encoder must reproduce `core` and `events_hex` from `fields` + `events`, byte for byte).

1. **Key.** Generate a P-256 key once. `device_id = keccak256(x ‖ y)` (32-byte big-endian coordinates).
2. **Register (once, manufacturer).** `POST /v1/admin/devices {x, y}` with header `x-admin-secret`. Registers the key in the DB and in `DeviceRegistry` on every configured chain.
3. **Log in.** `POST /v1/devices/:id/challenge` → `{challenge}`. Sign the UTF-8 string `MYOSIG/auth/v1:<challenge>` (ECDSA P-256 / SHA-256, low s, `r‖s` 64 bytes). `POST /v1/devices/:id/auth {challenge, sig}` → `{token}` (12 h).
4. **Connect.** WebSocket `/v1/devices/:id/app?token=…`. You receive:
   - `hello {last_seq, last_digest}`: continue the chain from here (seq = last_seq + 1, prev = last_digest);
   - `nonce {nonce}` every 5 s: put the latest one in each page;
   - `session_start {session_id}` / `session_end {session_id, pass}`: only for the UI;
   - `page_ack {ok, seq, digest}` or `page_ack {ok: false, error}`.
5. **Every second**, for the window [t0, t1) in ms:
   - take the OS events in the window; sum moves per 8 ms;
   - judge each one: `bound` (0/1) and `conf` (0–100);
   - encode each as a 24-byte InputEvent, concatenate, `ev_hash = sha256(...)`;
   - build the 192-byte PageCore (counters from the events, `human` 0–100, `model` 4 ASCII bytes);
   - sign it (ECDSA P-256 over SHA-256 of the 192 bytes, **normalize s to the low half**);
   - send `{"type":"page","core":"0x…","sig":"0x…","events":"0x…"}`;
   - on `page_ack ok`: `seq += 1`, `prev = digest`. Persist both.
   Pages are sent even when nothing happens (n_ev = 0): they prove the band is alive.
6. **Linking an exam account.** `POST /v1/link/code` with `Authorization: Bearer <token>` (or send `{"type":"link_code"}` on the socket) → a 6-digit code, valid 5 minutes. Show it; the student types it into the exam once.
7. **Clock sync (optional).** Send `{"type":"ping","t":<your ms>}`, get `{"type":"pong","t","server_time"}`.

Times: InputEvent `t` is in **µs**, PageCore `t0`/`t1` in **ms**, both band time; `utc_off` converts band ms to UTC ms (0 if the band clock is already UTC).

**Rust crates** that fit: `p256` (with `ecdsa`), `sha2`, `sha3` (`Keccak256`, not `Sha3_256`), `tokio-tungstenite`, `serde_json`, `hex`. Signing: `let sig: Signature = signing_key.sign(&core);` then normalize s (`sig.normalize_s()`), then `sig.to_bytes()` gives `r‖s`. OS hooks: `SetWindowsHookExW(WH_MOUSE_LL / WH_KEYBOARD_LL)`, injected = `flags & (LLMHF_INJECTED | LLMHF_LOWER_IL_INJECTED)` for the mouse and `flags & (LLKHF_INJECTED | LLKHF_LOWER_IL_INJECTED)` for keys. `packages/relay/myosig_relay.py` does all of this in ~350 lines of Python: read it as the reference.

## 5. API

| Caller | Endpoint | Auth |
|---|---|---|
| Manufacturer | `POST /v1/admin/devices {x, y, fw?}` | `x-admin-secret` |
| Band app | `POST /v1/devices/:id/challenge` · `POST /v1/devices/:id/auth` · `POST /v1/link/code` · `POST /v1/devices/:id/pages` (HTTP fallback) · `WS /v1/devices/:id/app` | device token |
| Exam backend | `POST /v1/sessions {user_ref, policy}` → `{session_id, client_token, watch_token, device_id}` · `GET /v1/sessions/:id` · `POST /v1/sessions/:id/finish` → `{token, pass, reasons, claims}` · `GET /v1/sessions/:id/evidence` | `x-api-key` |
| Exam page (SDK) | `WS /v1/sessions/:id/site?token=client_token` (sends `{type:'events', events:[{t, kind, btn?, key_class?}]}`) · `POST /v1/link {client_token, code}` | client token |
| Teacher panel | `WS /v1/sessions/:id/watch?token=watch_token` (receives `snapshot`, `state`, `items`, `page`, `anchor`, `flag`, `finished`) | watch token |
| Anyone | `GET /v1/pages/:device/:seq/proof` · `GET /v1/pages/:device/:seq/onchain` · `POST /v1/pages/:device/:seq/attest` · `GET /v1/chains` · `GET /v1/devices/:id` · `GET /.well-known/jwks.json` | none |

## 6. Tests

| Command | What it proves |
|---|---|
| `node --test packages/schema/test.mjs` | Formats round-trip; signatures; low s; Merkle; calldata identical to viem's; the cross-check |
| `forge test` (in `packages/contracts`) | 21 contract tests, including the **JS-made pages verified on-chain** |
| `python packages/relay/test_wire.py` | The Python encoder is byte-identical to the JS one |
| `node --test packages/verifier/test/e2e.test.ts` | The whole attack ladder against a real verifier and the local chain (below) |

The end-to-end test plays real-time sessions:
- **A human:** pass, the token verifies, the pages are anchored and `checkPage` returns Ok on-chain.
- **These fail:** an AI through the browser (`site_only`), an AI through `SendInput` (`injected`), the wiggle attack or a USB robot (`no_muscle`), a tampered app that hides two clicks, and no band at all.
- **These pages are refused:** replay, a stale nonce, a broken chain, a forged signature and an edited event list.

## 7. Honest limits of this build

- **The band key lives on the laptop**, in the relay or the Tauri app, because the Core2 only passes data through tonight. The laptop could therefore sign a fake page. In the product the watch holds the key and signs (`SOFTWARE.md`).
- `--judge sim` has no sensors. Only `--judge hub`, or the trained model, can catch a USB robot or the wiggle attack.
- OWNER (the muscle key) is not built. Pages carry `owner = 0`.
- Exam and teacher pages have no login. They are a local demo.
