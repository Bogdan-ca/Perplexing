// PERPLEX hub firmware, frame v2 (Arduino Nano 33 BLE Sense Rev2)
//
// Samples 7 analog channels at 1 kHz and the onboard BMI270 at 100 Hz.
// Every 10 ms it sends one 162-byte frame, unchanged, on two paths at once:
//   - native USB (Serial) to the laptop, when a host has the port open (baud rate ignored)
//   - the board's TX pin (P1.03) at 460800 baud to the Core2 Port C, sent by the UARTE's DMA in the background
// Frame layout: docs/HOW_IT_WORKS.md section 3. The hub decides nothing.
//
// Timing (measured 6 Dec 2026): the library's IMU read took ~10.7 ms and a blocking Serial1 write of one
// frame ~4.9 ms, so the loop only reached ~52 frames/s. Now the IMU is one 12-byte I2C burst at 400 kHz,
// the UART sends by DMA, and each slow job gets its own 1 ms slot, so sampling stays on time.
// Measured through the Core2 (6 Dec 2026): 100.8 frames/s, 0 CRC errors, 0 gaps, spacing 10000 +- 31 us.
//
// Board: "Arduino Nano 33 BLE" (Arduino Mbed OS Nano Boards core). Library: Arduino_BMI270_BMM150 (only to set up the IMU).

#include <Arduino_BMI270_BMM150.h>
#include <Wire.h>

// ---- which channels are wired. Bit i = channel i. Unwired channels are sent as 0.
// Channel order: 0 piezo1 (A0), 1 piezo2 (A1), 2 piezo3 (A2), 3 piezo4 (A3), 4 FSR (A6), 5 pulse (A7), 6 flex (A4)
static const uint8_t CONNECTED = 0b0100111;   // piezo 1-3 (A0-A2) + pulse (A7). First test: 0b0000001

static const uint8_t PINS[7] = {A0, A1, A2, A3, A6, A7, A4};
static const int NCH = 7;           // analog channels
static const int NS = 10;           // samples per frame
static const int FRAME = 162;       // bytes
static const int OFF_T0 = 4, OFF_AN = 8, OFF_IMU = 148, OFF_CRC = 160;
static const uint32_t PERIOD_US = 1000;   // 1 kHz
static const int SLOT_IMU = 5;            // sample slot in which the IMU is read
static const int SLOT_USB = 1;            // sample slot in which the previous frame goes out on USB

// BMI270 on the internal bus (Wire1), set up by the library: accel +-4 g, gyro +-2000 dps, 100 Hz
static const uint8_t BMI270_ADDR = 0x68;
static const uint8_t BMI270_DATA = 0x0C;   // ACC_X_LSB .. GYR_Z_MSB, 12 bytes

// UART to the Core2 by DMA. UARTE0 belongs to the core's Serial1, which is never started here.
static NRF_UARTE_Type *const HUB_UART = NRF_UARTE1;
static const uint32_t TX_PORT = 1, TX_PIN = 3;   // P1.03 = the board's TX pin

static uint8_t frame[FRAME];
static uint8_t uartBuf[FRAME];   // read by the DMA while a frame is going out: never touch it then
static uint8_t usbBuf[FRAME];
static bool uartStarted = false, usbPending = false;
static uint32_t uartSkipped = 0;
static uint16_t seq = 0;
static int s = 0;
static uint32_t nextT;
static bool imuOk = false;

static void put16(uint8_t *p, uint16_t v) { p[0] = v & 0xFF; p[1] = v >> 8; }
static void put32(uint8_t *p, uint32_t v) { for (int i = 0; i < 4; i++) p[i] = (v >> (8 * i)) & 0xFF; }

static int16_t sat16(float v) {
  if (v > 32767.0f) return 32767;
  if (v < -32768.0f) return -32768;
  return (int16_t)lroundf(v);
}

// CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF, no reflection, no final xor
static uint16_t crc16(const uint8_t *d, int n) {
  uint16_t c = 0xFFFF;
  for (int i = 0; i < n; i++) {
    c ^= (uint16_t)d[i] << 8;
    for (int b = 0; b < 8; b++) c = (c & 0x8000) ? (c << 1) ^ 0x1021 : (c << 1);
  }
  return c;
}

static void uartBegin() {
  NRF_P1->OUTSET = 1u << TX_PIN;   // idle high
  NRF_P1->DIRSET = 1u << TX_PIN;
  HUB_UART->ENABLE = UARTE_ENABLE_ENABLE_Disabled;
  HUB_UART->PSEL.TXD = (TX_PORT << 5) | TX_PIN;
  HUB_UART->PSEL.RXD = 0xFFFFFFFF;
  HUB_UART->PSEL.RTS = 0xFFFFFFFF;
  HUB_UART->PSEL.CTS = 0xFFFFFFFF;
  HUB_UART->CONFIG = 0;   // 8N1, no flow control
  HUB_UART->BAUDRATE = UARTE_BAUDRATE_BAUDRATE_Baud460800;
  HUB_UART->ENABLE = UARTE_ENABLE_ENABLE_Enabled;
}

static bool uartIdle() { return !uartStarted || HUB_UART->EVENTS_ENDTX; }

static void uartSend(const uint8_t *buf, int n) {
  HUB_UART->EVENTS_ENDTX = 0;
  HUB_UART->TXD.PTR = (uint32_t)buf;
  HUB_UART->TXD.MAXCNT = n;
  HUB_UART->TASKS_STARTTX = 1;
  uartStarted = true;
}

static void readImu() {
  // accel in mg, gyro in 0.1 deg/s (int16, little-endian). Zeros if the IMU did not start or the read failed.
  int16_t v[6] = {0, 0, 0, 0, 0, 0};
  if (imuOk) {
    Wire1.beginTransmission(BMI270_ADDR);
    Wire1.write(BMI270_DATA);
    if (Wire1.endTransmission() == 0 && Wire1.requestFrom(BMI270_ADDR, 12) == 12) {
      int16_t a[3], g[3];
      for (int i = 0; i < 3; i++) a[i] = (int16_t)(Wire1.read() | (Wire1.read() << 8));
      for (int i = 0; i < 3; i++) g[i] = (int16_t)(Wire1.read() | (Wire1.read() << 8));
      // Same axes as the library on this board (x = -y_raw, y = -x_raw, z = z_raw).
      // 4 g range = 8192 LSB/g; 2000 dps range = 16.384 LSB/dps.
      v[0] = sat16(-a[1] * (1000.0f / 8192.0f));
      v[1] = sat16(-a[0] * (1000.0f / 8192.0f));
      v[2] = sat16(a[2] * (1000.0f / 8192.0f));
      v[3] = sat16(-g[1] * (10.0f / 16.384f));
      v[4] = sat16(-g[0] * (10.0f / 16.384f));
      v[5] = sat16(g[2] * (10.0f / 16.384f));
    }
  }
  for (int i = 0; i < 6; i++) put16(frame + OFF_IMU + 2 * i, (uint16_t)v[i]);
}

void setup() {
  Serial.begin(115200);      // native USB: the number is ignored
  uartBegin();               // to Core2 Port C
  analogReadResolution(12);  // 0..4095 over 0..3.3 V
  imuOk = IMU.begin();
  Wire1.setClock(400000);
  frame[0] = 0xA5;
  frame[1] = 0x5A;
  nextT = micros() + PERIOD_US;
}

void loop() {
  // wait for the next sample time (absolute schedule, so the average rate stays exactly 1 kHz)
  while ((int32_t)(micros() - nextT) < 0) {}
  uint32_t t = micros();
  if ((int32_t)(t - nextT) > 5000) nextT = t;   // fell far behind: resync instead of bursting
  nextT += PERIOD_US;

  if (s == 0) put32(frame + OFF_T0, t);
  for (int ch = 0; ch < NCH; ch++) {
    uint16_t v = (CONNECTED >> ch) & 1 ? analogRead(PINS[ch]) : 0;
    put16(frame + OFF_AN + 2 * (s * NCH + ch), v);
  }
  s++;

  // at most one slow job per 1 ms slot
  if (s == SLOT_USB && usbPending) {
    if (Serial) Serial.write(usbBuf, FRAME);   // only when the laptop has the port open
    usbPending = false;
  } else if (s == SLOT_IMU) {
    readImu();
  } else if (s == NS) {
    put16(frame + 2, seq);
    put16(frame + OFF_CRC, crc16(frame + 2, OFF_CRC - 2));   // bytes 2..159
    memcpy(usbBuf, frame, FRAME);
    usbPending = true;
    if (uartIdle()) {   // a frame takes 3.5 ms on the wire, so the previous one is always done by now
      memcpy(uartBuf, frame, FRAME);
      uartSend(uartBuf, FRAME);
    } else {
      uartSkipped++;
    }
    seq++;
    s = 0;
  }
}
