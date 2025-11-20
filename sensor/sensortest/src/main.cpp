#include <Arduino.h>
#include <SHT1x.h>

#include "displaylogic.h"

#define DATA_PIN_G 17
#define CLOCK_PIN_G 16

#define DATA_PIN_S 22
#define CLOCK_PIN_S 23

#define BUTTON_PIN 36

SHT1x sht10_gold(DATA_PIN_G, CLOCK_PIN_G);	
SHT1x sht10_silver(DATA_PIN_S, CLOCK_PIN_S);

bool buttonPressed = false;

void setup()
{
    Serial.begin(9600);
    Serial.println("Starting SHT10 test...");

    pinMode(DATA_PIN_S, INPUT_PULLUP);
    pinMode(CLOCK_PIN_S, INPUT_PULLUP);
    pinMode(BUTTON_PIN, INPUT);

    showSplashScreen();
}

void loop()
{
    float tempG = sht10_gold.readTemperatureC();
    float humiG = sht10_gold.readHumidity();

    float tempS = sht10_silver.readTemperatureC();
    float humiS = sht10_silver.readHumidity();

    if (isnan(tempG) || isnan(humiG) || isnan(tempS) || isnan(humiS))
    {
        Serial.println("Failed to read from SHT10 sensor");
        showErrorMessage();
    }
    else
    {
        Serial.print("Temperature Gold: ");
        Serial.print(tempG);
        Serial.print("°C, Humidity Gold: ");
        Serial.print(humiG);
        Serial.println("%");

        Serial.print("Temperature Silver: ");
        Serial.print(tempS);
        Serial.print("°C, Humidity Silver: ");
        Serial.print(humiS);
        Serial.println("%\n");

        int buttonValue = analogRead(BUTTON_PIN);

        if (buttonValue < 1000) {
            buttonPressed = true;
        } else {
            buttonPressed = false;
        }

        if (buttonPressed) {
            toggleDisplay();
        }

        updateDisplay(tempS, humiS, tempG, humiG);

        // updateDisplay(tempG, humiG, tempS, humiS);
    }
}

// #include <Arduino.h>
// #include <Wire.h>

// void setup()
// {
//     Serial.begin(9600);
//     Wire.begin();
//     Serial.println("\nI2C Scanner");
// }

// void loop()
// {
//     byte error, address;
//     int nDevices = 0;

//     for (address = 1; address < 127; address++)
//     {
//         Wire.beginTransmission(address);
//         error = Wire.endTransmission();

//         if (error == 0)
//         {
//             Serial.print("I2C device found at address 0x");
//             if (address < 16)
//                 Serial.print("0");
//             Serial.print(address, HEX);
//             Serial.println(" !");
//             nDevices++;
//         }
//     }
//     if (nDevices == 0)
//         Serial.println("No I2C devices found\n");
//     else
//         Serial.println("done\n");
//     delay(5000);
// }

// #include <Arduino.h>

// #define PIN 2 // GPIO pin for test

// void setup()
// {
//     Serial.begin(9600);         // Start serial communication at 115200 baud
//     pinMode(PIN, INPUT_PULLUP); // Set the GPIO pin as input with internal pull-up
// }

// void loop()
// {
//     int pinState = digitalRead(PIN); // Read the state of the pin: 0 (LOW) or 1 (HIGH): 
//     Serial.println(pinState ? "HIGH" : "LOW"); // Print the state of the pin

//     delay(500); // Wait a bit to avoid flooding the serial monitor
// }