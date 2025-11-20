#ifndef mcplogic_h
#define mcplogic_h

#include <Arduino.h>
#include <Adafruit_MCP23X17.h>

// Traffic light state machine
enum TrafficLightState
{
    RED,
    GREEN,
    YELLOW
};

void initializeMCP();
void setTrafficLight(uint8_t red, uint8_t yellow, uint8_t green);
void updateTrafficLight(float humidity);
bool getButtonState();
void checkButtonState();

#endif