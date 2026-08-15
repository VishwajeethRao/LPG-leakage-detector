#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <SoftwareSerial.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

SoftwareSerial gsm(10, 11);   // Arduino RX, TX

int gasPin = A0;
int gasValue = 0;

String phone = "8793626573";

bool messageSent = false;
bool callMade = false;

void setup()
{
  Serial.begin(9600);
  gsm.begin(9600);

  lcd.init();
  lcd.backlight();

  lcd.setCursor(0, 0);
  lcd.print("LPG GAS");
  lcd.setCursor(0, 1);
  lcd.print("DETECTOR");

  delay(2000);

  gsm.println("AT");
  delay(1000);

  gsm.println("AT+CMGF=1");   // SMS text mode
  delay(1000);

  lcd.clear();
}

void loop()
{
  gasValue = analogRead(gasPin);

  Serial.print("Gas Value: ");
  Serial.println(gasValue);

  lcd.setCursor(0, 0);
  lcd.print("Gas Value: ");
  lcd.print(gasValue);
  lcd.print("   ");

  if (gasValue >= 400 && gasValue <= 700)
  {
    lcd.setCursor(0, 1);
    lcd.print("GAS DETECTED!  ");

    if (messageSent == false)
    {
      sendMessage();
      messageSent = true;
    }
  }

  if (gasValue > 700)
  {
    lcd.setCursor(0, 1);
    lcd.print("DANGER! GAS!   ");

    if (callMade == false)
    {
      makeCall();
      callMade = true;
    }
  }

  // Reset when gas level becomes safe
  if (gasValue < 350)
  {
    messageSent = false;
    callMade = false;

    lcd.setCursor(0, 1);
    lcd.print("SAFE            ");
  }

  delay(1000);
}

void sendMessage()
{
  gsm.println("AT+CMGF=1");
  delay(1000);

  gsm.print("AT+CMGS=\"");
  gsm.print(phone);
  gsm.println("\"");
  delay(1000);

  gsm.println("WARNING! LPG GAS LEAKAGE DETECTED.");
  gsm.println("Please check immediately.");
  delay(500);

  gsm.write(26);   // CTRL+Z
  delay(5000);
}

void makeCall()
{
  gsm.print("ATD");
  gsm.print(phone);
  gsm.println(";");

  delay(15000);    // Keep call active for 15 seconds

  gsm.println("ATH");   // Hang up
  delay(1000);
}