/*
To make this work, or if you did a full clean, follow these steps:

1. Go to:
.pio/libdeps/ttgo-lora32-v1/MCCI LoRaWAN LMIC library/project_config/lmic_project_config.h

and change the content to:

// project-specific definitions
#define CFG_eu868 1      # <-- uncomment this line
//#define CFG_us915 1    # <-- comment this line
//#define CFG_au915 1
//#define CFG_as923 1
//#define LMIC_COUNTRY_CODE LMIC_COUNTRY_CODE_JP
//#define CFG_kr920 1
//#define CFG_in866 1
#define CFG_sx1276_radio 1
//#define LMIC_USE_INTERRUPTS

2. Then, inside the file:

.pio/libdeps/ttgo-lora32-v1/MCCI LoRaWAN LMIC library/src/hal/hal.cpp

Change the name of the function `hal_init` to `hal_init_LMIC`.

3. After that, inside the file:

.pio/libdeps/ttgo-lora32-v1/MCCI LoRaWAN LMIC library/src/lmic/hal.h

Change the name of the function `hal_init` to `hal_init_LMIC`.

4. Last step here, change the keys and device address to the ones you got from TTN.

Now if it still doesnt work, try to reset the MAC state on the TTN console.
*/

#include <SPI.h>
#include <Wire.h>
#include <U8g2lib.h>
#include <lmic.h>
#include <hal/hal.h>
#include <SHT1x.h>

#include "displaylogic.h"
#include "mcplogic.h"

#define DATA_PIN 17
#define CLOCK_PIN 16

// Define sendjob
static osjob_t sendjob;

// SHT1x sensor
SHT1x sht1x(DATA_PIN, CLOCK_PIN);

float temperature = 0;
float humidity = 0;

// ABP credentials
// Copy the values from TTN console
// Keys are in MSB format
u1_t NWKSKEY[16] = {0x7D, 0xCC, 0x76, 0x29, 0x27, 0x94, 0x60, 0xF9, 0x13, 0x9F, 0x39, 0x06, 0xC5, 0x8F, 0x66, 0xAE};
u1_t APPSKEY[16] = {0x3E, 0x81, 0xA9, 0x54, 0x2F, 0xD8, 0xDE, 0x4A, 0xE9, 0x77, 0x41, 0xD2, 0xAA, 0x55, 0xE3, 0xB6};
u4_t DEVADDR = 0x260B48EC; // Device address in uint32_t format

// Pin mapping for TTGO LoRa32 (v1.6.1)
const lmic_pinmap lmic_pins = {
    .nss = 18,
    .rxtx = LMIC_UNUSED_PIN,
    .rst = 23,
    .dio = {26, 32, 33}};

// Empty OTAA-related functions (required by MCCI LMIC library even in ABP mode)
void os_getArtEui(u1_t *buf)
{
    // Empty stub
}

void os_getDevEui(u1_t *buf)
{
    // Empty stub
}

void os_getDevKey(u1_t *buf)
{
    // Empty stub
}

void do_send(osjob_t *j)
{
    if (LMIC.opmode & OP_TXRXPEND)
    {
        Serial.println(F("OP_TXRXPEND, not sending"));
    }
    else
    {
        // Encode temperature and humidity as integers
        uint16_t temp_int = (uint16_t)(temperature * 100);
        uint16_t hum_int = (uint16_t)(humidity * 100);

        // Create payload
        uint8_t payload[4];
        payload[0] = temp_int >> 8;   // High byte of temperature
        payload[1] = temp_int & 0xFF; // Low byte of temperature
        payload[2] = hum_int >> 8;    // High byte of humidity
        payload[3] = hum_int & 0xFF;  // Low byte of humidity

        // Send the payload
        LMIC_setTxData2(1, payload, sizeof(payload), 0);
        Serial.println(F("Packet queued"));
        Serial.println("Temperature: " + String(temperature) + " C");
        Serial.println("Humidity: " + String(humidity) + " %");
    }
}

void printFormattedTime(unsigned long ticks)
{
    unsigned long seconds = ticks / 32768;       // Convert ticks to seconds
    unsigned long hours = (seconds / 3600) % 24; // Calculate hours
    unsigned long minutes = (seconds / 60) % 60; // Calculate minutes
    unsigned long secs = seconds % 60;           // Calculate seconds

    char timeBuffer[10]; // Buffer for formatted time
    sprintf(timeBuffer, "%02lu:%02lu:%02lu", hours, minutes, secs);
    Serial.print(timeBuffer);
}

// LMIC event handler
void onEvent(ev_t ev)
{
    unsigned long currentTime = os_getTime();
    printFormattedTime(currentTime);
    Serial.print(": ");

    switch (ev)
    {
    case EV_TXCOMPLETE:
        Serial.println(F("EV_TXCOMPLETE"));
        if (LMIC.txrxFlags & TXRX_ACK)
        {
            Serial.println(F("Received ack"));
        }
        else
        {
            Serial.println(F("No ack"));
        }
        if (LMIC.dataLen)
        {
            Serial.print(F("Received "));
            Serial.print(LMIC.dataLen);
            Serial.println(F(" bytes of payload"));

            // Print the downlink data
            Serial.print(F("Data: "));
            for (int i = 0; i < LMIC.dataLen; i++)
            {
                Serial.print(LMIC.frame[LMIC.dataBeg + i], HEX);
                Serial.print(" ");
            }
            Serial.println();
            changeTrafficLight(LMIC.frame[LMIC.dataBeg]);
        }

        // Read sensor data
        temperature = sht1x.readTemperatureC();
        humidity = sht1x.readHumidity();

        printValues(temperature, humidity);
        os_setTimedCallback(&sendjob, os_getTime() + sec2osticks(30), do_send);

        // Schedule next transmission periodically
        // os_setTimedCallback(&sendjob, os_getTime() + sec2osticks(60), do_send);
        break;
    case EV_TXSTART:
        Serial.println(F("EV_TXSTART"));
        break;
    default:
        Serial.print(F("Unknown event: "));
        Serial.println((unsigned)ev);
        break;
    }
}

void setup()
{
    Serial.begin(115200);

    showSplashScreen();
    initializeMCP();

    // LMIC init
    os_init();
    // Reset the MAC state. Session and pending data transfers will be discarded.
    LMIC_reset();
    LMIC_setAdrMode(0);       // Disable ADR
    LMIC_setLinkCheckMode(0); // Disable link check

    // Set static session parameters for ABP
    LMIC_setSession(0x13, DEVADDR, NWKSKEY, APPSKEY);

    // Disable link check validation (automatically enabled in OTAA mode)
    // LMIC_setLinkCheckMode(0);
    LMIC.dn2Dr = DR_SF9;
    // Set data rate and transmit power (note: txpow seems to be ignored by the library)
    LMIC_setDrTxpow(DR_SF9, 14);

    // Remove the initial send call since we only want to send on button press
    // do_send(&sendjob);
}

void loop()
{
    os_runloop_once();

    checkSendButtonState();
    if (getSendButtonState() && !(LMIC.opmode & OP_TXRXPEND))
    {
        Serial.println("Button pressed");

        // Read sensor data
        temperature = sht1x.readTemperatureC();
        humidity = sht1x.readHumidity();

        printValues(temperature, humidity);
        do_send(&sendjob);
    }
}