// sensor_probe: forearm sensor test firmware for the M5Stack Core2.
//
// Samples 4 analog channels (piezo A/B, FSR, pulse) and the accelerometers
// (Core2 MPU6886 at 0x68, optional GY-521 at 0x69) at a fixed 1000 Hz and
// streams binary frames over USB serial at 921600 baud. Protocol and parser:
// packages/ml/tools/myoframes.py (keep the two in sync).
//
//   frame = 0xA5 0x5A type payload xor(type, payload)
//   0x01 DATA   counter:u32 adc_mV[4]:u16 (piezoA@35, flex@33, FSR@32, pulse@36) gy521_mg[3]:i16 mpu6886_mg[3]:i16
//   0x02 STATUS counter:u32 rate_hz:u16 drops:u32 battery:u8 flags:u8 max_tick_us:u16 imu_rate_hz:u16
//   0x03 MARKER counter:u32 marker_id:u8
//
// Timing: an esp_timer fires every 1000 us and notifies the sampler task
// (core 1). The sample counter is the tick number, so any missed tick shows
// up as a counter gap on the PC and in the drops field. Nothing in the hot
// path prints text.
//
// Screen: 4 scrolling traces + activity bar (RMS, last ~100 ms) per channel.
// Tap the screen = marker. Touch button A (left) = pause display,
// B (middle) = cycle display zoom. No vibration: the motor would shake the
// sensors and pollute the recording.
#include <M5Unified.h>
#include <esp_timer.h>
#include <freertos/stream_buffer.h>
#include <esp_log.h>

// ---- pins --------------------------------------------------------------------
// Changed from docs/HARDWARE.md §2b after the bench test on 5 Dec 2026:
// GPIO32/33 (Port A) read 3.15 V with nothing connected, even with the internal
// pulldown on, so the board pulls them up. The FSR goes from GPIO32 to GND
// (the pull-up is the top half of the divider). The pulse sensor moves to
// GPIO26 (Port B): an ADC2 pin, fine for this test with the radio off, but
// not usable once BLE runs. GPIO35 is not broken out on our base, so the second
// channel reads GPIO33 (Port A) for the flex sensor (flex from GPIO33 to GND).
//
// Pulse sensor without adapters: its 3-pin plug goes into the side header on
// [36 | 26 | G]. GPIO26 is driven HIGH as the sensor's 3.3 V supply (~4 mA,
// well under the pin's limit) and the signal is read on GPIO36. Piezo A moves
// to GPIO35 (not broken out on our base yet: that channel reads noise for now).
static const uint8_t PULSE_PWR_PIN = 26;
// PIEZO_RESET: a bare piezo (no bleed resistor) on GPIO26 <-> G, read as
// channel 0. With nothing to drain it the voltage wanders; when it nears a
// rail the sampler drives 26 with the DAC to 1.29 V for RESET_MS, then lets
// it float again and sends MARKER id RESET_MARKER. Set to 0 for the pulse
// sensor (26 then supplies it 3.3 V).
#ifndef PIEZO_RESET
#define PIEZO_RESET 1
#endif
static const uint8_t RESET_MARKER = 200;
static const uint8_t RESET_MS = 3;
static const uint16_t RESET_LO_MV = 300, RESET_HI_MV = 2900;
#if PIEZO_RESET
static const uint8_t ADC_PINS[4] = {26, 33, 32, 36};  // piezo (26), flex, FSR, pulse
#else
static const uint8_t ADC_PINS[4] = {35, 33, 32, 36};  // piezoA, flex, FSR, pulse
#endif
static const char* CH_NAME[4] = {"PzA", "Flx", "FSR", "Pls"};
static const uint8_t MPU6886_ADDR = 0x68;
static const uint8_t GY521_ADDR = 0x69;  // AD0 -> 3.3 V
static const uint32_t I2C_HZ = 400000;

// ---- protocol --------------------------------------------------------------
enum : uint8_t { T_DATA = 0x01, T_STATUS = 0x02, T_MARKER = 0x03 };
enum : uint8_t { F_GY521 = 0x01, F_IMU = 0x02, F_PAUSED = 0x04 };

#pragma pack(push, 1)
struct DataPayload {
  uint32_t counter;
  uint16_t adc[4];
  int16_t gy[3];
  int16_t imu[3];
};
struct StatusPayload {
  uint32_t counter;
  uint16_t rate_hz;
  uint32_t drops;
  uint8_t battery;
  uint8_t flags;
  uint16_t max_tick_us;
  uint16_t imu_rate_hz;
};
struct MarkerPayload {
  uint32_t counter;
  uint8_t marker_id;
};
#pragma pack(pop)
static_assert(sizeof(DataPayload) == 24, "DATA payload size");
static_assert(sizeof(StatusPayload) == 16, "STATUS payload size");
static_assert(sizeof(MarkerPayload) == 5, "MARKER payload size");

// ---- shared state ----------------------------------------------------------
static StreamBufferHandle_t txbuf;
static TaskHandle_t samplerTask;
static SemaphoreHandle_t i2cLock;  // M5.update()/battery (loop) vs IMU reads (sampler)
static esp_timer_handle_t tickTimer;

static volatile uint32_t tickCount = 0;    // incremented by the timer
static volatile uint32_t dropsTotal = 0;   // missed ticks + full tx buffer
static volatile uint8_t pendingMarker = 0; // set by loop, sent by sampler
static volatile uint8_t batteryPct = 0;    // updated by loop
static volatile bool paused = false;
static bool hasImu = false, hasGy = false;

// Display ring: one column per DECIM samples, min/max per channel.
static const int DECIM = 10;
static const int RING = 512;
struct Column { int16_t lo[4], hi[4]; };
static Column ring[RING];
static volatile uint32_t ringHead = 0;  // written by sampler only
static volatile float chMean[4] = {0, 0, 0, 0};
static volatile float chRms[4] = {0, 0, 0, 0};

// ---- helpers ---------------------------------------------------------------
static void sendFrame(uint8_t type, const void* payload, size_t len) {
  uint8_t buf[2 + 1 + 32 + 1];
  buf[0] = 0xA5;
  buf[1] = 0x5A;
  buf[2] = type;
  memcpy(&buf[3], payload, len);
  uint8_t x = type;
  for (size_t i = 0; i < len; i++) x ^= buf[3 + i];
  buf[3 + len] = x;
  size_t total = 4 + len;
  if (xStreamBufferSpacesAvailable(txbuf) < total ||
      xStreamBufferSend(txbuf, buf, total, 0) != total) {
    dropsTotal = dropsTotal + 1;
  }
}

static bool readAccel(uint8_t addr, int16_t out_mg[3]) {
  uint8_t b[6];
  if (!M5.In_I2C.readRegister(addr, 0x3B, b, 6, I2C_HZ)) return false;
  for (int i = 0; i < 3; i++) {
    int16_t raw = (int16_t)((b[2 * i] << 8) | b[2 * i + 1]);
    out_mg[i] = (int16_t)((int32_t)raw * 1000 / 4096);  // +-8 g range: 4096 LSB/g
  }
  return true;
}

// MPU6050/MPU6886 shared register map: 1 kHz output, +-8 g, accel DLPF ~218 Hz.
static bool setupImu(uint8_t addr, bool reset) {
  if (!M5.In_I2C.scanID(addr, I2C_HZ)) return false;
  if (reset) {
    M5.In_I2C.writeRegister8(addr, 0x6B, 0x80, I2C_HZ);  // PWR_MGMT_1: reset
    delay(50);
  }
  M5.In_I2C.writeRegister8(addr, 0x6B, 0x01, I2C_HZ);  // wake, PLL clock
  M5.In_I2C.writeRegister8(addr, 0x1A, 0x01, I2C_HZ);  // CONFIG: DLPF 1 -> 1 kHz internal rate
  M5.In_I2C.writeRegister8(addr, 0x19, 0x00, I2C_HZ);  // SMPLRT_DIV 0 -> 1 kHz output
  M5.In_I2C.writeRegister8(addr, 0x1C, 0x10, I2C_HZ);  // ACCEL_CONFIG: +-8 g
  M5.In_I2C.writeRegister8(addr, 0x1D, 0x00, I2C_HZ);  // ACCEL_CONFIG2 (MPU6886): DLPF 218 Hz
  return M5.In_I2C.readRegister8(addr, 0x19, I2C_HZ) == 0x00;
}

// ---- timing ----------------------------------------------------------------
static void IRAM_ATTR onTick(void*) {
  tickCount = tickCount + 1;
  xTaskNotifyGive(samplerTask);
}

static void samplerLoop(void*) {
  uint32_t counter = 0;
  bool first = true;
  uint32_t secStart = 0, samplesThisSec = 0, imuThisSec = 0;
  uint16_t maxTickUs = 0;
  uint16_t lastRate = 0, lastImuRate = 0;
  int16_t imu[3] = {0, 0, 0}, gy[3] = {0, 0, 0};
  Column col;
  int colN = 0;
  float mean[4] = {0, 0, 0, 0}, var[4] = {0, 0, 0, 0};
  bool meanInit = false;

  for (;;) {
    ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
    uint32_t c = tickCount - 1;  // index of the newest tick
    // a catch-up tick can leave a notification pending for a tick we already
    // sampled: skip it instead of sending the same counter twice
    if (!first && (int32_t)(c - counter) <= 0) continue;
    if (!first && c != counter + 1) {
      // ticks we did not sample: they become counter gaps
      dropsTotal = dropsTotal + (c - counter - 1);
    }
    first = false;
    counter = c;
    int64_t t0 = esp_timer_get_time();

    DataPayload d;
    d.counter = counter;
#if PIEZO_RESET
    static uint8_t resetLeft = 0;
    if (resetLeft) {
      if (--resetLeft == 0) {  // release: float again and read as ADC
        dacDisable(PULSE_PWR_PIN);
        analogSetPinAttenuation(PULSE_PWR_PIN, ADC_11db);
      }
      d.adc[0] = 1290;  // held at the DAC level while resetting
    } else {
      d.adc[0] = (uint16_t)analogReadMilliVolts(ADC_PINS[0]);
      if (d.adc[0] < RESET_LO_MV || d.adc[0] > RESET_HI_MV) {
        dacWrite(PULSE_PWR_PIN, 100);  // 1.29 V
        resetLeft = RESET_MS;
        MarkerPayload rp{counter, RESET_MARKER};
        sendFrame(T_MARKER, &rp, sizeof rp);
      }
    }
    for (int c = 1; c < 4; c++) d.adc[c] = (uint16_t)analogReadMilliVolts(ADC_PINS[c]);
#else
    for (int c = 0; c < 4; c++) d.adc[c] = (uint16_t)analogReadMilliVolts(ADC_PINS[c]);
#endif

    if (xSemaphoreTake(i2cLock, 0) == pdTRUE) {  // never wait: skip the IMU instead
      if (hasImu && readAccel(MPU6886_ADDR, imu)) imuThisSec++;
      if (hasGy) readAccel(GY521_ADDR, gy);
      xSemaphoreGive(i2cLock);
    }
    memcpy(d.gy, gy, sizeof gy);
    memcpy(d.imu, imu, sizeof imu);
    sendFrame(T_DATA, &d, sizeof d);

    uint8_t m = pendingMarker;
    if (m) {
      MarkerPayload mp{counter, m};
      sendFrame(T_MARKER, &mp, sizeof mp);
      pendingMarker = 0;
    }

    // activity: mean (tau ~1 s) and RMS of the deviation (tau ~100 ms)
    for (int c = 0; c < 4; c++) {
      float v = d.adc[c];
      if (!meanInit) mean[c] = v;
      mean[c] += (v - mean[c]) * 0.001f;
      float dv = v - mean[c];
      var[c] += (dv * dv - var[c]) * 0.01f;
      chMean[c] = mean[c];
      chRms[c] = sqrtf(var[c]);
      int16_t x = (int16_t)d.adc[c];
      if (colN == 0 || x < col.lo[c]) col.lo[c] = x;
      if (colN == 0 || x > col.hi[c]) col.hi[c] = x;
    }
    meanInit = true;
    if (++colN == DECIM) {
      ring[ringHead % RING] = col;
      ringHead = ringHead + 1;
      colN = 0;
    }

    samplesThisSec++;
    if (counter - secStart >= 1000) {
      lastRate = samplesThisSec;
      lastImuRate = imuThisSec;
      StatusPayload s{counter, lastRate, dropsTotal, batteryPct,
                      (uint8_t)((hasGy ? F_GY521 : 0) | (hasImu ? F_IMU : 0) | (paused ? F_PAUSED : 0)),
                      maxTickUs, lastImuRate};
      sendFrame(T_STATUS, &s, sizeof s);
      secStart = counter;
      samplesThisSec = 0;
      imuThisSec = 0;
      maxTickUs = 0;
    }
    uint16_t dt = (uint16_t)(esp_timer_get_time() - t0);
    if (dt > maxTickUs) maxTickUs = dt;
  }
}

static void writerLoop(void*) {
  static uint8_t buf[1024];
  for (;;) {
    size_t n = xStreamBufferReceive(txbuf, buf, sizeof buf, pdMS_TO_TICKS(5));
    if (n) Serial.write(buf, n);
  }
}

// ---- display ---------------------------------------------------------------
static const int LANE_H = 55, PLOT_W = 280, BAR_X = 284, BAR_W = 34;
static const float BASE_MV[4] = {50, 500, 500, 500};  // mV per half lane at zoom 1
static const int ZOOMS[] = {1, 2, 5, 10, 20};
static int zoomIdx = 0;
static int xCursor = 0;
static uint32_t drawnHead = 0;
static const uint16_t CH_COLOR[4] = {TFT_CYAN, TFT_MAGENTA, TFT_YELLOW, TFT_RED};

static int toY(int c, float v) {
  float half = LANE_H / 2.0f;
  float y = c * LANE_H + half - (v - chMean[c]) / BASE_MV[c] * ZOOMS[zoomIdx] * half;
  if (y < c * LANE_H) y = c * LANE_H;
  if (y > c * LANE_H + LANE_H - 1) y = c * LANE_H + LANE_H - 1;
  return (int)y;
}

static void drawFrame() {
  M5.Display.fillScreen(TFT_BLACK);
  for (int c = 0; c < 4; c++) {
    M5.Display.drawFastHLine(0, c * LANE_H + LANE_H - 1, 320, TFT_DARKGREY);
    M5.Display.setTextColor(CH_COLOR[c], TFT_BLACK);
    M5.Display.drawString(CH_NAME[c], BAR_X, c * LANE_H + 2);
  }
}

static void drawColumns() {
  uint32_t head = ringHead;
  if (head - drawnHead > RING) drawnHead = head - RING;
  M5.Display.startWrite();
  while (drawnHead != head) {
    const Column& col = ring[drawnHead % RING];
    drawnHead++;
    int x = xCursor;
    M5.Display.drawFastVLine(x, 0, 4 * LANE_H, TFT_BLACK);
    M5.Display.drawFastVLine((x + 1) % PLOT_W, 0, 4 * LANE_H, TFT_WHITE);  // sweep line
    for (int c = 0; c < 4; c++) {
      int y1 = toY(c, col.hi[c]), y2 = toY(c, col.lo[c]);
      M5.Display.drawFastVLine(x, y1, y2 - y1 + 1, CH_COLOR[c]);
    }
    xCursor = (xCursor + 1) % PLOT_W;
  }
  M5.Display.endWrite();
}

static void drawBars() {
  for (int c = 0; c < 4; c++) {
    int y = c * LANE_H + 14, h = LANE_H - 18;
    float frac = chRms[c] / (BASE_MV[c] / ZOOMS[zoomIdx]);
    if (frac > 1) frac = 1;
    int fh = (int)(frac * h);
    M5.Display.fillRect(BAR_X, y, BAR_W, h - fh, TFT_BLACK);
    M5.Display.fillRect(BAR_X, y + h - fh, BAR_W, fh, CH_COLOR[c]);
  }
}

static void drawStatus(uint32_t rate) {
  M5.Display.setTextColor(TFT_WHITE, TFT_BLACK);
  M5.Display.setCursor(0, 224);
  M5.Display.printf("%s x%-2d %4luHz drop%-6lu bat%3d%% %s%s   ", paused ? "PAUSE" : "LIVE ",
                    ZOOMS[zoomIdx], (unsigned long)rate, (unsigned long)dropsTotal, batteryPct,
                    hasImu ? "IMU" : "---", hasGy ? "+GY" : "");
}

// ---- setup / loop ----------------------------------------------------------
void setup() {
  esp_log_level_set("*", ESP_LOG_NONE);  // no IDF log text inside the binary stream
  auto cfg = M5.config();
  cfg.output_power = true;   // 5 V on M-Bus/Grove for the LM358
  cfg.internal_mic = false;  // GPIO34 stays untouched
  cfg.internal_spk = false;
  cfg.serial_baudrate = 0;   // we start Serial ourselves
  M5.begin(cfg);

  Serial.setTxBufferSize(8192);
  Serial.begin(921600);

  #if PIEZO_RESET
  // nothing here: the sampler owns GPIO26 (ADC, with DAC resets)
#else
  pinMode(PULSE_PWR_PIN, OUTPUT);
  digitalWrite(PULSE_PWR_PIN, HIGH);  // 3.3 V supply for the pulse sensor
#endif
  analogReadResolution(12);
  for (int c = 0; c < 4; c++) {
    pinMode(ADC_PINS[c], INPUT);
    analogSetPinAttenuation(ADC_PINS[c], ADC_11db);
  }

  hasImu = setupImu(MPU6886_ADDR, false);
  hasGy = setupImu(GY521_ADDR, true);
  batteryPct = (uint8_t)M5.Power.getBatteryLevel();

  M5.Display.setTextSize(1);
  drawFrame();

  txbuf = xStreamBufferCreate(32 * 1024, 1);
  i2cLock = xSemaphoreCreateMutex();
  xTaskCreatePinnedToCore(writerLoop, "writer", 4096, nullptr, 5, nullptr, 0);
  xTaskCreatePinnedToCore(samplerLoop, "sampler", 6144, nullptr, configMAX_PRIORITIES - 2, &samplerTask, 1);

  esp_timer_create_args_t ta = {};
  ta.callback = onTick;
  ta.name = "tick";
  ta.dispatch_method = ESP_TIMER_TASK;
  esp_timer_create(&ta, &tickTimer);
  esp_timer_start_periodic(tickTimer, 1000);
}

void loop() {
  static uint32_t lastStatusMs = 0, lastBatMs = 0, lastTick = 0;
  static uint32_t rate = 0;
  static uint8_t nextMarker = 1;
  static uint32_t flashUntil = 0;

  bool updated = false;
  if (xSemaphoreTake(i2cLock, pdMS_TO_TICKS(5)) == pdTRUE) {
    M5.update();
    if (millis() - lastBatMs > 5000) {
      batteryPct = (uint8_t)M5.Power.getBatteryLevel();
      lastBatMs = millis();
    }
    xSemaphoreGive(i2cLock);
    updated = true;
  }

  if (updated) {  // only read button/touch edges from a fresh M5.update()
    if (M5.BtnA.wasPressed()) paused = !paused;
    if (M5.BtnB.wasPressed()) {
      zoomIdx = (zoomIdx + 1) % (sizeof(ZOOMS) / sizeof(ZOOMS[0]));
    }
    auto t = M5.Touch.getDetail();
    if (t.wasPressed() && t.y < 220) {
      pendingMarker = nextMarker;
      nextMarker = nextMarker == 199 ? 1 : nextMarker + 1;  // 200+ reserved (piezo reset)
      M5.Display.fillRect(0, 0, 320, 4, TFT_GREEN);  // visual confirmation
      flashUntil = millis() + 200;
    }
  }
  if (flashUntil && millis() > flashUntil) {
    M5.Display.fillRect(0, 0, 320, 4, TFT_BLACK);
    flashUntil = 0;
  }

  if (!paused) drawColumns();
  else drawnHead = ringHead;
  drawBars();

  if (millis() - lastStatusMs >= 1000) {
    uint32_t tc = tickCount;
    rate = tc - lastTick;
    lastTick = tc;
    lastStatusMs = millis();
    drawStatus(rate);
  }
  delay(20);
}
