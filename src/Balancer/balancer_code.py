import vex
from vex import *

#--------------------Setup-----------------------------------------------------------------------------------------------------
brain = Brain()
controller = Controller()

# Renamed for clarity (verify which port is physically on your left vs. right side)
left_motor = vex.Motor(vex.Ports.PORT19, vex.GearSetting.RATIO_18_1, True)
right_motor = vex.Motor(vex.Ports.PORT10, vex.GearSetting.RATIO_18_1, False)
inertial = vex.Inertial(vex.Ports.PORT9)

#--------------------Calibration----------------------------------------------------------------------------------------------
inertial.calibrate()
brain.screen.clear_screen()
brain.screen.set_cursor(1, 1)
brain.screen.print("Inertial Sensor is Calibrating")
wait(2, SECONDS)
brain.screen.clear_screen()

#--------------------Controllers---------------------------------------------------------------------------------------------
base_target = 0.45   # Your tuned stationary balance point
max_tilt = 2.5       # Max degrees to lean when driving forward/backward
max_turn = 3.0       # Max volts added/subtracted for turning

Kp = 1.325
Ki = 0.07
Kd = 0.08            # Tip: try lowering to ~0.025 if standing jitter is still high

delta_t = 0.01       # Loop duration (10 ms)
prev_error = 0
integral = 0


def read_roll():
    return inertial.orientation(vex.OrientationType.ROLL, DEGREES)


def calc_output(error):
    return Kp * error


while True:
    # 1. Read sensor & controller sticks
    roll = read_roll()

    joy_forward = controller.axis3.position()
    if abs(joy_forward) < 5:
        joy_forward = 0

    joy_turn = controller.axis1.position()
    if abs(joy_turn) < 5:
        joy_turn = 0

    # 2. Shift balance target based on forward/backward stick
    drive_offset = (joy_forward / 100.0) * max_tilt
    current_target = base_target + drive_offset
    error = current_target - roll

    # 3. PID balance calculation
    P_output = calc_output(error)

    delta_e = error - prev_error
    derivative = delta_e / delta_t  # Degrees/Sec
    D_output = Kd * derivative

    integral += error * delta_t
    if (error * prev_error) < 0:
        integral = 0
    I_output = integral * Ki

    balance_output = P_output + I_output + D_output

    # 4. Combine balance voltage + differential turn voltage
    turn_output = (joy_turn / 100.0) * max_turn
    left_output = balance_output + turn_output
    right_output = balance_output - turn_output

    # 5. Clamp both motors individually to -12..12 V
    if left_output > 12:
        left_output = 12
    elif left_output < -12:
        left_output = -12

    if right_output > 12:
        right_output = 12
    elif right_output < -12:
        right_output = -12

    # 6. Tip-over safety shutoff
    if abs(roll) >= 35:
        left_motor.stop()
        right_motor.stop()
        break

    # 7. Spin left and right wheels independently
    left_motor.spin(FORWARD, left_output, VOLT)
    right_motor.spin(FORWARD, right_output, VOLT)

    wait(10, MSEC)
    prev_error = error





'''
Roll: Lean forward and back
Pitch side to side:
Yaw: Turning
'''
