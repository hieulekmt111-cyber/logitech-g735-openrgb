/*---------------------------------------------------------*\
| RGBController_LogitechG735.cpp                            |
|                                                           |
|   RGBController for Logitech G735 LIGHTSPEED Headset      |
|                                                           |
|   This file is part of the OpenRGB project                |
|   SPDX-License-Identifier: GPL-2.0-or-later               |
\*---------------------------------------------------------*/

#include "RGBController_LogitechG735.h"

/**------------------------------------------------------------------*\
    @name Logitech G735
    @category Headset
    @type USB
    @save :x:
    @direct :white_check_mark:
    @effects :x:
    @detectors DetectLogitechG735
    @comment
\*-------------------------------------------------------------------*/

RGBController_LogitechG735::RGBController_LogitechG735(LogitechG735Controller* controller_ptr)
{
    controller              = controller_ptr;

    name                    = controller->GetDeviceName();
    vendor                  = "Logitech";
    type                    = DEVICE_TYPE_HEADSET;
    description             = "Logitech G735 LIGHTSPEED Gaming Headset";
    location                = controller->GetDeviceLocation();
    serial                  = controller->GetSerialString();

    mode Direct;
    Direct.name             = "Direct";
    Direct.value            = LOGITECH_G735_MODE_DIRECT;
    Direct.flags            = MODE_FLAG_HAS_PER_LED_COLOR;
    Direct.color_mode       = MODE_COLORS_PER_LED;
    modes.push_back(Direct);

    mode Off;
    Off.name                = "Off";
    Off.value               = LOGITECH_G735_MODE_OFF;
    Off.flags               = 0;
    Off.color_mode          = MODE_COLORS_NONE;
    modes.push_back(Off);

    mode Onboard;
    Onboard.name            = "Onboard";
    Onboard.value           = LOGITECH_G735_MODE_ONBOARD;
    Onboard.flags           = 0;
    Onboard.color_mode      = MODE_COLORS_NONE;
    modes.push_back(Onboard);

    SetupZones();
}

RGBController_LogitechG735::~RGBController_LogitechG735()
{
    Shutdown();

    delete controller;
}

void RGBController_LogitechG735::SetupZones()
{
    zone earcups_zone;
    earcups_zone.name       = "Earcups";
    earcups_zone.type       = ZONE_TYPE_LINEAR;
    earcups_zone.leds_min   = 2;
    earcups_zone.leds_max   = 2;
    earcups_zone.leds_count = 2;
    earcups_zone.matrix_map = nullptr;
    zones.push_back(earcups_zone);

    led zone1_led;
    zone1_led.name          = "Zone 1";
    zone1_led.value         = 0x00;
    leds.push_back(zone1_led);

    led zone2_led;
    zone2_led.name          = "Zone 2";
    zone2_led.value         = 0x01;
    leds.push_back(zone2_led);

    SetupColors();
}

void RGBController_LogitechG735::DeviceUpdateLEDs()
{
    if(modes[active_mode].value == LOGITECH_G735_MODE_DIRECT)
    {
        if(colors.size() >= 2)
        {
            controller->SetDirectColors(colors[0], colors[1]);
        }
    }
    else if(modes[active_mode].value == LOGITECH_G735_MODE_OFF)
    {
        controller->SetOff();
    }
}

void RGBController_LogitechG735::DeviceUpdateZoneLEDs(int /*zone*/)
{
    DeviceUpdateLEDs();
}

void RGBController_LogitechG735::DeviceUpdateSingleLED(int /*led*/)
{
    DeviceUpdateLEDs();
}

void RGBController_LogitechG735::DeviceUpdateMode()
{
    if(modes[active_mode].value == LOGITECH_G735_MODE_ONBOARD)
    {
        controller->SetOnboardMode();
    }
    else if(modes[active_mode].value == LOGITECH_G735_MODE_OFF)
    {
        controller->InvalidateClaim();
        controller->SetOff();
    }
    else
    {
        controller->InvalidateClaim();
        DeviceUpdateLEDs();
    }
}
