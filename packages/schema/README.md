# PERPLEX wire formats (v1)

One source of truth for every implementation:
- JS: `perplex.js` and `match.js` (server and browser)
- Python: `packages/relay/perplex_wire.py`
- Solidity: `AttestationRegistry`
- Rust: the Tauri app (to do)

`vectors.json` holds a public **test** key, 5 chained pages with their events and signatures, and the Merkle root and proofs. Every encoder must reproduce `core` and `events_hex` from `fields` + `events` byte for byte. Regenerate it with `node packages/schema/gen_vectors.mjs`; it keeps the key, but the signatures change.

All integers are **big-endian**.

## PageCore: 192 bytes, signed by the band

| Offset | Size | Field | Notes |
|---|---|---|---|
| 0 | 1 | `ver` | 1 |
| 1 | 32 | `device_id` | keccak256(x ‖ y) |
| 33 | 8 | `seq` | u64, +1 per page, never reused |
| 41 | 8 | `t0` | u64 ms, band time, window start |
| 49 | 8 | `t1` | u64 ms, window end (1 s later) |
| 57 | 8 | `utc_off` | i64 ms, band time → UTC (0 if the band clock is UTC) |
| 65 | 16 | `nonce` | the latest nonce from the verifier |
| 81 | 32 | `prev` | sha256 of the previous PageCore (zeros for the first page) |
| 113 | 32 | `ev_hash` | sha256 of this window's InputEvents, concatenated in order |
| 145 | 2 | `n_ev` | events in the window |
| 147 | 2 | `n_bound` | events the band bound to muscle or motion |
| 149 | 2 | `n_inj` | events with the OS injected flag |
| 151 | 16 | `by_kind` | 4 × (u16 n, u16 bound), for move, click, key, wheel |
| 167 | 1 | `human` | 0–100, the band's HUMAN score |
| 168 | 1 | `owner` | 0–100 (0 = guest or locked) |
| 169 | 1 | `live` | bits: 1 pulse_ok, 2 contact_ok, 4 consistency_ok, 8 unlocked |
| 170 | 4 | `model` | ASCII, e.g. `SIM0`, `HUB0`, or a model hash prefix |
| 174 | 18 | reserved | zeros |

**Signature:**
- ECDSA P-256 over SHA-256 of the 192 bytes, sent as `r ‖ s` (64 bytes).
- `s` must be in the low half (s ≤ n/2). The contract refuses high `s`.
- `digest = sha256(core)` is also the hash-chain link (`prev`) and the input to the Merkle leaf.

## InputEvent: 24 bytes

| Offset | Size | Field | Values |
|---|---|---|---|
| 0 | 4 | `id` | u32, the app's counter |
| 4 | 8 | `t` | u64 **µs**, band time |
| 12 | 1 | `kind` | 0 move, 1 btn_down, 2 btn_up, 3 key_down, 4 key_up, 5 wheel |
| 13 | 1 | `src` | 0 unknown, 1 mouse, 2 touchpad, 3 keyboard |
| 14 | 1 | `btn` | 0 none, 1 left, 2 right, 3 middle, 4 x1, 5 x2 |
| 15 | 1 | `key_class` | 0 none, 1 letter, 2 digit, 3 space, 4 enter, 5 backspace, 6 modifier, 7 other. **Never a key code** |
| 16 | 2 | `dx` | i16 (moves summed per 8 ms; wheel delta for `wheel`) |
| 18 | 2 | `dy` | i16 |
| 20 | 1 | `injected` | 0/1, the OS flag |
| 21 | 1 | `bound` | 0/1, the judge's verdict |
| 22 | 1 | `conf` | 0–100 |
| 23 | 1 | reserved | 0 |

## Other rules

| What | Rule |
|---|---|
| Login message | UTF-8 `MYOSIG/auth/v1:<challenge hex with 0x>`, signed like a page |
| Revoke message | `"MYOSIG/revoke/v1" ‖ id ‖ chainid (u256) ‖ registry address (20 bytes)`, signed like a page (the contract checks its sha256) |
| Merkle | leaf = keccak256(digest); node = keccak256(min(a,b) ‖ max(a,b)); an odd last node moves up unchanged |
| Cross-check | `match.js`: offset = median of the nearest same-kind click/key pairs; clicks and keys matched 1:1 within ±60 ms; moves and wheel per 100 ms bin |
