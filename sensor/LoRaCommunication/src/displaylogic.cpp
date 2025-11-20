#include <displaylogic.h>

U8G2_SSD1306_128X64_NONAME_F_HW_I2C u8g2(U8G2_R0, /* reset=*/U8X8_PIN_NONE);

void showSplashScreen()
{
    u8g2.begin();
    u8g2.clearBuffer();
    u8g2.setFont(u8g2_font_helvB12_tf);
    u8g2.setCursor(0, 20);
    u8g2.print("LoRaWAN +");
    u8g2.setCursor(0, 40);
    u8g2.print("SHT10 sensor");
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

void printValues(float temp, float humi)
{
    u8g2.begin();
    u8g2.clearBuffer();
    u8g2.setFont(u8g2_font_helvB08_tf);
    u8g2.setCursor(0, 20);
    u8g2.print("Sensor: SHT10");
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