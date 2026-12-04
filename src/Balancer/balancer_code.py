import vex
from vex import *

# -------------------- Setup --------------------------------------------------
brain = Brain()
controller = Controller(PRIMARY)

# Verify which port is physically on your left vs. right side
left_motor = vex.Motor(vex.Ports.PORT19, vex.GearSetting.RATIO_18_1, True)
right_motor = vex.Motor(vex.Ports.PORT10, vex.GearSetting.RATIO_18_1, False)
inertial = vex.Inertial(vex.Ports.PORT9)

# -------------------- Controllers --------------------------------------------
base_target = 0.71   # Stationary balance point
max_tilt = 2.5       # Max degrees to lean when driving forward/backward
max_turn = 3.0       # Max volts added/subtracted for turning

Kp = 1.3
Ki = 0.07
Kd = 0.08            # Lower to ~0.025 if standing jitter is still high

delta_t = 0.01       # Loop duration (10 ms)
prev_error = 0.0
integral = 0.0


def read_roll():
    return inertial.orientation(vex.OrientationType.ROLL, DEGREES)


def calc_output(error):
    return Kp * error


# -------------------- Calibration --------------------------------------------
inertial.calibrate()
brain.screen.clear_screen()
brain.screen.set_cursor(1, 1)
brain.screen.print("Inertial Sensor is Calibrating...")

# Wait until calibration finishes completely
while inertial.is_calibrating():
    wait(20, MSEC)

# Wait for button press so wheels don't spin while leaning against the wall
brain.screen.clear_screen()
brain.screen.set_cursor(1, 1)
brain.screen.print("Ready! Stand robot up & press A")

while not controller.buttonA.pressing():
    wait(20, MSEC)

brain.screen.clear_screen()
brain.screen.set_cursor(1, 1)
brain.screen.print("Balancing Active")

# -------------------- Main PID + Drive Loop ----------------------------------
while True:
    # 1. Read sensor & controller sticks
    current_roll = read_roll()

    joy_forward = controller.axis3.position()
    if abs(joy_forward) < 5.0:
        joy_forward = 0.0

    joy_turn = controller.axis1.position()
    if abs(joy_turn) < 5.0:
        joy_turn = 0.0

    # 2. Shift balance target based on forward/backward stick
    drive_offset = (joy_forward / 100.0) * max_tilt
    current_target = base_target + drive_offset
    error = current_target - current_roll

    # 3. PID balance calculation
    P_output = calc_output(error)

    delta_e = error - prev_error
    derivative = delta_e / delta_t  # Degrees/Sec
    D_output = Kd * derivative

    integral += error * delta_t
    if (error * prev_error) < 0.0:
        integral = 0.0
    I_output = integral * Ki

    balance_output = P_output + I_output + D_output

    # 4. Combine balance voltage + differential turn voltage
    turn_output = (joy_turn / 100.0) * max_turn
    left_output = balance_output + turn_output
    right_output = balance_output - turn_output

    # 5. Clamp both motors individually to -12..12 V
    if left_output > 12.0:
        left_output = 12.0
    elif left_output < -12.0:
        left_output = -12.0

    if right_output > 12.0:
        right_output = 12.0
    elif right_output < -12.0:
        right_output = -12.0

    # 6. Tip-over safety shutoff
    if abs(current_roll) >= 35.0:
        left_motor.stop()
        right_motor.stop()
        break

    # 7. Spin left and right wheels independently
    left_motor.spin(FORWARD, left_output, VOLT)
    right_motor.spin(FORWARD, right_output, VOLT)

    wait(10, MSEC)
    prev_error = error
