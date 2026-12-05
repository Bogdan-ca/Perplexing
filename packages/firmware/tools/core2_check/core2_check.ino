// Core2 health check: board type, internal I2C devices (AWS edition = ATECC608),
// IMU, battery, touch. Output goes to the screen and to Serial at 115200.
// Arduino IDE: board "M5Core2" (M5Stack boards package), library "M5Unified".
#include <Wire.h>
#include <M5Unified.h>

static bool found[128];

static const char* devName(uint8_t a) {
  switch (a) {
    case 0x34: return "AXP192 power";
    case 0x35: return "ATECC608 -> AWS!";
    case 0x6A: return "ATECC608 (custom) -> AWS!";
    case 0x38: return "FT6336 touch";
    case 0x51: return "BM8563 RTC";
    case 0x68: return "MPU6886 IMU";
    default:   return "?";
  }
}

void setup() {
  // 1) Raw scan of the internal bus (SDA 21, SCL 22) before M5Unified takes it.
  //    The ATECC608 sleeps, so wake it first: writing to address 0x00 holds SDA
  //    low long enough to wake it.
  Wire.begin(21, 22, 100000);
  Wire.beginTransmission(0x00);
  Wire.endTransmission();
  delay(3);
  for (uint8_t a = 8; a < 120; a++) {
    Wire.beginTransmission(a);
    found[a] = (Wire.endTransmission() == 0);
  }
  Wire.end();

  // 2) Bring up the board and report.
  auto cfg = M5.config();
  M5.begin(cfg);
  Serial.begin(115200);
  M5.Display.setTextSize(2);

  bool isCore2 = (M5.getBoard() == m5::board_t::board_M5StackCore2);
  M5.Display.printf("%s\n", isCore2 ? "Core2: OK" : "NU e Core2?!");
  Serial.printf("board id=%d core2=%d\n", (int)M5.getBoard(), isCore2);

  bool aws = false;
  for (uint8_t a = 8; a < 120; a++) {
    if (!found[a]) continue;
    M5.Display.printf("0x%02X %s\n", a, devName(a));
    Serial.printf("i2c 0x%02X %s\n", a, devName(a));
    if (a == 0x35 || a == 0x6A) aws = true;
  }
  M5.Display.printf("AWS (ATECC608): %s\n", aws ? "DA" : "nu");
  M5.Display.printf("IMU: %s\n", M5.Imu.isEnabled() ? "da" : "NU (lipseste Core2_Ext?)");
  M5.Display.printf("Baterie: %d%%\n", M5.Power.getBatteryLevel());
  M5.Display.println("Atinge ecranul / misca-l");
  M5.Power.setVibration(150); delay(200); M5.Power.setVibration(0);  // vibration test
}

void loop() {
  M5.update();
  if (M5.Touch.getCount()) {  // touch test: draws green dots
    auto t = M5.Touch.getDetail();
    M5.Display.fillCircle(t.x, t.y, 4, TFT_GREEN);
  }
  if (M5.Imu.update()) {      // IMU test: live accelerometer in the bottom line
    auto d = M5.Imu.getImuData();
    M5.Display.fillRect(0, 220, 320, 20, TFT_BLACK);
    M5.Display.setCursor(0, 220);
    M5.Display.printf("acc %.2f %.2f %.2f", d.accel.x, d.accel.y, d.accel.z);
  }
  delay(20);
}
