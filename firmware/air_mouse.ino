#include <Wire.h>

#define MPU_ADDR 0x68

// Button states are sent for compatibility; the Python app uses Z-axis turns for clicks.
#define LEFT_BUTTON  22
#define RIGHT_BUTTON 23

int16_t ax, ay, az, gx, gy, gz;

void setup() {
  Serial.begin(115200);
  Wire.begin();

  pinMode(LEFT_BUTTON, INPUT_PULLUP);
  pinMode(RIGHT_BUTTON, INPUT_PULLUP);

  // Wake up the MPU6050.
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x6B);
  Wire.write(0x00);
  byte error = Wire.endTransmission();
  if (error != 0) {
    while (true) {}
  }

  // Gyroscope range: ±250 degrees per second.
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x1B);
  Wire.write(0x00);
  Wire.endTransmission();

  // Low-pass filter.
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x1A);
  Wire.write(0x03);
  Wire.endTransmission();
}

void loop() {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x3B);  // Start at accelerometer data; gyroscope data follows.
  Wire.endTransmission(false);
  Wire.requestFrom(MPU_ADDR, 14, true);

  if (Wire.available() == 14) {
    ax = (int16_t)((Wire.read() << 8) | Wire.read());
    ay = (int16_t)((Wire.read() << 8) | Wire.read());
    az = (int16_t)((Wire.read() << 8) | Wire.read());
    Wire.read(); Wire.read();  // Discard temperature; it is not used by the mouse app.
    gx = (int16_t)((Wire.read() << 8) | Wire.read());
    gy = (int16_t)((Wire.read() << 8) | Wire.read());
    gz = (int16_t)((Wire.read() << 8) | Wire.read());

    int leftButton = !digitalRead(LEFT_BUTTON);
    int rightButton = !digitalRead(RIGHT_BUTTON);

    // Serial format: AX,AY,AZ,GX,GY,GZ,LEFT,RIGHT
    Serial.print(ax); Serial.print(',');
    Serial.print(ay); Serial.print(',');
    Serial.print(az); Serial.print(',');
    Serial.print(gx); Serial.print(',');
    Serial.print(gy); Serial.print(',');
    Serial.print(gz); Serial.print(',');
    Serial.print(leftButton); Serial.print(',');
    Serial.println(rightButton);
  }

  delay(10);
}
