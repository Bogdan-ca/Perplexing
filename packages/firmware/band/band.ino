// Perplex band firmware for the M5Stack Core2 (hackathon mode).
//
// Reads the sensor hub (Arduino Nano 33 BLE Sense, frame v2, docs/HOW_IT_WORKS.md §3) on Port C,
// adds the Core2's own MPU6886 IMU (wrist: "the hand moves to the mouse"), puts everything on
// one clock (Core2 esp_timer µs) and streams text lines to the laptop over USB at 921600 baud.
// Line format: docs/DATA_FORMAT.md, version 2. The laptop app judges; this firmware decides nothing.
//
// Sources (touch button C, the right circle, cycles them; the choice is saved):
//   HUB   : analog channels from the hub frames (the real band)
//   LOCAL : no hub; a bare piezo on GPIO26 <-> G is p1 (with DAC resets), GPIO36 is p2
//   FAKE  : no sensors; synthetic noise + 70 bpm pulse, and a muscle burst while the screen is touched
// The Core2 IMU is real in every mode.
//
// Lines (all integers, comma separated, '\n'):
//   S,seq,t_us,p1,p2,p3,p4,fsr,ppg,flex   1000/s. Analog 0..4095 (12-bit, 0..3.3 V). Unwired = 0.
//   I,t_us,ax,ay,az,gx,gy,gz              200/s. Core2 MPU6886, mean of 5 samples. mg, 0.1 deg/s.
//   B,t_us,ax,ay,az,gx,gy,gz              100/s. Hub BMI270 (forearm). Same units. HUB source only.
//   M,t_us,id                             Marker. 1..199 = screen tap, 200+ch = piezo reset (LOCAL).
//   # ...                                 Header (every 2 s) and status (every 1 s). Parsers skip '#'.
// A gap in S.seq means samples were lost (hub frames dropped, or a full output queue).
#include <M5Unified.h>
#include <Preferences.h>
#include <esp_timer.h>
#include <esp_log.h>
#include <freertos/queue.h>

// ---- configuration -----------------------------------------------------------------------------
#ifndef USB_BAUD
#define USB_BAUD 921600
#endif
static const uint32_t HUB_BAUD = 460800;
static int hubRx = 14, hubTx = 13;        // Port C. Verified 5 Dec 2026: the hub TX arrives on G14. Else "hubrx=13" (or press A)
static const int64_t HUB_TRANSFER_US = 9150;  // frame done -> last byte at the Core2 (hub trickles 20 B/ms; calibrate)
static const uint8_t LOCAL_PIEZO_PIN = 26, LOCAL_P2_PIN = 36;
static const uint16_t RESET_LO = 372, RESET_HI = 3600;  // 0.3 V / 2.9 V in 12-bit units
static const uint8_t RESET_MS = 3;
static const uint8_t MPU6886 = 0x68;
static const uint32_t I2C_HZ = 400000;
static const int IMU_DECIM = 5;           // 1 kHz reads -> 200 Hz I lines

enum Source : uint8_t { SRC_HUB = 0, SRC_LOCAL = 1, SRC_FAKE = 2 };
static const char* SRC_NAME[3] = {"hub", "local", "fake"};
static volatile uint8_t source = SRC_HUB;

// ---- hub frame v2 --------------------------------------------------------------------------------
static const int FRAME = 162, NCH = 7, NS = 10;
static const int OFF_T0 = 4, OFF_AN = 8, OFF_IMU = 148, OFF_CRC = 160;

// ---- signed BLE pages (100 Hz, P-256) -----------------------------------------------------------------
#include "ble_pages.h"

// ---- output queue: one tagged record per line, written in order by the writer task ----------------
struct Rec {
  char type;      // 'S', 'I', 'B', 'M'
  uint32_t seq;   // S only
  int64_t t;      // Core2 µs
  int16_t v[7];   // S: 7 analog; I/B: 6 imu; M: v[0] = id
};
static QueueHandle_t outQ;
static volatile uint32_t dropsOut = 0;  // records lost to a full queue
static volatile uint32_t sampleCount = 0, imuCount = 0;

static void push(const Rec& r) {
  if (xQueueSend(outQ, &r, 0) != pdTRUE) dropsOut = dropsOut + 1;
}

// ---- shared state ------------------------------------------------------------------------------------
static SemaphoreHandle_t i2cLock;
static TaskHandle_t samplerTask;
static volatile bool hasImu = false;
static volatile bool fakeBurst = false;   // screen held in FAKE mode
static volatile uint8_t pendingMarker = 0;
static volatile float act[NCH];           // per-channel activity (RMS of deviation) for the screen
static volatile float lvl[NCH];           // per-channel mean
static volatile uint32_t hubFrames = 0, hubCrc = 0, hubGaps = 0, hubBytes = 0;
static volatile int64_t hubLatencyUs = 0;
static volatile uint32_t hubResyncs = 0;
static volatile bool reopenHub = false;
static volatile uint8_t batteryPct = 0;  // read in loop() under the I2C lock
static uint32_t outSeq = 0;               // S line sequence; guarded by seqMux (two producers during a switch)
static int64_t lastOutT = 0;
static portMUX_TYPE seqMux = portMUX_INITIALIZER_UNLOCKED;
static volatile uint32_t clampedT = 0;     // S timestamps pushed forward to stay monotonic

static void skipSeq(uint32_t n) {
  portENTER_CRITICAL(&seqMux);
  outSeq += n;
  portEXIT_CRITICAL(&seqMux);
}

static void track(const int16_t* v) {
  for (int c = 0; c < NCH; c++) {
    float x = v[c];
    float m = lvl[c] + (x - lvl[c]) * 0.002f;
    lvl[c] = m;
    float d = x - m;
    act[c] = act[c] + (fabsf(d) - act[c]) * 0.02f;
  }
}

static void pushSample(int64_t t, const int16_t* v) {
  Rec r{'S', 0, t, {0}};
  portENTER_CRITICAL(&seqMux);
  r.seq = outSeq++;
  if (r.t <= lastOutT) { r.t = lastOutT + 1; clampedT = clampedT + 1; }
  lastOutT = r.t;
  portEXIT_CRITICAL(&seqMux);
  memcpy(r.v, v, sizeof r.v);
  push(r);
  sampleCount = sampleCount + 1;
  track(v);
}

// ---- IMU (Core2 MPU6886) -----------------------------------------------------------------------------
static bool setupImu() {
  if (!M5.In_I2C.scanID(MPU6886, I2C_HZ)) return false;
  M5.In_I2C.writeRegister8(MPU6886, 0x6B, 0x01, I2C_HZ);  // wake, PLL clock
  M5.In_I2C.writeRegister8(MPU6886, 0x1A, 0x01, I2C_HZ);  // CONFIG: DLPF 1 -> 1 kHz, gyro BW 176 Hz
  M5.In_I2C.writeRegister8(MPU6886, 0x19, 0x00, I2C_HZ);  // SMPLRT_DIV 0 -> 1 kHz
  M5.In_I2C.writeRegister8(MPU6886, 0x1B, 0x18, I2C_HZ);  // GYRO_CONFIG: +-2000 deg/s, 16.4 LSB/(deg/s)
  M5.In_I2C.writeRegister8(MPU6886, 0x1C, 0x10, I2C_HZ);  // ACCEL_CONFIG: +-8 g, 4096 LSB/g
  M5.In_I2C.writeRegister8(MPU6886, 0x1D, 0x00, I2C_HZ);  // ACCEL_CONFIG2: DLPF 218 Hz
  return M5.In_I2C.readRegister8(MPU6886, 0x1B, I2C_HZ) == 0x18;
}

// accel mg and gyro 0.1 deg/s
static bool readImu(int32_t out[6]) {
  uint8_t b[14];
  if (!M5.In_I2C.readRegister(MPU6886, 0x3B, b, 14, I2C_HZ)) return false;
  for (int i = 0; i < 3; i++) {
    int16_t a = (int16_t)((b[2 * i] << 8) | b[2 * i + 1]);
    int16_t g = (int16_t)((b[8 + 2 * i] << 8) | b[8 + 2 * i + 1]);
    out[i] = (int32_t)a * 1000 / 4096;
    out[3 + i] = (int32_t)g * 100 / 164;
  }
  return true;
}

// ---- LOCAL source: bare piezo on GPIO26 with DAC resets ------------------------------------------
static uint16_t to12(uint32_t mv) { return mv >= 3300 ? 4095 : (uint16_t)(mv * 4095 / 3300); }

static void localSample(int64_t t) {
  static uint8_t resetLeft = 0;
  int16_t v[NCH] = {0};
  if (resetLeft) {
    if (--resetLeft == 0) {
      dacDisable(LOCAL_PIEZO_PIN);
      analogSetPinAttenuation(LOCAL_PIEZO_PIN, ADC_11db);
    }
    v[0] = 1601;  // held at the DAC level (1.29 V)
  } else {
    v[0] = to12(analogReadMilliVolts(LOCAL_PIEZO_PIN));
    if (v[0] < RESET_LO || v[0] > RESET_HI) {
      dacWrite(LOCAL_PIEZO_PIN, 100);  // 1.29 V
      resetLeft = RESET_MS;
      push(Rec{'M', 0, t, {200, 0}});
    }
  }
  v[1] = to12(analogReadMilliVolts(LOCAL_P2_PIN));
  pushSample(t, v);
}

// ---- FAKE source ------------------------------------------------------------------------------------
static uint32_t rng = 12345;
static float noise() {  // roughly uniform -1..1
  rng = rng * 1664525u + 1013904223u;
  return ((rng >> 8) & 0xFFFF) / 32768.0f - 1.0f;
}

static void fakeSample(int64_t t) {
  static float burst = 0;
  burst = fakeBurst ? 1.0f : burst * 0.97f;  // ~30 ms decay after release
  int16_t v[NCH] = {0};
  for (int c = 0; c < 3; c++) {
    float amp = 8 + burst * (c == 2 ? 120 : 300);  // flexors (p1, p2) react most
    v[c] = (int16_t)(2048 + amp * noise());
  }
  float ph = fmodf((float)(t % 60000000LL) / 1e6f * 70.0f / 60.0f, 1.0f);
  float beat = (ph - 0.2f) / 0.08f;
  v[5] = (int16_t)(2400 + 300 * expf(-beat * beat) + 6 * noise());
  pushSample(t, v);
}

// ---- sampler: 1 kHz tick on core 1 ---------------------------------------------------------------
static void IRAM_ATTR onTick(void*) { xTaskNotifyGive(samplerTask); }

static void samplerLoop(void*) {
  int32_t acc[6] = {0};
  int n = 0;
  int64_t tFirst = 0, lastTick = 0;
  for (;;) {
    ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
    int64_t t = esp_timer_get_time();
    uint8_t src = source;
    // ticks merged while the task was blocked (e.g. a flash write) become seq gaps, not silent losses
    if (lastTick && (src == SRC_LOCAL || src == SRC_FAKE)) {
      int64_t missed = (t - lastTick + 500) / 1000 - 1;
      if (missed > 0 && missed < 100000) skipSeq((uint32_t)missed);
    }
    lastTick = t;
    if (src == SRC_LOCAL) localSample(t);
    else if (src == SRC_FAKE) fakeSample(t);

    int32_t s[6];
    if (hasImu && xSemaphoreTake(i2cLock, 0) == pdTRUE) {  // never wait: skip one read instead
      bool ok = readImu(s);
      xSemaphoreGive(i2cLock);
      if (ok) {
        if (n == 0) tFirst = t;
        for (int i = 0; i < 6; i++) acc[i] += s[i];
        if (++n == IMU_DECIM) {
          Rec r{'I', 0, (tFirst + t) / 2, {0}};
          for (int i = 0; i < 6; i++) r.v[i] = (int16_t)constrain(acc[i] / n, -32768, 32767);
          push(r);
          imuCount = imuCount + 1;
          memset(acc, 0, sizeof acc);
          n = 0;
        }
      }
    }
    uint8_t m = pendingMarker;
    if (m) {
      push(Rec{'M', 0, t, {m, 0}});
      pendingMarker = 0;
    }
  }
}

// ---- hub reader: Serial2 on core 0 ----------------------------------------------------------------
static uint16_t crc16(const uint8_t* d, int n) {  // CRC-16/CCITT-FALSE
  uint16_t c = 0xFFFF;
  for (int i = 0; i < n; i++) {
    c ^= (uint16_t)d[i] << 8;
    for (int b = 0; b < 8; b++) c = (c & 0x8000) ? (c << 1) ^ 0x1021 : (c << 1);
  }
  return c;
}
static uint16_t rd16(const uint8_t* p) { return p[0] | (p[1] << 8); }
static uint32_t rd32(const uint8_t* p) { return p[0] | (p[1] << 8) | (p[2] << 16) | ((uint32_t)p[3] << 24); }

static void openHub() {
  Serial2.end();
  Serial2.setRxBufferSize(8192);
  Serial2.begin(HUB_BAUD, SERIAL_8N1, hubRx, hubTx);
}

static void hubLoop(void*) {
  static uint8_t buf[2048];
  int len = 0;
  bool haveSeq = false;
  uint16_t lastSeq = 0;
  uint32_t lastT0 = 0;
  int64_t hub64 = 0;
  // clock: core = hub + off. off = lower envelope of (arrival - frame end), refreshed every 2 s
  int64_t offCur = INT64_MAX, offPrev = INT64_MAX;
  int64_t blockStart = 0;

  for (;;) {
    int avail = Serial2.available();
    if (reopenHub) { openHub(); reopenHub = false; len = 0; haveSeq = false; }
    if (avail <= 0) {
      vTaskDelay(1);
      continue;
    }
    int64_t arrival = esp_timer_get_time();
    int room = sizeof buf - len;
    int n = Serial2.read(buf + len, avail < room ? avail : room);
    len += n;
    hubBytes = hubBytes + n;

    int i = 0;
    while (len - i >= FRAME) {
      if (buf[i] != 0xA5 || buf[i + 1] != 0x5A) { i++; continue; }
      const uint8_t* f = buf + i;
      if (crc16(f + 2, OFF_CRC - 2) != rd16(f + OFF_CRC)) { hubCrc = hubCrc + 1; i++; continue; }
      i += FRAME;
      hubFrames = hubFrames + 1;

      uint16_t seq = rd16(f + 2);
      uint32_t t0 = rd32(f + OFF_T0);
      if (haveSeq) {
        // frames are 10 ms apart: count the missing ones from the hub clock, not the u16 seq,
        // and treat a jump back or a long silence as a hub restart (resync, no fake gaps)
        int64_t dt = (int64_t)(uint32_t)(t0 - lastT0);
        int64_t missing = (dt + 5000) / 10000 - 1;
        if (missing < 0 || missing > 1000 || (uint16_t)(seq - lastSeq) == 0) {
          haveSeq = false;
          hubResyncs = hubResyncs + 1;
        } else {
          if (missing) {
            hubGaps = hubGaps + (uint32_t)missing;
            if (source == SRC_HUB) skipSeq((uint32_t)missing * NS);
          }
          hub64 += dt;  // unwraps the 32-bit micros()
        }
      }
      if (!haveSeq) {
        hub64 = t0;
        offCur = offPrev = INT64_MAX;
        blockStart = arrival;
      }
      haveSeq = true;
      lastSeq = seq;
      lastT0 = t0;

      int64_t lat = arrival - (hub64 + (NS - 1) * 1000);
      if (lat < offCur) offCur = lat;
      if (arrival - blockStart > 2000000) { offPrev = offCur; offCur = lat; blockStart = arrival; }
      int64_t off = (offPrev < offCur ? offPrev : offCur) - HUB_TRANSFER_US;
      hubLatencyUs = off;

      if (source != SRC_HUB) continue;
      for (int s = 0; s < NS; s++) {
        int16_t v[NCH];
        for (int c = 0; c < NCH; c++) v[c] = (int16_t)rd16(f + OFF_AN + 2 * (s * NCH + c));
        pushSample(hub64 + s * 1000 + off, v);
      }
      Rec b{'B', 0, hub64 + (NS - 1) * 1000 + off, {0}};
      for (int k = 0; k < 6; k++) b.v[k] = (int16_t)rd16(f + OFF_IMU + 2 * k);
      push(b);
    }
    if (i > 0) { memmove(buf, buf + i, len - i); len -= i; }
    if (len == sizeof buf) len = 0;  // only garbage: start over
  }
}

// ---- writer: formats records as text on core 0 ------------------------------------------------------
static void writeHeader() {
  Serial.printf("# MYOSIG v2 fs=1000 src=%s S=seq,t_us,p1,p2,p3,p4,fsr,ppg,flex "
                "I=t_us,ax,ay,az,gx,gy,gz B=t_us,ax,ay,az,gx,gy,gz M=t_us,id "
                "units=adc12,mg,0.1dps\n", SRC_NAME[source]);
  char did[65];
  for (int i = 0; i < 32; i++) sprintf(did + 2 * i, "%02x", deviceId[i]);
  Serial.printf("# KEY p256=%s ble=%s name=%s device=0x%s\n", bandPubHex, bleOk ? BLE.getAddress().toString().c_str() : "off",
                bleOk ? BLE.getDeviceName().c_str() : "-", did);
}

static void writerLoop(void*) {
  static char out[4096];
  int len = 0;
  Rec r;
  for (;;) {
    bool got = xQueueReceive(outQ, &r, pdMS_TO_TICKS(5)) == pdTRUE;
    while (got) {
      int w = 0;
      if (r.type == 'S') {
        w = snprintf(out + len, sizeof out - len, "S,%lu,%lld,%d,%d,%d,%d,%d,%d,%d\n",
                     (unsigned long)r.seq, (long long)r.t, r.v[0], r.v[1], r.v[2], r.v[3], r.v[4], r.v[5], r.v[6]);
      } else if (r.type == 'I' || r.type == 'B') {
        w = snprintf(out + len, sizeof out - len, "%c,%lld,%d,%d,%d,%d,%d,%d\n",
                     r.type, (long long)r.t, r.v[0], r.v[1], r.v[2], r.v[3], r.v[4], r.v[5]);
      } else if (r.type == 'M') {
        w = snprintf(out + len, sizeof out - len, "M,%lld,%d\n", (long long)r.t, r.v[0]);
      }
      len += w;
      pagesFeed(r.type, r.t, r.v, source);
      if (len > (int)sizeof out - 128) { Serial.write((uint8_t*)out, len); len = 0; }
      got = xQueueReceive(outQ, &r, 0) == pdTRUE;
    }
    if (len) { Serial.write((uint8_t*)out, len); len = 0; }

    static int64_t lastHdr = 0, lastStat = 0;
    static uint32_t lastS = 0, lastI = 0, lastF = 0;
    int64_t now = esp_timer_get_time();
    if (now - lastHdr > 2000000) { writeHeader(); lastHdr = now; }
    if (now - lastStat > 1000000) {
      uint32_t s = sampleCount, im = imuCount, f = hubFrames;
      Serial.printf("# STAT src=%s rate=%lu imu=%lu hub_fps=%lu hub_crc=%lu hub_gaps=%lu hub_resync=%lu "
                    "hub_off_us=%lld drops=%lu clamped=%lu hub_rx=%d bat=%d ble=%d ble_chunks=%lu ble_sigs=%lu "
                    "ble_lost=%lu ble_fail=%lu sign_us=%lu events=%lu verdicts=%lu k=%.1f w0=%d "
                    "pages=%lu seq=%llu ev_late=%lu ev_flood=%lu judge_lost=%lu cmd_in=%lu cmd_drop=%lu cmd_bad=%lu ble_cmd_drop=%lu lag_ms=%ld lag_max_ms=%ld loop_max_ms=%ld page_max_ms=%ld notify_max_ms=%ld queue_max_ms=%ld\n", SRC_NAME[source],
                    (unsigned long)(s - lastS), (unsigned long)(im - lastI), (unsigned long)(f - lastF),
                    (unsigned long)hubCrc, (unsigned long)hubGaps, (unsigned long)hubResyncs,
                    (long long)hubLatencyUs, (unsigned long)dropsOut, (unsigned long)clampedT, hubRx,
                    (int)batteryPct, (int)bleSubscribed, (unsigned long)bleChunks, (unsigned long)bleSigs,
                    (unsigned long)bleLost, (unsigned long)bleNotifyFail, (unsigned long)bleSignUs, (unsigned long)eventsIn,
                    (unsigned long)verdictsSigned, judge ? judge->cfg.k : 0.0f, judge ? judge->cfg.w0 : 0,
                    (unsigned long)pagesSigned, (unsigned long long)pgSeq, (unsigned long)evLate, (unsigned long)evFlood,
                    (unsigned long)judgeLost, (unsigned long)cmdIn, (unsigned long)cmdDrop, (unsigned long)cmdBad,
                    (unsigned long)bleCmdDrop, (long)evLagMs, (long)evLagMaxMs, (long)loopMaxMs, (long)pageMaxMs, (long)notifyMaxMs, (long)queueMaxMs);
      evLagMaxMs = loopMaxMs = pageMaxMs = notifyMaxMs = queueMaxMs = 0;
      lastS = s; lastI = im; lastF = f; lastStat = now;
    }
  }
}

// ---- screen -------------------------------------------------------------------------------------------
static const char* CH_LABEL[NCH] = {"P1", "P2", "P3", "P4", "FSR", "PLS", "FLX"};

static void drawScreen() {
  static uint32_t lastS = 0, lastF = 0;
  static uint32_t lastMs = 0;
  uint32_t now = millis();
  float dt = (now - lastMs) / 1000.0f;
  if (dt <= 0) return;
  uint32_t s = sampleCount, f = hubFrames;
  int rate = (int)((s - lastS) / dt), fps = (int)((f - lastF) / dt);
  lastS = s; lastF = f; lastMs = now;

  auto& d = M5.Display;
  d.startWrite();
  d.setTextColor(TFT_WHITE, TFT_BLACK);
  d.setCursor(0, 0);
  d.setTextSize(2);
  d.printf("PERPLEX src:%-5s \n", SRC_NAME[source]);
  d.setTextSize(1);
  d.printf("out %4d S/s  imu %s  drops %lu   \n", rate, hasImu ? "ok " : "---", (unsigned long)dropsOut);
  d.printf("hub %3d fps (want 100)  crc %lu  gaps %lu  rx G%d  \n", fps, (unsigned long)hubCrc,
           (unsigned long)hubGaps, hubRx);
  for (int c = 0; c < NCH; c++) {
    int y = 50 + c * 24;
    float a = act[c];
    int w = (int)(a * 2);  // 1 px per 0.5 ADC count of activity
    if (w > 220) w = 220;
    d.setCursor(0, y + 6);
    d.printf("%-3s %4d", CH_LABEL[c], (int)lvl[c]);
    d.fillRect(70, y, w, 18, c < 4 ? TFT_CYAN : (c == 5 ? TFT_RED : TFT_YELLOW));
    d.fillRect(70 + w, y, 250 - w, 18, TFT_BLACK);
  }
  d.setCursor(0, 222);
  d.printf("tap = marker%s  [A] = hub RX pin  [C] = source  ", source == SRC_FAKE ? "/burst" : "");
  d.endWrite();
}

// ---- setup / loop -------------------------------------------------------------------------------------
void setup() {
  esp_log_level_set("*", ESP_LOG_NONE);  // no IDF log text in the stream
  auto cfg = M5.config();
  cfg.output_power = true;   // 5 V on the Grove ports for the hub
  cfg.internal_mic = false;  // GPIO34 untouched
  cfg.internal_spk = false;
  cfg.serial_baudrate = 0;
  M5.begin(cfg);
  M5.Power.setExtOutput(true);

  Serial.setTxBufferSize(16384);
  Serial.setRxBufferSize(16384);  // the laptop sends every input as a hex line: ~6 kB/s while the mouse moves
  bleBegin();
  Serial.begin(USB_BAUD);

  Preferences p;
  p.begin("myosig", true);
  source = p.getUChar("src", SRC_HUB) % 3;
  p.end();

  analogReadResolution(12);
  pinMode(LOCAL_P2_PIN, INPUT);
  analogSetPinAttenuation(LOCAL_P2_PIN, ADC_11db);
  analogSetPinAttenuation(LOCAL_PIEZO_PIN, ADC_11db);

  hasImu = setupImu();
  M5.Display.fillScreen(TFT_BLACK);

  outQ = xQueueCreate(1024, sizeof(Rec));
  i2cLock = xSemaphoreCreateMutex();
  openHub();
  xTaskCreatePinnedToCore(writerLoop, "writer", 6144, nullptr, 4, nullptr, 0);
  xTaskCreatePinnedToCore(hubLoop, "hub", 4096, nullptr, 6, nullptr, 0);
  xTaskCreatePinnedToCore(samplerLoop, "sampler", 4096, nullptr, configMAX_PRIORITIES - 2, &samplerTask, 1);

  esp_timer_create_args_t ta = {};
  ta.callback = onTick;
  ta.name = "tick";
  ta.dispatch_method = ESP_TIMER_TASK;
  esp_timer_handle_t tick;
  esp_timer_create(&ta, &tick);
  esp_timer_start_periodic(tick, 1000);
}

static void setSource(uint8_t s) {
  source = s % 3;
  Preferences p;
  p.begin("myosig", false);
  p.putUChar("src", source);
  p.end();
  M5.Display.fillScreen(TFT_BLACK);
}

// The Core2 never needs to talk to the hub; TX is just the other Grove wire (hub D0 is an input).
static void setHubRx(int rx) {
  hubRx = rx;
  hubTx = rx == 13 ? 14 : 13;
  reopenHub = true;
}

// Commands from the laptop, one per line: "src=hub", "src=local", "src=fake", "hubrx=13", "hubrx=14"
static void readCommands() {
  static char cmd[2 + 2 * CMD_MAX + 8];
  static int n = 0;
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') {
      cmd[n] = 0;
      for (int k = 0; k < 3; k++)
        if (n > 4 && !strncmp(cmd, "src=", 4) && !strcmp(cmd + 4, SRC_NAME[k])) setSource(k);
      // test path without Bluetooth: "ev=id,kind,t_us" and "sign=id,<32 hex nonce>", same as the BLE EVENT/SIGN
      if (!strncmp(cmd, "ev=", 3) && cmdQ) {
        unsigned long id, kind; long long t;
        if (sscanf(cmd + 3, "%lu,%lu,%lld", &id, &kind, &t) == 3) {
          Cmd c; c.at = esp_timer_get_time(); c.n = 15; c.b[0] = 0x10; put32(c.b + 1, id); c.b[5] = kind; c.b[6] = 0; put64(c.b + 7, (uint64_t)t);
          xQueueSend(cmdQ, &c, 0);
        }
      }
      if (!strncmp(cmd, "sign=", 5) && cmdQ) {
        unsigned long id; char hx[40] = {0};
        if (sscanf(cmd + 5, "%lu,%32s", &id, hx) == 2 && strlen(hx) == 32) {
          Cmd c; c.at = esp_timer_get_time(); c.n = 21; c.b[0] = 0x11; put32(c.b + 1, id);
          for (int i = 0; i < 16; i++) { unsigned v; sscanf(hx + 2 * i, "%2x", &v); c.b[5 + i] = v; }
          xQueueSend(cmdQ, &c, 0);
        }
      }
      if ((!strncmp(cmd, "k=", 2) || !strncmp(cmd, "w0=", 3) || !strncmp(cmd, "raw=", 4)) && strlen(cmd) <= 32) {
        Cmd c; c.at = esp_timer_get_time(); c.n = (uint8_t)strlen(cmd); memcpy(c.b, cmd, c.n);
        if (cmdQ) xQueueSend(cmdQ, &c, 0);
      }
      // any binary command of ble_pages.h, as hex: "x=<hex>" (the laptop's USB path, same bytes as over BLE)
      if (!strncmp(cmd, "x=", 2) && cmdQ) {
        size_t h = strlen(cmd + 2);
        if (h % 2 == 0 && h / 2 >= 1 && h / 2 <= CMD_MAX) {
          Cmd c; c.at = esp_timer_get_time(); c.n = (uint8_t)(h / 2);
          bool ok = true;
          for (size_t i = 0; i < c.n && ok; i++) { unsigned v; ok = sscanf(cmd + 2 + 2 * i, "%2x", &v) == 1; c.b[i] = v; }
          if (!ok) cmdBad = cmdBad + 1;
          else if (xQueueSend(cmdQ, &c, 0) != pdTRUE) cmdDrop = cmdDrop + 1;
          else cmdIn = cmdIn + 1;
        } else {
          cmdBad = cmdBad + 1;
        }
      }
      if (!strcmp(cmd, "hubrx=13")) setHubRx(13);
      if (!strcmp(cmd, "hubrx=14")) setHubRx(14);
      n = 0;
    } else if (n < (int)sizeof cmd - 1) {
      cmd[n++] = ch;
    }
  }
}

void loop() {
  static uint8_t nextMarker = 1;
  static uint32_t lastDraw = 0, lastBat = 0;
  readCommands();
  if (blePendingSrc >= 0) { setSource(blePendingSrc); blePendingSrc = -1; }
  if (xSemaphoreTake(i2cLock, pdMS_TO_TICKS(5)) == pdTRUE) {
    M5.update();
    if (millis() - lastBat > 5000 || lastBat == 0) {
      batteryPct = (uint8_t)M5.Power.getBatteryLevel();
      lastBat = millis();
    }
    xSemaphoreGive(i2cLock);
    if (M5.BtnC.wasPressed()) setSource(source + 1);
    if (M5.BtnA.wasPressed()) setHubRx(hubRx == 13 ? 14 : 13);
    auto t = M5.Touch.getDetail();
    fakeBurst = t.isPressed() && t.y < 220;
    if (t.wasPressed() && t.y < 220) {
      pendingMarker = nextMarker;
      nextMarker = nextMarker == 199 ? 1 : nextMarker + 1;
    }
  }
  if (millis() - lastDraw > 200) { drawScreen(); lastDraw = millis(); }
  delay(10);
}
