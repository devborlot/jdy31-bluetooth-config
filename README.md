# JDY-31 Bluetooth Module — Guia Completo de Identificação, Comunicação e Configuração via Arduino

> **Módulo vendido como "HC-05 clone" que é na verdade um Jieli AC63xx (logo JL)**
> Este guia documenta o processo completo de identificação do chip, protocolo AT correto e configuração via Arduino Nano com SoftwareSerial.

---

## 1. Identificação do Módulo

### Como saber se é JDY-31 (Jieli) e não HC-05 (CSR)

| Característica | JDY-31 (este guia) | HC-05 genuíno |
|---|---|---|
| Chip | Jieli AC63xx — **logo JL** na PCB | CSR BC417 |
| Chips visíveis | **1 chip pequeno e quadrado** | 2 chips (um grande + regulador) |
| Cristal | 24 MHz | 26 MHz |
| VCC máximo | **3.6V** (usar 3.3V) | 3.6V (placa tem regulador → 5V OK) |
| AT mode via EN/KEY | **Não** | Sim |
| Bluetooth | 3.0 SPP | 2.0 SPP |
| AT baud padrão | **115200** (ou 9600 após factory reset) | 38400 |
| AT terminador | **`\r` (CR only)** | `\r\n` |

### Família de firmware Jieli (AC63)

O chip Jieli pode vir com três tipos de firmware — o comportamento na UART depende totalmente de qual foi gravado:

| Firmware | UART | Teste |
|---|---|---|
| **SPP+BLE transparente** | Dados apenas, sem AT | BT conecta normalmente, UART silêncio em AT |
| **AT_COM binário** | Pacotes binários little-endian | Terminal texto não funciona |
| **AT_CHAR textual** | Comandos AT com `\r` | Funciona com terminal serial |

> O JDY-31 típico vem com **AT_CHAR**. Confirmar pelo boot: se aparecer `IM_READY` ao energizar, é AT_CHAR.

---

## 2. Pinout

```
┌─────────────────────────┐
│  [antena PCB dourada]   │
│                         │
│  STATE  RXD  TXD        │
│  GND    VCC  EN         │
└─────────────────────────┘
```

| Pino | Função | Detalhe |
|------|--------|---------|
| STATE | Status da conexão | LOW = desconectado, HIGH = conectado |
| RXD | Recebe dados serial | Conectar ao TX do MCU |
| TXD | Transmite dados serial | Conectar ao RX do MCU |
| GND | Terra | — |
| VCC | Alimentação | **1.8V a 3.6V — usar 3.3V** |
| EN | Enable | HIGH = ligado. **Sem função de AT mode** no JDY-31 |

---

## 3. Ligação com Arduino Nano para Configuração

```
Arduino Nano              JDY-31
────────────              ──────
3.3V  ──────────────────→ VCC     ← obrigatório 3.3V, nunca 5V
GND   ──────────────────→ GND
D2    ──────────────────→ TXD     ← Nano lê dados do módulo
D3    ──────────────────→ RXD     ← Nano envia dados ao módulo
```

> ⚠️ **VCC em 5V:** o módulo liga e aparece no Bluetooth, mas **não responde a nenhum AT**.  
> ⚠️ **EN:** pode ficar solto ou em 3.3V — não influencia AT mode no JDY-31.

---

## 4. Protocolo AT (AT_CHAR Jieli)

| Parâmetro | Valor |
|-----------|-------|
| Baud | **115200** (configurado) ou **9600** (após factory reset) |
| Data bits | 8 |
| Stop bits | 1 |
| Paridade | Nenhuma |
| Flow control | Nenhum |
| **Terminador** | **`\r` (CR only) — NUNCA `\r\n`** |
| AT mode | Ativo sempre que **nenhum dispositivo BT está conectado** |

### Armadilha crítica — AT+DEFAULT reseta para 9600

`AT+DEFAULT` reseta **nome, PIN e baud** para os valores de fábrica. O baud volta para **9600**.  
Após um factory reset, comunicar em 9600 para reconfigurar.

---

## 5. Comandos AT Verificados

### Formato
- **Query:** `AT+COMANDO\r` ou `AT+COMANDO?\r`
- **Set:** `AT+COMANDOVALOR\r` (sem `=` para nome e PIN; com `=` para nome em algumas versões)
- **Resposta OK:** `+OK`
- **Resposta query:** `+COMANDO=valor`

### Tabela de comandos

| Comando | Resposta | Observação |
|---------|----------|------------|
| `AT+NAME\r` | `+NAME=SPEEDUINO` | Query — retorna valor atual |
| `AT+NAME?\r` | `+OK` | Query alternativa — retorna só +OK nesta versão |
| `AT+NAMESPEEDUINO\r` | `+OK` | **Set nome sem `=`** |
| `AT+PIN4268\r` | `+OK` | Set senha (sem `=`) |
| `AT+BAUD\r` | `+BAUD=8` | Query baud atual |
| `AT+BAUD8\r` | `+OK` | Set baud para 115200 |
| `AT+LADDR\r` | `+LADDR=C7C967575C22` | MAC address |
| `AT+RESET\r` | `+OK` | Reinicia aplicando configs salvas |
| `AT+DEFAULT\r` | `+OK` | ⚠️ Factory reset — volta baud 9600 e nome padrão |
| `AT+GVER\r` | `+GVER=...` | Versão firmware (Jieli AT_CHAR) |
| `AT+DISC\r` | `+OK` | Desconectar (só quando conectado) |

### Tabela de baud rates

| Código | Baud |
|--------|------|
| 1 | 1200 |
| 2 | 2400 |
| 3 | 4800 |
| **4** | **9600** ← factory default após AT+DEFAULT |
| 5 | 19200 |
| 6 | 38400 |
| 7 | 57600 |
| **8** | **115200** ← recomendado |

---

## 6. Sketch Arduino — Scan de Baud + Configuração

O sketch `hc05_config.ino` faz scan em todos os bauds tentando resposta, depois configura.

### Método 1 — Scan automático (quando baud é desconhecido)

```cpp
#include <SoftwareSerial.h>

String tryCmd(uint8_t rx, uint8_t tx, uint32_t baud, const char* cmd) {
  SoftwareSerial bt(rx, tx);
  bt.begin(baud);
  delay(200);
  bt.print(cmd); bt.print("\r");
  uint32_t t = millis();
  String r = "";
  while (millis() - t < 1500)
    if (bt.available()) r += (char)bt.read();
  r.trim();
  return r;
}

void setup() {
  Serial.begin(115200);
  delay(1000);

  uint32_t bauds[] = {115200, 9600, 38400, 57600, 19200};
  const char* cmds[] = {"AT+NAME", "AT+BAUD", "AT+GVER"};

  for (uint8_t b = 0; b < 5; b++) {
    for (uint8_t c = 0; c < 3; c++) {
      String r = tryCmd(2, 3, bauds[b], cmds[c]);
      if (r.length()) {
        Serial.print("RESP em "); Serial.print(bauds[b]);
        Serial.print(" | "); Serial.print(cmds[c]);
        Serial.print(" >> "); Serial.println(r);
      }
    }
  }
}

void loop() {}
```

### Método 2 — Configuração direta (quando baud é 9600 após factory reset)

```cpp
#include <SoftwareSerial.h>

SoftwareSerial bt(2, 3); // RX=D2(←TXD módulo), TX=D3(→RXD módulo)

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
  bt.begin(9600);   // baud após factory reset
  delay(1000);

  Serial.println("=== CONFIG JDY-31 ===");
  send("AT+NAME");              // verifica nome atual
  send("AT+NAMESPEEDUINO");     // define nome
  send("AT+PIN4268");           // define senha
  send("AT+BAUD8");             // define 115200
  Serial.println("=== CONCLUIDO ===");
}

void loop() {}
```

> ⚠️ **SoftwareSerial a 115200 é instável no AVR 16MHz** (problema de timing de bit).  
> A 9600 funciona de forma confiável. Para configuração, use 9600 e depois mude com AT+BAUD8.

---

## 7. Script Python — Leitura via Serial

```python
import serial, time

PORT = "COM3"   # ajustar conforme sistema
BAUD = 115200   # ou 9600 se após factory reset

with serial.Serial(PORT, BAUD, timeout=1) as ser:
    time.sleep(2.5)
    ser.read_all()        # descarta boot
    time.sleep(18)        # aguarda sketch terminar
    output = ser.read(4096).decode(errors="replace")
    print(output)
```

---

## 8. Sequência de Recovery (módulo parou de responder)

1. **Desconectar** qualquer dispositivo BT pareado do módulo
2. Comunicar em **9600** — baud garantido após factory reset
3. Se não responder em 9600, tentar **115200** e **38400**
4. Usar terminador **`\r`** (CR only)
5. Reconfigurar:
   ```
   AT+NAMESPEEDUINO\r  →  +OK
   AT+PIN4268\r        →  +OK
   AT+BAUD8\r          →  +OK
   ```

---

## 9. Troubleshooting

| Sintoma | Causa | Solução |
|---------|-------|---------|
| Módulo aparece no BT mas não responde AT | VCC em 5V | Usar **3.3V obrigatoriamente** |
| Módulo não responde AT após `AT+DEFAULT` | Baud resetou para 9600 | Comunicar em **9600** |
| Módulo não responde AT com device Android conectado | Modo transparente ativo | Desconectar/desparear o device |
| Resposta corrompida/ilegível | SoftwareSerial instável a 115200 | Usar 9600 para configuração |
| `AT+NAME=SPEEDUINO` gravou `=SPEEDUINO` | Formato errado | Usar `AT+NAMESPEEDUINO` (sem `=`) |
| `AT` simples não responde | JDY-31 não suporta `AT` sozinho | Usar `AT+NAME`, `AT+BAUD`, `AT+GVER` |

---

## 10. Integração com Speeduino

### Ligação física

```
Speeduino                 JDY-31
─────────────             ──────
3.3V  ─────────────────→  VCC
GND   ─────────────────→  GND
TX2   ─────────────────→  RXD
RX2   ─────────────────→  TXD
```

### Configuração no Speeduino

1. Menu: **Acessórios → Serial Secundária**
2. Habilitar: **Sim**
3. Protocolo: **TunerStudio**
4. Baud rate: **115200**

### Pareamento

1. Buscar dispositivos Bluetooth no celular/PC
2. Selecionar **SPEEDUINO**
3. Senha: **4268**

---

## 11. Comparativo JDY-31 vs HC-05 vs HC-06

| | JDY-31 | HC-05 | HC-06 |
|-|--------|-------|-------|
| Chip | Jieli AC63xx | CSR BC417 | CSR BC417 |
| Chips na PCB | 1 pequeno | 2 | 2 |
| VCC | 3.3V | 3.3V (reg. → 5V OK) | 3.3V (reg. → 5V OK) |
| AT baud | **115200** (ou 9600 após reset) | 38400 | 9600 |
| AT terminador | **`\r`** | `\r\n` | `\r\n` |
| AT mode | Sempre (quando livre) | Via KEY/EN | Sempre (quando livre) |
| `AT` simples | ❌ não responde | ✅ | ✅ |
| Papel | Slave fixo | Master/Slave | Slave fixo |
| iOS | ❌ | ❌ | ❌ |
| Android SPP | ✅ | ✅ | ✅ |

---

## Valores de Fábrica

| Parâmetro | Valor padrão |
|-----------|-------------|
| Nome | JDY-31-SPP |
| Senha | 1234 |
| Baud | **9600** (código 4) |
| Papel | Slave (fixo) |

Para restaurar: `AT+DEFAULT\r` — lembre que o baud volta para **9600**.
