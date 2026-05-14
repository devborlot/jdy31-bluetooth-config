import serial, time

PORT = "COM5"
BAUD = 115200

cmds = ["AT+GVER", "AT+NAME?", "AT+BAUD?", "AT+LBDADDR?", "AT+ADV?"]

ser = serial.Serial()
ser.port = PORT
ser.baudrate = BAUD
ser.timeout = 2
ser.dtr = False
ser.open()

with ser:
    time.sleep(0.5)
    ser.read_all()

    for cmd in cmds:
        ser.write((cmd + "\r").encode())
        print(f">> {cmd}")
        time.sleep(1.5)
        resp = ser.read(256).decode(errors="replace").strip()
        print(f"<< {resp if resp else '(sem resposta)'}")
        print()
