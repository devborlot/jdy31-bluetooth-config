import serial, time

PORT = "COM3"
BAUD = 115200

with serial.Serial(PORT, BAUD, timeout=1) as ser:
    time.sleep(2.5)
    ser.read_all()
    time.sleep(36)  # 2s boot + 14 configs x 2.3s + margem
    output = ser.read(4096).decode(errors="replace")
    print(output)
