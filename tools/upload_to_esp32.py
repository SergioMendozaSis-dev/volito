import base64
import subprocess

def upload_file(local_path, remote_name):
    print(f"Uploading {local_path} -> {remote_name}...")
    with open(local_path, "rb") as f:
        data = f.read()

    b64 = base64.b64encode(data).decode("ascii")
    py_code = f"import ubinascii; open('{remote_name}', 'wb').write(ubinascii.a2b_base64('{b64}')); print('Wrote {len(data)} bytes')"
    subprocess.run(["D:/DEV/IOT/fastapi_bot/venv/Scripts/python.exe", "-m", "mpremote", "connect", "COM7", "exec", py_code], check=True)
    print(f"Uploaded {remote_name} successfully!")

upload_file("D:/DEV/IOT/volobot_totem/firmware/ws_client.py", "ws_client.py")
upload_file("D:/DEV/IOT/volobot_totem/firmware/mic_i2s.py", "mic_i2s.py")
upload_file("D:/DEV/IOT/volobot_totem/firmware/config.py", "config.py")
upload_file("D:/DEV/IOT/volobot_totem/firmware/main.py", "main.py")

subprocess.run(["D:/DEV/IOT/fastapi_bot/venv/Scripts/python.exe", "-m", "mpremote", "connect", "COM7", "reset"], check=True)
print("ESP32 Reset complete!")
