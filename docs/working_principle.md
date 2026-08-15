# Working Principle: LPG Gas Leakage Detection and Alert System

This document explains the technical operation, sensor mechanics, state machine logic, and communication protocol of the **LPG Gas Leakage Detection and Alert System**.

---

## System Architecture Overview

The system operates as an automated real-time gas safety monitor. It continuously samples gas concentrations using an MQ-2 semiconductor gas sensor, evaluates the sampled signal against predefined analog threshold limits on an Arduino UNO microcontroller, displays diagnostic status on an I2C-enabled 16×2 LCD screen, and dispatches remote alerts via a SIM900A GSM module.

```
+------------------+       +-------------------+       +--------------------+
|  MQ-2 Gas Sensor | ----> |    Arduino UNO    | ----> | 16x2 I2C LCD Screen|
|  (Analog Output) |  A0   | (Processing Unit) |  I2C  | (Local Display)    |
+------------------+       +-------------------+       +--------------------+
                                     |
                                     | SoftwareSerial (Pins 10/11)
                                     v
                           +-------------------+       +--------------------+
                           |  SIM900A GSM Mod. | ----> | User Mobile Phone  |
                           |  (External 2A Pwr)|  Cell | (SMS & Voice Call) |
                           +-------------------+       +--------------------+
```

---

## 1. MQ-2 Gas Sensor Operation

The **MQ-2 gas sensor** is a metal-oxide semiconductor gas sensor sensitive to combustible gases including Liquefied Petroleum Gas (LPG), propane, methane, butane, alcohol, hydrogen, and smoke.

### Chemical Sensing Mechanism
- **Sensing Element**: Tin Dioxide ($SnO_2$) ceramic micro-tube with an internal heating element.
- **Clean Air State**: In clean air, oxygen molecules adsorb onto the surface of the $SnO_2$ particles, trapping free electrons and forming a high electric resistance barrier.
- **Gas Presence State**: When exposed to combustible LPG molecules (primarily propane $C_3H_8$ and butane $C_4H_{10}$), the target gas reacts with adsorbed oxygen ions, releasing trapped electrons back into the semiconductor conduction band.
- **Electrical Output**: The internal electrical resistance decreases proportionally as gas concentration increases. An internal load resistor converts this resistance change into an analog output voltage ($0\text{ V}$ to $5\text{ V}$).

---

## 2. Signal Acquisition & Microcontroller Processing

1. **Analog-to-Digital Conversion (ADC)**:
   - The MQ-2 Analog Pin (`AO`) is wired to Arduino UNO Analog Input `A0`.
   - Arduino's 10-bit internal ADC converts the input voltage ($0\text{ V} - 5\text{ V}$) into a digital integer value ranging from **0 to 1023**.
   - Formula:
     $$\text{Gas Value} = \text{ADC Reading} = \left(\frac{V_{\text{out}}}{5.0\text{ V}}\right) \times 1023$$

2. **Real-time Display Update**:
   - The current analog gas value is rendered on Line 1 of the 16×2 Liquid Crystal Display using the $I^2C$ protocol (`SDA` on Pin `A4`, `SCL` on Pin `A5`).

---

## 3. Multi-Tier Alert State Machine

The system software evaluates `gasValue` on every loop iteration (~1 second) and transitions across three primary operational states:

| State | Gas Value Range | LCD Display Text | GSM Action | System Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **Normal / Safe** | `gasValue < 400` | `SAFE` | None | Continuous monitoring; no alerts sent. |
| **Gas Warning** | `400 <= gasValue <= 700` | `GAS DETECTED!` | **SMS Sent** | Dispatches warning SMS once to recipient number. |
| **Critical Danger** | `gasValue > 700` | `DANGER! GAS!` | **Voice Call Made** | Initiates phone call; holds line active ~15s, then hangs up. |

---

## 4. GSM Alert Communication Protocol

The Arduino UNO interfaces with the **SIM900A GSM module** via `SoftwareSerial` on Pin 10 (Arduino RX) and Pin 11 (Arduino TX) at a baud rate of 9600 baud using standard Hayes **AT Commands**.

### A. SMS Warning Message Flow
When `gasValue` enters the range **400 to 700**:
1. `AT+CMGF=1\r\n` — Configures the SIM900A to Text Mode.
2. `AT+CMGS="8793626573"\r\n` — Specifies recipient mobile number.
3. Message Payload:
   ```text
   WARNING! LPG GAS LEAKAGE DETECTED.
   Please check immediately.
   ```
4. `ASCII 26` (`CTRL+Z` / `0x1A`) — Transmits the message payload over the cellular network.

### B. Voice Call Emergency Flow
When `gasValue` exceeds **700**:
1. `ATD8793626573;\r\n` — Dials recipient phone number (the trailing semicolon `;` indicates a voice call command).
2. `delay(15000)` — Holds the phone call active for 15 seconds to alert the user even if their phone is on silent.
3. `ATH\r\n` — Sends hang-up command to terminate the call.

---

## 5. Anti-Spam Latching & Hysteresis Reset

To prevent the module from repeatedly sending dozens of SMS messages or repeatedly making phone calls during an ongoing gas leak event:

1. **State Latching Flags**:
   - `bool smsSent = false;`
   - `bool callMade = false;`
   - When an SMS is sent, `smsSent` is set to `true`. Further iterations in the warning zone skip sending SMS.
   - When a call is placed, `callMade` is set to `true`. Further iterations in the danger zone skip placing calls.

2. **Hysteresis Reset Threshold (`< 350`)**:
   - To prevent rapid alert toggling (oscillation) when gas levels hover near the 400 boundary, the system uses a **lower reset boundary of 350**.
   - Alert flags are reset (`smsSent = false`, `callMade = false`) **only when the gas reading drops strictly below 350**.
   - Once cleared, the system is fully re-armed to issue new alerts if gas levels rise again in the future.
