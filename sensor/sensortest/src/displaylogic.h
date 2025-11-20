#ifndef displaylogic_h
#define displaylogic_h

#include <Arduino.h>
#include <U8g2lib.h>

void showSplashScreen();
void updateDisplay(float tempS, float humiS, float tempG, float humiG);
void printValues(const char* sensor, float temp, float humi);
void printBothValues(float tempS, float humiS, float tempG, float humiG);
void showErrorMessage();
void toggleDisplay();

#endif