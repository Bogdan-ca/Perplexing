// PERPLEX Core2 pass-through (hackathon mode)
//
// Powers the hub from Port C (5 V), reads the hub's 162-byte frames on Port C
// (G14 = RX, G13 = TX, 460800 baud) and forwards every byte UNCHANGED to USB at 921600 baud.
// No judging, no signing, no BLE: the laptop records and runs the model.
// If the counter on the screen stays at 0, swap RX_PIN and TX_PIN.
//
// Debug screen: it also reads the frames it forwards (sync A5 5A, CRC-16/CCITT-FALSE, layout in
// docs/HOW_IT_WORKS.md section 3) and shows frames/s, CRC errors and one bar per piezo.
// Each bar spans 0..4095 (0..3.3 V) with a tick at the middle (2048 = 1.65 V, the rest level).
// The coloured span is min..max of the last 100 ms, the white line is the mean.
// Forwarding never waits for the screen: the screen only reads a copy of the bytes.

#include <M5Unified.h>

// Verified 5 Dec 2026: yellow wire on hub RX0, white on hub TX1 -> the hub's TX arrives on G14.
static const int RX_PIN = 14;
static const int TX_PIN = 13;
static const uint32_t HUB_BAUD = 460800;
static const uint32_t USB_BAUD = 921600;

static const int FRAME = 162, NCH = 7, NS = 10, OFF_AN = 8, OFF_CRC = 160;
static const int NPIEZO = 3;   // channels 0..2 = piezo 1..3 on A0..A2
static const uint32_t BAR_MS = 100;

static uint8_t buf[1024];
static uint32_t bytesThisSec = 0, lastShow = 0;

// frame parser state
static uint8_t fr[FRAME];
static int fpos = 0;
static uint32_t framesThisSec = 0, crcErrThisSec = 0;

// piezo stats over the current 100 ms window
static uint16_t pMin[NPIEZO], pMax[NPIEZO];
static uint32_t pSum[NPIEZO], pCount = 0, lastBars = 0;

static M5Canvas row(&M5.Display);

static uint16_t crc16(const uint8_t *d, int n) {
  uint16_t c = 0xFFFF;
  for (int i = 0; i < n; i++) {
    c ^= (uint16_t)d[i] << 8;
    for (int b = 0; b < 8; b++) c = (c & 0x8000) ? (c << 1) ^ 0x1021 : (c << 1);
  }
  return c;
}

static void resetStats() {
  for (int i = 0; i < NPIEZO; i++) { pMin[i] = 4095; pMax[i] = 0; pSum[i] = 0; }
  pCount = 0;
}

static void onFrame() {
  uint16_t got = fr[OFF_CRC] | (fr[OFF_CRC + 1] << 8);
  if (crc16(fr + 2, OFF_CRC - 2) != got) { crcErrThisSec++; return; }
  framesThisSec++;
  for (int s = 0; s < NS; s++) {
    for (int ch = 0; ch < NPIEZO; ch++) {
      const uint8_t *p = fr + OFF_AN + 2 * (s * NCH + ch);
      uint16_t v = p[0] | (p[1] << 8);
      if (v < pMin[ch]) pMin[ch] = v;
      if (v > pMax[ch]) pMax[ch] = v;
      pSum[ch] += v;
    }
    pCount++;
  }
}

static void parse(const uint8_t *d, int n) {
  for (int i = 0; i < n; i++) {
    uint8_t b = d[i];
    if (fpos == 0) { if (b == 0xA5) fr[fpos++] = b; continue; }
    if (fpos == 1) {
      if (b == 0x5A) fr[fpos++] = b;
      else fpos = (b == 0xA5) ? 1 : 0;
      continue;
    }
    fr[fpos++] = b;
    if (fpos == FRAME) { onFrame(); fpos = 0; }
  }
}

static int barX(int v) { return 36 + (int)((int32_t)v * 280 / 4096); }

static void drawBars() {
  for (int ch = 0; ch < NPIEZO; ch++) {
    row.fillSprite(TFT_BLACK);
    row.setTextSize(2);
    row.setTextColor(TFT_WHITE);
    row.setCursor(0, 2);
    row.printf("P%d", ch + 1);
    row.fillRect(36, 0, 280, 20, 0x2104);                  // bar background
    row.drawFastVLine(barX(2048), 0, 20, TFT_DARKGREY);    // rest level
    if (pCount == 0) {
      row.setTextSize(1);
      row.setCursor(36, 24);
      row.print("no frames");
    } else {
      int mean = pSum[ch] / pCount, p2p = pMax[ch] - pMin[ch];
      uint16_t col = p2p < 60 ? TFT_DARKGREEN : (p2p < 600 ? TFT_CYAN : TFT_ORANGE);
      int x0 = barX(pMin[ch]), x1 = barX(pMax[ch]);
      row.fillRect(x0, 3, max(2, x1 - x0 + 1), 14, col);
      row.fillRect(barX(mean) - 1, 0, 3, 20, TFT_WHITE);
      row.setTextSize(1);
      row.setCursor(36, 24);
      row.printf("mean %4d (%.2f V)  move %4d", mean, mean * 3.3f / 4095.0f, p2p);
    }
    row.pushSprite(0, 112 + ch * 40);
  }
}

void setup() {
  auto cfg = M5.config();
  cfg.serial_baudrate = USB_BAUD;   // M5.begin opens Serial (USB) at this rate
  M5.begin(cfg);
  M5.Power.setExtOutput(true);      // 5 V on the Grove ports, also when running from the battery

  Serial2.setRxBufferSize(8192);
  Serial2.begin(HUB_BAUD, SERIAL_8N1, RX_PIN, TX_PIN);

  M5.Display.setTextSize(2);
  M5.Display.println("PERPLEX pass-through");
  M5.Display.println("hub -> USB 921600");
  row.setColorDepth(16);
  row.createSprite(320, 36);
  resetStats();
}

void loop() {
  int n = Serial2.available();
  if (n > 0) {
    if (n > (int)sizeof(buf)) n = sizeof(buf);
    n = Serial2.readBytes(buf, n);
    Serial.write(buf, n);
    bytesThisSec += n;
    parse(buf, n);
  }
  uint32_t now = millis();
  if (now - lastBars >= BAR_MS) {
    drawBars();
    resetStats();
    lastBars = now;
  }
  if (now - lastShow >= 1000) {
    // expected: 16200 bytes/s (100 frames of 162 bytes)
    M5.Display.fillRect(0, 50, 320, 56, TFT_BLACK);
    M5.Display.setTextSize(2);
    M5.Display.setCursor(0, 50);
    M5.Display.printf("%lu B/s  (want 16200)\n", (unsigned long)bytesThisSec);
    M5.Display.printf("%lu fr/s  CRC err %lu", (unsigned long)framesThisSec, (unsigned long)crcErrThisSec);
    bytesThisSec = 0;
    framesThisSec = 0;
    crcErrThisSec = 0;
    lastShow = now;
  }
}
