#region VEXcode Generated Robot Configuration
from vex import *
import urandom
import math

# Brain should be defined by default
brain=Brain()

# Robot configuration code
left_motor_a = Motor(Ports.PORT3, GearSetting.RATIO_6_1, True)
left_motor_b = Motor(Ports.PORT4, GearSetting.RATIO_6_1, True)
left_drive_smart = MotorGroup(left_motor_a, left_motor_b)
right_motor_a = Motor(Ports.PORT1, GearSetting.RATIO_6_1, False)
right_motor_b = Motor(Ports.PORT2, GearSetting.RATIO_6_1, False)
right_drive_smart = MotorGroup(right_motor_a, right_motor_b)
drivetrain_inertial = Inertial(Ports.PORT5)
drivetrain = SmartDrive(left_drive_smart, right_drive_smart, drivetrain_inertial, 299.24, 320, 40, MM, 1.6666666666666667)
rightdist = Distance(Ports.PORT19)
leftdist = Distance(Ports.PORT18)
liftmotors_motor_a = Motor(Ports.PORT6, GearSetting.RATIO_18_1, False)
liftmotors_motor_b = Motor(Ports.PORT15, GearSetting.RATIO_18_1, True)
liftmotors = MotorGroup(liftmotors_motor_a, liftmotors_motor_b)
clawpitch = Motor(Ports.PORT7, GearSetting.RATIO_36_1, True)
clawyaw = Motor(Ports.PORT11, GearSetting.RATIO_36_1, True)
clawpiston = DigitalOut(brain.three_wire_port.a)
flipper = Motor(Ports.PORT10, GearSetting.RATIO_6_1, False)


# wait for rotation sensor to fully initialize
wait(30, MSEC)


# Make random actually random
def initializeRandomSeed():
    wait(100, MSEC)
    random = brain.battery.voltage(MV) + brain.battery.current(CurrentUnits.AMP) * 100 + brain.timer.system_high_res()
    urandom.seed(int(random))
      
# Set random seed 
initializeRandomSeed()

vexcode_initial_drivetrain_calibration_completed = False
def calibrate_drivetrain():
    # Calibrate the Drivetrain Inertial
    global vexcode_initial_drivetrain_calibration_completed
    sleep(200, MSEC)
    brain.screen.print("Calibrating")
    brain.screen.next_row()
    brain.screen.print("Inertial")
    drivetrain_inertial.calibrate()
    while drivetrain_inertial.is_calibrating():
        sleep(25, MSEC)
    vexcode_initial_drivetrain_calibration_completed = True
    brain.screen.clear_screen()
    brain.screen.set_cursor(1, 1)


# Calibrate the Drivetrain
calibrate_drivetrain()


def play_vexcode_sound(sound_name):
    # Helper to make playing sounds from the V5 in VEXcode easier and
    # keeps the code cleaner by making it clear what is happening.
    print("VEXPlaySound:" + sound_name)
    wait(5, MSEC)

# add a small delay to make sure we don't print in the middle of the REPL header
wait(200, MSEC)
# clear the console to make sure we don't have the REPL in the console
print("\033[2J")

#endregion VEXcode Generated Robot Configuration
moe = 0.05
sprecicion = 20
def align():
    global sprecicion, moe
    precision = sprecision
    while ((abs(rightdist.object_distance(MM)-leftdist.object_distance(MM)))>(((leftdist.object_distance(MM)+rightdist.object_distance(MM))/2)*moe)):
        if rightdist.object_distance(MM) > leftdist.object_distance(MM):
            drivetrain.turn_for(LEFT, precicion, DEGREES)
            if rightdist.object_distance(MM) < leftdist.object_distance(MM):
                precicion = precicion / 2
        if rightdist.object_distance(MM) < leftdist.object_distance(MM):
            drivetrain.turn_for(RIGHT, precicion, DEGREES)
            if rightdist.object_distance(MM) < leftdist.object_distance(MM):
                precicion = precicion / 2
    
        

def when_started1():
    #max lift rotations 4
    global moe, precicion
    clawpitch.set_stopping(BRAKE)
    clawyaw.set_stopping(BRAKE)
    liftmotors.set_stopping(BRAKE)
    drivetrain.set_stopping(BRAKE)
    drivetrain.set_drive_velocity(20, PERCENT)
    drivetrain.set_turn_velocity(35, PERCENT)
    drivetrain.set_timeout(2, SECONDS)
    drivetrain.set_rotation(0, DEGREES)
    liftmotors.set_timeout(3,SECONDS)
    clawpitch.set_velocity(25,PERCENT)
    clawpitch.spin_for(FORWARD, 105, DEGREES)


    #begin running

    #for x in range(0,36):
    #    liftmotors.spin_for(FORWARD, 10, DEGREES)
    #    wait(5,SECONDS)
    #for x in range(0,36):
    #    liftmotors.spin_for(REVERSE, 10, DEGREES)
    #    wait(5,SECONDS)

    
    



    #while True:
    #    print(rightdist.object_distance(MM))
    #    print(leftdist.object_distance(MM))


    
    

when_started1()
    
    