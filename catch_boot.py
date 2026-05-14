import serial, time

PORT = "COM5"

print("Abrindo porta...")
ser = serial.Serial()
ser.port = PORT
ser.baudrate = 115200
ser.timeout = 0.1
ser.dtr = False  # nao reseta o Arduino
ser.open()

print(">>> AGORA: desconecte e reconecte o VCC do modulo BT <<<")
print("Escutando por 10 segundos...\n")

start = time.time()
total = 0
while time.time() - start < 10:
    data = ser.read(256)
    if data:
        total += len(data)
        print(data.decode(errors="replace"), end="", flush=True)

ser.close()
print(f"\n\n--- FIM: {total} bytes recebidos ---")
