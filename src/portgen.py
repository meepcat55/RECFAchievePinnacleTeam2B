#MOTOR NUMBER INCREASES AS IT GETS FARTHER FROM BACK
#LEFT MOTORS
L1=3
L2=4
L3=19
#RIGHT MOTORS
R1=2
R2=1
R3=20
#VERTICAL MOTOR
VMR=6
VML=15
#CLAW ROTATOR VERTICAL AS IN THE ONE THAT SWINGS IT
CR=7
#CLAW ROTATOR CLOCKWIZE/COUNTERCLOCKWISE
CLC=11
#MISC
RADIO=21
ROTATIONSENSOR=8



print("brain=Brain()")
print("Right1_motor_a = Motor(Ports.PORT" + str(R3) + ", GearSetting.RATIO_6_1, False)")
print("Right1_motor_b = Motor(Ports.PORT" + str(R2) + ", GearSetting.RATIO_6_1, False)")
print("Right1 = MotorGroup(Right1_motor_a, Right1_motor_b)")
print("Right2 = Motor(Ports.PORT" + str(R1) + ", GearSetting.RATIO_6_1, False)")
print("Left1_motor_a = Motor(Ports.PORT" + str(L3) + ", GearSetting.RATIO_6_1, True)")
print("Left1_motor_b = Motor(Ports.PORT" + str(L2) + ", GearSetting.RATIO_6_1, True)")
print("Left1 = MotorGroup(Left1_motor_a, Left1_motor_b)")
print("Left2 = Motor(Ports.PORT" + str(L1) + ", GearSetting.RATIO_6_1, True)")
print("LiftR = Motor(Ports.PORT" + str(VMR) + ", GearSetting.RATIO_18_1, True)")
print("LiftL = Motor(Ports.PORT" + str(VML) + ", GearSetting.RATIO_18_1, False)")
print("ClawR = Motor(Ports.PORT" + str(CR) + ", GearSetting.RATIO_6_1, True)")
print("ClawC = Motor(Ports.PORT" + str(CLC) + ", GearSetting.RATIO_36_1, False)")
print("Rotationsensor = Rotation(Ports.PORT" + str(ROTATIONSENSOR) +", False)")
print("clawP = DigitalOut(brain.three_wire_port.a)")
print("controller_1 = Controller(PRIMARY)")