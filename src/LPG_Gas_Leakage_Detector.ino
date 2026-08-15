/*
 * Project: LPG Gas Leakage Detection and Alert System
 * Board: Arduino UNO
 * Modules: MQ-2 Gas Sensor, SIM900A GSM Module, 16x2 I2C LCD Display
 * 
 * Description:
 * This sketch continuously monitors LPG gas levels using an MQ-2 sensor.
 * Current values and status are displayed on a 16x2 I2C LCD screen.
 * - Gas Value < 400       : SAFE
 * - Gas Value 400 - 700   : GAS DETECTED! (Sends warning SMS via GSM)
 * - Gas Value > 700       : DANGER! GAS! (Makes emergency phone call via GSM)
 * - Gas Value < 350       : Resets alert status to allow future notifications
 */

#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <SoftwareSerial.h>

// Initialize 16x2 I2C LCD (I2C Address: 0x27 or 0x3F)
LiquidCrystal_I2C lcd(0x27, 16, 2);

// Initialize GSM module software serial connection
// SIM900A TX connects to Arduino Pin 10 (SoftwareSerial RX)
// SIM900A RX connects to Arduino Pin 11 (SoftwareSerial TX)
SoftwareSerial gsmSerial(10, 11);

// Hardware Pin Definitions
const int gasSensorPin = A0;

// Configurable Alert Phone Number
// IMPORTANT: Replace this number with your actual 10-digit mobile number
String recipientNumber = "8793626573";

// Gas Threshold Values (Calibrated Analog Readings 0-1023)
const int WARNING_THRESHOLD = 400;  // Level to trigger SMS alert
const int DANGER_THRESHOLD  = 700;  // Level to trigger emergency call
const int RESET_THRESHOLD   = 350;  // Level to reset alert system state

// Variable to store sensor value
int gasValue = 0;

// Flags to prevent repeated SMS/calls during continuous gas presence
bool smsSent  = false;
bool callMade = false;

// Function Declarations
void sendSMS();
void makePhoneCall();

void setup()
{
  // Start serial communications for debugging and GSM module
  Serial.begin(9600);
  gsmSerial.begin(9600);

  // Initialize the LCD screen
  lcd.init();
  lcd.backlight();

  // Display initial startup message
  lcd.setCursor(0, 0);
  lcd.print("LPG GAS LEAKAGE");
  lcd.setCursor(0, 1);
  lcd.print("DETECTOR SYSTEM ");
  delay(2000);

  // Send initial AT commands to verify GSM module readiness
  Serial.println("Initializing GSM Module...");
  gsmSerial.println("AT");
  delay(1000);
  
  // Set GSM module to SMS Text Mode
  gsmSerial.println("AT+CMGF=1");
  delay(1000);

  lcd.clear();
  Serial.println("System Ready. Monitoring Gas Level...");
}

void loop()
{
  // Read analog value from MQ-2 sensor (Range: 0 to 1023)
  gasValue = analogRead(gasSensorPin);

  // Print value to Serial Monitor for debugging
  Serial.print("Gas Value: ");
  Serial.println(gasValue);

  // Display gas value on top row of LCD
  lcd.setCursor(0, 0);
  lcd.print("Gas Value: ");
  lcd.print(gasValue);
  lcd.print("   "); // Clear trailing characters

  // State 1: Gas Warning Level (400 <= gasValue <= 700)
  if (gasValue >= WARNING_THRESHOLD && gasValue <= DANGER_THRESHOLD)
  {
    lcd.setCursor(0, 1);
    lcd.print("GAS DETECTED!   ");

    // Send SMS alert once when threshold is first crossed
    if (!smsSent)
    {
      sendSMS();
      smsSent = true;
    }
  }

  // State 2: Critical Gas Danger Level (gasValue > 700)
  if (gasValue > DANGER_THRESHOLD)
  {
    lcd.setCursor(0, 1);
    lcd.print("DANGER! GAS!    ");

    // Send SMS if not already sent
    if (!smsSent)
    {
      sendSMS();
      smsSent = true;
    }

    // Make emergency phone call once when critical threshold is crossed
    if (!callMade)
    {
      makePhoneCall();
      callMade = true;
    }
  }

  // State 3: Safe Level & System Reset (gasValue < 350)
  if (gasValue < RESET_THRESHOLD)
  {
    // Reset alert flags so new alerts can trigger if gas rises again
    smsSent  = false;
    callMade = false;

    lcd.setCursor(0, 1);
    lcd.print("SAFE            ");
  }

  delay(1000); // 1-second monitoring interval
}

// Function to send SMS alert using GSM module
void sendSMS()
{
  Serial.println("Sending SMS alert...");
  
  // Ensure GSM is in text mode
  gsmSerial.println("AT+CMGF=1");
  delay(1000);

  // Set recipient phone number
  gsmSerial.print("AT+CMGS=\"");
  gsmSerial.print(recipientNumber);
  gsmSerial.println("\"");
  delay(1000);

  // Message content
  gsmSerial.println("WARNING! LPG GAS LEAKAGE DETECTED.");
  gsmSerial.println("Please check immediately.");
  delay(500);

  // Send CTRL+Z (ASCII code 26) to transmit message
  gsmSerial.write(26);
  delay(5000);

  Serial.println("SMS sent successfully.");
}

// Function to make emergency phone call using GSM module
void makePhoneCall()
{
  Serial.println("Placing emergency phone call...");

  // Dial the number (ATD command ended with ;)
  gsmSerial.print("ATD");
  gsmSerial.print(recipientNumber);
  gsmSerial.println(";");

  // Keep call active for approximately 15 seconds
  delay(15000);

  // Hang up the call (ATH command)
  gsmSerial.println("ATH");
  delay(1000);

  Serial.println("Call ended.");
}
