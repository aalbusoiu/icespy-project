#include <displaylogic.h>

U8G2_SSD1306_128X64_NONAME_F_HW_I2C u8g2(U8G2_R0, /* reset=*/U8X8_PIN_NONE);

int isButtonPressed = 0;

void showSplashScreen()
{
    u8g2.begin();
    u8g2.clearBuffer();
    u8g2.setFont(u8g2_font_helvB12_tf);
    u8g2.setCursor(0, 20);
    u8g2.print("Temp. & Humi.");
    u8g2.setCursor(0, 40);
    u8g2.print("Test");
    u8g2.sendBuffer();
}

void updateDisplay(float tempS, float humiS, float tempG, float humiG)
{
    if (isButtonPressed == 0)
    {
        printBothValues(tempS, humiS, tempG, humiG);
    }
    else if (isButtonPressed == 1)
    {
        printValues("Silver", tempS, humiS);
    }
    else
    {
        printValues("Gold", tempG, humiG);
    }
}

void printValues(const char *sensor, float temp, float humi)
{
    u8g2.begin();
    u8g2.clearBuffer();
    u8g2.setFont(u8g2_font_helvB08_tf);
    u8g2.setCursor(0, 20);
    u8g2.print("Sensor: ");
    u8g2.print(sensor);
    u8g2.setCursor(0, 40);
    u8g2.print("Temperature: ");
    u8g2.print(temp);
    u8g2.print("C");
    u8g2.setCursor(0, 60);
    u8g2.print("Humidity: ");
    u8g2.print(humi);
    u8g2.print("%");
    u8g2.sendBuffer();
}

void printBothValues(float tempS, float humiS, float tempG, float humiG)
{
    // print both values in this table format:
    //       | Silver | Gold
    // ------|--------|------
    // Temp. | 25.00C | 26.00C
    // Humi. | 50.00% | 60.00%
    u8g2.begin();
    u8g2.clearBuffer();
    u8g2.setFont(u8g2_font_helvB08_tf);
    u8g2.setCursor(0, 20);
    u8g2.print("             | Silver  | Gold");
    u8g2.setCursor(0, 30);
    u8g2.print(" -------|--------|------");
    u8g2.setCursor(0, 45);
    u8g2.print("Temp.  | ");
    u8g2.print(tempS);
    u8g2.print("C | ");
    u8g2.print(tempG);
    u8g2.print("C");
    u8g2.setCursor(0, 60);
    u8g2.print(" Humi.  | ");
    u8g2.print(humiS);
    u8g2.print("% | ");
    u8g2.print(humiG);
    u8g2.print("%");
    u8g2.sendBuffer();
}

void showErrorMessage()
{
    u8g2.begin();
    u8g2.clearBuffer();
    u8g2.setFont(u8g2_font_helvB08_tf);
    u8g2.setCursor(0, 20);
    u8g2.print("Failed to read");
    u8g2.setCursor(0, 40);
    u8g2.print("from SHT10 sensor");
    u8g2.sendBuffer();
}

void toggleDisplay()
{
    isButtonPressed++;
    if (isButtonPressed > 2)
    {
        isButtonPressed = 0;
    }
}