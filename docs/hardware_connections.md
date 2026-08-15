# Hardware Connections & Power Supply Guide

This document contains complete wiring instructions, pinout tables, power supply requirements, and setup guidelines for the **LPG Gas Leakage Detection and Alert System**.

---

## Complete Wiring Connection Table

| Component | Component Pin | Arduino UNO Pin | Notes / Description |
| :--- | :--- | :--- | :--- |
| **MQ-2 Gas Sensor** | `VCC` | `5V` | Sensor power (+5V DC) |
| | `GND` | `GND` | System Ground |
| | `AO` | `A0` | Analog Output signal |
| | `DO` | *Not Connected* | Digital Output (unused in this project) |
| **SIM900A GSM Module**| `TX` | `Pin 10` | Transmit pin $\rightarrow$ Arduino SoftwareSerial RX |
| | `RX` | `Pin 11` | Receive pin $\rightarrow$ Arduino SoftwareSerial TX |
| | `GND` | `GND` | Shared Common Ground |
| | `VCC` / `5V-12V` | **External PSU** | **Must use external 5V-12V 2A DC Power Supply** |
| **16×2 I2C LCD Display**| `VCC` | `5V` | Display power (+5V DC) |
| | `GND` | `GND` | System Ground |
| | `SDA` | `A4` | $I^2C$ Data line |
| | `SCL` | `A5` | $I^2C$ Clock line |

---

## Crucial Power Supply Instructions

> [!CAUTION]
> **DO NOT power the SIM900A GSM module directly from the Arduino 5V pin!**
> 
> Doing so will result in system instability, unexpected Arduino micro-resets, network registration failure, or dropped calls.

### Why an External Power Supply is Mandatory
- During cellular transmission bursts (such as sending an SMS or establishing a voice call), the SIM900A module draws transient peak current bursts of up to **2.0 Amperes (2000 mA)**.
- The onboard voltage regulator of the Arduino UNO can only safely supply approximately **500 mA** total across all 5V header pins.
- Attempting to supply the GSM module from the Arduino will pull down the 5V power rail, causing a brownout reset on the microcontroller.

### Recommended Power Setup
1. **SIM900A Module**: Connect a dedicated **12V 2A DC adapter** (or **5V 2A regulated DC power supply**, depending on your specific SIM900A breakout board voltage regulator).
2. **Arduino UNO**: Powered via USB cable or separate 9V 1A DC barrel adapter.
3. **Common Ground**: Wire the `GND` of the SIM900A power supply, the SIM900A board, the Arduino UNO, the MQ-2 sensor, and the LCD display together. **A shared ground plane is essential for serial signal communication.**

```
+--------------------------+          +--------------------------+
| External 12V/2A DC Power |          |       Arduino UNO        |
|      +12V  |  GND        |          |    5V    |   GND         |
+--------|------|----------+          +---|-------|--------------+
         |      |                         |       |
         v      v                         v       v
   [SIM900A VCC] [SIM900A GND] -------> [MQ-2 VCC] [MQ-2 GND]
                      ^                           ^
                      |                           |
                      +---------------------------+
                        (SHARED COMMON GROUND PLANE)
```

---

## GSM Module SIM Card Guidelines

1. **Cellular Network Band**: The SIM900A is a Dual-Band GSM/GPRS module operating at **900 MHz / 1800 MHz (2G)**.
2. **SIM Compatibility**: Ensure your SIM card provider supports 2G network connectivity in your region.
3. **SIM Card Size**: Standard Mini-SIM size (or use a SIM adapter for Micro/Nano SIMs).
4. **Disable SIM PIN**: Insert the SIM card into a mobile phone first to **disable any PIN lock** before inserting it into the SIM900A slot.
5. **Active Balance**: Ensure sufficient SMS balance and active voice calling service on the SIM.
6. **LED Status Indicators**:
   - **Fast Flashing (1s interval)**: GSM module searching for network.
   - **Slow Flashing (3s interval)**: GSM module successfully registered on the cellular network.

---

## LCD I2C Module Setup

The 16×2 Liquid Crystal Display uses an $I^2C$ PCF8574 backpack module:
- **I2C Address**: Default factory addresses are usually `0x27` or `0x3F`. If your LCD screen displays solid black blocks, use an $I^2C$ Scanner sketch to verify your backpack's exact address and update line 15 in `LPG_Gas_Leakage_Detector.ino`:
  ```cpp
  LiquidCrystal_I2C lcd(0x27, 16, 2); // Change 0x27 if scanner detects 0x3F
  ```
- **Contrast Adjustment**: Turn the small blue potentiometer on the back of the I2C adapter with a screwdriver until text characters are clearly legible.
