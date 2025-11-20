#ifndef displaylogic_h
#define displaylogic_h

#include <Arduino.h>
#include <U8g2lib.h>

void showSplashScreen();
void showErrorMessage();
void printValues(float temp, float humi);
void showPausedScreen();

#endif