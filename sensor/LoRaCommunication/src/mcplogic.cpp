#include "mcplogic.h"

#define FETCH_BUTTON 36

// MCP23017 and OLED setup
Adafruit_MCP23X17 mcp;

// Pin definitions
constexpr uint8_t GREEN_LED = 5;    // GPA5
constexpr uint8_t YELLOW_LED = 6;   // GPA6
constexpr uint8_t RED_LED = 7;      // GPA7
constexpr uint8_t SEND_BUTTON = 9;  // GPB1 (pin 9 on MCP23017)

bool sendButtonState = HIGH;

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
    mcp.pinMode(SEND_BUTTON, INPUT_PULLUP);

    // Turn all LEDs off initially
    mcp.digitalWrite(GREEN_LED, LOW);
    mcp.digitalWrite(YELLOW_LED, LOW);
    mcp.digitalWrite(RED_LED, LOW);

    pinMode(FETCH_BUTTON, INPUT);
}

void setTrafficLight(uint8_t red, uint8_t yellow, uint8_t green)
{
    mcp.digitalWrite(RED_LED, red);
    mcp.digitalWrite(YELLOW_LED, yellow);
    mcp.digitalWrite(GREEN_LED, green);
}

void changeTrafficLight(int state)
{
    switch (state)
    {
    case 1: // Red
        setTrafficLight(HIGH, LOW, LOW);
        break;
    case 2: // Yellow
        setTrafficLight(LOW, HIGH, LOW);
        break;
    case 3: // Green
        setTrafficLight(LOW, LOW, HIGH);
        break;
    case 4: // Red + Yellow
        setTrafficLight(HIGH, HIGH, LOW);
        break;
    case 5: // Yellow + Green
        setTrafficLight(LOW, HIGH, HIGH);
        break;
    case 6: // Red + Green
        setTrafficLight(HIGH, LOW, HIGH);
        break;
    case 7: // All
        setTrafficLight(HIGH, HIGH, HIGH);
        break;
    default:
        setTrafficLight(LOW, LOW, LOW);
        break;
    }
}

bool getSendButtonState()
{
    return sendButtonState;
}

void checkSendButtonState()
{
    bool currentButtonState = mcp.digitalRead(SEND_BUTTON) == LOW;
    sendButtonState = currentButtonState;
}