# Software specification (PERPLEX, working name)

> Companion to `SCOPE.md`. This is the design of the full product, made in the grilling session on 5 Dec 2026.
> **It is not a description of what runs today.** What is built and how it works: `ARCHITECTURE.md`, `VERIFIER.md`, `CHAIN.md`.

What the hackathon build does differently from this design:

| Design (this file) | Built |
|---|---|
| The band (ESP32) judges and signs | The band app on the laptop judges and signs; the Core2 only passes the sensor frames through |
| CBOR over BLE | JSON over WebSockets; the hub reaches the laptop over a USB cable |
| One Durable Object per session | Three kinds: one per band, one per exam, one for all chain writes |
| Supabase Realtime for the teacher panel | The exam's Durable Object pushes updates over a WebSocket |
| `@noble/curves` for P-256 | WebCrypto, built into Workers, Node and browsers |
| Tables and Redis keys in sections 3.4 and 3.5 | `packages/server/schema.sql`, and the `K` keys in `packages/server/src/store.ts` |
| API in section 5, contracts in section 6 | `VERIFIER.md` section 5, `CHAIN.md` |
| OWNER (muscle key), training mode, ML on the band, ZK | Not built |

## 0. Decisions in one table

| Topic | Decision |
|---|---|
| Who issues the verdict | **The band.** The model runs on the ESP32, and the band signs every 1 s page. The server only relays and checks; it cannot forge a HUMAN verdict. |
| Core claim | **Hybrid.** Clicks and keys: "the muscle vibrated BEFORE the input" (lead of ~100–140 ms, estimated; see `research_notes/MMG muscle sensing/`). Mouse and trackpad: "the hand motion MATCHES the cursor" (direction and speed from the IMU). Each input type gets its own confidence score. |
| Keyboard data | **Timing and key class only** (letter, digit, space, enter, backspace, modifier, other). No key codes ever leave the PC. |
| Raw sensor data | **Never leaves the band**, except in an explicit, consented **training mode** (encrypted, pseudonymous, deleted on request). The live signal graphs travel band → laptop app only. |
| Band users | **One owner plus a guest mode.** A guest can be HUMAN ✓, but is always OWNER ✗. |
| Chain | **Base Sepolia** for the live demo (a block every 200 ms since the Denim upgrade of 21 Oct 2026; native P-256 precompile, RIP-7212). The **same contracts are also deployed on Ethereum Sepolia** (P-256 precompile since Fusaka, EIP-7951; check it at deploy time) to show we are chain-agnostic. |
| What goes on-chain | A **Merkle root every ~1 min**, plus **on-demand verification**: anyone can submit one page with the band signature and a Merkle proof, and the contract checks it fully on-chain. |
| Device registry | **The manufacturer (us) registers** each band's public key. The owner can revoke with a signature from the band itself. |
| ZK (stretch goal) | "I own a genuine band", proved anonymously (Semaphore-style membership in the registry), so sites cannot link sessions. |
| Server | **TypeScript** (Hono) on **Cloudflare Workers**. **Durable Objects** hold the WebSockets and do the live matching. **Supabase Postgres** for what must last. **Upstash Redis** for nonces, pairing codes and the Merkle queue. |
| Site integration | A JS **SDK** plus a **signed verdict token** (JWS ES256) that the site verifies **locally**, with an optional on-chain check. |
| Who matches site events against band events | **Both.** The server matches live for the teacher panel. The SDK also receives the band-signed pages and event lists, so **the site can redo the match itself** at any time. The server is only a postman: it cannot forge anything, because the stamp belongs to the band. |
| Why blockchain (pitch) | **"Not even we can cheat."** (1) We cannot secretly mint fake bands (the registry is public and append-only). (2) We cannot rewrite results later (anchored roots). (3) Everything stays verifiable even if we disappear. The chain does **not** do the live matching. |
| Band ↔ app | **CBOR** messages over BLE GATT notifications. **NTP-style clock sync** every ~2 s (target ±5 ms). |
| Demo site | A **fake exam platform** with a live teacher panel. |
| Repo | **Monorepo** with a shared schema package. |

> Hardware correction: the ESP32-S3 "Digital Signature" peripheral is **RSA-only**. For P-256 we use **software ECDSA** (mbedTLS), with the key in **NVS under flash encryption + eFuse**. In the product version this moves to an ATECC608, or to an ESP32-C6/H2, which have an ECDSA peripheral.

---

## 1. Components

```
perplex/
├─ packages/schema/   CDDL + generated TS / Rust / C types, test vectors (one source of truth)
├─ firmware/          ESP32 (Arduino-ESP32 or ESP-IDF, C++): sensors, judge, fuzzy extractor, signing, BLE
├─ app/               Tauri (Rust core + TS UI): OS input hooks, BLE central, clock sync, relay, Mission Control
├─ server/            Cloudflare Worker (Hono) + Durable Objects + cron batcher; Supabase + Upstash
├─ sdk/               Browser SDK (TS): page events, WebSocket, pairing UI, local token/page verify
├─ demo-exam/         Fake exam platform (Vite + React) + its tiny backend that verifies tokens
├─ contracts/         Solidity + Foundry: DeviceRegistry, AttestationRegistry (+ ZK group, stretch)
├─ ml/                Python: training-mode data capture, features, training, int8 export to TFLite Micro
└─ paper/             LaTeX draft + figures generated from ml/
```

| Component | Main libraries |
|---|---|
| firmware | MPU6050 driver, ESP32 ADC (ADC1 pins only), NimBLE, mbedTLS (ECDSA P-256, SHA-256, HKDF), TFLite Micro, a small BCH codec, a CBOR encoder (tinycbor) |
| app | `windows` crate (SetWindowsHookEx WH_MOUSE_LL / WH_KEYBOARD_LL, Raw Input for the device type); macOS CGEventTap; Linux evdev; `btleplug`; `ciborium`; `tokio-tungstenite` |
| server | Hono, Durable Objects, `@supabase/supabase-js`, `@upstash/redis`, `viem`, `jose` (JWS), `cbor-x`, `@noble/curves` (P-256) |
| sdk | Pointer, Keyboard and Wheel events, `cbor-x`, `jose`, `@noble/curves` |
| contracts | Foundry; the P-256 precompile at `0x100`; OpenZeppelin MerkleProof |

---

## 2. Keys and identities

| Key | Where it lives | Created | Used for |
|---|---|---|---|
| `K_dev` (P-256) | Band NVS, flash-encrypted; never exported | First boot (manufacturing) | Signing every page; device auth to the server; revocation |
| `K_owner` (P-256) | **Only in band RAM while worn and unlocked.** Never stored. | Re-derived at every unlock from the muscle key | Co-signing pages, which is what "OWNER ✓" means |
| Fuzzy-extractor helper `P`, salt, commitment `H(R)` | Band NVS | Owner enrolment | Rebuilding `R` from a noisy gesture |
| `K_mfr` (secp256k1 wallet) | Our manufacturer wallet | Once | Registering devices on-chain |
| `K_relay` (secp256k1 wallet) | Worker secret | Once | Publishing Merkle roots (in the build, the same wallet as `K_mfr`) |
| `K_srv` (P-256, JWS ES256) | Worker secret, published as JWKS | Once | Signing verdict tokens |

`device_id = keccak256(pubX || pubY)` (bytes32).

### Muscle key (fuzzy extractor, code-offset construction)
1. **Enrol.** The owner performs their gesture 5 times. The band extracts a feature vector, binarises it to `b` (e.g. 255 bits), picks a random BCH codeword `c`, and stores `P = c ⊕ b`, a random `salt` and `H(R)`, where `R = HKDF(c, salt)`.
2. **Unlock.** A new gesture gives `b'`. Decode `P ⊕ b'` → `c` (succeeds if `b'` is within the code's error radius of `b`). Then `R = HKDF(c, salt)`, check it against `H(R)`, and set `K_owner = P256_from_seed(HKDF(R || device_secret, "owner"))`.
3. **While worn:** pulse and contact are monitored continuously, and a per-user anomaly score runs. **Removing the band, or the anomaly score crossing its threshold, wipes `K_owner` from RAM.**
4. **Guest:** no gesture or a failed decode means no `K_owner`, so pages are HUMAN-only.

Paper point: the owner key **does not exist at rest anywhere**. It exists only while the right muscles are attached to the band.

---

## 3. Data models

### 3.1 InputEvent (app → band over BLE; app → server in the session's event list)
| Field | Type | Notes |
|---|---|---|
| `id` | u32 | App sequence number |
| `t` | u64 µs | **Band time** (the app converts using the clock-sync offset) |
| `kind` | enum | `move, btn_down, btn_up, key_down, key_up, wheel` |
| `src` | enum | `mouse, touchpad, keyboard, unknown` (from Raw Input's device handle) |
| `btn` | u8? | left / right / middle |
| `dx, dy` | i16? | Moves are aggregated per 8 ms |
| `key_class` | enum? | `letter, digit, space, enter, backspace, modifier, other`. **No key codes.** |
| `injected` | bool | The OS flag (LLMHF_INJECTED / LLKHF_INJECTED; on macOS, the source PID) |

### 3.2 Page (signed by the band, one per ~1 s window)
Sent over the wire as CBOR. **What gets signed is a fixed 192-byte packed layout (`PageCore`)**, so the contract can parse it cheaply.

| Field | Type | Meaning |
|---|---|---|
| `ver` | u8 | Format version |
| `device_id` | bytes32 | |
| `seq` | u64 | Monotonic, persisted (anti-rollback) |
| `t0, t1` | u64 ms | Window, in band time |
| `utc_off` | i64 ms | Band → UTC offset (from server sync) |
| `nonce` | bytes16 | The latest server nonce (anti-replay; it must be ≤ 10 s old) |
| `prev` | bytes32 | `sha256(PageCore_{seq-1})`, i.e. the hash chain |
| `ev_hash` | bytes32 | `sha256` over the packed InputEvents judged in this window, in order |
| `n_ev`, `n_bound`, `n_inj` | u16 ×3 | Total events, events matched to muscle or motion, events with the injected flag |
| `by_kind` | 4 × (u16 n, u16 bound) | For move, click, key, wheel |
| `human` | u8 0–100 | The band's HUMAN score |
| `owner` | u8 0–100 | 0 if guest or locked |
| `live` | u8 bitflags | `pulse_ok, contact_ok, consistency_ok, unlocked` |
| `model` | bytes4 | Model or firmware hash prefix |

`digest = sha256(PageCore)`, `sig_dev = ECDSA_P256(K_dev, digest)`, and an optional `sig_owner = ECDSA_P256(K_owner, digest)`.

### 3.3 Verdict token (JWS ES256, signed by `K_srv`, given to the site)
As built (valid 1 hour; header `typ: myosig-verdict+jwt`):
```json
{
  "iss": "perplex", "aud": "<site_id>", "sub": "<hash of the site's user ref>", "sid": "<session_id>",
  "iat": 0, "exp": 0, "jti": "<uuid>", "policy": "normal|strict", "pass": true, "reasons": [],
  "device": { "id": "0x..", "status": "active" },
  "summary": { "n_ev": 0, "n_bound": 0, "n_inj": 0, "n_site_only": 0, "n_no_muscle": 0,
               "human_ratio": 0.0, "owner_ratio": 0.0, "groups": {},
               "unbound": [{ "t": 0, "kind": "click", "reason": "no_muscle|injected|no_match|no_band" }], "unbound_total": 0 },
  "pages": { "count": 0, "from_seq": 0, "to_seq": 0, "head": "0x<digest of last page>", "rejected": 0 },
  "anchors": [{ "batch_id": 0, "root": "0x..", "count": 0, "session_pages": { "from_seq": 0, "to_seq": 0, "count": 0 },
               "chains": [{ "network": "base-sepolia", "chain_id": 84532, "root_id": 0, "tx": "0x..", "status": "pending|sent|final|error" }] }],
  "session_anchor": { "key": "0x<keccak256(session_id)>", "chains": [] }
}
```
The site verifies it with our JWKS. For "don't trust us" mode, it fetches the pages and Merkle proofs and verifies the band signatures itself (`recheck(evidence, siteLog)` in the SDK, or one page at a time with `/v1/pages/:device/:seq/proof` and `checkPageOnChain`) or on-chain.

### 3.4 Postgres (Supabase)
The tables as built are in `packages/server/schema.sql`. This was the plan; the retention column is still a plan (nothing deletes rows yet).

| Table | Columns (main) | Retention |
|---|---|---|
| `devices` | `id` pk, `pub_x`, `pub_y`, `owner_pub_x/y` (nullable), `status`, `fw`, `reg_tx`, `created_at` | Lifetime |
| `sites` | `id`, `name`, `api_key_hash`, `default_policy`, `created_at` | Lifetime |
| `site_links` | `site_id`, `user_ref_hash`, `device_id`, `created_at` | Until unlinked |
| `sessions` | `id`, `site_id`, `device_id`, `policy`, `status`, `started_at`, `ended_at`, `summary` jsonb, `token_jti` | 1 year (exam audit) |
| `pages` | (`device_id`, `seq`) pk, `session_id`, `t0`, `t1`, `core` bytea, `sig_dev`, `sig_owner`, `human`, `owner`, `n_ev`, `n_bound`, `n_inj`, `batch_id`, `leaf_idx` | 1 year (scores and counters only, no biometrics) |
| `flags` | `session_id`, `t`, `kind`, `reason` | 1 year (what the teacher sees) |
| `batches` | `id`, `root`, `count`, `from_ts`, `to_ts`, `chain_id`, `tx`, `published_at` | Lifetime |
| `training.*` (separate schema) | `consents`, `recordings` (encrypted blobs in Supabase Storage, pseudonym) | Until deletion request |

**Event lists are not persisted.** Keystroke timing is a behavioural biometric. Event lists live only in the session's Durable Object memory and in Redis with a 1 h TTL.

### 3.5 Redis (Upstash)
The keys as built are the `K` object in `packages/server/src/store.ts` (prefix `m:`; what each holds and for how long: `ARCHITECTURE.md` section 5). This was the plan:

| Key | Value | TTL |
|---|---|---|
| `nonce:{session}` | The current 16-byte nonce + history | 30 s |
| `pair:{code}` | `device_id` | 5 min |
| `evlist:{session}:{device}:{seq}` | CBOR event list | 1 h |
| `merkle:queue` | List of `(device_id, seq, digest)` | Until batched |
| `rl:{key}` | Rate-limit counters | 1 min |

---

## 4. Flows

### 4.1 Manufacturing (once per band)
The band boots → generates `K_dev` → flash encryption is enabled → it prints its public key over USB → an admin script (`K_mfr`) calls `DeviceRegistry.register(device_id, x, y)` and inserts the device into `devices`.

### 4.2 Owner enrolment and daily unlock
In the app's enrolment wizard, the owner does the gesture 5 times → the band stores `P`, `salt`, `H(R)` → the app sends `owner_pub` to the server, signed by `K_dev`. For the daily unlock, see section 2.

### 4.3 Linking a site account (once)
In the exam site, the SDK shows "Enter the code from your PERPLEX app". The app gets a 6-digit code: `POST /v1/link/code`, authenticated by a `K_dev` challenge-response. The user types it into the site, and the SDK calls `POST /v1/link {client_token, code}`, which writes `site_links`. **No localhost, no extension, no browser prompt.**

### 4.4 Exam session (the main loop)
1. The exam backend calls `POST /v1/sessions` (API key) → gets `session_id` and `client_token`.
2. The page runs `Perplex.start(client_token)` → opens a WebSocket to the session's Durable Object and streams the page's own events (same `InputEvent` shape, timestamped with `performance.now()`).
3. The Durable Object tells the linked device's app (over the app's WebSocket): `session_start {session_id, nonce}`. After that it pushes a new nonce every 5 s.
4. **App:** hooks OS input → converts it to band time → sends it to the band. In **strict** mode it also drops events with the injected flag.
5. **Band:** samples sensors → judges each event → every ~1 s emits a signed Page → app → Durable Object, **together with that window's event list**.
6. **Durable Object checks**, per page:
   - `sig_dev` is valid and the device is active
   - `seq` is consecutive and `prev` matches the previous page
   - the nonce is fresh
   - `sha256(event list) == ev_hash`, so the app cannot change the list after the band signed it
   - **cross-check: every site-seen event has a matching event in the band-signed list** (the time offset is found by aligning the sequences; the build uses a tolerance of ±60 ms). An extra event seen only by the site is flagged `site_only`.
   - Then it writes `pages` and `flags`, pushes a live update to the site/teacher panel, and appends the digest to `merkle:queue`.
7. The exam backend calls `POST /v1/sessions/:id/finish` → gets the **verdict token**.
8. **Independent re-check (optional, for any site):** `GET /v1/sessions/:id/evidence` (API key) returns every page with its `sig_dev` and its event list. `sdk.recheck(evidence, siteEvents)` then redoes, locally, the hash, signature, chain and nonce checks and the cross-match. If the result differs from the server's, the site has caught us lying. Event lists are available only while the session's 1 h TTL lasts, so a site that wants this must fetch the evidence at the end of the session.

### 4.5 Anchoring and on-demand verification
- **A cron job every 1 min:** pop `merkle:queue` → build a keccak Merkle tree over `sha256(PageCore)` leaves → call `AttestationRegistry.publishRoot(root, count, from, to)` (`K_relay`) → write `batches`, `pages.batch_id` and `leaf_idx`.
- **Anyone can call:** `GET /v1/pages/{device}/{seq}/proof` → `{core, sig_dev, sig_owner, proof[], root_id}` → `AttestationRegistry.verifyPage(...)`, either on Basescan or with the demo's "verify on-chain" button.

### 4.6 The attack ladder (what each check catches)
| Attack | Caught by |
|---|---|
| A software AI agent (SendInput) | The `injected` flag (strict mode blocks it); the band finds no muscle or motion, so `n_bound` < `n_ev` |
| A hardware USB-HID robot (no injected flag) | The band finds no muscle or motion |
| A tampered app hides AI events from the band | The site's events have no match in the signed list → `site_only` |
| Replaying old pages | Nonce freshness, the `seq` / `prev` chain |
| The wiggle attack (human waves an arm while the AI drives) | The motion direction and speed don't match the cursor; there are no muscle bursts before the clicks |
| A different person wears the band | No `K_owner` (guest) → OWNER ✗; the anomaly score |
| A vibration motor on the sensor | The pulse must be present, and the sensors must agree with each other. **Residual risk, stated in the paper.** |
| Small AI nudges riding on real human motion | **Residual risk** within the tolerance window. Stated in the paper. |
| A human puppet relaying AI instructions | **Out of scope by design** |

---

## 5. APIs (server)

The API as built is in `VERIFIER.md` section 5. Login is a challenge and a signed answer under `/v1/devices/:id/`, and the token is an opaque random string, not a JWT. Messages are JSON, not CBOR; events travel inside `page`, and `evlist`, `clock`, `live` and `/owner` do not exist.

| Caller | Endpoint | Auth |
|---|---|---|
| Site backend | `POST /v1/sessions` · `POST /v1/sessions/:id/finish` · `GET /v1/sessions/:id` | API key |
| SDK (browser) | `WS /v1/sessions/:id/site` · `POST /v1/link` | `client_token` (short-lived) |
| App | `POST /v1/devices/auth` (sign a challenge with `K_dev`) → app JWT · `WS /v1/devices/:id/app` · `POST /v1/link/code` · `POST /v1/devices/:id/owner` | Device JWT |
| Public | `GET /v1/pages/:device/:seq/proof` · `GET /.well-known/jwks.json` · `GET /v1/devices/:id` | None |
| Admin | `POST /v1/admin/devices` | Admin secret |

**WebSocket messages (CBOR):**
- app → server: `page`, `evlist`, `clock`
- server → app: `session_start`, `nonce`, `session_end`
- site → server: `events`
- server → site: `live {t, kind, status, human, owner}`

---

## 6. Contracts (Solidity, Foundry)

As built, see `CHAIN.md`. The differences: `register` also takes a firmware tag; `revoke` is signed over `sha256("MYOSIG/revoke/v1" || id || chainid || registry address)`; there is also `revokeByManufacturer` and `recordSession`; `checkPage` returns a reason code (`verifyPage` only true or false), checks length and version first, and accepts a band that was revoked only after the root was published; P-256 goes through OpenZeppelin's `P256`, which falls back to Solidity without the precompile.

```solidity
interface IDeviceRegistry {
  function register(bytes32 id, bytes32 x, bytes32 y) external;               // onlyManufacturer
  function revoke(bytes32 id, bytes32 r, bytes32 s) external;                 // signed by K_dev over ("revoke", id, chainid)
  function device(bytes32 id) external view returns (bytes32 x, bytes32 y, uint8 status, address mfr, uint64 at);
}
interface IAttestationRegistry {
  function publishRoot(bytes32 root, uint32 count, uint64 fromTs, uint64 toTs) external returns (uint256 rootId); // onlyPublisher
  function verifyPage(bytes calldata core, bytes32 r, bytes32 s, bytes32[] calldata proof, uint256 rootId,
                      uint8 minHuman) external view returns (bool);
  function attestPage(/* same args */) external;   // the same checks + emits PageVerified (for the stage / Basescan)
}
```
`verifyPage` does these checks in order:
1. `rootId` exists
2. the Merkle inclusion of `keccak256(sha256(core))`
3. parses `device_id` and `human` from `core`
4. the device is active
5. P-256 verification via the precompile `0x100`
6. `human ≥ minHuman`

Stretch: a `HumanGroup` (Semaphore) whose members are the device commitments, so a user proves "a genuine band" without revealing which one.

---

## 7. On-band judge (ML)

| Input type | Rule / model | Bound if |
|---|---|---|
| Click / key | Onset detection on the 5–100 Hz MMG band (mic + IMU high-pass), TKEO + threshold, plus a small classifier | Onset in the window **[t−250, t−40] ms** before the event (to be tuned on our data) |
| Mouse move | Correlation between IMU-derived velocity and the cursor's (dx, dy) over a sliding 250 ms window | r ≥ threshold and the direction agrees (±30 ms alignment) |
| Trackpad | Same as move, plus MMG activity of the finger muscles. **Best effort**, lower confidence. | Reported separately |
| Live wearer | Pulse at 40–180 bpm with good signal quality; contact; cross-sensor consistency | Flags in `live` |
| Owner anomaly | A tiny one-class model (autoencoder) on gesture and typing features | Score → `owner` |

Budget: an int8 TFLite Micro model under ~50 KB and under 5 ms per window. **Fallback:** if the model doesn't fit or isn't ready, use rules (thresholds) on the band and keep the same Page format.

---

## 8. Mission Control and the teacher panel

The "Built" notes in brackets describe the hackathon build.

| View | Where | Data source |
|---|---|---|
| **Live signals** (MMG, IMU and pulse waveforms, with clicks and keys marked) | **Tauri app window, local only** | BLE stream from the band, demo mode. Never sent to the server. (Built: not yet.) |
| **Verdict per input** (green/red dots, big HUMAN / OWNER) | Teacher panel (web) + Tauri | Durable Object `live` messages. (Built: `items` and `state` messages, HUMAN only.) |
| **Signed journal** (pages chaining in, `seq`, hash, ✓ signature) | Teacher panel | Durable Object (the build does not use Supabase Realtime) |
| **Blockchain** (batches, Basescan links, "verify on-chain" button) | Teacher panel | `batches` table + viem. (Built: `SessionDO` `snapshot` and `anchor` messages; the button sends an `eth_call` from the browser.) |

---

## 9. Team split (3 people)

| Person | Owns |
|---|---|
| **A: firmware** | Sensors and sampling, clock sync, BLE GATT + CBOR, signing + NVS, fuzzy extractor, plugging the judge into the firmware |
| **B: ML + paper + chain** | Training-mode capture tool, features, thresholds and model, int8 export, experiments and figures, the paper; contracts + deployment (Foundry is quick) |
| **C: app + server + web** | Tauri hooks + BLE relay + Mission Control, the Worker / Durable Object / Supabase / Upstash, the SDK, the fake exam + teacher panel |

**Build order:**
1. `packages/schema` (PageCore + InputEvent + test vectors), so all three can work in parallel against fixtures.
2. A mock band (a Python/TS script that emits signed pages).
3. The real band.
4. Swap the rules for the trained model.
5. On-chain verification.
6. ZK, if time allows.
