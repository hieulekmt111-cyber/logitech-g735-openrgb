/*---------------------------------------------------------*\
| RGBController_LogitechG735.h                              |
|                                                           |
|   RGBController for Logitech G735 LIGHTSPEED Headset      |
|                                                           |
|   This file is part of the OpenRGB project                |
|   SPDX-License-Identifier: GPL-2.0-or-later               |
\*---------------------------------------------------------*/

#pragma once

#include "RGBController.h"
#include "LogitechG735Controller.h"

class RGBController_LogitechG735 : public RGBController
{
public:
    RGBController_LogitechG735(LogitechG735Controller* controller_ptr);
    ~RGBController_LogitechG735();

    void        SetupZones();

    void        DeviceUpdateLEDs();
    void        DeviceUpdateZoneLEDs(int zone);
    void        DeviceUpdateSingleLED(int led);

    void        DeviceUpdateMode();

private:
    LogitechG735Controller* controller;
};
