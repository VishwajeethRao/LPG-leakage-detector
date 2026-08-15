# Testing & Calibration Guide

This document outlines step-by-step testing procedures, expected outputs, troubleshooting steps, and threshold calibration instructions for the **LPG Gas Leakage Detection and Alert System**.

---

## Test Verification Matrix

| Test Case | Simulated Gas Level | Gas Value Range | Expected LCD Display | Expected System Action |
| :--- | :--- | :--- | :--- | :--- |
| **Test 1: Safe Baseline** | Ambient air (Clean) | `gasValue < 350` | `Gas Value: XXX`<br>`SAFE` | LCD active, green status; no SMS sent, no call placed. |
| **Test 2: Warning Alert** | Moderate gas exposure | `400 <= gasValue <= 700` | `Gas Value: XXX`<br>`GAS DETECTED!` | **SMS alert sent** to configured phone number once. |
| **Test 3: Danger Alert** | High gas exposure | `gasValue > 700` | `Gas Value: XXX`<br>`DANGER! GAS!` | **Emergency call placed**; remains active for 15s, then hangs up. |
| **Test 4: Reset Recovery** | Gas dissipated | `gasValue < 350` | `Gas Value: XXX`<br>`SAFE` | System alert flags reset; ready for future alerts. |

---

## Detailed Step-by-Step Test Protocols

### Pre-Test Checklist
1. Verify all hardware connections match [hardware_connections.md](hardware_connections.md).
2. Ensure the SIM900A module is powered by an external 12V 2A DC supply and its netlight LED flashes slowly (3-second interval), indicating successful cellular network registration.
3. Open Arduino IDE **Serial Monitor** at **9600 baud**.

---

### Test 1: Normal Safe Condition Monitoring
- **Procedure**: Keep the MQ-2 sensor in clean ambient room air.
- **Observed Behavior**:
  - Serial monitor prints `Gas Value: 120` (or similar baseline value under 350).
  - LCD Line 1 displays current `Gas Value`.
  - LCD Line 2 displays `SAFE`.
  - No SMS or call is triggered.

---

### Test 2: Gas Warning Level & SMS Alert
- **Procedure**: Bring an unlit butane gas lighter close to the MQ-2 sensor mesh for 2–3 seconds until the reading rises between 400 and 700.
- **Observed Behavior**:
  - LCD Line 2 changes to `GAS DETECTED!`.
  - Serial monitor displays `Sending SMS alert...`.
  - Within 5–15 seconds, the recipient mobile phone receives the following SMS text:
    ```text
    WARNING! LPG GAS LEAKAGE DETECTED.
    Please check immediately.
    ```
  - **Latching Check**: While gas remains between 400 and 700, the system will **not** send additional SMS messages.

---

### Test 3: Critical Gas Leakage & Emergency Phone Call
- **Procedure**: Press and hold the lighter valve near the MQ-2 sensor until the reading exceeds 700.
- **Observed Behavior**:
  - LCD Line 2 changes to `DANGER! GAS!`.
  - Serial monitor displays `Placing emergency phone call...`.
  - The recipient mobile phone receives an incoming voice call from the SIM900A SIM number.
  - The call rings/remains active for approximately **15 seconds** before automatically disconnecting.

---

### Test 4: Hysteresis & System Reset
- **Procedure**: Remove the gas source and blow fresh air onto the MQ-2 sensor until the gas reading drops below 350.
- **Observed Behavior**:
  - LCD Line 2 returns to `SAFE`.
  - `smsSent` and `callMade` internal flags reset to `false`.
  - Exposing the sensor to gas again successfully triggers new SMS and phone call alerts.

---

## Important Calibration Note: Analog Thresholds vs. PPM Concentration

> [!NOTE]
> The threshold values used in this project (`400`, `700`, and `350`) represent **raw 10-bit analog voltage values (0 to 1023)** read from the Arduino ADC pin `A0`, **not direct PPM (parts-per-million) concentration figures**.

### Sensor Warm-Up Period
The MQ-2 gas sensor contains an internal nickel-chromium heater element. When first powered on, the sensor requires a **1 to 2 minute warm-up period** to burn off residual moisture and reach thermal equilibrium. Sensor readings during the first 60 seconds may fluctuate before stabilizing.

### Sensor Calibration Instructions
Different rooms, ambient humidity, and individual MQ-2 sensor module load resistors ($R_L$) vary. To calibrate thresholds for your specific setup:

1. Upload the sketch and leave the system running in clean air for 5 minutes.
2. Note the baseline reading printed to the Serial Monitor (e.g., $V_{\text{clean}} = 150$).
3. Release a small amount of gas to determine your desired warning level ($V_{\text{warn}}$) and danger level ($V_{\text{danger}}$).
4. Update the constants in `src/LPG_Gas_Leakage_Detector.ino`:
   ```cpp
   const int WARNING_THRESHOLD = 400;  // Adjust based on your test readings
   const int DANGER_THRESHOLD  = 700;  // Adjust based on your test readings
   const int RESET_THRESHOLD   = 350;  // Set ~50 counts below WARNING_THRESHOLD
   ```
