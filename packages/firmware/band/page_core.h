// Perplex PageCore v1 on the band: the verifier's page format (packages/schema/README.md), built and signed
// here so the signing key never leaves the band. Plain C++17, no Arduino: tools/page_host.cpp checks it
// against packages/schema/vectors.json byte for byte.
//
//   InputEvent 24 B big-endian: id u32 | t u64 µs | kind | src | btn | key_class | dx i16 | dy i16 |
//                               injected | bound | conf | 0
//   PageCore  192 B big-endian: ver | device_id 32 | seq u64 | t0 u64 ms | t1 u64 ms | utc_off i64 |
//                               nonce 16 | prev 32 | ev_hash 32 | n_ev | n_bound | n_inj | 4 x (n, bound) |
//                               human | owner | live | model 4 | 18 zero bytes
//   device_id = keccak256(x || y); signature = ECDSA P-256 over SHA-256(core), r || s with s <= n/2.
#pragma once
#include <stdint.h>
#include <string.h>

namespace mp {

constexpr int CORE_LEN = 192, EVENT_LEN = 24;
enum Kind : uint8_t { MOVE = 0, BTN_DOWN = 1, BTN_UP = 2, KEY_DOWN = 3, KEY_UP = 4, WHEEL = 5 };
enum Live : uint8_t { PULSE_OK = 1, CONTACT_OK = 2, CONSISTENCY_OK = 4, UNLOCKED = 8 };

struct InEv {
  uint32_t id = 0;
  uint64_t t = 0;      // band µs
  uint8_t kind = 0, src = 0, btn = 0, key_class = 0;
  int16_t dx = 0, dy = 0;
  uint8_t injected = 0, bound = 0, conf = 0;
};

inline int group(uint8_t kind) { return kind == MOVE ? 0 : kind <= BTN_UP ? 1 : kind <= KEY_UP ? 2 : 3; }

inline void be16(uint8_t* p, uint16_t v) { p[0] = v >> 8; p[1] = v; }
inline void be32(uint8_t* p, uint32_t v) { for (int i = 0; i < 4; i++) p[i] = v >> (24 - 8 * i); }
inline void be64(uint8_t* p, uint64_t v) { for (int i = 0; i < 8; i++) p[i] = v >> (56 - 8 * i); }

inline void encodeEvent(const InEv& e, uint8_t* o) {
  be32(o, e.id);
  be64(o + 4, e.t);
  o[12] = e.kind; o[13] = e.src; o[14] = e.btn; o[15] = e.key_class;
  be16(o + 16, (uint16_t)e.dx);
  be16(o + 18, (uint16_t)e.dy);
  o[20] = e.injected ? 1 : 0; o[21] = e.bound ? 1 : 0; o[22] = e.conf > 100 ? 100 : e.conf; o[23] = 0;
}

struct Page {
  uint8_t device_id[32];
  uint64_t seq = 0, t0 = 0, t1 = 0;
  int64_t utc_off = 0;
  uint8_t nonce[16], prev[32], ev_hash[32];
  uint16_t n_ev = 0, n_bound = 0, n_inj = 0, by_n[4] = {0}, by_bound[4] = {0};
  uint8_t human = 0, owner = 0, live = 0;
  char model[4] = {'M', 'Y', 'J', '1'};
};

// counters and the human score from the events (same rule as perplex.js humanScore)
inline void count(Page& p, const InEv* ev, int n) {
  p.n_ev = (uint16_t)n; p.n_bound = p.n_inj = 0;
  for (int g = 0; g < 4; g++) p.by_n[g] = p.by_bound[g] = 0;
  for (int i = 0; i < n; i++) {
    int g = group(ev[i].kind);
    p.by_n[g]++;
    if (ev[i].bound) { p.n_bound++; p.by_bound[g]++; }
    if (ev[i].injected) p.n_inj++;
  }
  p.human = n ? (uint8_t)((200 * p.n_bound + n) / (2 * n)) : ((p.live & PULSE_OK) && (p.live & CONTACT_OK) ? 100 : 0);
}

inline void encodeCore(const Page& p, uint8_t* o) {
  memset(o, 0, CORE_LEN);
  o[0] = 1;
  memcpy(o + 1, p.device_id, 32);
  be64(o + 33, p.seq); be64(o + 41, p.t0); be64(o + 49, p.t1); be64(o + 57, (uint64_t)p.utc_off);
  memcpy(o + 65, p.nonce, 16); memcpy(o + 81, p.prev, 32); memcpy(o + 113, p.ev_hash, 32);
  be16(o + 145, p.n_ev); be16(o + 147, p.n_bound); be16(o + 149, p.n_inj);
  for (int g = 0; g < 4; g++) { be16(o + 151 + 4 * g, p.by_n[g]); be16(o + 153 + 4 * g, p.by_bound[g]); }
  o[167] = p.human; o[168] = p.owner; o[169] = p.live;
  memcpy(o + 170, p.model, 4);
}

// ---- keccak-256 (Ethereum's padding 0x01, not SHA3's 0x06) ---------------------------------------------
inline uint64_t rol(uint64_t v, int n) { return n ? (v << n) | (v >> (64 - n)) : v; }

inline void keccakF(uint64_t a[25]) {
  static const uint64_t RC[24] = {
      0x0000000000000001ULL, 0x0000000000008082ULL, 0x800000000000808AULL, 0x8000000080008000ULL,
      0x000000000000808BULL, 0x0000000080000001ULL, 0x8000000080008081ULL, 0x8000000000008009ULL,
      0x000000000000008AULL, 0x0000000000000088ULL, 0x0000000080008009ULL, 0x000000008000000AULL,
      0x000000008000808BULL, 0x800000000000008BULL, 0x8000000000008089ULL, 0x8000000000008003ULL,
      0x8000000000008002ULL, 0x8000000000000080ULL, 0x000000000000800AULL, 0x800000008000000AULL,
      0x8000000080008081ULL, 0x8000000000008080ULL, 0x0000000080000001ULL, 0x8000000080008008ULL};
  static const int ROT[5][5] = {{0, 36, 3, 41, 18}, {1, 44, 10, 45, 2}, {62, 6, 43, 15, 61},
                                {28, 55, 25, 21, 56}, {27, 20, 39, 8, 14}};  // ROT[x][y]
  for (int r = 0; r < 24; r++) {
    uint64_t c[5], d[5], b[25];
    for (int x = 0; x < 5; x++) c[x] = a[x] ^ a[x + 5] ^ a[x + 10] ^ a[x + 15] ^ a[x + 20];
    for (int x = 0; x < 5; x++) d[x] = c[(x + 4) % 5] ^ rol(c[(x + 1) % 5], 1);
    for (int i = 0; i < 25; i++) a[i] ^= d[i % 5];
    for (int x = 0; x < 5; x++)
      for (int y = 0; y < 5; y++) b[y + 5 * ((2 * x + 3 * y) % 5)] = rol(a[x + 5 * y], ROT[x][y]);
    for (int x = 0; x < 5; x++)
      for (int y = 0; y < 5; y++) a[x + 5 * y] = b[x + 5 * y] ^ (~b[(x + 1) % 5 + 5 * y] & b[(x + 2) % 5 + 5 * y]);
    a[0] ^= RC[r];
  }
}

inline void keccak256(const uint8_t* in, size_t n, uint8_t out[32]) {
  uint64_t a[25] = {0};
  const size_t R = 136;
  uint8_t blk[R];
  for (;;) {
    size_t m = n < R ? n : R;
    memset(blk, 0, R);
    memcpy(blk, in, m);
    if (m < R) { blk[m] ^= 0x01; blk[R - 1] ^= 0x80; }
    for (size_t i = 0; i < R / 8; i++) {
      uint64_t w = 0;
      for (int k = 7; k >= 0; k--) w = (w << 8) | blk[8 * i + k];
      a[i] ^= w;
    }
    keccakF(a);
    if (m < R) break;
    in += R; n -= R;
    if (n == 0) {  // exact multiple of the rate: one more block of pure padding
      memset(blk, 0, R); blk[0] = 0x01; blk[R - 1] |= 0x80;
      for (size_t i = 0; i < R / 8; i++) { uint64_t w = 0; for (int k = 7; k >= 0; k--) w = (w << 8) | blk[8 * i + k]; a[i] ^= w; }
      keccakF(a);
      break;
    }
  }
  for (int i = 0; i < 4; i++)
    for (int k = 0; k < 8; k++) out[8 * i + k] = (uint8_t)(a[i] >> (8 * k));
}

// ---- low s: the contract refuses s > n/2 -------------------------------------------------------------
inline void lowS(uint8_t sig[64]) {
  static const uint8_t N[32] = {0xFF, 0xFF, 0xFF, 0xFF, 0x00, 0x00, 0x00, 0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF,
                                0xBC, 0xE6, 0xFA, 0xAD, 0xA7, 0x17, 0x9E, 0x84, 0xF3, 0xB9, 0xCA, 0xC2, 0xFC, 0x63, 0x25, 0x51};
  static const uint8_t H[32] = {0x7F, 0xFF, 0xFF, 0xFF, 0x80, 0x00, 0x00, 0x00, 0x7F, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF,
                                0xDE, 0x73, 0x7D, 0x56, 0xD3, 0x8B, 0xCF, 0x42, 0x79, 0xDC, 0xE5, 0x61, 0x7E, 0x31, 0x92, 0xA8};  // n/2
  uint8_t* s = sig + 32;
  if (memcmp(s, H, 32) <= 0) return;
  int borrow = 0;
  for (int i = 31; i >= 0; i--) {
    int v = N[i] - s[i] - borrow;
    borrow = v < 0;
    s[i] = (uint8_t)(v + (borrow ? 256 : 0));
  }
}

}  // namespace mp
