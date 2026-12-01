from vex import *

brain = Brain()
controller_1 = Controller(PRIMARY)

# ==============================================================================
# 1. HARDWARE & PORT CONFIGURATION (Edit here to remap ports or motor directions)
# ==============================================================================
PORTS = {
    # 4-Motor Drivetrain: (Port, GearSetting, Reverse)
    # L3 (Port 19) and R3 (Port 20) removed since they are disconnected
    "LEFT_DRIVE": [
        (Ports.PORT3, GearSetting.RATIO_6_1, True),   # L1
        (Ports.PORT4, GearSetting.RATIO_6_1, True),   # L2
    ],
    "RIGHT_DRIVE": [
        (Ports.PORT2, GearSetting.RATIO_6_1, False),  # R1
        (Ports.PORT1, GearSetting.RATIO_6_1, False),  # R2
    ],

    # Vertical Rope Lift Motors
    "LIFT_RIGHT": (Ports.PORT6,  GearSetting.RATIO_18_1, True),   # VMR
    "LIFT_LEFT":  (Ports.PORT15, GearSetting.RATIO_18_1, False),  # VML

    # Claw Pitch (vertical swing) & Roll (CW / CCW rotation)
    "CLAW_PITCH": (Ports.PORT7,  GearSetting.RATIO_6_1,  True),   # CR
    "CLAW_ROLL":  (Ports.PORT11, GearSetting.RATIO_36_1, False),  # CLC

    # Sensors & 3-Wire Pneumatics (Radio on Port 21 is handled automatically by VEXos)
    "LIFT_ROTATION": (Ports.PORT8, False),
    "CLAW_SOLENOID": brain.three_wire_port.a,
}

# ==============================================================================
# 2. DRIVE CURVE & MECHANISM TUNING
# ==============================================================================
DRIVE_TUNING = {
    "DEADBAND": 5,               # Ignore stick drift below +/- 5%
    "THROTTLE_CURVE": 0.65,      # 0.0 = linear, 1.0 = pure cubic (0.65 = soft center, full top speed)
    "TURN_CURVE": 0.75,          # Higher = softer micro-steering around center
    "TURN_SENSITIVITY": 0.75,    # Caps max turn rate (0.0 to 1.0) so tall lift stays stable
    "INVERT_TURN_REVERSE": False # Set True if driver prefers car-style inverted reverse steering
}

SPEEDS = {
    "LIFT_UP": 100,
    "LIFT_DOWN": 100,
    "CLAW_PITCH": 15,
    "CLAW_ROLL": 25,
    "CLAW_STEP_SPEED": 40,
    "CLAW_STEP_DEG": 10,
    "CLAW_MAX_DEG": 190,
}

# ==============================================================================
# 3. CONTROLLER MAPPING (Edit here to remap any stick axis or button)
# ==============================================================================
CONTROLS = {
    # Drivetrain
    "THROTTLE_AXIS": controller_1.axis3,
    "TURN_AXIS":     controller_1.axis1,

    # Lift
    "LIFT_UP":       controller_1.buttonUp,
    "LIFT_DOWN":     controller_1.buttonDown,

    # Claw Pitch (vertical swing)
    "PITCH_UP":      controller_1.buttonX,
    "PITCH_DOWN":    controller_1.buttonB,

    # Claw Roll (CW / CCW)
    "ROLL_CW":       controller_1.buttonR1,
    "ROLL_CCW":      controller_1.buttonL1,
    "ROLL_STEP_CW":  controller_1.buttonA,
    "ROLL_STEP_CCW": controller_1.buttonY,
    "ROLL_RESET":    controller_1.buttonRight,

    # Pneumatic Claw
    "CLAW_OPEN":     controller_1.buttonL2,
    "CLAW_CLOSE":    controller_1.buttonR2,
}

# ==============================================================================
# DEVICE INITIALIZATION
# ==============================================================================
left_drive = MotorGroup(*[Motor(p, g, r) for p, g, r in PORTS["LEFT_DRIVE"]])
right_drive = MotorGroup(*[Motor(p, g, r) for p, g, r in PORTS["RIGHT_DRIVE"]])

lift_right = Motor(*PORTS["LIFT_RIGHT"])
lift_left = Motor(*PORTS["LIFT_LEFT"])
claw_pitch = Motor(*PORTS["CLAW_PITCH"])
claw_roll = Motor(*PORTS["CLAW_ROLL"])

lift_rotation = Rotation(*PORTS["LIFT_ROTATION"])
claw_pneumatic = DigitalOut(PORTS["CLAW_SOLENOID"])

for m in (lift_right, lift_left, claw_pitch, claw_roll):
    m.set_stopping(HOLD)

left_drive.set_stopping(COAST)
right_drive.set_stopping(COAST)

# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================
_prev_button_states = {}

def just_pressed(button):
    """Returns True only on the initial frame a button is pressed."""
    current = button.pressing()
    previous = _prev_button_states.get(button, False)
    _prev_button_states[button] = current
    return current and not previous

def shape_stick(raw_val, deadband, curve_blend, scale=1.0):
    """Applies deadband rescaling and a linear-cubic blend for fine low-speed control."""
    if abs(raw_val) < deadband:
        return 0.0
    sign = 1.0 if raw_val > 0 else -1.0
    normalized = (abs(raw_val) - deadband) / (100.0 - deadband)
    normalized = min(1.0, max(0.0, normalized))
    shaped = curve_blend * (normalized ** 3) + (1.0 - curve_blend) * normalized
    return sign * shaped * 100.0 * scale

# ==============================================================================
# SUBSYSTEM CONTROLLERS
# ==============================================================================
def update_drivetrain():
    throttle = shape_stick(
        CONTROLS["THROTTLE_AXIS"].position(),
        DRIVE_TUNING["DEADBAND"],
        DRIVE_TUNING["THROTTLE_CURVE"],
    )
    turn = shape_stick(
        CONTROLS["TURN_AXIS"].position(),
        DRIVE_TUNING["DEADBAND"],
        DRIVE_TUNING["TURN_CURVE"],
        DRIVE_TUNING["TURN_SENSITIVITY"],
    )

    if DRIVE_TUNING["INVERT_TURN_REVERSE"] and throttle < 0:
        turn = -turn

    left_power = throttle + turn
    right_power = throttle - turn

    # Proportionally scale down if combined power exceeds 100% so turning stays smooth
    peak = max(abs(left_power), abs(right_power))
    if peak > 100.0:
        left_power = (left_power / peak) * 100.0
        right_power = (right_power / peak) * 100.0

    if left_power == 0:
        left_drive.stop()
    else:
        left_drive.spin(FORWARD, left_power, PERCENT)

    if right_power == 0:
        right_drive.stop()
    else:
        right_drive.spin(FORWARD, right_power, PERCENT)

claw_target_deg = 0

def update_mechanisms():
    global claw_target_deg

    # 1. Vertical Lift
    if CONTROLS["LIFT_UP"].pressing():
        lift_right.spin(FORWARD, SPEEDS["LIFT_UP"], PERCENT)
        lift_left.spin(FORWARD, SPEEDS["LIFT_UP"], PERCENT)
    elif CONTROLS["LIFT_DOWN"].pressing():
        lift_right.spin(REVERSE, SPEEDS["LIFT_DOWN"], PERCENT)
        lift_left.spin(REVERSE, SPEEDS["LIFT_DOWN"], PERCENT)
    else:
        lift_right.stop()
        lift_left.stop()

    # 2. Claw Pitch (vertical swing)
    if CONTROLS["PITCH_UP"].pressing():
        claw_pitch.spin(FORWARD, SPEEDS["CLAW_PITCH"], PERCENT)
    elif CONTROLS["PITCH_DOWN"].pressing():
        claw_pitch.spin(REVERSE, SPEEDS["CLAW_PITCH"], PERCENT)
    else:
        claw_pitch.stop()

    # 3. Pneumatic Claw Actuation
    if CONTROLS["CLAW_OPEN"].pressing():
        claw_pneumatic.set(True)
    elif CONTROLS["CLAW_CLOSE"].pressing():
        claw_pneumatic.set(False)

    # 4. Claw Roll (continuous hold OR non-blocking 10-degree steps)
    if CONTROLS["ROLL_RESET"].pressing():
        claw_target_deg = 0
        claw_roll.set_position(0, DEGREES)

    if CONTROLS["ROLL_CW"].pressing():
        claw_roll.spin(FORWARD, SPEEDS["CLAW_ROLL"], PERCENT)
        claw_target_deg = claw_roll.position(DEGREES)
    elif CONTROLS["ROLL_CCW"].pressing():
        claw_roll.spin(REVERSE, SPEEDS["CLAW_ROLL"], PERCENT)
        claw_target_deg = claw_roll.position(DEGREES)
    else:
        if just_pressed(CONTROLS["ROLL_STEP_CW"]) and claw_target_deg < SPEEDS["CLAW_MAX_DEG"]:
            claw_target_deg += SPEEDS["CLAW_STEP_DEG"]
            claw_roll.spin_for(FORWARD, SPEEDS["CLAW_STEP_DEG"], DEGREES, SPEEDS["CLAW_STEP_SPEED"], PERCENT, wait=False)
        elif just_pressed(CONTROLS["ROLL_STEP_CCW"]) and claw_target_deg > -SPEEDS["CLAW_MAX_DEG"]:
            claw_target_deg -= SPEEDS["CLAW_STEP_DEG"]
            claw_roll.spin_for(REVERSE, SPEEDS["CLAW_STEP_DEG"], DEGREES, SPEEDS["CLAW_STEP_SPEED"], PERCENT, wait=False)
        elif not claw_roll.is_spinning():
            claw_roll.stop()

# ==============================================================================
# COMPETITION ENTRY POINTS
# ==============================================================================
def autonomous():
    pass

def driver_control():
    tick = 0
    while True:
        update_drivetrain()
        update_mechanisms()

        # Print lift rotation sensor angle every ~200ms so you can record min/max limits
        if tick % 10 == 0:
            brain.screen.set_cursor(1, 1)
            brain.screen.print("Lift Sensor: {:7.1f} deg   ".format(lift_rotation.position(DEGREES)))
        tick += 1

        wait(20, MSEC)

competition = Competition(driver_control, autonomous)