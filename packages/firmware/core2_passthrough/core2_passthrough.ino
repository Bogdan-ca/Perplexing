// PERPLEX Core2 pass-through (hackathon mode)
//
// Powers the hub from Port C (5 V), reads the hub's 162-byte frames on Port C
// (G13 = RX, G14 = TX, 460800 baud) and forwards every byte UNCHANGED to USB at 921600 baud.
// No judging, no signing, no BLE: the laptop records and runs the model.
// If the counter on the screen stays at 0, swap RX_PIN and TX_PIN (Grove colours of G13/G14 not verified).

#include <M5Unified.h>

static const int RX_PIN = 13;
static const int TX_PIN = 14;
static const uint32_t HUB_BAUD = 460800;
static const uint32_t USB_BAUD = 921600;

static uint8_t buf[1024];
static uint32_t bytesThisSec = 0, lastShow = 0;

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
}

void loop() {
  int n = Serial2.available();
  if (n > 0) {
    if (n > (int)sizeof(buf)) n = sizeof(buf);
    n = Serial2.readBytes(buf, n);
    Serial.write(buf, n);
    bytesThisSec += n;
  }
  uint32_t now = millis();
  if (now - lastShow >= 1000) {
    // expected: 16200 bytes/s (100 frames of 162 bytes)
    M5.Display.fillRect(0, 60, 320, 40, TFT_BLACK);
    M5.Display.setCursor(0, 60);
    M5.Display.printf("%lu B/s  (want 16200)", (unsigned long)bytesThisSec);
    bytesThisSec = 0;
    lastShow = now;
  }
}
