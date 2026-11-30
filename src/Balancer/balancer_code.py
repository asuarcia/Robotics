import vex
from vex import *

#--------------------Setup-----------------------------------------------------------------------------------------------------
brain = Brain()
motor_group_10_motor_a = vex.Motor(vex.Ports.PORT19, vex.GearSetting.RATIO_18_1, True)
motor_group_10_motor_b = vex.Motor(vex.Ports.PORT10, vex.GearSetting.RATIO_18_1, False)
motor_wheels = MotorGroup(motor_group_10_motor_a, motor_group_10_motor_b)
inertial = vex.Inertial(vex.Ports.PORT9)

#--------------------Calibration----------------------------------------------------------------------------------------------
inertial.calibrate()
brain.screen.clear_screen()
brain.screen.set_cursor(1,1)
brain.screen.print("Inertial Sensor is Calibrating")
wait(2, SECONDS)
brain.screen.clear_screen()
#--------------------Controllers---------------------------------------------------------------------------------------------

# P (Proportion)--------------------------------

target = 0.45 #Balance point (If doesn't work then: 0.9-1.2)
Kp = 1.325 # Test for num in volts/degree (to move one degree use x volts)
Kd = 0.08
delta_t = 0.01 # Loop duration
prev_error = 0
integral = 0
Ki = 0.07


def read_roll():
    roll = inertial.orientation(vex.OrientationType.ROLL, DEGREES)
    return roll

def calc_output(error):
    output = Kp * error
    return output


while True:
    roll = read_roll()
    error  = target - roll
    P_output = calc_output(error)
    
   
    delta_e = error - prev_error
    derivative = delta_e / delta_t # Degrees/Sec
    D_output = Kd * derivative

    integral += error * delta_t
    if (error * prev_error) < 0:
        integral = 0

    I_output = integral * Ki

    output = P_output + I_output + D_output 
  

    if output > 12:
        output = 12
    elif output < -12:
        output = -12

    if abs(roll) >=  35:
        motor_wheels.stop()
        break

    motor_wheels.spin(FORWARD, output, VOLT)  

    wait(10, MSEC)
    prev_error = error





'''
Roll: Lean forward and back
Pitch side to side:
Yaw: Turning
'''
