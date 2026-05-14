import serial, time

PORT = "COM5"
BAUD = 115200

with serial.Serial(PORT, BAUD, timeout=1) as ser:
    time.sleep(30)
    output = ser.read(512).decode(errors="replace")
    print(output)
