#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_MCP23X17.h> // For MCP23017 I2C GPIO Expander
#include <U8g2lib.h>           // For OLED display
#include <SHT1x.h>             // For SHT10 sensor

#include "displaylogic.h"
#include "mcplogic.h"

#define DATA_PIN 17
#define CLOCK_PIN 16

bool pausedScreenShown = false; // Flag to track if paused screen is displayed

SHT1x sht10(DATA_PIN, CLOCK_PIN);

void setup()
{
    Serial.begin(9600);
    Serial.println("Starting SHT10 test...");
    Wire.begin();
    initializeMCP();
    showSplashScreen();
}

void loop()
{
    checkButtonState();

    if (getButtonState())
    {
        pausedScreenShown = false; // Reset the flag when reading begins

        // Perform sensor readings
        float temp = sht10.readTemperatureC();
        float humi = sht10.readHumidity();

        if (temp > 500 || humi < 0)
        {
            Serial.println("Failed to read from SHT10 sensor");
            showErrorMessage();
        }
        else
        {
            Serial.print("Temperature: ");
            Serial.print(temp);
            Serial.print("°C, Humidity: ");
            Serial.print(humi);
            Serial.println("%");

            printValues(temp, humi);
            updateTrafficLight(humi);
        }
    }
    else
    {
        // If not reading, turn off LEDs and show paused screen
        setTrafficLight(LOW, LOW, LOW);

        // Only show the paused screen once
        if (!pausedScreenShown)
        {
            showPausedScreen();
            pausedScreenShown = true; // Set the flag
            Serial.println("\nReading paused...\n");
        }
    }

    delay(500); // Adjust loop delay as needed
}