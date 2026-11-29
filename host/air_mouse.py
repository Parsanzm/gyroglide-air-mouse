import time

import serial
from pynput.mouse import Button, Controller

# Settings
PORT = "/dev/ttyACM0"
BAUD = 115200
CALIBRATION_SAMPLES = 150

# Pointer movement
DEAD_ZONE = 2.5
SENSITIVITY = 2.0
MAX_STEP = 40
GYRO_SCALE = 131.0

# Clicks with quick turns around the Z axis
TURN_THRESHOLD = 120.0
REARM_THRESHOLD = 40.0

INVERT_X = False
INVERT_Y = False

mouse = Controller()
ser = serial.Serial(PORT, BAUD, timeout=1)
time.sleep(2)
ser.reset_input_buffer()

print("AIR MOUSE STARTING")
print("Keep sensor still for calibration...")


def read_data():
    while True:
        line = ser.readline().decode("ascii", errors="ignore").strip()
        try:
            values = list(map(int, line.split(",")))
            if len(values) == 8:
                return values  # ax, ay, az, gx, gy, gz, left, right
        except ValueError:
            pass


# Calibrate gyroscope bias on all three axes; keep the hand still during calibration.
sum_x = sum_y = sum_z = 0
for _ in range(CALIBRATION_SAMPLES):
    ax, ay, az, gx, gy, gz, _, _ = read_data()
    sum_x += gx
    sum_y += gy
    sum_z += gz

bias_x = sum_x / CALIBRATION_SAMPLES
bias_y = sum_y / CALIBRATION_SAMPLES
bias_z = sum_z / CALIBRATION_SAMPLES

print("Calibration completed!")
print("Air Mouse is ready!\n")

last_time = time.monotonic()
fraction_x = 0.0
fraction_y = 0.0
turn_armed = True

try:
    while True:
        ax, ay, az, gx, gy, gz, _, _ = read_data()

        now = time.monotonic()
        dt = min(now - last_time, 0.05)
        last_time = now

        # Move the pointer based on rotation speed around the X and Y axes.
        rate_x = (gx - bias_x) / GYRO_SCALE
        rate_y = (gy - bias_y) / GYRO_SCALE
        if abs(rate_x) < DEAD_ZONE:
            rate_x = 0.0
        if abs(rate_y) < DEAD_ZONE:
            rate_y = 0.0

        dx = rate_y * dt * SENSITIVITY
        dy = rate_x * dt * SENSITIVITY
        if INVERT_X:
            dx = -dx
        if INVERT_Y:
            dy = -dy

        fraction_x += dx
        fraction_y += dy
        move_x = int(fraction_x)
        move_y = int(fraction_y)
        fraction_x -= move_x
        fraction_y -= move_y

        move_x = max(-MAX_STEP, min(MAX_STEP, move_x))
        move_y = max(-MAX_STEP, min(MAX_STEP, move_y))
        if move_x or move_y:
            mouse.move(move_x, move_y)

        # Trigger one click per quick turn; re-arm after the sensor slows down.
        rate_z = (gz - bias_z) / GYRO_SCALE
        if turn_armed and rate_z > TURN_THRESHOLD:
            mouse.click(Button.left)
            print("LEFT CLICK")
            turn_armed = False
        elif turn_armed and rate_z < -TURN_THRESHOLD:
            mouse.click(Button.right)
            print("RIGHT CLICK")
            turn_armed = False
        elif abs(rate_z) < REARM_THRESHOLD:
            turn_armed = True

except KeyboardInterrupt:
    print("\nAIR MOUSE STOPPED")
finally:
    ser.close()
