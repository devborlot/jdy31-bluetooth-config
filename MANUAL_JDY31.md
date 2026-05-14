# Manual Completo — Módulo Bluetooth JDY-31 (Jieli)
### PCB Azul 6 Pinos | Bluetooth 3.0 SPP | Compatível HC-06

---

## 1. Identificação

O JDY-31 é um módulo Bluetooth Serial frequentemente vendido como "HC-05 clone". Para identificar:

| Característica | JDY-31 | HC-05 genuíno |
|----------------|--------|---------------|
| Chip | Jieli AC63xx (logo **JL**) | CSR BC417 |
| Cristal | 24 MHz | 26 MHz |
| Chips na PCB | 1 (pequeno, quadrado) | 2 (um grande + regulador) |
| VCC máximo | **3.6V** | 3.6V (com regulador na placa → 5V OK) |
| AT mode via EN | **Não** | Sim |
| Bluetooth | 3.0 SPP | 2.0 SPP |
| Compatível HC-06 | **Sim** (pinout) | — |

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
| VCC | Alimentação | **1.8V a 3.6V** (3.3V recomendado) |
| EN | Enable | HIGH = ligado, LOW = desligado. Sem função de AT mode. |

> ⚠️ **ATENÇÃO:** VCC máximo é 3.6V. Conectar 5V pode danificar o módulo a longo prazo, mesmo que funcione inicialmente.

---

## 3. Especificações Técnicas

| Parâmetro | Valor |
|-----------|-------|
| Bluetooth | 3.0 (SPP — Serial Port Profile) |
| Frequência | 2.4 GHz ISM |
| Modulação | GFSK |
| Potência TX | até 8 dBm |
| Alcance | até 30 metros (campo aberto) |
| Lógica | 3.3V |
| Corrente típica | ~30–50 mA em transmissão |
| Corrente sleep | < 1 mA |
| Compatibilidade | Windows, Linux, Android (SPP) |

> ℹ️ iOS **não** é compatível — iOS não suporta Bluetooth Classic SPP sem certificação MFi.

---

## 4. Ligação com Arduino Nano (5V)

```
Arduino Nano              JDY-31
──────────────            ──────
3.3V  ─────────────────→  VCC
GND   ─────────────────→  GND
D2    ─────────────────→  TXD   (Nano lê dados do módulo)
D3 ──[1kΩ]─────────────→  RXD   (Nano envia dados ao módulo)
3.3V  ─────────────────→  EN    (ou deixar solto)
```

> O resistor de 1kΩ em série no D3→RXD é recomendado para proteger o módulo de 5V lógicos do Nano. Sem ele o módulo pode funcionar mas opera fora da especificação.

### Código Arduino (SoftwareSerial)

```cpp
#include <SoftwareSerial.h>

SoftwareSerial btSerial(2, 3); // RX=D2(←TXD), TX=D3(→RXD)

void setup() {
  Serial.begin(115200);
  btSerial.begin(115200); // baud padrão de fábrica
}

void loop() {
  if (Serial.available())  btSerial.write(Serial.read());
  if (btSerial.available()) Serial.write(btSerial.read());
}
```

---

## 5. Comunicação Serial (AT Commands)

### Parâmetros obrigatórios

| Parâmetro | Valor |
|-----------|-------|
| Baud rate | **115200** (padrão de fábrica) |
| Data bits | 8 |
| Stop bits | 1 |
| Paridade | Nenhuma |
| Flow control | Nenhum |
| **Terminador** | **`\r` (CR only — NÃO usar `\r\n`)** |

### Quando o módulo responde AT?

O JDY-31 **não tem "AT mode"** como o HC-05. Ele responde a comandos AT **sempre que não está pareado/conectado** a um dispositivo Bluetooth. Assim que um dispositivo conecta, a UART passa a ser transparente (dados).

Não é necessário nenhum procedimento especial de pino EN ou botão.

---

## 6. Tabela Completa de Comandos AT

### Formato
- **Query:** `AT+COMANDO` + `\r`
- **Set:** `AT+COMANDOVALOR` + `\r` (SEM `=` — exceto nomes/valores com caracteres especiais)
- **Resposta OK:** `+OK`
- **Resposta query:** `+COMANDO=valor`

### Comandos verificados

| Comando | Tipo | Exemplo | Resposta |
|---------|------|---------|----------|
| `AT+NAME` | Query nome | `AT+NAME\r` | `+NAME=JDY-31-SPP` |
| `AT+NAME<xxx>` | Set nome | `AT+NAMESPEEDUINO\r` | `+OK` |
| `AT+PIN<xxxx>` | Set senha | `AT+PIN4268\r` | `+OK` |
| `AT+BAUD` | Query baud | `AT+BAUD\r` | `+BAUD=8` |
| `AT+BAUD<n>` | Set baud | `AT+BAUD8\r` | `+OK` |
| `AT+LADDR` | Query MAC | `AT+LADDR\r` | `+LADDR=C7C967575C22` |
| `AT+RESET` | Reset | `AT+RESET\r` | `+OK` |
| `AT+DEFAULT` | Factory reset | `AT+DEFAULT\r` | `+OK` |
| `AT+DISC` | Desconectar | `AT+DISC\r` | `+OK` (só quando conectado) |
| `AT+NAME?` | (não retorna valor) | `AT+NAME?\r` | `+OK` |

> ⚠️ **Inconsistência do firmware:** SET de nome usa `=`, SET de PIN e BAUD não usa `=`. Atenção ao formato correto de cada comando.

### Códigos de Baud Rate

| Código | Baud |
|--------|------|
| 1 | 1200 |
| 2 | 2400 |
| 3 | 4800 |
| 4 | 9600 |
| 5 | 19200 |
| 6 | 38400 |
| 7 | 57600 |
| **8** | **115200** |

---

## 7. Configuração via Arduino Nano (Script Completo)

Sketch para configurar o JDY-31 automaticamente:

```cpp
#include <SoftwareSerial.h>

SoftwareSerial btSerial(2, 3);

String readBT(uint16_t ms = 1500) {
  uint32_t t = millis();
  String r = "";
  while (millis() - t < ms)
    if (btSerial.available()) r += (char)btSerial.read();
  r.trim();
  return r;
}

void send(const char* cmd) {
  btSerial.print(cmd); btSerial.print("\r");
  String r = readBT(1500);
  Serial.print(">> "); Serial.print(cmd);
  Serial.print("  <<  "); Serial.println(r.length() ? r : "(sem resposta)");
}

void setup() {
  Serial.begin(115200);
  btSerial.begin(115200);
  delay(1000);

  Serial.println("=== JDY-31 CONFIG ===");
  send("AT+NAME");              // verifica nome atual
  send("AT+NAMESPEEDUINO");     // define nome (SEM = para nao gravar =SPEEDUINO)
  send("AT+PIN4268");           // define senha
  send("AT+BAUD8");             // define 115200
  send("AT+NAME");              // confirma nome
  send("AT+BAUD");              // confirma baud
  send("AT+LADDR");             // mostra MAC
  send("AT+RESET");             // aplica configurações
  Serial.println("=== CONCLUIDO ===");
}

void loop() {}
```

**Ligação para configuração:**
```
Nano 3.3V → JDY-31 VCC
Nano GND  → JDY-31 GND
Nano D2   → JDY-31 TXD
Nano D3   → JDY-31 RXD  (idealmente com 1kΩ em série)
Nano 3.3V → JDY-31 EN   (ou deixar solto)
```

---

## 8. Integração com Speeduino

### Ligação física

```
Speeduino                 JDY-31
─────────────             ──────
3.3V  ─────────────────→  VCC
GND   ─────────────────→  GND
TX2   ─────────────────→  RXD
RX2   ─────────────────→  TXD
```

> Usar a serial secundária do Speeduino (Serial2 / pinos dedicados BT na placa).

### Configuração no Speeduino

1. Acessar menu: **Acessórios → Serial Secundária**
2. Habilitar: **Sim**
3. Protocolo: **TunerStudio** (ou MSdroid/RealDash conforme app)
4. Baud rate: **115200**

### Pareamento

1. No celular/PC: buscar dispositivos Bluetooth
2. Selecionar **SPEEDUINO**
3. Senha: **4268**
4. No TunerStudio: **Comunicações → Bluetooth → Parear novo dispositivo**

---

## 9. Troubleshooting

### Módulo não responde AT

| Causa | Solução |
|-------|---------|
| Módulo pareado com outro dispositivo | Desparear todos os dispositivos no celular/PC |
| Baud errado | JDY-31 usa 115200 (não 38400 como HC-05) |
| Terminador errado | Usar `\r` (CR only), não `\r\n` |
| VCC alto | Verificar se VCC está em 3.3V, não 5V |
| Tentando usar fluxo HC-05 | JDY-31 não tem AT mode via EN — ignorar pino EN |

### Módulo não aparece no Bluetooth

| Causa | Solução |
|-------|---------|
| Já está pareado/conectado | Desconectar do dispositivo pareado |
| EN em LOW | Colocar EN em HIGH ou 3.3V |
| Sem alimentação | Verificar VCC e GND |

### Dados corrompidos / comunicação instável

| Causa | Solução |
|-------|---------|
| Nível lógico 5V no RXD | Adicionar resistor 1kΩ em série no TX do MCU |
| SoftwareSerial instável em 115200 | Usar hardware serial se disponível, ou reduzir baud (`AT+BAUD7` = 57600) |

---

## 10. Valores de Fábrica (Default)

| Parâmetro | Valor padrão |
|-----------|-------------|
| Nome | JDY-31-SPP |
| Senha | 1234 |
| Baud | 9600 (código 4) |
| Papel | Slave (fixo) |

Para restaurar: `AT+DEFAULT\r`

---

## 11. Comparativo JDY-31 vs HC-05 vs HC-06

| | JDY-31 | HC-05 | HC-06 |
|-|--------|-------|-------|
| Chip | Jieli AC63xx | CSR BC417 | CSR BC417 |
| Pinos | 6 (com STATE e EN) | 6 (com STATE e KEY) | 4 (VCC, GND, TX, RX) |
| VCC | 3.3V | 3.3V (placa tem reg. 5V) | 3.3V (placa tem reg. 5V) |
| AT baud | 115200 | 38400 | 9600 |
| AT terminador | `\r` | `\r\n` | `\r\n` |
| AT mode | Sempre (quando livre) | Via pino KEY/EN | Sempre (quando livre) |
| Papel | Slave fixo | Master/Slave | Slave fixo |
| iOS | ❌ | ❌ | ❌ |
| Android SPP | ✅ | ✅ | ✅ |
| Identificar | Logo JL no chip | 2 chips na PCB | 4 pinos apenas |
