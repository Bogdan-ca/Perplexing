# PERPLEX architecture

This file explains how the whole system fits together: every technology we use and why, where each step runs, how the parts connect, what data exists, where it is stored and for how long. It describes what is built and running, as of 5 Dec 2026. Things that are designed but not built are listed in section 10.

Details live in other files, and this one points to them instead of repeating them:
- the verifier's checks, API and band protocol: `VERIFIER.md`;
- contracts and chain: `CHAIN.md`;
- byte layouts: `packages/schema/README.md`;
- hardware: `HOW_IT_WORKS.md` and `WIRING.md`.

## 1. The whole system

```
 FOREARM                         WRIST                          LAPTOP
 piezo x4, FSR, pulse,           M5Stack Core2                  band app (Python relay today, Tauri later)
 flex, BMI270 IMU                (pass-through for now)           - reads the hub frames
   |                               |                              - hooks every OS mouse/key event
 Arduino Nano 33 BLE Sense  --UART 460800-->  --USB 921600-->     - judge: muscle activity before/around it?
 (hub: samples, no decisions)                                     - signs one page per second (K_dev)
                                                                    |
                                                                    | WSS + HTTPS, JSON, device token
                                                                    v
 CLOUDFLARE  +--------------------- myosig-verifier (Worker, Hono) ---------------------+
             |  DeviceDO (one per band)   SessionDO (one per exam)   AnchorDO (one)      |
             |  checks pages, nonces      live cross-check, verdict  Merkle + chain txs  |
             +-------+------------------------+------------------------+-----------------+
                     | HTTPS (REST)           | HTTPS (REST)           | JSON-RPC (viem)
                     v                        v                        v
              Supabase Postgres         Upstash Redis            Base Sepolia (and Sepolia)
              eu-west-1 (Ireland)       Frankfurt                DeviceRegistry, AttestationRegistry
                     ^                        ^                        ^
                     |                        |                        | eth_call checkPage (free)
             +-------+------- myosig-exam (Worker: static pages + /api) -------+          |
             |  student page, teacher panel, grades, keeps the verdict          |          |
             +------------------------------+-----------------------------------+          |
                                            | service binding (x-api-key)                  |
                                            v                                              |
                                     myosig-verifier                                       |
 BROWSER                                                                                   |
 exam page + PERPLEX SDK  --WSS (client token): time + type of every input------------> SessionDO
 teacher panel           --WSS (watch token): live verdicts <---------------------------- SessionDO
 teacher panel           --eth_call to a public RPC: "is this page on-chain?"-----------------+
```

There is also an offline build of the verifier (`packages/verifier`): the same API and checks in a single Node process, with SQLite instead of Supabase and Redis, and a local anvil chain. It is used for demos without internet and for the end-to-end tests. Everything below describes the hosted build unless it says otherwise.

## 2. Technologies, one by one

### On the body and the laptop

| Technology | What it is | What we use it for | Code |
|---|---|---|---|
| Piezo discs + LM358 amplifiers | A piezo makes a small voltage when it bends. Pressed on the skin, it picks up the vibration of a contracting muscle (mechanomyography, MMG) | Timing of clicks and key presses. The judge looks for a muscle burst 40 to 250 ms before the button event (a window still to be tuned on our recordings) | `docs/HOW_IT_WORKS.md` |
| FSR, pulse sensor, flex sensor, BMI270 IMU | Pressure, blood volume, finger bend, arm motion | Grip force, a live wearer, training ground truth, arm motion against cursor motion | same |
| Arduino Nano 33 BLE Sense Rev2 (the hub) | Microcontroller on the forearm | Samples 7 analog channels at 1 kHz and the IMU at 100 Hz, sends a 162-byte frame every 10 ms. Decides nothing | `packages/firmware/hub` |
| M5Stack Core2 (ESP32) | The watch | Today it powers the hub and forwards the frames to USB unchanged. In the product it judges and signs | `packages/firmware/core2_passthrough` |
| Band app | Program on the laptop | Hooks OS input (with the Windows "injected" flag), judges each event against the sensor data, signs pages, talks to the verifier. Today: the Python relay (`ctypes` hooks, `cryptography` for P-256, `websockets`). Later: the Tauri app (Rust) | `packages/relay` |

### Shared code

| Technology | What it is | What we use it for | Code |
|---|---|---|---|
| WebCrypto (`crypto.subtle`) | The crypto API built into browsers, Node and Cloudflare Workers | SHA-256, and checking the band's ECDSA P-256 signatures | `packages/schema/perplex.js` |
| `@noble/hashes` | Small hash library in plain JS | Keccak-256, which WebCrypto does not have (device ids, Merkle tree) | same |
| `@perplex/schema` | Our own package, plain JS with no build step | Page and event encoding, signatures, Merkle proofs, the cross-check, pass rules. The same file runs in the verifier, the browser and the tests, so they cannot disagree | `packages/schema` |

### The verifier and the exam site (Cloudflare)

| Technology | What it is | What we use it for | Code |
|---|---|---|---|
| Cloudflare Workers | JavaScript that runs on Cloudflare's servers, close to whoever calls it. No server of ours to keep running | Two Workers: `myosig-verifier` (the API) and `myosig-exam` (the demo exam) | `packages/server`, `packages/exam/worker.ts` |
| Hono | A small web framework for routing HTTP requests | The verifier's API routes and the exam's `/api` routes | `packages/server/src/index.ts` |
| Durable Objects | A Worker class with exactly one live instance per name, its own small storage, and the ability to hold WebSockets. An object runs on a single thread, but requests can interleave while one of them waits on the network, so our objects keep their own queues where order matters (page checks, chain transactions) | `DeviceDO` (one per band), `SessionDO` (one per exam), `AnchorDO` (a single one for all chain writes) | `packages/server/src/device.ts`, `session.ts`, `anchor.ts` |
| Cron Triggers | Cloudflare calls the Worker on a schedule | Every minute: Merkle batch and publish the root | `packages/server/wrangler.toml` |
| Workers Static Assets, service binding | Static files served by Cloudflare; a direct call from one Worker to another inside Cloudflare | The exam pages; the exam backend calling the verifier | `packages/exam/wrangler.toml` |
| Supabase | Hosted Postgres with a REST API in front of it | Everything that must last: bands, sessions, page hashes and counters, batches, anchors. Also the demo exam's own table | `packages/server/schema.sql` |
| `@supabase/supabase-js` | Client library for that REST API | All database reads and writes, with the project's secret key | `packages/server/src/store.ts` |
| Upstash Redis | Hosted Redis reached over HTTPS, so a Worker can use it without a database driver | Short-lived things with an expiry: login challenges, tokens, 6-digit codes, nonces, event lists (1 hour), and the queue of pages waiting for the next Merkle root | same |
| jose | JWT/JWS library | Signs the verdict token (ES256) and publishes the public key as a JWKS. The exam backend uses it to check the token | `packages/server/src/token.ts` |
| viem | TypeScript library for Ethereum | Sends the transactions (register a band, publish a root, record an exam) and makes view calls (`checkPage`) | `packages/server/src/chain.ts` |
| wrangler | Cloudflare's command-line tool | Deploy, local dev (`wrangler dev`), secrets | `scripts/cf.mjs` |

### The chain

| Technology | What it is | What we use it for | Code |
|---|---|---|---|
| Base Sepolia | Test network of Base, an Ethereum layer 2. Test ETH has no value | The public record: genuine bands and Merkle roots of signed pages. It has a P-256 signature precompile, so checking a band signature on-chain is cheap | `packages/contracts` |
| Solidity, Foundry (`forge`, `anvil`) | Contract language; test runner and local chain | `DeviceRegistry`, `AttestationRegistry`, 21 tests, the local chain for offline demos | same |
| OpenZeppelin Contracts 5.6 | Widely used library of contract building blocks | `P256` signature check and `MerkleProof` | same |

### Offline build only

| Technology | What we use it for |
|---|---|
| Node 24, `node:sqlite`, `ws` | The single-process verifier and the Node exam backend |

## 3. Where each step runs, for one exam

| Step | What happens | Runs on | Stored |
|---|---|---|---|
| 1. Register a band (once) | The manufacturer sends the band's public key. The verifier stores it and writes it to `DeviceRegistry` | Worker, then `AnchorDO` for the transaction | Supabase `devices`, `device_regs`; chain |
| 2. App logs in | The app signs a random challenge with the band key and gets a 12-hour token | Worker | Redis: challenge (60 s), token (12 h) |
| 3. App connects | WebSocket to the band's own `DeviceDO`. It sends a fresh nonce every 5 s | `DeviceDO` | DO memory; Redis nonce (30 s) |
| 4. Exam starts | The student types a name. The exam backend asks the verifier for a session and gets a client token (for the page) and a watch token (for the teacher) | exam Worker, then verifier Worker, then `SessionDO` | Supabase `sessions`, `exam_attempts`; Redis tokens (6 h, 24 h) |
| 5. Link the account (first exam only) | The app shows a 6-digit code, the student types it into the exam page, and the account stays linked to that band | app, browser, Worker | Redis code (5 min); Supabase `site_links` |
| 6. During the exam, browser side | The SDK sends the time and type of every input the page sees (never the key or the text) | browser, then `SessionDO` | `SessionDO` memory |
| 7. During the exam, band side | Every second the app sends a signed page with that second's input events. `DeviceDO` checks it (section 3 of `VERIFIER.md`), stores it, and passes the band's events to the exam's `SessionDO` | laptop, then `DeviceDO` | Supabase `pages`; Redis event list (1 h) and Merkle queue |
| 8. Live matching | Every 250 ms, `SessionDO` matches what the page saw against what the band signed (it waits until 3 s after the page saw the input, so the band's page for that second has arrived over Bluetooth; it measures how far the page's clock runs behind its own and adds that, so a PC with a wrong clock is judged correctly). It pushes each judged input to the teacher panel as soon as it is matched, and a summary every second | `SessionDO` | `SessionDO` memory; rejected pages and gaps in Supabase `flags` |
| 9. Every minute | The cron wakes `AnchorDO`, which takes up to 4,000 queued pages, builds a Merkle tree and publishes the root on every configured chain. It also retries band registrations and exam records that failed earlier | `AnchorDO` | Supabase `batches`, `anchors`; chain |
| 10. Exam ends | `SessionDO` does a last match, applies the pass rules, seals the exam's pages in a Merkle root, records the result on-chain, and signs the verdict token | `SessionDO`, `AnchorDO` | Supabase `sessions`, `session_anchors`; DO storage; chain |
| 11. The exam site checks the token | The exam backend fetches the verifier's public key and checks the token's signature itself before trusting it | exam Worker | Supabase `exam_attempts` |
| 12. Later, anyone | Gets a page's Merkle proof and asks the contract to check it. A site can also fetch the full evidence and redo every check itself (`recheck` in the SDK), but only right after the exam: each event list expires 1 hour after its page arrived, and the nonce list and per-input results live only in the exam's object memory | browser, public RPC | nothing new |

Who decides what, and who can check it:

| Decision | Made by | Can be checked by |
|---|---|---|
| Was there muscle activity behind this input? (`bound` per event) | The judge in the band app (on the watch in the product) | Nobody afterwards: the raw signal never leaves the laptop. This is why the band key matters |
| Is this page genuine and in order? | The verifier | Anyone, from the evidence or on-chain with `checkPage` |
| Did every input the page saw happen on the band? | The verifier | The site, by redoing the match from the evidence (same code, `match.js`) |
| Pass or fail | The verifier, with the policy the site chose | The site, from the claims in the token and the evidence |
| Has this record been changed since? | Nobody can change it | Anyone, against the Merkle root on-chain |

## 4. How the parts talk

| From | To | Transport | Proves who it is with |
|---|---|---|---|
| hub | Core2 | UART, 460,800 baud, 162-byte frames with CRC | nothing (same arm) |
| Core2 | laptop | USB serial, 921,600 baud | nothing (cable) |
| band app | verifier | HTTPS and a WebSocket (WSS), JSON | a signed challenge, then a device token |
| exam page | exam Worker | HTTPS, same site | nothing (demo) |
| exam Worker | verifier | service binding: a call inside Cloudflare, not over the internet | `x-api-key` (`EXAM_API_KEY`) |
| exam page (SDK) | verifier | WSS, plus HTTPS for linking | client token |
| teacher panel | verifier | WSS; HTTPS for `/proof` | watch token; none for `/proof` |
| Worker | Durable Objects, and DO to DO | Durable Object RPC (method calls inside Cloudflare). WebSocket upgrades are handed over with `stub.fetch()` | internal |
| verifier, exam Worker | Supabase | HTTPS, Supabase REST API | the secret key |
| verifier, exam Worker | Upstash | HTTPS, Upstash REST API | the REST token |
| `AnchorDO` | chain | JSON-RPC over HTTPS | transactions signed with `CHAIN_KEY` |
| browser | chain | JSON-RPC `eth_call` to a public RPC | nothing (read-only) |

## 5. Data: what exists, where it goes, how long it stays

Three rules from `SCOPE.md` shape this table: raw body signals do not leave the band and laptop, no key codes are stored anywhere, and nothing personal goes on-chain.

| Data | Made by | Goes to | Stored in | Kept for | Who can read it |
|---|---|---|---|---|---|
| Raw sensor samples (piezo, FSR, pulse, flex, IMU) | hub | Core2, then the band app over USB | band app memory (the relay keeps the last 6 s) | seconds | the laptop only |
| Which key was pressed | the OS | band app hook | nowhere: the hook reduces it to a key class (letter, digit, space, enter, backspace, modifier, other) on the spot | not kept | the laptop only |
| Band input events (time in µs, type, button, key class, mouse movement summed per 8 ms, injected flag, bound, confidence) | band app | verifier | Redis `m:ev:<band>:<seq>`; `SessionDO` memory during the exam | 1 hour | the verifier; the site through `/evidence` |
| Page events (time, type, button, key class; no key, text or cursor position) | SDK in the exam page | verifier | `SessionDO` memory. The demo exam also keeps its own copy in Redis `exam:log:<id>` | the exam; 1 hour for the copy | the verifier; the exam site |
| Signed page (192 bytes: band id, seq, time window, nonce, hashes, counters per second, HUMAN score) + signature | band app | verifier | Supabase `pages` | no automatic deletion yet | the verifier; anyone who knows the band id, through `/proof` (see the note below) |
| Page digest | verifier | Merkle tree, root on-chain | Supabase `pages`; chain (root only) | chain: permanent | anyone |
| Band public key, status, firmware tag | manufacturer | verifier, chain | Supabase `devices`; `DeviceRegistry` | permanent | anyone |
| Name typed into the exam | student | exam backend | Supabase `exam_attempts` (the demo site's own table, in clear) | no automatic deletion yet | the exam site; the teacher panel, which has no login |
| Student reference sent to the verifier | exam backend | verifier | as `sha256("exam-demo:" + lowercased name)` in `sessions` and `site_links` | no automatic deletion yet | the verifier. The hash is not salted, so anyone who guesses the name can match it |
| Answers and grade | student, exam backend | | Supabase `exam_attempts` | no automatic deletion yet | the exam site |
| Session result (counts, ratios, reasons, up to 100 unbound inputs with their time and type) and the verdict token | `SessionDO` | exam site | Supabase `sessions`, `exam_attempts`; `SessionDO` storage | no automatic deletion yet | the verifier; the exam site |
| Flags (rejected page, missing pages, band moved to another exam) | `DeviceDO`, `SessionDO` | teacher panel | Supabase `flags` | no automatic deletion yet | the verifier; the teacher |
| Exam result on-chain (session hash, band id, first and last page, HUMAN and OWNER ratios, pass) | `AnchorDO` | chain | `AttestationRegistry` | permanent | anyone. No name, only `keccak256(session id)` |
| Batches and anchors (root, count, time range, tx hash, status) | `AnchorDO` | | Supabase `batches`, `anchors`, `session_anchors` | no automatic deletion yet | the verifier; anyone through `/proof` |
| Login challenge, device token, client and watch tokens, link code, nonce | verifier | | Redis `m:ch:`, `m:at:`, `m:ct:` (both tokens), `m:lc:`, `m:n:` | 60 s, 12 h, 6 h and 24 h, 5 min, 30 s | the verifier |
| Merkle queue entry (band, seq, digest, time window, session) | `DeviceDO` | `AnchorDO` | Redis list `m:mq` | until the next batch (about a minute) | the verifier |
| Error messages | verifier | | Cloudflare Workers Logs | see section 8 | the Cloudflare account |

Two things in this table are weaker than they should be, and are listed in section 10:
- Pages are public on purpose, so anyone can verify them. But a page also says how many inputs the wearer made in that second, so someone who knows a band id can read when that person was at the computer and how busy they were.
- The band id appears in every verdict token and in the on-chain exam record, so two sites can tell they saw the same band. The planned fix is the ZK proof in section 10.

Where the stored data physically sits: Supabase in AWS `eu-west-1` (Ireland), Upstash in Frankfurt, Durable Object storage in the Cloudflare data center that holds the object (section 8), the chain on every node of the network.

## 6. Keys and secrets

| Key | Type | Lives in | Used for |
|---|---|---|---|
| `K_dev`, the band key | ECDSA P-256 private key | Today a file on the laptop (`~/.myosig/band.json`, made by `perplex_relay.py init`). In the product, inside the watch | Signing pages and logging in |
| `K_srv`, the verdict key | ECDSA P-256 (ES256) private key | Cloudflare secret `SIGNER_JWK`; local copy in `.data/k_srv.cf.jwk.json`, made by `scripts/cf.mjs`. Public half at `/.well-known/jwks.json` | Signing verdict tokens |
| Chain wallet `0x5Dbc7FBc57776898eC1ddCEcCB530633c09cD537` | secp256k1 private key | `.env` (`DEPLOYER_KEY`) and Cloudflare secret `CHAIN_KEY` | Deploying contracts, registering bands, publishing roots |
| `ADMIN_SECRET` | random string | `.env`, Cloudflare secret | Registering bands |
| `EXAM_API_KEY` | random string | `.env`, Cloudflare secrets of both Workers | The exam site talking to the verifier |
| `SUPABASE_SECRET_KEY` | Supabase secret API key (`sb_secret_...`) | `.env`, Cloudflare secrets | Database access. It bypasses row level security. Supabase refuses it when it comes from a browser |
| `UPSTASH_REDIS_REST_TOKEN` | Upstash REST token | `.env`, Cloudflare secrets | Redis access |
| Cloudflare login | OAuth session of `wrangler` | the machine that deploys | Deploying to Bogdan's account |

`.env`, `.dev.vars` and `.data/` are in `.gitignore`. `node scripts/cf.mjs secrets <url>` copies the values from `.env` to Cloudflare without printing them. Once set, a Cloudflare secret cannot be read back, only replaced.

## 7. What has to be trusted

| Who | Could cheat by | What stops it |
|---|---|---|
| The laptop (band app) | Signing pages for input that had no muscle behind it, because it holds `K_dev` today | Nothing in this build. In the product the watch holds the key and runs the judge, and the laptop only relays |
| The verifier (us) | Lying about the match or the verdict | The site can redo the match from the evidence and check every signature. It cannot forge a band signature |
| The verifier (us) | Rewriting history after the fact | Roots on-chain: a changed page no longer matches its root |
| The manufacturer (us) | Registering fake bands | The registry is public; every band ever added is visible |
| Cloudflare, Supabase, Upstash | Reading or changing what they host | They host it, so they can read it. A changed page fails its signature and its Merkle proof |
| The exam site | Showing a pass that never happened | It cannot sign a token; anyone can check the token against our public key |

## 8. Limits and costs

Limits are from the vendors' own pages, checked on 5 Dec 2026 (links below). Our usage is computed from the code; the database row size is an estimate. We have not checked which Cloudflare plan Bogdan's account is on, so both plans are listed.

What one band costs while its app is connected (from `device.ts`): a page every second means 2 Redis commands (event list, Merkle queue) and 2 database requests (insert the page, update the band). A nonce every 5 s adds 1 Redis command. During an exam, every page and nonce is also one call from `DeviceDO` to `SessionDO`. When nothing is connected, the cron still costs 1 Redis command and 2 database requests a minute.

| Service and plan | Limit | What we use | What it means |
|---|---|---|---|
| Upstash Redis, Free | 500,000 commands a month, 250 MB, 1 database | about 190,000 commands per day per connected band, plus 43,200 a month for the cron | About 57 hours of one connected band per month. Then every command fails with `ERR max requests limit exceeded`, and the verifier stops accepting pages. Pay as you go is $0.20 per 100,000 commands, about $0.38 a day per band |
| Supabase, Free | 500 MB database, 5 GB egress, 2 active projects, paused after 1 week without activity | about 1 KB per page row with its indexes (estimate), so about 3.6 MB per band-hour | About 140 band-hours before the database is full. The cron queries the database every minute, which should count as activity and keep the project from pausing |
| Cloudflare Workers, Free | 100,000 requests a day, 10 ms CPU per request and per cron run, 50 subrequests | a few requests per exam; WebSocket messages through a Worker are not billed as requests | Fine for the demo |
| Durable Objects, Free | 100,000 requests a day, 13,000 GB-s of duration a day, 5 GB storage | Our objects use `ws.accept()` and timers, not the hibernation API, so an object is billed for the whole time a socket is open: 0.125 GB x 3,600 s = 450 GB-s per hour. Incoming WebSocket messages count 20 to 1 as requests, and every call between objects counts as one | About 28 hours of open sockets a day, counting each band and each exam separately. Requests: up to about 6,000 per exam-hour (pages, nonces, and the page's event batches every 150 ms), so about 16 exam-hours a day |
| Durable Objects, CPU | 30 s per request or message on Paid. Whether the Free plan's 10 ms also applies to Durable Objects is not clear in Cloudflare's docs | Page checks use native WebCrypto and are light. A Merkle batch hashes every page in JS | If the Free limit is 10 ms, large batches (thousands of pages) are what would hit it first |
| Workers Paid | $5 a month: 10 million requests and 400,000 GB-s of Durable Object duration included | | Removes every Cloudflare limit above for a project of this size |
| Workers Logs, Free | 0.5 GB a day, kept 7 days | request logs and our error messages | Logs stop until midnight UTC if the cap is hit |
| Base Sepolia public RPC | free, rate limited, "not suitable for production apps" (Base docs) | one root a minute, view calls from browsers | Requests from Cloudflare to it fail now and then: the verifier retries each call, and every minute retries the band registrations and exam records that still failed. Set `BASE_SEPOLIA_RPC` to a provider URL (Alchemy, QuickNode) beyond the demo. Blocks come every 200 ms since 21 Oct 2026 |

The cheapest fixes if we outgrow the free plans: move the WebSockets to the hibernation API (no duration billed while idle), keep event lists in the band's Durable Object instead of Redis, store pages only while an exam is running, and delete old rows.

Placement: a Durable Object is created in a Cloudflare data center near the first request that used its name, and it stays there. For a band in Bucharest that is a European data center. The `AnchorDO` was first called from the cron, so its location is wherever that cron ran. Cloudflare also offers location hints and an `eu` jurisdiction that pins objects inside the EU; we do not use them yet.

Sources: [Workers limits](https://developers.cloudflare.com/workers/platform/limits/), [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/), [Durable Objects pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/), [Durable Objects limits](https://developers.cloudflare.com/durable-objects/platform/limits/), [Durable Objects data location](https://developers.cloudflare.com/durable-objects/reference/data-location/), [Observability pricing](https://developers.cloudflare.com/observability/pricing/), [Supabase pricing](https://supabase.com/pricing), [Supabase API keys](https://supabase.com/docs/guides/api/api-keys), [Upstash pricing](https://upstash.com/pricing/redis), [Base network info](https://docs.base.org/get-started/connect-to-base), [Base 200 ms blocks](https://docs.base.org/upgrades/denim/200ms-blocks).

## 9. State of the deployment

| Piece | State |
|---|---|
| `myosig-verifier` | Deployed at <https://myosig-verifier.bogdan-c-2206.workers.dev>. The end-to-end tests pass against it (9 of 9; the test that reads the verifier's memory is skipped remotely) |
| `myosig-exam` | Deployed at <https://myosig-exam.bogdan-c-2206.workers.dev>. An exam starts and finishes through it, and the verdict token verifies |
| Supabase project `myosig` | Created; tables and functions from `schema.sql` applied |
| Upstash database `myosig` | Created |
| Secrets | Pushed to both Workers on 5 Dec 2026 with `node scripts/cf.mjs secrets https://myosig-verifier.bogdan-c-2206.workers.dev`. Run it again after changing `.env` or deploying to a new chain. The verdict key's local copy is `.data/k_srv.cf.jwk.json`; if it is lost, the next run makes a new key and older tokens no longer verify |
| Chain | Base Sepolia since 5 Dec 2026: `DeviceRegistry` `0x607b83b16997a481f01fbbedc8254e7e0e7bd6d4`, `AttestationRegistry` `0x0100122fca7322671ee3913e9fc4ee4aa50e2ce3` (`CHAIN.md`). Pages, roots and exam records arrive there, and `checkPage` on a band's page returns Ok |

Useful places when something goes wrong: `npx wrangler tail myosig-verifier` streams the Worker's logs live; the Supabase table editor shows the rows; the Upstash data browser shows the keys.

## 10. Designed but not built

From `SOFTWARE.md` and `SCOPE.md`:
- The watch judging and signing (the key leaves the laptop).
- OWNER: the muscle key (fuzzy extractor) that proves who is wearing the band. Pages carry `owner = 0`.
- A trained judge model in place of the simple rules.
- BLE between watch and laptop, and CBOR instead of JSON.
- Automatic deletion of old rows (`SOFTWARE.md` plans 1 year for sessions and pages).
- A login for the teacher panel, and more than one site (today the only site is the demo exam, set in `packages/server/src/config.ts`).
- Keeping the exam's nonce list and per-input results in Durable Object storage. Today they live in memory, so a restart of the object during an exam would lose them.
- The ZK proof of "I own a genuine band", so sites cannot link sessions through the band id.
- Limiting `/proof` to the sites that ran a session with that band, so page counters are not public.
