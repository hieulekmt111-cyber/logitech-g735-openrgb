/*---------------------------------------------------------*\
| LogitechG735Controller.h                                  |
|                                                           |
|   Driver for Logitech G735 LIGHTSPEED Gaming Headset      |
|                                                           |
|   This file is part of the OpenRGB project                |
|   SPDX-License-Identifier: GPL-2.0-or-later               |
\*---------------------------------------------------------*/

#pragma once

#include <chrono>
#include <cstdint>
#include <mutex>
#include <string>
#include <hidapi.h>
#include "RGBController.h"

#define LOGITECH_G735_PACKET_SIZE           271
#define LOGITECH_G735_SW_ID                 0x0B

#define LOGITECH_G735_FEAT_RGB_STREAMING    0x0635
#define LOGITECH_G735_FEAT_ONBOARD_PROFILES 0x0634
#define LOGITECH_G735_FEAT_RGB_EFFECTS      0x0600

enum
{
    LOGITECH_G735_MODE_DIRECT               = 0x00,
    LOGITECH_G735_MODE_OFF                  = 0x01,
    LOGITECH_G735_MODE_ONBOARD              = 0x02,
};

class LogitechG735Controller
{
public:
    LogitechG735Controller(hid_device* dev_handle, const char* path, std::string dev_name);
    ~LogitechG735Controller();

    std::string GetDeviceLocation();
    std::string GetDeviceName();
    std::string GetSerialString();

    void        InvalidateClaim();
    void        SetDirectColors(RGBColor zone0, RGBColor zone1);
    void        SetOff();
    void        SetOnboardMode();

private:
    hid_device* dev;
    std::string location;
    std::string name;
    std::mutex  io_mutex;

    uint8_t     idx_rgb_streaming;
    uint8_t     idx_onboard_profiles;
    uint8_t     idx_rgb_effects;
    bool        features_probed;
    bool        streaming_claimed;

    std::chrono::steady_clock::time_point last_fail_time;

    int         SendPacket(uint8_t feat_idx, uint8_t fn, const uint8_t* params, size_t len);
    int         Transfer(uint8_t feat_idx, uint8_t fn, const uint8_t* params, size_t len,
                         uint8_t* resp_out, size_t resp_max, int timeout_ms);
    bool        ProbeFeatures();
    bool        ClaimStreamingMode();
    void        ReleaseControlLocked();
};
