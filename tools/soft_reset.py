"""Pulse the ESP32 serial reset lines once."""

import argparse
import sys
import time

import serial
from serial.tools import list_ports


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", nargs="?", help="Puerto serie, por ejemplo /dev/cu.usbserial-XXXX")
    args = parser.parse_args()

    available_ports = [port.device for port in list_ports.comports()]
    if args.port:
        port = args.port
    elif len(available_ports) == 1:
        port = available_ports[0]
    else:
        print("Indica el puerto serie del ESP32.")
        for available_port in available_ports:
            print(f"  {available_port}")
        return 2

    with serial.Serial(port, 115200, timeout=1) as connection:
        connection.setDTR(False)
        connection.setRTS(True)
        time.sleep(0.1)
        connection.setRTS(False)
        time.sleep(1.0)
    print(f"ESP32 reiniciado por {port}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
