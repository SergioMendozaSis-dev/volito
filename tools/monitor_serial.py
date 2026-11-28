import serial
import time

s = serial.Serial('COM7', 115200, timeout=1)
# Reset once cleanly
s.setDTR(False)
s.setRTS(True)
time.sleep(0.1)
s.setRTS(False)

start = time.time()
while time.time() - start < 30:
    chunk = s.read(s.in_waiting or 1)
    if chunk:
        print(chunk.decode('latin1', errors='ignore'), end='', flush=True)
    time.sleep(0.05)
s.close()
