# Estado do Módulo BT JDY-31 — Configurado e Funcional

## Hardware

### Módulo
- **Modelo:** JDY-31 (chip Jieli AC63xx, logo JL na PCB)
- **NÃO é HC-05** (HC-05 usa CSR BC417, tem 2 chips na PCB)
- **Bluetooth:** 3.0 SPP, slave fixo
- **VCC máximo:** 3.6V (usar 3.3V do Nano)

### Pinagem de configuração (Nano ↔ JDY-31)

```
Arduino Nano          JDY-31
────────────          ──────
3.3V  ──────────────→ VCC
GND   ──────────────→ GND
D2    ──────────────→ TXD   (Nano lê dados do módulo)
D3    ──────────────→ RXD   (Nano envia dados ao módulo)
```

> ⚠️ VCC **obrigatoriamente em 3.3V**. Em 5V o módulo liga mas não responde AT.
> ⚠️ EN pode ficar solto ou em 3.3V — não tem função de AT mode no JDY-31.

---

## Estado atual do módulo

| Parâmetro | Valor |
|-----------|-------|
| Nome BT   | **SPEEDUINO** |
| PIN       | **4268** |
| Baud      | **8 = 115200** |
| Papel     | Slave (fixo) |

---

## Protocolo AT do JDY-31 (AT_CHAR Jieli)

| Parâmetro | Valor |
|-----------|-------|
| Baud para AT | **115200** (quando configurado) ou **9600** (factory default) |
| Data bits | 8 |
| Stop bits | 1 |
| Paridade | Nenhuma |
| Terminador | **`\r` (CR only)** — NUNCA `\r\n` |
| AT mode | Sempre ativo quando nenhum dispositivo BT está conectado |

> ⚠️ **Armadilha crítica:** `AT+DEFAULT` reseta o baud para **9600**. Após factory reset,
> comunicar em 9600 para reconfigurar, depois `AT+BAUD8` para voltar a 115200.

### Comandos verificados

| Comando | Resposta | Observação |
|---------|----------|------------|
| `AT+NAME?\r` | `+OK` | Query — retorna +OK, não o valor |
| `AT+NAME\r` | `+NAME=SPEEDUINO` | Query alternativa que retorna o valor |
| `AT+NAMESPEEDUINO\r` | `+OK` | Set nome (SEM `=`) |
| `AT+PIN4268\r` | `+OK` | Set senha (SEM `=`) |
| `AT+BAUD8\r` | `+OK` | Set baud 115200 |
| `AT+BAUD?\r` | `+BAUD=8` | Query baud |
| `AT+LADDR\r` | `+LADDR=...` | MAC address |
| `AT+RESET\r` | `+OK` | Reinicia com configs salvas |
| `AT+DEFAULT\r` | `+OK` | ⚠️ Factory reset — reseta baud para 9600 e nome |

### Tabela de bauds

| Código | Baud |
|--------|------|
| 4 | 9600 (factory default após AT+DEFAULT) |
| 7 | 57600 |
| **8** | **115200** |

---

## Sketch Arduino de configuração

**Arquivo:** `hc05_config.ino`

Fluxo que funcionou (quando módulo está em 9600 após AT+DEFAULT):

```cpp
#include <SoftwareSerial.h>

SoftwareSerial bt(2, 3); // RX=D2(←TXD módulo), TX=D3(→RXD módulo)

void setup() {
  Serial.begin(115200);
  bt.begin(9600);        // factory default após AT+DEFAULT
  delay(1000);

  // Configurar
  bt.print("AT+NAMESPEEDUINO\r");  delay(2000); // set nome
  bt.print("AT+PIN4268\r");        delay(2000); // set senha
  bt.print("AT+BAUD8\r");          delay(2000); // set 115200

  // Módulo agora em 115200
  bt.end();
  bt.begin(115200);
  // verificar...
}
```

> ⚠️ **SoftwareSerial a 115200 é instável no AVR 16MHz.** A 9600 funciona bem.
> Recomendado: configurar em 9600, setar AT+BAUD8, e não depender de leitura de resposta a 115200.

---

## Sequência para reconfigurar do zero

Se o módulo parar de responder:

1. Verificar se algum dispositivo BT está conectado — **desconectar tudo**
2. Comunicar em **9600** (factory default ou último baud conhecido)
3. Se não responder em 9600, tentar 115200, 38400
4. Enviar comandos com terminador **`\r`** (CR only)
5. Reconfigurar: `AT+NAMESPEEDUINO\r`, `AT+PIN4268\r`, `AT+BAUD8\r`

---

## Ligação final no Speeduino

```
Speeduino             JDY-31
─────────             ──────
3.3V  ──────────────→ VCC
GND   ──────────────→ GND
TX2   ──────────────→ RXD
RX2   ──────────────→ TXD
```

**Configuração Speeduino:** Acessórios → Serial Secundária → Habilitar → TunerStudio → 115200 baud

**Pareamento:** buscar SPEEDUINO, senha **4268**
