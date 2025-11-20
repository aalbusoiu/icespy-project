#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_MCP23X17.h> // For MCP23017 I2C GPIO Expander
#include <U8g2lib.h>           // For OLED display

// MCP23017 and OLED setup
Adafruit_MCP23X17 mcp;
U8G2_SSD1306_128X64_NONAME_F_HW_I2C u8g2(U8G2_R0, /* reset=*/U8X8_PIN_NONE);

// Pin definitions
constexpr uint8_t GREEN_LED = 5;    // GPA5
constexpr uint8_t YELLOW_LED = 6;   // GPA6
constexpr uint8_t RED_LED = 7;      // GPA7
constexpr uint8_t RESET_BUTTON = 9; // GPB1 (pin 9 on MCP23017)

// Traffic light state machine
enum TrafficLightState
{
    RED,
    RED_YELLOW,
    GREEN,
    YELLOW
};

TrafficLightState currentState = YELLOW;                         // Initial state
unsigned long lastStateChange = 0;                               // Tracks the time of the last state change
const unsigned long stateDurations[] = {3000, 1500, 3000, 1500}; // State durations in milliseconds

// Function to display text on the OLED
void showDisplay(const char *text)
{
    u8g2.begin();
    u8g2.clearBuffer();
    u8g2.setFont(u8g2_font_helvB12_tf);
    u8g2.setCursor(0, 20);
    u8g2.print(text);
    u8g2.sendBuffer();
}

// Function to initialize the MCP23017
void initializeMCP()
{
    if (!mcp.begin_I2C())
    {
        Serial.println("Error: Failed to connect to MCP23017. Check wiring.");
        showDisplay("MCP23017 Error");
        while (1)
            ;
    }

    // Configure pins
    mcp.pinMode(GREEN_LED, OUTPUT);
    mcp.pinMode(YELLOW_LED, OUTPUT);
    mcp.pinMode(RED_LED, OUTPUT);
    mcp.pinMode(RESET_BUTTON, INPUT_PULLUP);

    // Turn all LEDs off initially
    mcp.digitalWrite(GREEN_LED, LOW);
    mcp.digitalWrite(YELLOW_LED, LOW);
    mcp.digitalWrite(RED_LED, LOW);
}

// Function to control the traffic light LEDs
void setTrafficLight(uint8_t red, uint8_t yellow, uint8_t green)
{
    mcp.digitalWrite(RED_LED, red);
    mcp.digitalWrite(YELLOW_LED, yellow);
    mcp.digitalWrite(GREEN_LED, green);
}

// Function to check if the reset button is pressed
bool isResetButtonPressed()
{
    return mcp.digitalRead(RESET_BUTTON) == LOW; // LOW = button pressed
}

// Function to reset the traffic light
void resetTrafficLight()
{
    setTrafficLight(LOW, LOW, LOW); // Turn all LEDs off
    currentState = YELLOW;             // Reset state machine
    showDisplay("Resetting...");
    delay(1000);
}

// Arduino setup function
void setup()
{
    Serial.begin(9600);
    Wire.begin();               // Start I2C
    u8g2.begin();               // Initialize OLED
    initializeMCP();            // Initialize MCP23017
    lastStateChange = millis(); // Initialize the timer
}

// Arduino main loop function
void loop()
{
    // Check button state
    if (isResetButtonPressed())
    {
        resetTrafficLight();
        return; // Skip traffic light sequence when reset button is pressed
    }

    // Traffic light state machine
    unsigned long currentTime = millis();
    if (currentTime - lastStateChange >= stateDurations[currentState])
    {
        // Move to the next state
        lastStateChange = currentTime;
        currentState = static_cast<TrafficLightState>((currentState + 1) % 4);

        // Update traffic light LEDs and display based on the current state
        switch (currentState)
        {
        case RED:
            setTrafficLight(HIGH, LOW, LOW);
            showDisplay("Red");
            break;
        case RED_YELLOW:
            setTrafficLight(HIGH, HIGH, LOW);
            showDisplay("Red + Yellow");
            break;
        case GREEN:
            setTrafficLight(LOW, LOW, HIGH);
            showDisplay("Green");
            break;
        case YELLOW:
            setTrafficLight(LOW, HIGH, LOW);
            showDisplay("Yellow");
            break;
        }
    }
}