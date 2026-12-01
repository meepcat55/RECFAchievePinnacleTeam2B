#region VEXcode Generated Robot Configuration
from vex import *
import math

#USE PORTGEN FOR THIS
brain=Brain()
Right1_motor_a = Motor(Ports.PORT20, GearSetting.RATIO_6_1, False)
Right1_motor_b = Motor(Ports.PORT1, GearSetting.RATIO_6_1, False)
Right1 = MotorGroup(Right1_motor_a, Right1_motor_b)
Right2 = Motor(Ports.PORT2, GearSetting.RATIO_6_1, False)
Left1_motor_a = Motor(Ports.PORT19, GearSetting.RATIO_6_1, True)
Left1_motor_b = Motor(Ports.PORT4, GearSetting.RATIO_6_1, True)
Left1 = MotorGroup(Left1_motor_a, Left1_motor_b)
Left2 = Motor(Ports.PORT3, GearSetting.RATIO_6_1, True)
LiftR = Motor(Ports.PORT6, GearSetting.RATIO_18_1, True)
LiftL = Motor(Ports.PORT15, GearSetting.RATIO_18_1, False)
ClawR = Motor(Ports.PORT7, GearSetting.RATIO_6_1, True)
ClawC = Motor(Ports.PORT11, GearSetting.RATIO_36_1, False)
Rotationsensor = Rotation(Ports.PORT8, False)
clawP = DigitalOut(brain.three_wire_port.a)
controller_1 = Controller(PRIMARY)

# add a small delay to make sure we don't print in the middle of the REPL header
wait(200, MSEC)
# clear the console to make sure we don't have the REPL in the console

#endregion VEXcode Generated Robot Configuration

### VARIABLE DECLERATION
leftmult = float(1)
rightmult = float(1)
clawdegrees=0
left=0
right=0
rsr=0
rsl=0
ClawR.set_velocity(100, PERCENT)
LiftR.set_velocity(100, PERCENT)
LiftL.set_velocity(100, PERCENT)
ClawR.set_stopping(HOLD)
LiftR.set_stopping(HOLD)
LiftL.set_stopping(HOLD)
ClawC.set_stopping(HOLD)





### BEGIN DRIVE TRAIN CODE
def Drive():
    Left1.spin(FORWARD)
    Left2.spin(FORWARD)
    Right1.spin(FORWARD)
    Right2.spin(FORWARD)
    
def velocitys(l,r):
    Right1.set_velocity(r, PERCENT)
    Right2.set_velocity(r, PERCENT)
    Left1.set_velocity(l, PERCENT)
    Left2.set_velocity(l, PERCENT)

def newdrivetrainctl(l,r):
    #convert input values to local variables and ensures they are floating point
    #exponential drivetrain stick responce curve
    rstick=(float(r) ** 2)/100
    lstick=(float(l) ** 2)/100
    if rstick>100:
        rstick=100
    if lstick<-100:
        lstick=-100
    if r<0:
        rstick = rstick*(-1)
    if l<0:
        lstick = lstick*(-1)
    rstick=float(rstick+rstick*(lstick/100))
    #the above function can result in cases where the value is over 100 or under 100 in such cases it is scaled approprietly
    if rstick>100:
        rstick=100
    elif rstick<-100:
        rstick=-100
    #when its driving backward the right stick needs to be applied differently so this ensures that
    if lstick>=0:
        leftdrive=lstick+rstick
        rightdrive=lstick-rstick
    else:
        leftdrive=lstick-rstick
        rightdrive=lstick+rstick
    #applies everything
    velocitys(leftdrive, rightdrive)
    Drive()
### END DRIVE TRAIN CODE

### BEGIN MISC CONTROL CODE
def limbctrl():
    
    #claw lift controlls
    global clawdegrees
    if controller_1.buttonUp.pressing():
        LiftR.set_velocity(100, PERCENT)
        LiftR.spin(FORWARD)
        LiftL.set_velocity(100, PERCENT)
        LiftL.spin(FORWARD)
    elif controller_1.buttonDown.pressing():
        LiftR.set_velocity(100, PERCENT)
        LiftR.spin(REVERSE)
        LiftL.set_velocity(100, PERCENT)
        LiftL.spin(REVERSE)
    else:
        LiftR.stop()
        LiftL.stop()

    # Claw rotate vertically controlls
    if 	controller_1.buttonX.pressing():
        ClawR.set_velocity(10, PERCENT)
        ClawR.spin(FORWARD)
    elif controller_1.buttonB.pressing():
        ClawR.set_velocity(10, PERCENT)
        ClawR.spin(REVERSE)
    else:
        ClawR.stop()

    #claw opening and closing control
    if controller_1.buttonL2.pressing():
        clawP.set(True)
    if controller_1.buttonR2.pressing():
        clawP.set(False)

    #Claw rotating clockwize and CC
    if 	controller_1.buttonR1.pressing():
        ClawC.spin(FORWARD)
        ClawC.set_velocity(25, PERCENT)
        ClawC.spin(FORWARD)
    elif controller_1.buttonL1.pressing():
        ClawC.spin(REVERSE)
        ClawC.set_velocity(25, PERCENT)
        ClawC.spin(REVERSE)
    else:
        ClawC.stop()
    if clawdegrees > -190 and controller_1.buttonY.pressing():
        clawdegrees = clawdegrees - 10
        ClawC.spin_for(REVERSE, 10, DEGREES)
    if clawdegrees < 190 and controller_1.buttonA.pressing():
        clawdegrees = clawdegrees + 10
        ClawC.spin_for(FORWARD, 10, DEGREES)
    #reset the claw rotators position
    if controller_1.buttonRight.pressing():
        clawdegrees = 0

    
### END MISC CONTROL CODE

def when_started1():
    while True:
        newdrivetrainctl(controller_1.axis3.position(), controller_1.axis1.position())
        limbctrl()
when_started1()