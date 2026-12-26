/*---------------------------------------------------------*\
| LogitechG735Controller.cpp                                |
|                                                           |
|   Driver for Logitech G735 LIGHTSPEED Gaming Headset      |
|                                                           |
|   Uses Logitech Centurion 0xF2 vendor reports (271 bytes) |
|   on usage page 0xFF03 / usage 0x0001 to control both     |
|   earcup RGB lighting zones via feature 0x0635 streaming. |
|                                                           |
|   This file is part of the OpenRGB project                |
|   SPDX-License-Identifier: GPL-2.0-or-later               |
\*---------------------------------------------------------*/

#include <cstring>
#include "LogitechG735Controller.h"
#include "LogManager.h"
#include "StringUtils.h"

static const uint8_t LOGI_G735_F2_HEADER[16] =
{
    0xF2, 0x01, 0x05, 0x1E, 0xFA, 0x82, 0x40, 0xCE,
    0x00, 0x00, 0x00, 0x20, 0x00, 0x00, 0x00, 0x00
};

LogitechG735Controller::LogitechG735Controller(hid_device* dev_handle, const char* path, std::string dev_name)
{
    dev                     = dev_handle;
    location                = path;
    name                    = dev_name;

    /*-----------------------------------------------------*\
    | Default feature indices observed on G735 firmware;    |
    | ProbeFeatures() resolves them dynamically via IRoot   |
    | whenever the headset is awake.                        |
    \*-----------------------------------------------------*/
    idx_rgb_streaming       = 0x0E;
    idx_onboard_profiles    = 0x0F;
    idx_rgb_effects         = 0x10;
    features_probed         = false;
    streaming_claimed       = false;
    last_fail_time          = std::chrono::steady_clock::time_point{};

    std::lock_guard<std::mutex> lock(io_mutex);
    ProbeFeatures();
}

LogitechG735Controller::~LogitechG735Controller()
{
    std::lock_guard<std::mutex> lock(io_mutex);

    if(streaming_claimed)
    {
        ReleaseControlLocked();
    }

    if(dev)
    {
        hid_close(dev);
        dev = nullptr;
    }
}

std::string LogitechG735Controller::GetDeviceLocation()
{
    return("HID: " + location);
}

std::string LogitechG735Controller::GetDeviceName()
{
    return(name);
}

std::string LogitechG735Controller::GetSerialString()
{
    if(!dev)
    {
        return("");
    }

    wchar_t serial_string[128];
    int ret = hid_get_serial_number_string(dev, serial_string, 128);

    if(ret != 0)
    {
        return("");
    }

    return(StringUtils::wstring_to_string(serial_string));
}

int LogitechG735Controller::SendPacket(uint8_t feat_idx, uint8_t fn, const uint8_t* params, size_t len)
{
    if(!dev)
    {
        return -1;
    }

    uint8_t pkt[LOGITECH_G735_PACKET_SIZE];
    memset(pkt, 0, sizeof(pkt));
    memcpy(pkt, LOGI_G735_F2_HEADER, sizeof(LOGI_G735_F2_HEADER));

    pkt[16] = feat_idx;
    pkt[17] = (uint8_t)(((fn & 0x0F) << 4) | (LOGITECH_G735_SW_ID & 0x0F));

    if(params && len > 0)
    {
        size_t max_len = LOGITECH_G735_PACKET_SIZE - 18;
        if(len > max_len)
        {
            len = max_len;
        }
        memcpy(pkt + 18, params, len);
    }

    return hid_write(dev, pkt, sizeof(pkt));
}

int LogitechG735Controller::Transfer
    (
    uint8_t         feat_idx,
    uint8_t         fn,
    const uint8_t*  params,
    size_t          len,
    uint8_t*        resp_out,
    size_t          resp_max,
    int             timeout_ms
    )
{
    if(SendPacket(feat_idx, fn, params, len) < 0)
    {
        return -1;
    }

    std::chrono::steady_clock::time_point deadline =
        std::chrono::steady_clock::now() + std::chrono::milliseconds(timeout_ms);

    uint8_t rbuf[LOGITECH_G735_PACKET_SIZE];

    while(true)
    {
        std::chrono::steady_clock::time_point now = std::chrono::steady_clock::now();
        if(now >= deadline)
        {
            return 0;
        }

        int remaining = (int)std::chrono::duration_cast<std::chrono::milliseconds>(deadline - now).count();
        if(remaining <= 0)
        {
            return 0;
        }

        memset(rbuf, 0, sizeof(rbuf));
        int rd = hid_read_timeout(dev, rbuf, sizeof(rbuf), remaining);

        if(rd <= 0)
        {
            return rd;
        }

        if(rd < 20 || rbuf[0] != 0xF2)
        {
            continue;
        }

        if(rbuf[16] == feat_idx && (rbuf[17] & 0x0F) == LOGITECH_G735_SW_ID && ((rbuf[17] >> 4) & 0x0F) == (fn & 0x0F))
        {
            if(resp_out && resp_max > 0)
            {
                size_t avail = (size_t)(rd - 18);
                size_t copy  = (avail < resp_max) ? avail : resp_max;
                memcpy(resp_out, rbuf + 18, copy);
            }
            return rd;
        }

        if(rbuf[16] == 0xFF && rbuf[17] == feat_idx && (rbuf[18] & 0x0F) == LOGITECH_G735_SW_ID)
        {
            return -2;
        }
    }
}

bool LogitechG735Controller::ProbeFeatures()
{
    uint8_t resp[16];
    bool    ok = true;

    const uint16_t feat_ids[3] =
    {
        LOGITECH_G735_FEAT_RGB_STREAMING,
        LOGITECH_G735_FEAT_ONBOARD_PROFILES,
        LOGITECH_G735_FEAT_RGB_EFFECTS
    };
    uint8_t* targets[3] =
    {
        &idx_rgb_streaming,
        &idx_onboard_profiles,
        &idx_rgb_effects
    };

    for(int i = 0; i < 3; i++)
    {
        uint8_t query[2] =
        {
            (uint8_t)((feat_ids[i] >> 8) & 0xFF),
            (uint8_t)(feat_ids[i] & 0xFF)
        };
        memset(resp, 0, sizeof(resp));

        int rd = Transfer(0x00, 0x00, query, sizeof(query), resp, sizeof(resp), 250);
        if(rd > 0 && resp[0] != 0)
        {
            *targets[i] = resp[0];
        }
        else
        {
            ok = false;
            break;
        }
    }

    if(ok)
    {
        features_probed = true;
        LOG_INFO("[Logitech G735] Features resolved: 0x0635=%u, 0x0634=%u, 0x0600=%u",
                 idx_rgb_streaming, idx_onboard_profiles, idx_rgb_effects);
    }
    else
    {
        LOG_DEBUG("[Logitech G735] Feature probe timed out (headset may be asleep); will retry on update");
    }

    return ok;
}

bool LogitechG735Controller::ClaimStreamingMode()
{
    if(!features_probed)
    {
        if(!ProbeFeatures())
        {
            return false;
        }
    }

    uint8_t resp[16];

    /*-----------------------------------------------------*\
    | 1. Switch Centurion Onboard Profiles (0x0634) to      |
    |    Host Mode (0x02)                                   |
    \*-----------------------------------------------------*/
    uint8_t host_mode = 0x02;
    if(Transfer(idx_onboard_profiles, 1, &host_mode, 1, resp, sizeof(resp), 350) <= 0)
    {
        return false;
    }

    /*-----------------------------------------------------*\
    | 2. Claim SW Control on Headset RGB Effects (0x0600)   |
    |    SetSWControl(mode=3, flags=5)                      |
    \*-----------------------------------------------------*/
    uint8_t sw_ctrl[3] = { 0x01, 0x03, 0x05 };
    if(Transfer(idx_rgb_effects, 5, sw_ctrl, sizeof(sw_ctrl), resp, sizeof(resp), 350) <= 0)
    {
        return false;
    }

    /*-----------------------------------------------------*\
    | 3. Engage device-wide cluster 0xFF effect 5           |
    |    (0x8081 / 0x0635 Streaming Mode) with persist=1    |
    \*-----------------------------------------------------*/
    uint8_t stream_slot[13] =
    {
        0xFF, 0x05,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x01
    };
    if(Transfer(idx_rgb_effects, 1, stream_slot, sizeof(stream_slot), resp, sizeof(resp), 350) <= 0)
    {
        return false;
    }

    streaming_claimed = true;
    return true;
}

void LogitechG735Controller::ReleaseControlLocked()
{
    uint8_t resp[16];

    uint8_t sw_release[3] = { 0x01, 0x00, 0x00 };
    Transfer(idx_rgb_effects, 5, sw_release, sizeof(sw_release), resp, sizeof(resp), 200);

    uint8_t onboard_mode = 0x01;
    Transfer(idx_onboard_profiles, 1, &onboard_mode, 1, resp, sizeof(resp), 200);

    streaming_claimed = false;
}

void LogitechG735Controller::InvalidateClaim()
{
    std::lock_guard<std::mutex> lock(io_mutex);
    streaming_claimed = false;
    last_fail_time    = std::chrono::steady_clock::time_point{};
}

void LogitechG735Controller::SetDirectColors(RGBColor zone0, RGBColor zone1)
{
    std::lock_guard<std::mutex> lock(io_mutex);

    if(!dev)
    {
        return;
    }

    /*-----------------------------------------------------*\
    | Backoff while headset is powered off / asleep so we   |
    | do not stall OpenRGB's update thread.                 |
    \*-----------------------------------------------------*/
    if(!streaming_claimed && last_fail_time.time_since_epoch().count() != 0)
    {
        auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(
            std::chrono::steady_clock::now() - last_fail_time).count();
        if(elapsed < 1500)
        {
            return;
        }
    }

    if(!streaming_claimed)
    {
        if(!ClaimStreamingMode())
        {
            last_fail_time = std::chrono::steady_clock::now();
            return;
        }
    }

    /*-----------------------------------------------------*\
    | Pipeline 0x0635 fn1 SetIndividual (Zone 0 + Zone 1)   |
    | followed immediately by 0x0635 fn7 FrameEnd (0x01).   |
    \*-----------------------------------------------------*/
    uint8_t payload[16] =
    {
        0x00, (uint8_t)RGBGetRValue(zone0), (uint8_t)RGBGetGValue(zone0), (uint8_t)RGBGetBValue(zone0),
        0x01, (uint8_t)RGBGetRValue(zone1), (uint8_t)RGBGetGValue(zone1), (uint8_t)RGBGetBValue(zone1),
        0xFF, 0x00, 0x00, 0x00,
        0xFF, 0x00, 0x00, 0x00
    };
    uint8_t frame_type = 0x01;

    if(SendPacket(idx_rgb_streaming, 1, payload, sizeof(payload)) < 0 ||
       SendPacket(idx_rgb_streaming, 7, &frame_type, 1) < 0)
    {
        streaming_claimed = false;
        last_fail_time    = std::chrono::steady_clock::now();
        return;
    }

    /*-----------------------------------------------------*\
    | Drain both ACKs (may arrive in either order over RF)  |
    \*-----------------------------------------------------*/
    bool got_fn1 = false;
    bool got_fn7 = false;
    bool had_err = false;

    std::chrono::steady_clock::time_point deadline =
        std::chrono::steady_clock::now() + std::chrono::milliseconds(300);

    uint8_t rbuf[LOGITECH_G735_PACKET_SIZE];

    while(!got_fn1 || !got_fn7)
    {
        std::chrono::steady_clock::time_point now = std::chrono::steady_clock::now();
        if(now >= deadline)
        {
            break;
        }

        int remaining = (int)std::chrono::duration_cast<std::chrono::milliseconds>(deadline - now).count();
        if(remaining <= 0)
        {
            break;
        }

        memset(rbuf, 0, sizeof(rbuf));
        int rd = hid_read_timeout(dev, rbuf, sizeof(rbuf), remaining);

        if(rd <= 0)
        {
            break;
        }

        if(rd < 20 || rbuf[0] != 0xF2)
        {
            continue;
        }

        if(rbuf[16] == idx_rgb_streaming && (rbuf[17] & 0x0F) == LOGITECH_G735_SW_ID)
        {
            uint8_t rfn = (uint8_t)((rbuf[17] >> 4) & 0x0F);
            if(rfn == 1)
            {
                got_fn1 = true;
            }
            else if(rfn == 7)
            {
                got_fn7 = true;
            }
        }
        else if(rbuf[16] == 0xFF && rbuf[17] == idx_rgb_streaming && (rbuf[18] & 0x0F) == LOGITECH_G735_SW_ID)
        {
            had_err = true;
            break;
        }
    }

    if(had_err || !got_fn1 || !got_fn7)
    {
        streaming_claimed = false;
        last_fail_time    = std::chrono::steady_clock::now();
    }
    else
    {
        last_fail_time = std::chrono::steady_clock::time_point{};
    }
}

void LogitechG735Controller::SetOff()
{
    SetDirectColors(0, 0);
}

void LogitechG735Controller::SetOnboardMode()
{
    std::lock_guard<std::mutex> lock(io_mutex);
    ReleaseControlLocked();
}
