// PERPLEX hub firmware, frame v2 (Arduino Nano 33 BLE Sense Rev2)
//
// Samples 7 analog channels at 1 kHz and the onboard BMI270 at 100 Hz.
// Every 10 ms it sends one 162-byte frame, unchanged, on two paths at once:
//   - native USB (Serial) to the laptop, when a host has the port open (baud rate ignored)
//   - Serial1 (D1 = TX) at 460800 baud to the Core2 Port C (G13 = RX)
// Frame layout: docs/HOW_IT_WORKS.md section 3. The hub decides nothing.
//
// Board: "Arduino Nano 33 BLE" (Arduino Mbed OS Nano Boards core). Library: Arduino_BMI270_BMM150.

#include <Arduino_BMI270_BMM150.h>

// ---- which channels are wired. Bit i = channel i. Unwired channels are sent as 0.
// Channel order: 0 piezo1 (A0), 1 piezo2 (A1), 2 piezo3 (A2), 3 piezo4 (A3), 4 FSR (A6), 5 pulse (A7), 6 flex (A4)
static const uint8_t CONNECTED = 0b0100111;   // piezo 1-3 (A0-A2) + pulse (A7). First test: 0b0000001

static const uint8_t PINS[7] = {A0, A1, A2, A3, A6, A7, A4};
static const int NCH = 7;           // analog channels
static const int NS = 10;           // samples per frame
static const int FRAME = 162;       // bytes
static const int OFF_T0 = 4, OFF_AN = 8, OFF_IMU = 148, OFF_CRC = 160;
static const uint32_t PERIOD_US = 1000;   // 1 kHz
static const int TX_CHUNK = 20;           // bytes to Serial1 per sample (20 B at 460800 = 0.43 ms)

static uint8_t frame[FRAME];
static uint8_t txbuf[FRAME];
static int txLen = 0, txPos = 0;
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

static void readImu() {
  // accel in mg, gyro in 0.1 deg/s (int16, little-endian). Zeros if the IMU did not start.
  float ax = 0, ay = 0, az = 0, gx = 0, gy = 0, gz = 0;
  if (imuOk) {
    if (IMU.accelerationAvailable()) IMU.readAcceleration(ax, ay, az);   // g
    if (IMU.gyroscopeAvailable()) IMU.readGyroscope(gx, gy, gz);         // deg/s
  }
  int16_t v[6] = {sat16(ax * 1000), sat16(ay * 1000), sat16(az * 1000),
                  sat16(gx * 10), sat16(gy * 10), sat16(gz * 10)};
  for (int i = 0; i < 6; i++) put16(frame + OFF_IMU + 2 * i, (uint16_t)v[i]);
}

void setup() {
  Serial.begin(115200);      // native USB: the number is ignored
  Serial1.begin(460800);     // to Core2 Port C
  analogReadResolution(12);  // 0..4095 over 0..3.3 V
  imuOk = IMU.begin();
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

  // trickle the previous frame out to the Core2, a few bytes per sample, so the UART never stalls sampling
  if (txPos < txLen) {
    int n = min(TX_CHUNK, txLen - txPos);
    Serial1.write(txbuf + txPos, n);
    txPos += n;
  }

  if (s == NS) {
    readImu();
    put16(frame + 2, seq);
    put16(frame + OFF_CRC, crc16(frame + 2, OFF_CRC - 2));   // bytes 2..159
    if (Serial) Serial.write(frame, FRAME);                    // only when the laptop has the port open
    memcpy(txbuf, frame, FRAME);
    txLen = FRAME;
    txPos = 0;
    seq++;
    s = 0;
  }
}
