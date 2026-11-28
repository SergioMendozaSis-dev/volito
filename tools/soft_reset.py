import serial
import time

s = serial.Serial('COM7', 115200, timeout=1)
s.setDTR(False); s.setRTS(True); time.sleep(0.1); s.setRTS(False)
time.sleep(1.0)
s.close()
print("Board reset via DTR/RTS pulse, port closed cleanly!")
