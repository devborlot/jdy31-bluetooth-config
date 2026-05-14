# Dossiê: Investigação do Módulo Bluetooth "HC-05" Jieli JDY-31

**Data:** 2026-05-13  
**Resultado final:** Módulo configurado com sucesso  
**Tempo de investigação:** ~3 horas  

---

## 1. Contexto

Objetivo: configurar um módulo Bluetooth para comunicar com uma ECU Speeduino via TunerStudio/MSdroid, definindo nome `SPEEDUINO` e senha `4268`.

Hardware envolvido:
- Arduino Nano (clone CH340)
- Módulo Bluetooth de PCB azul, 6 pinos (STATE, RXD, TXD, GND, VCC, EN)
- Aparência idêntica ao HC-05 padrão

---

## 2. Linha do Tempo da Investigação

### Fase 1 — Presunção de HC-05

**Hipótese inicial:** Módulo é um HC-05 clássico (CSR BC417).  
**Procedimento padrão:**
- EN conectado à 3.3V do Nano
- VCC em 5V
- SoftwareSerial: RX=D2 (←TXD do módulo), TX=D3 (→RXD do módulo)
- Baud 38400, terminador `\r\n`
- Comandos: `AT`, `AT+VERSION`, etc.

**Resultado:** Sem resposta alguma.

---

### Fase 2 — Descartando problemas de fiação

Testado metodicamente:

| Teste | Resultado |
|-------|-----------|
| Continuidade de todos os fios (multímetro) | OK |
| Teste de continuidade digital D2↔D3 (sketch) | OK |
| Módulo aparece no Bluetooth do celular | ✅ Módulo vivo |
| LED acende quando energizado | ✅ |
| Scan de bauds: 9600, 19200, 38400, 57600, 115200 | Sem resposta |
| Scan de terminadores: `\r\n`, `\r`, `\n`, sem terminador | Sem resposta |

**Conclusão:** Hardware OK, problema era de protocolo/firmware.

---

### Fase 3 — Tentativas de forçar AT mode (modo HC-05)

Tentativas de entrar em AT mode via pino EN:

| Tentativa | Detalhe | Resultado |
|-----------|---------|-----------|
| EN fixo em 3.3V | Static HIGH durante power-on | Sem resposta |
| EN em D4 (5V), toggle LOW→HIGH | Software-controlled | Sem resposta |
| EN HIGH antes do VCC via D5 | Controlando VCC pelo Nano | Sem resposta |
| EN toggle enquanto módulo ligado | Algumas variantes HC-05 | Sem resposta |
| Swap D2↔D3 no SoftwareSerial | Labels invertidos? | Sem resposta |

**Lição:** O pino EN neste módulo **não** funciona como no HC-05 clássico.

---

### Fase 4 — Identificação do chip

Fotografia do chip revelou o logo **JL** (Jieli Technology, 珠海炬力) com cristal de 24MHz ao lado.

**Descoberta crítica:** Não é HC-05. É da família **Jieli AC63/AC632x** — chip completamente diferente, com firmware proprietário.

---

### Fase 5 — Pesquisa sobre Jieli

Documentação oficial Jieli (SDK no GitHub) revela três perfis de firmware possíveis:

| Firmware | UART | AT |
|----------|------|----|
| SPP+BLE transparente | Dados apenas | Nenhum |
| AT_COM | Protocolo binário | Binário (não texto) |
| **AT_CHAR** | **Texto** | **Textual, 115200, CR only** |

**Diferença-chave identificada:**
- HC-05: `38400 baud`, `\r\n`, pino EN para AT mode
- Jieli AT_CHAR: `115200 baud`, `\r` apenas, sem modo especial — responde AT quando não pareado

---

### Fase 6 — Identificação como JDY-31

Pesquisa adicional: módulo é um **JDY-31**, baseado em chip Jieli, compatível pinout com HC-06, Bluetooth 3.0 SPP.

**Mudança crítica de fiação:**  
- VCC de 5V → **3.3V** (JDY-31 aceita 1.8–3.6V, não 5V)

---

### Fase 7 — Primeiro contato (breakthrough)

Com VCC em 3.3V, 115200 baud e terminador `\r`:

```
AT+NAME?  →  +OK          ← módulo respondeu!
AT+NAME   →  +NAME=?      ← nome não configurado
AT+LADDR  →  +LADDR=C7C967575C22  ← MAC address
```

---

### Fase 8 — Mapeamento dos comandos corretos

Por tentativa e erro, descoberto o formato exato:

| Operação | Formato correto | Formato que NÃO funciona |
|----------|----------------|--------------------------|
| Query nome | `AT+NAME` | `AT+NAME?` |
| Set nome | `AT+NAME=SPEEDUINO` | `AT+NAMESPEEDUINO` |
| Query baud | `AT+BAUD` | `AT+BAUD?` |
| Set baud | `AT+BAUD8` | `AT+BAUD=8`, `AT+UART=...` |
| Set PIN | `AT+PIN4268` | `AT+PIN=4268`, `AT+PSWD=...` |
| Reset | `AT+RESET` | — |

---

### Fase 9 — Configuração final

```
AT+NAME=SPEEDUINO  →  +OK  ✅
AT+PIN4268         →  +OK  ✅
AT+BAUD8           →  +OK  ✅
AT+RESET           →  +OK  ✅

Verificação:
AT+NAME  →  +NAME==SPEEDUINO  ✅
AT+BAUD  →  +BAUD=8  (115200)  ✅
```

---

## 3. Causa Raiz

| Problema | Causa Real |
|----------|-----------|
| Não entrava em AT mode | Não existe "AT mode" no JDY-31 — ele sempre responde quando não pareado |
| Não respondia em 38400 | Baud correto é 115200 |
| Não respondia com `\r\n` | Terminador correto é `\r` (CR only) |
| Danos potenciais | VCC em 5V (máximo é 3.6V) — corrigido para 3.3V |
| Confusão inicial | PCB idêntica ao HC-05, mas chip completamente diferente |

---

## 4. Lições Aprendidas

1. **Logo no chip > aparência da PCB.** PCB azul de 6 pinos não significa HC-05.
2. **JL = Jieli** — protocolo completamente diferente do CSR/HC-05.
3. **Sempre verificar VCC máximo** antes de energizar módulo desconhecido.
4. **JDY-31 não tem "AT mode"** — responde AT a 115200, CR only, quando não pareado.
5. **Comandos Jieli sem `=` para SET de PIN e BAUD** (formato inconsistente por comando).

---

## 5. Configuração Final Aplicada

```
Nome:   SPEEDUINO
Senha:  4268
Baud:   115200 (código 8)
MAC:    C7:C9:67:57:5C:22
```
