import os
import sys
import serial
import time
import base64
from serial.tools import list_ports

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FIRMWARE_DIR = os.path.join(BASE_DIR, "firmware")

FILES = [
    (os.path.join(FIRMWARE_DIR, "device_secrets.py"), "device_secrets.py"),
    (os.path.join(FIRMWARE_DIR, "config.py"), "config.py"),
    (os.path.join(FIRMWARE_DIR, "display.py"), "display.py"),
    (os.path.join(FIRMWARE_DIR, "mic_base.py"), "mic_base.py"),
    (os.path.join(FIRMWARE_DIR, "mic.py"), "mic.py"),
    (os.path.join(FIRMWARE_DIR, "mic_adc.py"), "mic_adc.py"),
    (os.path.join(FIRMWARE_DIR, "mic_i2s.py"), "mic_i2s.py"),
    (os.path.join(FIRMWARE_DIR, "noise_filter.py"), "noise_filter.py"),
    (os.path.join(FIRMWARE_DIR, "main.py"), "main.py"),
    (os.path.join(FIRMWARE_DIR, "ws_client.py"), "ws_client.py"),
]


def read_until(serial_port, marker: bytes, timeout: float = 10.0) -> bytes:
    """Read serial output until a marker arrives or the timeout expires."""
    deadline = time.monotonic() + timeout
    received = bytearray()
    while time.monotonic() < deadline:
        chunk = serial_port.read(256)
        if chunk:
            received.extend(chunk)
            if marker in received or b"Traceback" in received:
                break
    return bytes(received)

def flash(port: str):
    missing = [local_path for local_path, _ in FILES if not os.path.isfile(local_path)]
    if missing:
        raise FileNotFoundError("Faltan módulos de firmware: " + ", ".join(missing))

    print(f"Opening {port}...")
    s = serial.Serial(port, 115200, timeout=2)
    # Reset board via DTR/RTS
    s.setDTR(False)
    s.setRTS(True)
    time.sleep(0.1)
    s.setRTS(False)
    print("Waiting 1.2s for bootloader...")
    time.sleep(1.2)

    # Send Ctrl+C during the 3s window in main.py
    for _ in range(3):
        s.write(b'\x03')
        time.sleep(0.1)

    time.sleep(0.2)
    s.read(s.in_waiting or 1)

    # Enter raw REPL (Ctrl+A)
    s.write(b'\x01')
    resp = read_until(s, b"raw REPL", timeout=3)
    print("Raw REPL prompt:", repr(resp[-240:]))
    if b"raw REPL" not in resp:
        print("No se detectó MicroPython; se intentará entrar al REPL una vez más...")
        s.write(b'\x03\x01')
        resp = read_until(s, b"raw REPL", timeout=3)
        print("Respuesta del segundo intento:", repr(resp[-240:]))

    if b"raw REPL" not in resp:
        s.close()
        raise RuntimeError(
            "No se encontró el REPL de MicroPython. No se copiaron los módulos. "
            "La placa puede tener otro firmware instalado; instala MicroPython "
            "solo si quieres reemplazar ese firmware."
        )

    for local_path, remote_name in FILES:
        print(f"Flashing {remote_name}...")
        # Descarta invitaciones antiguas del REPL para leer solo esta respuesta.
        s.reset_input_buffer()
        with open(local_path, "rb") as f:
            data = f.read()
        b64 = base64.b64encode(data).decode("ascii")
        code = f"""
import ubinascii
raw = ubinascii.a2b_base64('{b64}')
with open('{remote_name}', 'wb') as f:
    f.write(raw)
print('SUCCESS_WROTE_{remote_name}:', len(raw))
"""
        s.write(code.encode() + b'\x04')
        marker = f"SUCCESS_WROTE_{remote_name}".encode("ascii")
        out = read_until(s, marker, timeout=10)
        print(out.decode('latin1', errors='replace').strip()[-500:])
        if marker not in out:
            s.close()
            raise RuntimeError(f"No se confirmó la escritura de {remote_name}; se detuvo el flasheo.")

    print("Soft-resetting ESP32 to start main.py...")
    s.write(b'\x04')
    time.sleep(0.5)
    s.close()
    print("Flashing completed successfully!")

if __name__ == '__main__':
    ports = [port.device for port in list_ports.comports()]
    if len(sys.argv) > 1:
        target_port = sys.argv[1]
    elif len(ports) == 1:
        target_port = ports[0]
        print(f"Puerto detectado: {target_port}")
    else:
        if ports:
            print("Puertos serie disponibles:")
            for port in ports:
                print(f"  {port}")
        print("Uso: python flash_esp32.py <puerto-serie>")
        print("Ejemplo macOS: python flash_esp32.py /dev/cu.usbserial-XXXX")
        sys.exit(2)
    flash(target_port)
