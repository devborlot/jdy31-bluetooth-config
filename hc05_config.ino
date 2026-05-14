#include <SoftwareSerial.h>

SoftwareSerial bt(2, 3);

String readBT() {
  String r = "";
  uint32_t t = millis();
  while (millis() - t < 2000)
    if (bt.available()) r += (char)bt.read();
  r.trim();
  return r;
}

void send(const char* cmd) {
  bt.print(cmd); bt.print("\r");
  String r = readBT();
  Serial.print(">> "); Serial.print(cmd);
  Serial.print("  <<  "); Serial.println(r.length() ? r : "(sem resposta)");
}

void setup() {
  Serial.begin(115200);
  bt.begin(9600);
  delay(1000);

  Serial.println("=== CONFIG JIELI 9600 ===");
  send("AT+NAME?");
  send("AT+NAMESPEEDUINO");
  send("AT+NAME?");
  send("AT+PIN4268");
  send("AT+BAUD8");
  Serial.println("=== modulo agora em 115200, testando... ===");
  bt.end();
  bt.begin(115200);
  delay(500);
  send("AT+NAME?");
  send("AT+BAUD?");
  Serial.println("=== FIM ===");
}

void loop() {}
