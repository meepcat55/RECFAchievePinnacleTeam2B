from vex import *
import math

brain = Brain()
controller_1 = Controller(PRIMARY)

### PORT CONFIGURATION (Change port numbers here to remap)
# LEFT MOTORS (L3 disconnected)
L1 = Ports.PORT3
L2 = Ports.PORT4

# RIGHT MOTORS (R3 disconnected)
R1 = Ports.PORT2
R2 = Ports.PORT1

# VERTICAL LIFT MOTORS
VMR = Ports.PORT6
VML = Ports.PORT15

# CLAW MOTORS
CR  = Ports.PORT7   # Claw pitch (vertical swing)
CLC = Ports.PORT11  # Claw rotation (clockwise / counter-clockwise)
flip =  Ports.PORT10


# SENSORS & PNEUMATICS (Radio on Port 21 is handled automatically)
ROTATIONSENSOR = Ports.PORT8
CLAW_SOLENOID  = brain.three_wire_port.a

### CONTROL MAPPING 
AXIS_DRIVE     = controller_1.axis3
AXIS_TURN      = controller_1.axis1

BTN_LIFT_UP    = controller_1.buttonUp
BTN_LIFT_DOWN  = controller_1.buttonDown

BTN_PITCH_UP   = controller_1.buttonX
BTN_PITCH_DOWN = controller_1.buttonB

BTN_CLAW_CW    = controller_1.buttonA
BTN_CLAW_CCW   = controller_1.buttonY
BTN_CLAW_RESET = controller_1.buttonRight

BTN_CLAW_OPEN  = controller_1.buttonL2
BTN_CLAW_CLOSE = controller_1.buttonR2

BTN_FLIPPER = controller_1.buttonLeft

### DEVICE SETUP
Right1 = Motor(R1, GearSetting.RATIO_6_1, False)
Right2 = Motor(R2, GearSetting.RATIO_6_1, False)
Left1  = Motor(L1, GearSetting.RATIO_6_1, True)
Left2  = Motor(L2, GearSetting.RATIO_6_1, True)

LiftR  = Motor(VMR, GearSetting.RATIO_18_1, True)
LiftL  = Motor(VML, GearSetting.RATIO_18_1, False)
ClawR  = Motor(CR,  GearSetting.RATIO_6_1,  True)
ClawC  = Motor(CLC, GearSetting.RATIO_36_1, False)
flipper  = Motor(flip, GearSetting.RATIO_6_1, False)

Rotationsensor = Rotation(ROTATIONSENSOR, False)
clawP = DigitalOut(CLAW_SOLENOID)

wait(200, MSEC)

### VARIABLE DECLARATION
DEADBAND         = 5     # Ignore stick drift below +/- 5%
DRIVE_CURVE      = 1.0  # 0.0 = linear, 1.0 = pure cubic (softer near center)
TURN_CURVE       = 0.75  # Higher = finer low-speed steering control
TURN_SENSITIVITY = 0.75  # Caps max turn speed (0.0 to 1.0)

LIFT_SPEED       = 100
PITCH_SPEED      = 15
CLAW_ROLL_SPEED  = 35
CLAW_MAX_DEG     = 180
FLIPPER_SPEED    = 20

clawdegrees      = 0
claw_state       = "STOP"
reset_was_pressed = False

ClawR.set_stopping(HOLD)
LiftR.set_stopping(HOLD)
LiftL.set_stopping(HOLD)
ClawC.set_stopping(HOLD)
ClawC.set_position(0, DEGREES)

### BEGIN DRIVE TRAIN CODE
def apply_curve(raw_val, curve_amount):
    if abs(raw_val) < DEADBAND:
        return 0.0
    sign = 1.0 if raw_val > 0 else -1.0
    scaled = (abs(raw_val) - DEADBAND) / (100.0 - DEADBAND)
    if scaled > 1.0:
        scaled = 1.0
    curved = curve_amount * (scaled ** 3) + (1.0 - curve_amount) * scaled
    return sign * curved * 100.0

def Drive():
    Left1.spin(FORWARD)
    Left2.spin(FORWARD)
    Right1.spin(FORWARD)
    Right2.spin(FORWARD)

def velocitys(l, r):
    Right1.set_velocity(r, PERCENT)
    Right2.set_velocity(r, PERCENT)
    Left1.set_velocity(l, PERCENT)
    Left2.set_velocity(l, PERCENT)

def newdrivetrainctl(l, r):
    lstick = apply_curve(float(l), DRIVE_CURVE)
    rstick = apply_curve(float(r), TURN_CURVE) * TURN_SENSITIVITY

    leftdrive  = lstick + rstick
    rightdrive = lstick - rstick

    # Scale both sides down proportionally if combined power exceeds 100%
    max_power = max(abs(leftdrive), abs(rightdrive))
    if max_power > 100.0:
        leftdrive  = (leftdrive / max_power) * 100.0
        rightdrive = (rightdrive / max_power) * 100.0

    velocitys(leftdrive, rightdrive)
    Drive()
### END DRIVE TRAIN CODE

### BEGIN MISC CONTROL CODE
def limbctrl():
    global clawdegrees, claw_state, reset_was_pressed

    # Lift controls
    if BTN_LIFT_UP.pressing():
        LiftR.set_velocity(LIFT_SPEED, PERCENT)
        LiftL.set_velocity(LIFT_SPEED, PERCENT)
        LiftR.spin(FORWARD)
        LiftL.spin(FORWARD)
    elif BTN_LIFT_DOWN.pressing():
        LiftR.set_velocity(LIFT_SPEED, PERCENT)
        LiftL.set_velocity(LIFT_SPEED, PERCENT)
        LiftR.spin(REVERSE)
        LiftL.spin(REVERSE)
    else:
        LiftR.stop()
        LiftL.stop()

    # Claw pitch controls (vertical swing)
    if BTN_PITCH_UP.pressing():
        ClawR.set_velocity(PITCH_SPEED, PERCENT)
        ClawR.spin(FORWARD)
    elif BTN_PITCH_DOWN.pressing():
        ClawR.set_velocity(PITCH_SPEED, PERCENT)
        ClawR.spin(REVERSE)
    else:
        ClawR.stop()

    # Pneumatic claw open/close controls
    if BTN_CLAW_OPEN.pressing():
        clawP.set(True)
    elif BTN_CLAW_CLOSE.pressing():
        clawP.set(False)

    # Reset claw rotation 0 position on D-pad Right
    reset_pressed = BTN_CLAW_RESET.pressing()
    if reset_pressed and not reset_was_pressed:
        ClawC.set_position(0, DEGREES)
    reset_was_pressed = reset_pressed

    # Claw clockwise (A) and counter-clockwise (Y) bounded to +/- 180 degrees
    clawdegrees = ClawC.position(DEGREES)

    if BTN_CLAW_CW.pressing() and not BTN_CLAW_CCW.pressing() and clawdegrees < CLAW_MAX_DEG:
        desired_state = "CW"
    elif BTN_CLAW_CCW.pressing() and not BTN_CLAW_CW.pressing() and clawdegrees > -CLAW_MAX_DEG:
        desired_state = "CCW"
    else:
        desired_state = "STOP"

    # Only send motor command when state changes so holding A or Y spins smoothly
    if desired_state != claw_state:
        claw_state = desired_state
        if claw_state == "CW":
            ClawC.set_velocity(CLAW_ROLL_SPEED, PERCENT)
            ClawC.spin(FORWARD)
        elif claw_state == "CCW":
            ClawC.set_velocity(CLAW_ROLL_SPEED, PERCENT)
            ClawC.spin(REVERSE)
        else:
            ClawC.stop()
    if BTN_FLIPPER.pressing():
        flipper.set_velocity(FLIPPER_SPEED, PERCENT)
        flipper.spin(FORWARD)
    else:
        flipper.set_velocity(0, PERCENT)
        flipper.stop()



### END MISC CONTROL CODE

def when_started1():
    while True:
        newdrivetrainctl(AXIS_DRIVE.position(), AXIS_TURN.position())
        limbctrl()
        wait(5, MSEC)

when_started1()