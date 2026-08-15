# LPG Gas Leakage Detection and Alert System

![Arduino](https://img.shields.io/badge/Board-Arduino%20UNO-00979D?style=for-the-badge&logo=arduino&logoColor=white)
![C++](https://img.shields.io/badge/Language-Embedded%20C%2B%2B-00599C?style=for-the-badge&logo=cplusplus&logoColor=white)
![GSM](https://img.shields.io/badge/Communication-SIM900A%20GSM-FF6F00?style=for-the-badge)
![IoT Safety](https://img.shields.io/badge/Domain-IoT%20%26%20Safety-10B981?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)

An automated, real-time IoT safety project designed to detect Liquefied Petroleum Gas (LPG) leakage and trigger immediate visual and cellular alerts (SMS and phone call) to prevent fire accidents and hazardous gas exposure in homes and industrial environments.

---

## Table of Contents
1. [Project Title](#lpg-gas-leakage-detection-and-alert-system)
2. [Project Description](#2-project-description)
3. [Problem Statement](#3-problem-statement)
4. [Objective](#4-objective)
5. [Key Features](#5-key-features)
6. [Components Required](#6-components-required)
7. [Hardware Connections](#7-hardware-connections)
8. [Working Principle](#8-working-principle)
9. [Gas Detection Thresholds](#9-gas-detection-thresholds)
10. [GSM SMS Functionality](#10-gsm-sms-functionality)
11. [GSM Calling Functionality](#11-gsm-calling-functionality)
12. [Circuit & System Architecture](#12-circuit--system-architecture)
13. [Software Requirements](#13-software-requirements)
14. [Arduino Library Requirements](#14-arduino-library-requirements)
15. [How to Upload the Code](#15-how-to-upload-the-code)
16. [How to Test the Project](#16-how-to-test-the-project)
17. [Safety Precautions](#17-safety-precautions)
18. [Limitations](#18-limitations)
19. [Future Improvements](#19-future-improvements)
20. [Project Folder Structure](#20-project-folder-structure)

---

## 2. Project Description

The **LPG Gas Leakage Detection and Alert System** uses an **Arduino UNO**, an **MQ-2 gas sensor**, a **16×2 I2C LCD display**, and a **SIM900A GSM module** to continuously monitor gas levels in the surrounding environment.

When gas levels remain safe, the LCD displays current readings alongside a `SAFE` indicator. When gas levels rise above pre-calibrated safety limits, the system automatically escalates alerts:
- **Moderate Gas Leak (400–700)**: Displays `GAS DETECTED!` on the LCD and dispatches a warning **SMS text message** to the user's mobile phone.
- **Critical Gas Leak (> 700)**: Displays `DANGER! GAS!` on the LCD and places an **emergency voice call** to ensure immediate attention even if the user's phone is muted.

---

## 3. Problem Statement

LPG (Liquefied Petroleum Gas) is widely used for residential cooking and industrial heating. However, un-detected gas leaks pose severe risks of explosion, fire hazards, and asphyxiation. Traditional gas detectors often rely on local buzzers that go unnoticed when occupants are asleep or away from home. A remote cellular alert system bridges this critical safety gap by notifying users anywhere over the GSM network.

---

## 4. Objective

- Develop an affordable, reliable, micro-controller-based gas monitoring unit.
- Provide clear local visual status using a 16×2 Liquid Crystal Display ($I^2C$).
- Implement remote cellular notification via SMS and voice call using the SIM900A GSM module.
- Prevent false alert spams using alert-state latching and hysteresis reset logic.

---

## 5. Key Features

- **Real-Time Monitoring**: Continuous sampling of combustible gas concentration.
- **Dual-Tier Alert Escalation**: SMS warning for moderate leaks; phone call for critical danger.
- **Anti-Spam State Latching**: Prevents sending dozens of SMS messages or repeated calling during an ongoing leak event.
- **Hysteresis Recovery (< 350)**: Resets system alert state only after gas dissipates safely below 350.
- **Compact I2C Wiring**: Reduces LCD pin usage down to just 2 wires (SDA & SCL).
- **Beginner-Friendly Code**: Clean C++ code structure with configurable parameters.

---

## 6. Components Required

| Component | Quantity | Specification / Description |
| :--- | :--- | :--- |
| **Arduino UNO R3** | 1 | Microcontroller board based on ATmega328P |
| **MQ-2 Gas Sensor** | 1 | Semiconductor sensor for LPG, Propane, Smoke, Butane |
| **SIM900A GSM Module** | 1 | Dual-Band 900/1800 MHz GSM module with SIM card slot |
| **16×2 LCD Display with I2C** | 1 | HD44780 LCD with PCF8574 I2C adapter backpack |
| **External Power Supply** | 1 | 12V / 5V DC power adapter (minimum 2A output) |
| **2G/3G/4G SIM Card** | 1 | Mini SIM card with active 2G network support & balance |
| **Breadboard & Jumper Wires**| Set | Male-to-Male and Male-to-Female jumper wires |
| **Mobile Phone** | 1 | Recipient phone to receive warning SMS and calls |

---

## 7. Hardware Connections

| Component Pin | Arduino UNO Pin | Notes |
| :--- | :--- | :--- |
| **MQ-2 VCC** | `5V` | Powered by Arduino +5V rail |
| **MQ-2 GND** | `GND` | Shared Common Ground |
| **MQ-2 AO** | `A0` | Analog signal input |
| **SIM900A TX** | `Pin 10` | Connects to Arduino SoftwareSerial RX |
| **SIM900A RX** | `Pin 11` | Connects to Arduino SoftwareSerial TX |
| **SIM900A GND** | `GND` | Shared Common Ground |
| **SIM900A VCC** | **External PSU** | **Must use separate 12V/2A or 5V/2A Power Supply!** |
| **LCD SDA** | `A4` | $I^2C$ Data line |
| **LCD SCL** | `A5` | $I^2C$ Clock line |
| **LCD VCC** | `5V` | Powered by Arduino 5V |
| **LCD GND** | `GND` | Shared Common Ground |

> [!CAUTION]
> **Important Power Supply Requirement**: The SIM900A module consumes peak current bursts up to **2 Amperes** during cellular transmission. **Do NOT power the SIM900A directly from the Arduino 5V pin**, as it will cause system brownouts and resets. Use a dedicated external 2A power supply and connect all GND pins together.

---

## 8. Working Principle

1. **Gas Sensing**: The MQ-2 sensor's Tin Dioxide ($SnO_2$) layer changes electrical resistance when exposed to LPG gas molecules.
2. **Signal Sampling**: Arduino samples the analog voltage on pin `A0` ($0 - 1023$ integer range).
3. **Display Update**: The current gas value is shown on Line 1 of the 16×2 I2C LCD.
4. **State Machine Processing**:
   - `gasValue < 400`: System displays `SAFE`.
   - `400 <= gasValue <= 700`: LCD displays `GAS DETECTED!`. Arduino triggers `sendSMS()` once.
   - `gasValue > 700`: LCD displays `DANGER! GAS!`. Arduino triggers `makePhoneCall()` once (~15 sec active call).
5. **Hysteresis & Reset**: The alert state resets only when `gasValue` drops below **350**, re-arming the system for future events.

---

## 9. Gas Detection Thresholds

| State | Analog Range (0-1023) | LCD Display | Action Taken |
| :--- | :--- | :--- | :--- |
| **Normal** | `< 400` | `SAFE` | Monitoring active; no SMS or call. |
| **Gas Warning** | `400 – 700` | `GAS DETECTED!` | Sends warning SMS via SIM900A GSM. |
| **Critical Danger**| `> 700` | `DANGER! GAS!` | Places emergency phone call (~15s duration). |
| **System Reset** | `< 350` | `SAFE` | Resets alert flags (`smsSent` & `callMade`). |

*Note: Threshold values are raw ADC readings and can be calibrated for specific room environments in `src/LPG_Gas_Leakage_Detector.ino`.*

---

## 10. GSM SMS Functionality

When `gasValue` enters the range **400 to 700**, the Arduino executes `sendSMS()` using standard GSM AT commands:
```text
AT+CMGF=1\r\n           --> Set Text Mode
AT+CMGS="8793626573"\r\n --> Set Recipient Mobile Number
WARNING! LPG GAS LEAKAGE DETECTED.
Please check immediately.
ASCII 26 (Ctrl+Z)      --> Transmit SMS Payload
```

---

## 11. GSM Calling Functionality

When `gasValue` exceeds **700**, the Arduino executes `makePhoneCall()`:
```text
ATD8793626573;\r\n  --> Dial phone number (voice mode)
delay(15000)        --> Hold call active for 15 seconds
ATH\r\n             --> Hang up call
```

---

## 12. Circuit & System Architecture

### Simple System Flow
```text
MQ-2 Sensor
    ↓
Arduino UNO
    ↓
Gas Level Analysis
    ↓
LCD Display
    ↓
400+ → SMS Alert
    ↓
700+ → Phone Call
```

### Mermaid Block Diagram
```mermaid
flowchart TD
    A[MQ-2 Gas Sensor] -->|Analog Voltage A0| B[Arduino UNO Microcontroller]
    B -->|I2C SDA/SCL| C[16x2 LCD Display]
    B -->|SoftwareSerial Pins 10/11| D[SIM900A GSM Module]
    E[External 12V 2A Power Supply] -->|Power Line| D
    
    subgraph Threshold Evaluation
        B --> F{Gas Value Check}
        F -->|< 400| G[Display: SAFE]
        F -->|400 to 700| H[Display: GAS DETECTED! & Send SMS]
        F -->|> 700| I[Display: DANGER! GAS! & Make Phone Call]
        F -->|< 350| J[Reset Alert State & Display SAFE]
    end
    
    H -->|GSM Network| K[User Mobile Phone - SMS]
    I -->|GSM Network| L[User Mobile Phone - Call]
```

### System Images
| Circuit Wiring Diagram | Prototype Hardware Setup | 16x2 LCD Display Readout |
| :---: | :---: | :---: |
| ![Circuit Diagram](images/circuit_diagram.png) | ![Prototype](images/prototype.jpg) | ![LCD Display](images/lcd_display.jpg) |

*Note: The images above are generated visual schematics for this project. Replace them with your own hardware photos in the `images/` folder if desired.*

---

## 13. Software Requirements

- **Arduino IDE**: Version 1.8.x or 2.x ([Download Arduino IDE](https://www.arduino.cc/en/software))
- **USB Driver**: CH340 or FTDI driver (if using Arduino UNO clone board)

---

## 14. Arduino Library Requirements

The project uses standard and well-maintained Arduino libraries:
1. **`Wire.h`** (Built-in Arduino library for I2C communication)
2. **`SoftwareSerial.h`** (Built-in Arduino library for virtual serial UART on pins 10 & 11)
3. **`LiquidCrystal_I2C.h`** by Frank de Brabander / Marco Schwartz

### Installing LiquidCrystal_I2C in Arduino IDE:
1. Open Arduino IDE.
2. Go to **Sketch** -> **Include Library** -> **Manage Libraries...**
3. Search for `LiquidCrystal_I2C`.
4. Click **Install**.

---

## 15. How to Upload the Code

1. Connect your Arduino UNO to your computer using a USB Type-B cable.
2. Open [`src/LPG_Gas_Leakage_Detector.ino`](src/LPG_Gas_Leakage_Detector.ino) in Arduino IDE.
3. Replace the phone number variable with your target mobile number:
   ```cpp
   String recipientNumber = "YOUR_10_DIGIT_NUMBER";
   ```
4. Select board: **Tools** -> **Board** -> **Arduino AVR Boards** -> **Arduino Uno**.
5. Select port: **Tools** -> **Port** -> Select your COM port (e.g., `COM3`).
6. Click **Upload** (or press `Ctrl + U`).

---

## 16. How to Test the Project

Refer to [docs/testing.md](docs/testing.md) for detailed test procedures.

1. **Safe Test**: Power on the system. Observe `Gas Value` below 350 and `SAFE` on LCD.
2. **Warning Test**: Hold an unlit gas lighter near the MQ-2 sensor until the gas value reaches 400–700. Verify `GAS DETECTED!` on LCD and SMS receipt.
3. **Danger Test**: Hold gas lighter closer until gas value exceeds 700. Verify `DANGER! GAS!` on LCD and incoming phone call.
4. **Reset Test**: Remove gas source. Allow gas value to drop below 350. Verify LCD displays `SAFE` and alert state resets.

---

## 17. Safety Precautions

- Perform gas leak testing in a well-ventilated area.
- Use an unlit gas lighter to release gas for testing; **never use open flames**.
- Ensure the external SIM900A power supply is regulated and shares a common ground with the Arduino.
- Double-check all wiring connections before connecting power.

---

## 18. Limitations

- **Network Dependency**: SMS and call alerts depend on 2G cellular network coverage and SIM card account balance.
- **Analog Threshold Calibration**: Sensor readings vary with ambient temperature and humidity; calibration is required.
- **MQ-2 Warm-Up**: Requires 1–2 minutes after power-on to give accurate readings.

---

## 19. Future Improvements

- **Buzzer & Exhaust Fan Relay**: Automatically trigger an audible alarm buzzer and turn on an exhaust fan to clear leaked gas.
- **Solenoid Valve Control**: Integrate an automatic gas pipe shut-off valve when danger threshold (>700) is reached.
- **Wi-Fi / IoT Cloud Dashboard**: Add ESP8266/ESP32 integration for real-time cloud data logging on ThingSpeak or Blynk.
- **Battery Backup**: Add a lithium-ion battery backup system to keep the detector active during power outages.

---

## 20. Project Folder Structure

```text
LPG-Gas-Leakage-Detector/
│
├── README.md                          # Main project overview & documentation
├── LICENSE                            # MIT License file
│
├── src/
│   └── LPG_Gas_Leakage_Detector.ino   # Main Arduino source code sketch
│
├── docs/
│   ├── working_principle.md           # Detailed technical working principle & theory
│   ├── hardware_connections.md        # Complete pin connections & power guide
│   └── testing.md                     # Step-by-step test matrix & calibration guide
│
└── images/
    ├── circuit_diagram.png            # Circuit schematic wiring diagram
    ├── prototype.jpg                  # Project prototype hardware layout graphic
    └── lcd_display.jpg                # 16x2 LCD screen state representation
```

---

## License

This project is licensed under the [MIT License](LICENSE).
