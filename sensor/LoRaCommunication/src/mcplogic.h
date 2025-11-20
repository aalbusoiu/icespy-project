#ifndef mcplogic_h
#define mcplogic_h

#include <Arduino.h>
#include <Adafruit_MCP23X17.h>

void initializeMCP();
void setTrafficLight(uint8_t red, uint8_t yellow, uint8_t green);
void changeTrafficLight(int state);
bool getSendButtonState();
void checkSendButtonState();

#endif