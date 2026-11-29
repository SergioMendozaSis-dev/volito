"""Show serial output from the ESP32 for up to 30 seconds."""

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
        start = time.monotonic()
        while time.monotonic() - start < 30:
            chunk = connection.read(connection.in_waiting or 1)
            if chunk:
                print(chunk.decode("latin1", errors="replace"), end="", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
