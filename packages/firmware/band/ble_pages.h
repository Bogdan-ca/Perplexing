// The band judges, signs, and keeps the raw data to itself (included by band.ino). DATA_FORMAT.md §4.
//
// Over BLE the laptop only learns WHEN things happened, never the muscle signal:
//   laptop -> band  EVENT   every click and key, in band time (the laptop keeps the clock from BEACONs)
//                   SIGN    "sign the verdict of event id, with this nonce" (the nonce comes from the website)
//   band -> laptop  BEACON  10/s: band clock, which channels are wired, pulse state and bpm, settings
//                   RESULT  per event: human, bound, lead, z, reasons (unsigned, for the live display)
//                   VERDICT on SIGN: the result + nonce, signed with the band's P-256 key (made on first boot,
//                           kept in flash). A website or a contract checks it with the band's public key.
//                   REFUSE  SIGN refused: unknown event, not judged yet, older than 5 s, or already signed
// The judge is judge_core.h: the laptop's Python judge, ported, fed with the 100 Hz decimated samples.
// Debug only, off by default ("raw=1"): signed raw pages (CHUNK + SIG), as before.
//
// Verifier pages (docs/VERIFIER.md §4, packages/schema/README.md): the band also builds and signs the
// verifier's 192-byte PageCore once a second, so the page key never sits on the laptop. page_core.h.
//   laptop -> band  EVENT2  every OS input (move per 8 ms, button, key class, wheel), in band time
//                   NONCE   the verifier's latest nonce; HELLO where to continue the chain; TIME utc_off
//                   AUTH    a login challenge from the verifier, signed as "MYOSIG/auth/v1:<challenge>"
//   band -> laptop  PAGE    core(192) | sig r||s low-s (64) | events (24 each); over BLE in PART fragments
// Events are accepted only within [-1000, +50] ms of the band clock when they arrive, so the laptop cannot
// look for a past muscle burst and attach an invented click to it; one burst binds at most one press.
//
// Wire format, little endian:
//   EVENT   0:0x10 1:u32 id 5:u8 kind(1 click, 2 key) 6:u8 injected 7:u64 t_us                      15 B
//   EVENT2  0:0x16 1:u32 id 5:u64 t_us 13:u8 kind(0 move 1 btn_down 2 btn_up 3 key_down 4 key_up 5 wheel)
//           14:u8 src 15:u8 btn 16:u8 key_class 17:i16 dx 19:i16 dy 21:u8 injected                  22 B
//   EVENTS  0:0x17 1:u8 n(<=8) 2:n x EVENT2 without its type byte (21 B each): fewer BLE writes
//   NONCE   0:0x12 1:16 nonce        HELLO 0:0x13 1:u64 next_seq 9:32 prev        TIME 0:0x14 1:i64 utc_off_ms
//   AUTH    0:0x15 1:challenge ("0x" + 64 hex)     -> "# AUTH <r||s hex>" / BLE 0:0x08 1:64 r||s
//   PART    0:0x07 1:u32 seq 5:u16 total 7:u16 offset 9:payload (the PAGE bytes, <= 170 per part)
//   SIGN    0:0x11 1:u32 id 5:16 nonce                                                                  21 B
//   text    "src=hub|local|fake"  "k=2.5"  "w0=20"  "raw=0|1"
//   RESULT  0:0x03 1:u32 id 5:u8 human%(255 none) 6:u8 flags(1 bound, 2 injected) 7:i8 channel
//           8:i16 lead_ms(-1 none) 10:i16 z*10 12:u8 reasons(1 no_piezo 2 no_muscle 4 short_baseline 8 injected 16 no_data)
//   BEACON  0:0x04 1:u64 t_us 9:u8 wired(bit p1 p2 p3 ppg) 10:u8 pulse(0 unwired 1 checking 2 ok 3 absent)
//           11:u8 bpm 12:u16 k*10 14:u8 w0_ms 15:u8 raw 16:u8 src                                     17 B
//   VERDICT 0:0x05 1:u32 boot_id 5:u32 id 9:u64 t_us 17:u8 kind 18:u8 human% 19:u8 flags(1 bound,
//           2 injected, 4 pulse required, 8 pulse ok) 20:i16 lead_ms 22:i16 z*10 24:u16 k*10 26:u8 bpm
//           27:u8 reasons 28:16 nonce 44:64 r||s                                                       108 B
//           signed digest = SHA256("MYOSIG-VERDICT-1" || bytes 1..43)
//   REFUSE  0:0x06 1:u32 id 5:u8 code(1 unknown, 2 not judged, 3 too old, 4 already signed)
//   CHUNK   0:u8 0x01|src<<4  1:u32 seq  5:u64 t0_us  13:u8 nS  14:u8 nI  15:u8 nM, then
//           nS x (i16 dt, u16 p1, p2, p3, ppg), nI x (i16 dt, i16 ax..gz), nM x (i16 dt, u8 id); dt in 100 us
//   SIG     0:u8 0x02  1:u32 boot_id  5:u32 seq_first  9:u32 seq_last  13:32 H  45:64 r||s
//           H = SHA256 chained over the block's chunks; digest = SHA256("MYOSIG-PAGE-1" || bytes 1..44)
#pragma once
#include <BLE.h>
#include <Preferences.h>
#include <esp_random.h>
#include <psa/crypto.h>
#include <esp_heap_caps.h>
#include <new>
#include <string>
#include "judge_core.h"
#include "move_judge.h"
#include "page_core.h"

static const BLEUUID PERPLEX_SVC("6d796f73-6967-4c1a-9c3e-5b2f0a7e1d01");
static const BLEUUID PERPLEX_DATA("6d796f73-6967-4c1a-9c3e-5b2f0a7e1d02");  // notify: chunks and SIGs
static const BLEUUID PERPLEX_KEY("6d796f73-6967-4c1a-9c3e-5b2f0a7e1d03");   // read: 65-byte uncompressed P-256 key
static const BLEUUID PERPLEX_CMD("6d796f73-6967-4c1a-9c3e-5b2f0a7e1d04");   // write: "src=hub|local|fake"

static const int PAGE_DECIM = 10;          // 1 kHz -> 100 Hz
static const int CHUNK_MAX_S = 5, CHUNK_MAX_I = 6, CHUNK_MAX_M = 4;
static const int BLOCK_CHUNKS = 20;        // ~1 s per signature
static const int CHUNK_BYTES = 16 + CHUNK_MAX_S * 10 + CHUNK_MAX_I * 14 + CHUNK_MAX_M * 3;  // 162

struct Packet { uint8_t len; uint8_t b[CHUNK_BYTES]; };
static QueueHandle_t pageQ;
static BLECharacteristic bleData;
static BLECharacteristic bleKey;
static BLECharacteristic bleCmd;
static volatile bool bleSubscribed = false;
static volatile int8_t blePendingSrc = -1;         // a src= command from BLE, applied in loop()
static volatile uint32_t bleChunks = 0, bleSigs = 0, bleLost = 0, bleSignUs = 0, bleNotifyFail = 0;
static volatile bool bleOk = false;
static volatile bool rawOn = false;                // debug: stream signed raw pages too
static mj::Judge* judge = nullptr;                  // in PSRAM; owned by the BLE task only
static mm::MoveJudge* moveJudge = nullptr;          // in PSRAM; owned by the BLE task only
struct JItem { int64_t t; int16_t v[4]; char type; };  // 'S' 100 Hz p1 p2 p3 ppg, 'R' reset, 'G' 50 Hz gyro
static QueueHandle_t judgeQ;                        // writer task -> BLE task (no shared lock)
static volatile uint32_t cmdIn = 0, cmdDrop = 0, cmdBad = 0, bleCmdDrop = 0;
static volatile int32_t queueMaxMs = 0;
static volatile int32_t evLagMs = 0, evLagMaxMs = 0, loopMaxMs = 0, pageMaxMs = 0, notifyMaxMs = 0;  // band now - input time when it arrives (last one, max)
static volatile uint32_t judgeLost = 0, evLate = 0, evFlood = 0, pagesSigned = 0;
constexpr int CMD_MAX = 180;  // one BLE write at MTU 185
struct Cmd { uint8_t n; uint8_t b[CMD_MAX]; int64_t at; };  // at: band µs when it arrived
static QueueHandle_t cmdQ;
static volatile uint32_t verdictsSigned = 0, eventsIn = 0;
static uint8_t bandPub[65];
static char bandPubHex[131];
static uint32_t bootId = 0;
static psa_key_id_t bandKey = 0;

// ---- key: generated once, stored in NVS ------------------------------------------------------------
static void loadKey() {
  psa_crypto_init();
  psa_key_attributes_t a = PSA_KEY_ATTRIBUTES_INIT;
  psa_set_key_usage_flags(&a, PSA_KEY_USAGE_SIGN_HASH | PSA_KEY_USAGE_EXPORT);
  psa_set_key_algorithm(&a, PSA_ALG_ECDSA(PSA_ALG_SHA_256));
  psa_set_key_type(&a, PSA_KEY_TYPE_ECC_KEY_PAIR(PSA_ECC_FAMILY_SECP_R1));
  psa_set_key_bits(&a, 256);
  Preferences p;
  p.begin("myosig", false);
  uint8_t sk[32];
  size_t n = 0;
  if (p.getBytes("sk", sk, 32) != 32 || psa_import_key(&a, sk, 32, &bandKey) != PSA_SUCCESS) {
    psa_generate_key(&a, &bandKey);
    psa_export_key(bandKey, sk, 32, &n);
    p.putBytes("sk", sk, 32);
  }
  memset(sk, 0, sizeof sk);
  p.end();
  psa_export_public_key(bandKey, bandPub, 65, &n);
  for (int i = 0; i < 65; i++) sprintf(bandPubHex + 2 * i, "%02x", bandPub[i]);
  bootId = esp_random();
}

static void sha256(const uint8_t* a, size_t na, const uint8_t* b, size_t nb, uint8_t out[32]) {
  psa_hash_operation_t op = PSA_HASH_OPERATION_INIT;
  size_t n = 0;
  psa_hash_setup(&op, PSA_ALG_SHA_256);
  psa_hash_update(&op, a, na);
  psa_hash_update(&op, b, nb);
  psa_hash_finish(&op, out, 32, &n);
}

// ---- chunk builder (runs in the writer task, fed with every output record) ----------------------------
static uint8_t chunk[CHUNK_BYTES];
static int64_t chunkT0 = 0;
static uint8_t cS = 0, cI = 0, cM = 0;
static uint32_t chunkSeq = 0;
static uint8_t curSrc = 0;
// S/I/M are written in separate areas, then packed on flush
static uint8_t areaS[CHUNK_MAX_S * 10], areaI[CHUNK_MAX_I * 14], areaM[CHUNK_MAX_M * 3];

static inline void put16(uint8_t* p, int v) { p[0] = v & 0xff; p[1] = (v >> 8) & 0xff; }
static inline void put32(uint8_t* p, uint32_t v) { for (int i = 0; i < 4; i++) p[i] = v >> (8 * i); }
static inline void put64(uint8_t* p, uint64_t v) { for (int i = 0; i < 8; i++) p[i] = v >> (8 * i); }

static void flushChunk() {
  if (!cS && !cI && !cM) return;
  Packet pk;
  uint8_t* b = pk.b;
  b[0] = 0x01 | (curSrc << 4);
  put32(b + 1, chunkSeq++);
  put64(b + 5, (uint64_t)chunkT0);
  b[13] = cS; b[14] = cI; b[15] = cM;
  int n = 16;
  memcpy(b + n, areaS, cS * 10); n += cS * 10;
  memcpy(b + n, areaI, cI * 14); n += cI * 14;
  memcpy(b + n, areaM, cM * 3);  n += cM * 3;
  pk.len = n;
  if (xQueueSend(pageQ, &pk, 0) != pdTRUE) bleLost = bleLost + 1;
  cS = cI = cM = 0;
}

static bool chunkRoom(int64_t t) {  // start a chunk at t, or flush if t does not fit in i16 x 100 us
  if (!cS && !cI && !cM) { chunkT0 = t; return true; }
  int64_t d = (t - chunkT0) / 100;
  if (d < -32000 || d > 32000) { flushChunk(); chunkT0 = t; }
  return true;
}

static void pageAddS(int64_t t, const int32_t* v4) {
  chunkRoom(t);
  uint8_t* p = areaS + cS * 10;
  put16(p, (int)((t - chunkT0) / 100));
  for (int k = 0; k < 4; k++) put16(p + 2 + 2 * k, v4[k]);
  if (++cS == CHUNK_MAX_S) flushChunk();
}

static void pageAddI(int64_t t, const int32_t* v6) {
  chunkRoom(t);
  uint8_t* p = areaI + cI * 14;
  put16(p, (int)((t - chunkT0) / 100));
  for (int k = 0; k < 6; k++) put16(p + 2 + 2 * k, v6[k]);
  if (++cI == CHUNK_MAX_I) flushChunk();
}

static void pageAddM(int64_t t, int id) {
  chunkRoom(t);
  uint8_t* p = areaM + cM * 3;
  put16(p, (int)((t - chunkT0) / 100));
  p[2] = (uint8_t)id;
  if (++cM == CHUNK_MAX_M) flushChunk();
}

static inline void judgePush(char type, int64_t t, int16_t a, int16_t b, int16_t c, int16_t d) {
  if (!judgeQ) return;
  JItem it{t, {a, b, c, d}, type};
  if (xQueueSend(judgeQ, &it, 0) != pdTRUE) judgeLost = judgeLost + 1;
}

// Called by the writer task for every record it prints (r.type 'S', 'I', 'B', 'M').
static void pagesFeed(char type, int64_t t, const int16_t* v, uint8_t src) {
  static int32_t accS[4]; static int nS = 0;
  static int32_t accI[6]; static int nI = 0;
  static int32_t accG[3]; static int nG = 0;
  const bool pages = rawOn && bleSubscribed;
  if (!pages) cS = cI = cM = 0;
  if (src != curSrc) { if (pages) flushChunk(); curSrc = src; nS = nI = nG = 0; }
  if (type == 'S') {
    const int idx[4] = {0, 1, 2, 5};  // p1 p2 p3 ppg
    for (int k = 0; k < 4; k++) accS[k] = (nS ? accS[k] : 0) + v[idx[k]];
    if (++nS == PAGE_DECIM) {
      for (int k = 0; k < 4; k++) accS[k] = (accS[k] + PAGE_DECIM / 2) / PAGE_DECIM;
      judgePush('S', t, accS[0], accS[1], accS[2], accS[3]);
      if (pages) pageAddS(t, accS);
      nS = 0;
    }
  } else if (type == 'M' && v[0] >= 200) {
    judgePush('R', t, v[0] - 200, 0, 0, 0);
    if (pages) pageAddM(t, v[0]);
  } else if (type == 'I') {
    for (int k = 0; k < 3; k++) accG[k] = (nG ? accG[k] : 0) + v[3 + k];
    if (++nG == 4) {  // 200 Hz -> 50 Hz gyro for the move rule
      judgePush('G', t, accG[0] / 4, accG[1] / 4, accG[2] / 4, 0);
      nG = 0;
    }
    if (!pages) return;
    for (int k = 0; k < 6; k++) accI[k] = (nI ? accI[k] : 0) + v[k];
    if (++nI == 2) {
      for (int k = 0; k < 6; k++) accI[k] = accI[k] / 2;
      pageAddI(t, accI);
      nI = 0;
    }
  } else if (pages && type == 'M') {
    pageAddM(t, v[0]);
  }
}

// ---- BLE task: hash, notify, sign --------------------------------------------------------------------
static void notifyRaw(const uint8_t* b, int n) {
  int64_t t0 = esp_timer_get_time();
  if (!bleData.notify(b, n)) bleNotifyFail = bleNotifyFail + 1;
  int32_t ms = (int32_t)((esp_timer_get_time() - t0) / 1000);
  if (ms > notifyMaxMs) notifyMaxMs = ms;
}

static inline uint32_t get32(const uint8_t* p) { return p[0] | (p[1] << 8) | (p[2] << 16) | ((uint32_t)p[3] << 24); }
static inline int64_t get64(const uint8_t* p) { uint64_t v = 0; for (int i = 7; i >= 0; i--) v = (v << 8) | p[i]; return (int64_t)v; }
static inline uint8_t humanPct(float h) { return h < 0 ? 255 : (uint8_t)lroundf(std::min(1.0f, h) * 100); }
static inline int clamp16(long v) { return v < -32768 ? -32768 : v > 32767 ? 32767 : (int)v; }
static inline int z10(float z) { return isfinite(z) ? clamp16(lroundf(std::max(-3000.0f, std::min(3000.0f, z)) * 10)) : 0; }

static void saveSettings() {
  Preferences p;
  p.begin("myosig", false);
  p.putFloat("k", judge->cfg.k);
  p.putInt("w0b", judge->cfg.w0);
  p.end();
}

static uint8_t pulseState = 0, pulseBpm = 0, wiredMask = 0;

// the laptop decides WHEN, never the band's past: an input must be reported close to now. 1 s, not less:
// macOS delivers BLE writes in bursts up to ~0.9 s late (measured), and a late input is a lost one.
constexpr int64_t FRESH_US = 1000000;
static bool fresh(int64_t t, int64_t now) { return t >= now - FRESH_US && t <= now + 50000; }

// one muscle burst binds at most one press (a laptop cannot hang several invented clicks on it)
static int64_t usedOnset[64];
static uint8_t usedN = 0;
static bool onsetFree(int64_t onset) {
  for (int i = 0; i < 64; i++) if (usedOnset[i] && llabs(usedOnset[i] - onset) < 20000) return false;
  return true;
}
static void onsetUse(int64_t onset) { usedOnset[usedN++ % 64] = onset; }

static void handleSign(uint32_t id, const uint8_t* nonce, int64_t now) {
  uint8_t refuse = 0;
  uint8_t v[108];
  mj::Event* e = judge->find(id);
  if (source == SRC_FAKE) refuse = 5;
  else if (!e) refuse = 1;
  else if (!e->done) refuse = 2;
  else if (now - e->arrived > 5000000) refuse = 3;
  else if (e->signed_) refuse = 4;
  if (!refuse) {
    v[0] = 0x05;
    put32(v + 1, bootId);
    put32(v + 5, id);
    put64(v + 9, (uint64_t)e->t);
    v[17] = e->kind;
    v[18] = humanPct(e->human);
    v[19] = (e->bound ? 1 : 0) | (e->injected ? 2 : 0) | (pulseState != mj::P_UNWIRED ? 4 : 0) | (pulseState == mj::P_OK ? 8 : 0);
    put16(v + 20, clamp16(e->lead_ms));
    put16(v + 22, z10(e->z));
    put16(v + 24, clamp16(lroundf(judge->cfg.k * 10)));
    v[26] = pulseBpm;
    v[27] = e->reasons;
    memcpy(v + 28, nonce, 16);
  }
  if (refuse) {
    uint8_t r[6] = {0x06};
    put32(r + 1, id);
    r[5] = refuse;
    if (bleSubscribed) notifyRaw(r, 6);
    Serial.printf("# REFUSE %lu %u\n", (unsigned long)id, refuse);
    return;
  }
  uint8_t d[32];
  sha256((const uint8_t*)"MYOSIG-VERDICT-1", 16, v + 1, 43, d);
  size_t sl = 0;
  if (psa_sign_hash(bandKey, PSA_ALG_ECDSA(PSA_ALG_SHA_256), d, 32, v + 44, 64, &sl) == PSA_SUCCESS && sl == 64) {
    e->signed_ = true;
    if (bleSubscribed) notifyRaw(v, sizeof v);
    char hex[217];
    for (int i = 0; i < 108; i++) sprintf(hex + 2 * i, "%02x", v[i]);
    Serial.printf("# VERDICT %s\n", hex);  // USB mirror, for testing without Bluetooth
    verdictsSigned = verdictsSigned + 1;
  }
}

// ---- verifier pages --------------------------------------------------------------------------------
static uint8_t deviceId[32];
static uint8_t pgNonce[16], pgPrev[32];
static uint64_t pgSeq = 0;
static int64_t pgUtcOff = 0, pgNonceAt = 0, pgNextT1 = 0;   // band µs
static bool pgOn = false;
static bool pgHello = false;    // no page before the relay said where the verifier's chain stands (after a
                                // reboot seq would restart at 0 and every page be refused as a replay)
static bool pgTimeSet = false;
static std::vector<mp::InEv>* pgPending = nullptr;           // inputs not paged yet (PSRAM)
static uint32_t pgPress = 0, pgMove = 0;                     // inputs this second, for the flood limit
static int64_t pgRateAt = 0;

static void addInput(const uint8_t* b, int64_t now) {
  mp::InEv e;
  e.id = get32(b + 1);
  e.t = (uint64_t)get64(b + 5);
  e.kind = b[13]; e.src = b[14]; e.btn = b[15]; e.key_class = b[16];
  e.dx = (int16_t)(b[17] | (b[18] << 8)); e.dy = (int16_t)(b[19] | (b[20] << 8));
  e.injected = b[21] ? 1 : 0;
  if (e.kind > mp::WHEEL) return;
  evLagMs = (int32_t)((now - (int64_t)e.t) / 1000);
  if (evLagMs > evLagMaxMs) evLagMaxMs = evLagMs;
  if (!fresh((int64_t)e.t, now)) { evLate = evLate + 1; return; }
  if (now - pgRateAt > 1000000) { pgRateAt = now; pgPress = pgMove = 0; }
  if ((e.kind == mp::MOVE ? ++pgMove > 250 : ++pgPress > 60) || pgPending->size() > 2000) { evFlood = evFlood + 1; return; }
  if (e.kind == mp::BTN_DOWN || e.kind == mp::KEY_DOWN || e.kind == mp::WHEEL) {
    mj::Event* o = judge->find(e.id);  // an id is judged once (a restarted relay reuses old ids: those are old)
    if (o && now - o->arrived < 30000000) { cmdBad = cmdBad + 1; return; }
    judge->addEvent(e.id, e.kind == mp::BTN_DOWN ? 1 : 2, e.injected, (int64_t)e.t, now);
  }
  if (e.kind == mp::MOVE) moveJudge->addMove((int64_t)e.t, e.dx, e.dy);
  pgPending->push_back(e);
  eventsIn = eventsIn + 1;
}

static void sendPage(const uint8_t* core, const uint8_t* sig, const uint8_t* ev, int n) {
  // USB: one line, written with ONE call so the writer task's sample lines cannot land inside it
  static const char* HX = "0123456789abcdef";
  static std::string line;
  line.clear();
  line.reserve(16 + 2 * (192 + 64 + 24 * n));
  line += "# PAGE ";
  auto put = [&](const uint8_t* b, int len) { for (int i = 0; i < len; i++) { line += HX[b[i] >> 4]; line += HX[b[i] & 15]; } };
  put(core, 192); line += ' ';
  put(sig, 64); line += ' ';
  put(ev, 24 * n); line += '\n';
  Serial.write((const uint8_t*)line.data(), line.size());
  if (!bleSubscribed) return;
  const int total = 192 + 64 + 24 * n;
  for (int off = 0; off < total; off += 170) {
    uint8_t f[9 + 170];
    int m = std::min(170, total - off);
    f[0] = 0x07; put32(f + 1, (uint32_t)pgSeq); put16(f + 5, total); put16(f + 7, off);
    for (int j = 0; j < m; j++) {
      int x = off + j;
      f[9 + j] = x < 192 ? core[x] : x < 256 ? sig[x - 192] : ev[x - 256];
    }
    notifyRaw(f, 9 + m);
  }
}

static int64_t fakeUntil = 0;  // band µs: pages count as FAKE until then (set while the source is FAKE)

static void buildPage(int64_t t0, int64_t t1) {
  const bool fakeTaint = source == SRC_FAKE || esp_timer_get_time() < fakeUntil;
  mm::Result mr = moveJudge->judge(t1);
  std::vector<mp::InEv> ev, keep;
  for (auto& e : *pgPending) {
    if ((int64_t)e.t >= t1) { keep.push_back(e); continue; }
    if ((int64_t)e.t < t0) continue;  // too late for its page
    ev.push_back(e);
  }
  pgPending->swap(keep);
  std::sort(ev.begin(), ev.end(), [](const mp::InEv& a, const mp::InEv& b) { return a.t < b.t; });
  // presses still held, oldest first: a release takes the verdict of ITS press (same button, or same key
  // class, first in first out), never of whatever was pressed last; a release with no press is unbound
  struct Held { uint8_t g, btn, kc, bound, conf; int64_t t; };
  static Held held[32];
  static int nHeld = 0;
  for (int i = 0; i < nHeld;)  // a press held for 30 s: its release was lost
    if ((int64_t)t1 - held[i].t > 30000000) held[i] = held[--nHeld]; else i++;
  for (auto& e : ev) {
    bool press = e.kind == mp::BTN_DOWN || e.kind == mp::KEY_DOWN;
    bool release = e.kind == mp::BTN_UP || e.kind == mp::KEY_UP;
    uint8_t g = e.kind <= mp::BTN_UP ? 0 : 1;
    if (e.injected || fakeTaint) {  // FAKE (now or within 45 s): synthetic sensors, nothing it judged is human
      e.bound = 0; e.conf = 0;
    } else if (e.kind == mp::MOVE) {
      e.bound = mr.bound; e.conf = (uint8_t)std::max(0, (int)lroundf(mr.r * 100));
    } else if (press || e.kind == mp::WHEEL) {
      // the judged event must be THIS input (same time, same kind), not another one that reused its id
      mj::Event* j = judge->find(e.id);
      bool same = j && j->t == (int64_t)e.t && j->kind == (e.kind == mp::BTN_DOWN ? 1 : 2);
      bool b = same && j->done && j->bound && !j->injected && j->human >= 0.5f;
      if (b) {
        int64_t onset = j->t - (int64_t)j->lead_ms * 1000;
        static int64_t wOnset = 0;
        static int wN = 0;
        if (!onsetFree(onset)) b = false;
        else if (e.kind != mp::WHEEL) onsetUse(onset);  // a scroll never takes the onset a click needs
        else {  // ...but one burst binds at most 6 scroll events (300 ms of 50 ms groups: one honest flick)
          if (llabs(onset - wOnset) < 20000) wN++; else { wOnset = onset; wN = 1; }
          if (wN > 6) b = false;
        }
      }
      e.bound = b; e.conf = same && j->human >= 0 ? humanPct(j->human) : 0;
    }
    if (release) {
      int k = -1;
      for (int i = 0; i < nHeld; i++)
        if (held[i].g == g && (g == 0 ? held[i].btn == e.btn : held[i].kc == e.key_class) && (k < 0 || held[i].t < held[k].t)) k = i;
      bool ok = k >= 0 && !e.injected && !fakeTaint;
      e.bound = ok && held[k].bound; e.conf = ok ? held[k].conf : 0;
      if (k >= 0) { for (int i = k; i + 1 < nHeld; i++) held[i] = held[i + 1]; nHeld--; }
    } else if (press) {
      if (nHeld == 32) { for (int i = 0; i + 1 < nHeld; i++) held[i] = held[i + 1]; nHeld--; }
      held[nHeld++] = {g, e.btn, e.key_class, e.bound, e.conf, (int64_t)e.t};
    }
  }
  int n = (int)ev.size();
  std::vector<uint8_t> eb(24 * n);
  for (int i = 0; i < n; i++) mp::encodeEvent(ev[i], eb.data() + 24 * i);
  mp::Page p;
  memcpy(p.device_id, deviceId, 32);
  p.seq = pgSeq; p.t0 = (uint64_t)(t0 / 1000); p.t1 = (uint64_t)(t1 / 1000); p.utc_off = pgUtcOff;
  memcpy(p.nonce, pgNonce, 16); memcpy(p.prev, pgPrev, 32);
  sha256(eb.data(), eb.size(), nullptr, 0, p.ev_hash);
  p.live = (pulseState == mj::P_OK ? mp::PULSE_OK : 0) | ((wiredMask & 7) ? mp::CONTACT_OK : 0);
  memcpy(p.model, fakeTaint ? "FAKE" : source == SRC_LOCAL ? "MYL1" : "MYH1", 4);
  mp::count(p, ev.data(), n);
  uint8_t core[192], sig[64], dg[32];
  mp::encodeCore(p, core);
  sha256(core, 192, nullptr, 0, dg);
  size_t sl = 0;
  if (psa_sign_hash(bandKey, PSA_ALG_ECDSA(PSA_ALG_SHA_256), dg, 32, sig, 64, &sl) != PSA_SUCCESS || sl != 64) return;
  mp::lowS(sig);
  sendPage(core, sig, eb.data(), n);
  memcpy(pgPrev, dg, 32);
  pgSeq++;
  pagesSigned = pagesSigned + 1;
}

static void handleAuth(const uint8_t* b, int n) {
  // "0x" + 64 hex: anything else is not a verifier challenge
  if (n != 1 + 66 || b[1] != '0' || b[2] != 'x') return;
  for (int i = 3; i < n; i++) if (!isxdigit(b[i])) return;
  uint8_t d[32], sig[64];
  sha256((const uint8_t*)"MYOSIG/auth/v1:", 15, b + 1, n - 1, d);
  size_t sl = 0;
  if (psa_sign_hash(bandKey, PSA_ALG_ECDSA(PSA_ALG_SHA_256), d, 32, sig, 64, &sl) != PSA_SUCCESS || sl != 64) return;
  mp::lowS(sig);
  char hex[129];
  for (int i = 0; i < 64; i++) sprintf(hex + 2 * i, "%02x", sig[i]);
  Serial.printf("# AUTH %s\n", hex);
  if (bleSubscribed) { uint8_t r[65] = {0x08}; memcpy(r + 1, sig, 64); notifyRaw(r, 65); }
}

static void handleCmd(const Cmd& c, int64_t now) {
  const uint8_t* b = c.b;
  const int n = std::min<int>(c.n, CMD_MAX);
  if (n == 15 && b[0] == 0x10 && !pgOn) {
    int64_t t = get64(b + 7);
    if (!fresh(t, now)) { evLate = evLate + 1; return; }
    judge->addEvent(get32(b + 1), b[5], b[6] != 0, t, now);
    eventsIn = eventsIn + 1;
  } else if (n == 21 && b[0] == 0x11 && !pgOn) {
    handleSign(get32(b + 1), b + 5, now);
  } else if (n == 22 && b[0] == 0x16) {
    addInput(b, now);
  } else if (n >= 2 && b[0] == 0x17 && n == 2 + 21 * b[1] && b[1] <= 8) {  // EVENTS: up to 8 EVENT2 bodies
    uint8_t one[22];
    one[0] = 0x16;
    for (int i = 0; i < b[1]; i++) { memcpy(one + 1, b + 2 + 21 * i, 21); addInput(one, now); }
  } else if (n == 17 && b[0] == 0x12) {
    memcpy(pgNonce, b + 1, 16);
    pgNonceAt = now;
    if (!pgOn) { pgOn = true; pgNextT1 = (now / 1000000 + 1) * 1000000; }
  } else if (n == 41 && b[0] == 0x13) {
    pgSeq = (uint64_t)get64(b + 1);
    memcpy(pgPrev, b + 9, 32);
    pgHello = true;
  } else if (n == 9 && b[0] == 0x14) {
    // taken as is: a clamp here would only lag a real clock step (NTP, wake) while a laptop could still walk
    // it by sending many messages. The verifier must anchor it: reject a page whose t1 + utc_off is far from
    // when it arrived (docs/BAND_TESTS.md §8).
    pgUtcOff = get64(b + 1);
    pgTimeSet = true;
  } else if (n > 1 && b[0] == 0x15) {
    handleAuth(b, n);
  } else if (n <= 32) {
    char t[33];
    memcpy(t, b, n);
    t[n] = 0;
    for (int k = 0; k < 3; k++)
      if (!strncmp(t, "src=", 4) && !strcmp(t + 4, SRC_NAME[k])) blePendingSrc = k;
    // never below the measured operating point: a laptop must not be able to make noise count as muscle
    if (!strncmp(t, "k=", 2)) { float k = atof(t + 2); if (k >= 3 && k <= 12) { judge->cfg.k = k; saveSettings(); } }
    if (!strncmp(t, "w0=", 3)) { int w = atoi(t + 3); if (w >= 20 && w <= 200) { judge->cfg.w0 = w; saveSettings(); } }
    if (!strcmp(t, "raw=1")) rawOn = true;
    if (!strcmp(t, "raw=0")) rawOn = false;
  }
}

static void sendResult(const mj::Event& e) {
  uint8_t r[13];
  r[0] = 0x03;
  put32(r + 1, e.id);
  r[5] = humanPct(e.human);
  r[6] = (e.bound ? 1 : 0) | (e.injected ? 2 : 0);
  r[7] = (uint8_t)e.channel;
  put16(r + 8, clamp16(e.lead_ms));
  put16(r + 10, z10(e.z));
  r[12] = e.reasons;
  notifyRaw(r, sizeof r);
}

static void bleLoop(void*) {
  uint8_t H[32];
  memset(H, 0, 32);
  uint32_t first = 0, last = 0, n = 0;
  int64_t blockStart = 0, lastBeacon = 0, lastPulse = 0;
  Packet pk;
  Cmd c;
  JItem it;
  std::vector<mj::Event> done;
  for (;;) {
    static int64_t loopStart = 0;
    if (loopStart) { int32_t ms = (int32_t)((esp_timer_get_time() - loopStart) / 1000) - 5; if (ms > loopMaxMs) loopMaxMs = ms; }
    bool got = xQueueReceive(pageQ, &pk, pdMS_TO_TICKS(5)) == pdTRUE;
    loopStart = esp_timer_get_time();
    bleSubscribed = bleData.getSubscribedCount() > 0;
    while (xQueueReceive(judgeQ, &it, 0) == pdTRUE) {  // samples first, then the inputs that refer to them
      if (it.type == 'S') { uint16_t u[4] = {(uint16_t)it.v[0], (uint16_t)it.v[1], (uint16_t)it.v[2], (uint16_t)it.v[3]}; judge->addSample(it.t, u); }
      else if (it.type == 'R') judge->addReset(it.t, it.v[0]);
      else if (it.type == 'G') moveJudge->addImu(it.t, it.v[0], it.v[1], it.v[2]);
    }
    int64_t now = esp_timer_get_time();
    if (source == SRC_FAKE) fakeUntil = now + 45000000;  // inputs judged on synthetic data stay tainted
    while (xQueueReceive(cmdQ, &c, 0) == pdTRUE) {
      // freshness counts from arrival: a page being signed (~0.4 s on this chip) must not age the inputs waiting
      int32_t q = (int32_t)((esp_timer_get_time() - c.at) / 1000);
      if (q > queueMaxMs) queueMaxMs = q;
      handleCmd(c, c.at);
    }

    // judge pending events (always, so results are ready when the laptop asks)
    done.clear();
    judge->poll([&](const mj::Event& e) { done.push_back(e); }, now);
    if (now - lastPulse > 1000000) {
      int bpm = 0;
      pulseState = judge->pulse(bpm);
      pulseBpm = (uint8_t)bpm;
      wiredMask = judge->wired();
      lastPulse = now;
    }
    for (auto& e : done)  // USB mirror, for testing without Bluetooth
      Serial.printf("# RESULT %lu %d %d %d %d %d %u\n", (unsigned long)e.id, humanPct(e.human),
                    (e.bound ? 1 : 0) | (e.injected ? 2 : 0), e.channel, e.lead_ms, z10(e.z), e.reasons);

    // verifier pages: window [t1 - 1 s, t1), built 1.1 s after it closes (inputs may arrive up to 1 s late)
    // the verifier went away: stop before its nonce is too old to be accepted (it refuses 15 s)
    if (pgOn && now - pgNonceAt > 12000000) { pgOn = false; pgPending->clear(); }
    const bool pgReady = pgHello && pgTimeSet;  // where the chain stands, and the UTC offset
    if (pgOn && !pgReady && now >= pgNextT1) pgNextT1 += 1000000;  // skip: no page with a 1970 time or seq 0
    if (pgOn && pgReady && now >= pgNextT1 + FRESH_US + 100000) {
      int64_t tp = esp_timer_get_time();
      buildPage(pgNextT1 - 1000000, pgNextT1);
      int32_t ms = (int32_t)((esp_timer_get_time() - tp) / 1000);
      if (ms > pageMaxMs) pageMaxMs = ms;
      pgNextT1 += 1000000;
      if (now - pgNextT1 > 5000000) pgNextT1 = (now / 1000000) * 1000000;  // fell behind: skip ahead
    }

    if (!bleSubscribed) { n = 0; memset(H, 0, 32); continue; }
    if (!pgOn) for (auto& e : done) sendResult(e);  // live results only off the page path (no onset oracle)

    if (now - lastBeacon >= 250000) {  // 4/s: enough for the laptop's clock, light on the link
      uint8_t bc[17];
      bc[0] = 0x04;
      put64(bc + 1, (uint64_t)esp_timer_get_time());
      bc[9] = wiredMask;
      bc[10] = pulseState;
      bc[11] = pulseBpm;
      put16(bc + 12, clamp16(lroundf(judge->cfg.k * 10)));
      bc[14] = (uint8_t)judge->cfg.w0;
      bc[15] = rawOn;
      bc[16] = source;
      notifyRaw(bc, sizeof bc);
      lastBeacon = now;
    }

    // debug raw pages, hash-chained and signed once a second
    if (got && rawOn) {
      uint32_t seq = get32(pk.b + 1);
      if (n == 0) { first = seq; blockStart = now; }
      sha256(H, 32, pk.b, pk.len, H);  // H = SHA256(H || chunk)
      last = seq;
      notifyRaw(pk.b, pk.len);
      bleChunks = bleChunks + 1;
      n++;
    }
    if (n && (n >= BLOCK_CHUNKS || now - blockStart > 1500000)) {
      uint8_t s[109];
      s[0] = 0x02;
      put32(s + 1, bootId);
      put32(s + 5, first);
      put32(s + 9, last);
      memcpy(s + 13, H, 32);
      uint8_t d[32];
      sha256((const uint8_t*)"MYOSIG-PAGE-1", 13, s + 1, 44, d);
      int64_t t0 = esp_timer_get_time();
      size_t sl = 0;
      if (psa_sign_hash(bandKey, PSA_ALG_ECDSA(PSA_ALG_SHA_256), d, 32, s + 45, 64, &sl) == PSA_SUCCESS && sl == 64) {
        notifyRaw(s, sizeof s);
        bleSigs = bleSigs + 1;
      }
      bleSignUs = (uint32_t)(esp_timer_get_time() - t0);
      n = 0;
      memset(H, 0, 32);
    }
  }
}

// ---- GATT server ---------------------------------------------------------------------------------------
static void bleBegin() {
  loadKey();
  pageQ = xQueueCreate(64, sizeof(Packet));
  cmdQ = xQueueCreate(64, sizeof(Cmd));
  judgeQ = xQueueCreate(512, sizeof(JItem));
  void* mem = heap_caps_malloc(sizeof(mj::Judge), MALLOC_CAP_SPIRAM);
  if (!mem) mem = malloc(sizeof(mj::Judge));
  judge = mem ? new (mem) mj::Judge() : nullptr;
  void* mm_ = heap_caps_malloc(sizeof(mm::MoveJudge), MALLOC_CAP_SPIRAM);
  if (!mm_) mm_ = malloc(sizeof(mm::MoveJudge));
  moveJudge = mm_ ? new (mm_) mm::MoveJudge() : nullptr;
  pgPending = new std::vector<mp::InEv>();
  pgPending->reserve(512);
  {  // device_id = keccak256(x || y), the verifier's name for this band
    mp::keccak256(bandPub + 1, 64, deviceId);
  }
  if (!judge || !moveJudge) return;
  Preferences p;
  p.begin("myosig", true);
  judge->cfg.k = std::max(3.0f, std::min(12.0f, p.getFloat("k", 3.0f)));
  judge->cfg.w0 = std::max(20, std::min(200, (int)p.getInt("w0b", 20)));
  p.end();
  char name[20];
  snprintf(name, sizeof name, "PERPLEX-%02X%02X", bandPub[63], bandPub[64]);  // stable per key
  if (!BLE.begin(name)) return;
  BLE.setMTU(185);
  BLEServer server = BLE.createServer();
  server.onConnect([](BLEServer s, const BLEConnInfo& c) {
    Serial.printf("# BLE connect\n");
    // Apple's limits: min >= 15 ms, max >= min + 15 ms. The default (30 ms+) is too slow for inputs + pages.
    BLEConnParams cp = {12, 24, 0, 400};
    s.updateConnParams(c.getHandle(), cp);
  });
  server.onDisconnect([](BLEServer, const BLEConnInfo&, uint8_t reason) {
    Serial.printf("# BLE disconnect reason=0x%02x\n", reason);
    bleSubscribed = false;
    BLE.startAdvertising();
  });
  BLEService svc = server.createService(PERPLEX_SVC);
  // Read + Notify: the library rejects a read permission without the READ property (the char then vanishes)
  bleData = svc.createCharacteristic(PERPLEX_DATA, BLEProperty::Read | BLEProperty::Notify, BLEPermission::ReadOpen);
  bleKey = svc.createCharacteristic(PERPLEX_KEY, BLEProperty::Read, BLEPermission::ReadOpen);
  bleKey.setValue(bandPub, 65);
  // WriteNR too: inputs go without a response, or the queue grows past the band's 400 ms freshness window
  bleCmd = svc.createCharacteristic(PERPLEX_CMD, BLEProperty::Write | BLEProperty::WriteNR, BLEPermission::WriteOpen);
  bleCmd.onWrite([](BLECharacteristic& ch, const BLEConnInfo&) {
    size_t n = 0;
    const uint8_t* v = ch.getValue(&n);
    if (!v || n == 0 || n > CMD_MAX) return;
    Cmd c;
    c.n = (uint8_t)n;
    memcpy(c.b, v, n);
    c.at = esp_timer_get_time();
    if (xQueueSend(cmdQ, &c, 0) != pdTRUE) bleCmdDrop = bleCmdDrop + 1;  // handled in the BLE task, never here
  });
  if (!server.start()) return;
  BLEAdvertising adv = BLE.getAdvertising();
  adv.addServiceUUID(PERPLEX_SVC);
  if (!adv.start()) return;
  bleOk = true;
  xTaskCreatePinnedToCore(bleLoop, "ble", 12288, nullptr, 3, nullptr, 0);
}
