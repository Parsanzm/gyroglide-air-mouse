<div align="center">

# 🖱️ GyroGlide

### A Gesture-Controlled Air Mouse

**Move your cursor with natural hand movements. Click with a quick wrist turn.**

![Arduino](https://img.shields.io/badge/Arduino-Mega%202560-00979D?logo=arduino&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Sensor](https://img.shields.io/badge/Sensor-MPU6050-orange)

</div>

GyroGlide reads motion data from an MPU6050 with an Arduino Mega 2560 and streams it to a Python application over USB. The Python app translates the sensor data into cursor movement and mouse clicks.

## ✨ Features

- Move the cursor by rotating your hand; gyroscope X and Y control pointer movement.
- Trigger left and right clicks with quick turns in opposite directions around the Z axis.
- Calibrate gyroscope bias automatically at startup.
- Stream sensor data over USB using a simple CSV format.
- Tune sensitivity, dead zone, movement limits, and axis direction.

## 🧰 Hardware

- Arduino Mega 2560 based on the ATmega2560 microcontroller
- MPU6050 module
- Two push buttons, optional
- Jumper wires and a USB cable
- Computer running Python 3.9 or newer

## 🔌 Wiring

| Component | Module pin | Arduino Mega 2560 |
|---|---:|---:|
| MPU6050 | VCC | 5V |
| MPU6050 | GND | GND |
| MPU6050 | SDA | 20 (SDA) |
| MPU6050 | SCL | 21 (SCL) |
| Optional left button | One terminal | 22 |
| Optional right button | One terminal | 23 |

Connect the other terminal of each button to GND. The firmware configures the button pins as `INPUT_PULLUP`. Button states are included in the serial stream, but the current Python app uses gyro turns for clicking.

This project uses the wiring `VCC → 5V`. Check the voltage requirements of your specific breakout board if it behaves unexpectedly or uses a different power circuit.

## 📁 Project Structure

```text
gyroglide-air-mouse/
├── README.md
├── .gitignore
├── requirements.txt
├── firmware/
│   └── air_mouse.ino
└── host/
    └── air_mouse.py
```

## 🚀 Getting Started

### 1. Upload the Arduino firmware

1. Open `firmware/air_mouse.ino` in the Arduino IDE.
2. Select **Arduino Mega or Mega 2560** and the correct serial port.
3. Upload the sketch.
4. Close the Serial Monitor after uploading so Python can access the port.

### 2. Install Python dependencies

From the project directory, create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it and install the requirements.

**Linux / macOS:**

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 3. Configure the serial port

Set `PORT` in `host/air_mouse.py` to the serial port used by your Arduino.

**Windows:** Arduino ports use names such as `COM3` or `COM4`. Find the port in **Device Manager → Ports (COM & LPT)**, then set it in the Python file, for example:

```python
PORT = "COM3"
```

**Linux:** The default is `/dev/ttyACM0`. Find the device with:

```bash
ls /dev/ttyACM* /dev/ttyUSB* 2>/dev/null
```

If you get a permission error, the preferred persistent fix on many Linux distributions is to add your user to the `dialout` group, then sign out and back in:

```bash
sudo usermod -a -G dialout "$USER"
```

As a temporary workaround for `/dev/ttyACM0`, you can also run:

```bash
sudo chmod a+rw /dev/ttyACM0
```

This grants every local user read/write access to that device and usually resets when the board is unplugged or the system restarts. Prefer the `dialout` group method when possible.

### 4. Run GyroGlide

```bash
python host/air_mouse.py
```

Keep your hand and sensor still during startup calibration. Press `Ctrl+C` to stop the application.

## 🎮 Controls

| Hand movement | Result |
|---|---|
| Rotate around the X/Y axes | Move the pointer |
| Quick turn in one direction around Z | Left click |
| Quick turn in the opposite direction around Z | Right click |

Axis direction depends on sensor mounting. If pointer movement is reversed, toggle `INVERT_X` or `INVERT_Y` in the Python file. If left and right clicks are swapped, swap the two click actions in that file.

## ⚙️ Tuning

Adjust these values near the top of `host/air_mouse.py`:

| Setting | Purpose |
|---|---|
| `DEAD_ZONE` | Ignore small gyroscope noise |
| `SENSITIVITY` | Change pointer speed |
| `MAX_STEP` | Limit pointer movement per update |
| `TURN_THRESHOLD` | Minimum turn speed required to click |
| `REARM_THRESHOLD` | How much the sensor must slow before another click can trigger |

## 🧵 Serial Data Format

The Arduino sends eight comma-separated values per line:

```text
AX,AY,AZ,GX,GY,GZ,LEFT,RIGHT
```

Gyroscope values are raw MPU6050 counts. With the configured ±250 degrees-per-second range, Python uses a scale factor of `131.0` counts per degree per second.

## 🛠️ Troubleshooting

- **Cannot connect to the port:** Check `PORT` and close the Arduino Serial Monitor.
- **Linux permission error:** Check your user's serial-port permissions.
- **Cursor drifts while still:** Keep the sensor still during startup and increase `DEAD_ZONE` slightly.
- **Pointer is too slow or too fast:** Adjust `SENSITIVITY`.
- **Accidental clicks:** Increase `TURN_THRESHOLD`.
- **No serial data:** Check SDA/SCL wiring, power, I²C address `0x68`, and baud rate `115200`.

## 🤝 Contributing

Found a bug or have an idea? Open an issue. To contribute code, create a branch and submit a pull request.

## 📄 License

No license has been selected yet. Add a license file before publishing if you want to define how others may use and redistribute this project.
