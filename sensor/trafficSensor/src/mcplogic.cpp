#include "mcplogic.h"

// MCP23017 and OLED setup
Adafruit_MCP23X17 mcp;

// Pin definitions
constexpr uint8_t GREEN_LED = 5;    // GPA5
constexpr uint8_t YELLOW_LED = 6;   // GPA6
constexpr uint8_t RED_LED = 7;      // GPA7
constexpr uint8_t START_BUTTON = 9; // GPB1 (pin 9 on MCP23017)

bool buttonPressed = false;

void initializeMCP()
{
    if (!mcp.begin_I2C())
    {
        Serial.println("Error: Failed to connect to MCP23017. Check wiring.");
        while (1)
            ;
    }

    // Configure pins
    mcp.pinMode(GREEN_LED, OUTPUT);
    mcp.pinMode(YELLOW_LED, OUTPUT);
    mcp.pinMode(RED_LED, OUTPUT);
    mcp.pinMode(START_BUTTON, INPUT_PULLUP);

    // Turn all LEDs off initially
    mcp.digitalWrite(GREEN_LED, LOW);
    mcp.digitalWrite(YELLOW_LED, LOW);
    mcp.digitalWrite(RED_LED, LOW);
}

void setTrafficLight(uint8_t red, uint8_t yellow, uint8_t green)
{
    mcp.digitalWrite(RED_LED, red);
    mcp.digitalWrite(YELLOW_LED, yellow);
    mcp.digitalWrite(GREEN_LED, green);
}

void updateTrafficLight(float humidity)
{
    if (humidity < 50)
    {
        setTrafficLight(LOW, LOW, HIGH);
    }
    else if (humidity >= 50 && humidity < 70)
    {
        setTrafficLight(LOW, HIGH, LOW);
    }
    else
    {
        setTrafficLight(HIGH, LOW, LOW);
    }
}

bool getButtonState()
{
    return buttonPressed;
}

void checkButtonState()
{
    if (mcp.digitalRead(START_BUTTON) == LOW)
    {
        buttonPressed = !buttonPressed;
        delay(50); // Debounce
    }
}