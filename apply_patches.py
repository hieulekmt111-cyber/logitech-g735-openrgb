#!/usr/bin/env python3
"""
Apply custom OpenRGB v1.1 (commit 8e16de27) patches:
  1. LEOBOG Hi75C (0x9B) in SinowealthKeyboard10cDevices.cpp
  2. Monka 3075 Pro V2 (81-key 6x16) in ValkyrieKeyboardController
  3. Logitech G735 Gaming Headset (046D:0AD8, Centurion 0xF2 / 0x0635)
"""

import os
import shutil
import sys
from pathlib import Path


def replace_exact(path: Path, old: str, new: str, label: str) -> None:
    raw = path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw[3:].decode("utf-8") if has_bom else raw.decode("utf-8")
    crlf = "\r\n" in text
    if crlf:
        text_norm = text.replace("\r\n", "\n")
    else:
        text_norm = text

    count = text_norm.count(old)
    if count != 1:
        raise RuntimeError(f"[{label}] Expected 1 match in {path}, found {count}")

    updated = text_norm.replace(old, new, 1)
    if crlf:
        updated = updated.replace("\n", "\r\n")

    out = (b"\xef\xbb\xbf" if has_bom else b"") + updated.encode("utf-8")
    path.write_bytes(out)
    print(f"  OK: {label} ({path})")


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <openrgb_repo_dir>")
        sys.exit(1)

    repo = Path(sys.argv[1]).resolve()
    patches_dir = Path(__file__).resolve().parent

    print(f"Applying patches to {repo} ...")

    # ------------------------------------------------------------------
    # 1. LEOBOG Hi75C (0x9B)
    # ------------------------------------------------------------------
    sino = repo / "Controllers/SinowealthController/SinowealthKeyboard10cController/SinowealthKeyboard10cDevices.cpp"
    replace_exact(
        sino,
        '    {\n'
        '        0xA3, { "LEOBOG Hi75C Pro", leobog_hi75c_pro_layout },\n'
        '    },\n',
        '    {\n'
        '        0xA3, { "LEOBOG Hi75C Pro", leobog_hi75c_pro_layout },\n'
        '    },\n'
        '    {\n'
        '        0x9B, { "LEOBOG Hi75C", leobog_hi75c_pro_layout },\n'
        '    },\n',
        "LEOBOG Hi75C 0x9B entry",
    )

    # ------------------------------------------------------------------
    # 2. Monka 3075 Pro V2 (81-key 6x16 on 05AC:024F MI_03)
    # ------------------------------------------------------------------
    valk_det = repo / "Controllers/ValkyrieKeyboardController/ValkyrieKeyboardControllerDetect.cpp"
    replace_exact(
        valk_det,
        'REGISTER_HID_DETECTOR_IPU("Valkyrie VK99 Pro",  DetectValkyrieKeyboardControllers,    VALKYRIE_VID,   VALKYRIE_99_PRO_PID,    3,  0xFF13, 0x0001);',
        'REGISTER_HID_DETECTOR_IPU("Monka 3075 Pro V2",  DetectValkyrieKeyboardControllers,    VALKYRIE_VID,   VALKYRIE_99_PRO_PID,    3,  0xFF13, 0x0001);',
        "Monka 3075 Pro V2 detector name",
    )

    valk_h = repo / "Controllers/ValkyrieKeyboardController/ValkyrieKeyboardController.h"
    replace_exact(
        valk_h,
        '    int             key_code_99[98] =\n'
        '                        {\n'
        '                            0x01,0x02,0x03,0x04,0x05,0x06,0x07,0x08,0x09,0x0A,0x0B,0x0C,0x0D,0x77,\n'
        '                            0x13,0x14,0x15,0x16,0x17,0x18,0x19,0x1A,0x1B,0x1C,0x1D,0x1E,0x1F,0x67,\n'
        '                            0x74,0x20,0x21,0x22,0x7A,0x25,0x26,0x27,0x28,0x29,0x2A,0x2B,0x2C,0x2D,\n'
        '                            0x2E,0x2F,0x30,0x31,0x43,0x76,0x32,0x33,0x34,0x7B,0x37,0x38,0x39,0x3A,\n'
        '                            0x3B,0x3C,0x3D,0x3E,0x3F,0x40,0x41,0x42,0x55,0x79,0x44,0x45,0x46,0x49,\n'
        '                            0x4A,0x4B,0x4C,0x4D,0x4E,0x4F,0x50,0x51,0x52,0x53,0x54,0x65,0x56,0x57,\n'
        '                            0x58,0x6A,0x5B,0x5C,0x5D,0x5E,0x5F,0x60,0x62,0x63,0x64,0x66,0x68,0x69\n'
        '                        };',
        '    int             key_code_99[98] =\n'
        '                        {\n'
        '                            0x01,0x02,0x03,0x04,0x05,0x06,0x07,0x08,0x09,0x0A,0x0B,0x0C,0x0D,\n'
        '                            0x13,0x14,0x15,0x16,0x17,0x18,0x19,0x1A,0x1B,0x1C,0x1D,0x1E,0x1F,0x67,0x77,\n'
        '                            0x25,0x26,0x27,0x28,0x29,0x2A,0x2B,0x2C,0x2D,0x2E,0x2F,0x30,0x31,0x43,0x74,\n'
        '                            0x37,0x38,0x39,0x3A,0x3B,0x3C,0x3D,0x3E,0x3F,0x40,0x41,0x42,0x55,0x76,\n'
        '                            0x49,0x4A,0x4B,0x4C,0x4D,0x4E,0x4F,0x50,0x51,0x52,0x53,0x54,0x65,0x79,\n'
        '                            0x5B,0x5C,0x5D,0x5E,0x5F,0x60,0x62,0x63,0x64,0x66,\n'
        '                            0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00\n'
        '                        };',
        "Monka 3075 Pro V2 key_code_99 table",
    )

    valk_cpp = repo / "Controllers/ValkyrieKeyboardController/ValkyrieKeyboardController.cpp"
    replace_exact(
        valk_cpp,
        'void ValkyrieKeyboardController::SendColors(unsigned char* color_data, unsigned int /*color_data_size*/)\n'
        '{\n'
        '    unsigned char usb_buf_pro[392];\n'
        '    unsigned char usb_buf_normal[408];\n'
        '    int led_num = 0;\n'
        '\n'
        '    switch(interface_num)\n'
        '    {\n'
        '    case 3:\n'
        '        led_num = 98;\n'
        '        for(int i = 0; i < led_num; i++)\n'
        '        {\n'
        '            usb_buf_pro[i * 4]     = key_code_99[i];\n'
        '            usb_buf_pro[i * 4 + 1] = color_data[i * 3];\n'
        '            usb_buf_pro[i * 4 + 2] = color_data[i * 3 + 1];\n'
        '            usb_buf_pro[i * 4 + 3] = color_data[i * 3 + 2];\n'
        '        }\n'
        '        break;',
        'void ValkyrieKeyboardController::SendColors(unsigned char* color_data, unsigned int color_data_size)\n'
        '{\n'
        '    unsigned char usb_buf_pro[392];\n'
        '    unsigned char usb_buf_normal[408];\n'
        '    int led_num = 0;\n'
        '\n'
        '    switch(interface_num)\n'
        '    {\n'
        '    case 3:\n'
        '        led_num = 98;\n'
        '        for(int i = 0; i < led_num; i++)\n'
        '        {\n'
        '            usb_buf_pro[i * 4]     = key_code_99[i];\n'
        '            if((unsigned int)(i * 3 + 2) < color_data_size)\n'
        '            {\n'
        '                usb_buf_pro[i * 4 + 1] = color_data[i * 3];\n'
        '                usb_buf_pro[i * 4 + 2] = color_data[i * 3 + 1];\n'
        '                usb_buf_pro[i * 4 + 3] = color_data[i * 3 + 2];\n'
        '            }\n'
        '            else\n'
        '            {\n'
        '                usb_buf_pro[i * 4 + 1] = 0;\n'
        '                usb_buf_pro[i * 4 + 2] = 0;\n'
        '                usb_buf_pro[i * 4 + 3] = 0;\n'
        '            }\n'
        '        }\n'
        '        break;',
        "Monka 3075 Pro V2 bounds-safe SendColors",
    )

    valk_rgb = repo / "Controllers/ValkyrieKeyboardController/RGBController_ValkyrieKeyboard.cpp"
    replace_exact(
        valk_rgb,
        'static unsigned int matrix_map[6][22] =\n'
        '    { {   0,  NA,   1,   2,   3,   4,  NA,   5,   6,   7,   8,  NA,   9,  10,  11,  12,  NA,  13,  NA,  NA,  NA,  NA },\n'
        '      {  14,  15,  16,  17,  18,  19,  20,  21,  22,  23,  24,  25,  26,  27,  NA,  NA,  NA,  28,  29,  30,  31,  32 },\n'
        '      {  33,  NA,  34,  35,  36,  37,  38,  39,  40,  41,  42,  43,  44,  45,  46,  NA,  NA,  47,  48,  49,  50,  51 },\n'
        '      {  52,  NA,  NA,  53,  54,  55,  56,  57,  58,  59,  60,  61,  62,  NA,  63,  64,  NA,  65,  66,  67,  68,  NA },\n'
        '      {  69,  NA,  NA,  70,  71,  72,  73,  74,  75,  76,  77,  78,  79,  80,  NA,  NA,  81,  NA,  82,  83,  84,  85 },\n'
        '      {  86,  87,  88,  NA,  NA,  NA,  NA,  89,  NA,  NA,  NA,  NA,  90,  91,  92,  93,  94,  95,  NA,  96,  97,  NA } };',
        'static unsigned int matrix_map[6][16] =\n'
        '    { {   0,  NA,   1,   2,   3,   4,   5,   6,   7,   8,   9,  10,  11,  12,  NA,  NA },\n'
        '      {  13,  14,  15,  16,  17,  18,  19,  20,  21,  22,  23,  24,  25,  26,  NA,  27 },\n'
        '      {  28,  29,  30,  31,  32,  33,  34,  35,  36,  37,  38,  39,  40,  41,  NA,  42 },\n'
        '      {  43,  44,  45,  46,  47,  48,  49,  50,  51,  52,  53,  54,  NA,  55,  NA,  56 },\n'
        '      {  57,  NA,  58,  59,  60,  61,  62,  63,  64,  65,  66,  67,  68,  NA,  69,  70 },\n'
        '      {  71,  72,  73,  NA,  NA,  NA,  74,  NA,  NA,  NA,  75,  76,  77,  78,  79,  80 } };',
        "Monka 3075 Pro V2 matrix_map 6x16",
    )
    replace_exact(
        valk_rgb,
        'static const unsigned int zone_sizes[] =\n{\n    98\n};',
        'static const unsigned int zone_sizes[] =\n{\n    81\n};',
        "Monka 3075 Pro V2 zone_sizes=81",
    )
    replace_exact(
        valk_rgb,
        'static const char *led_names[] =\n'
        '{\n'
        '    KEY_EN_ESCAPE,\n'
        '    KEY_EN_F1,\n'
        '    KEY_EN_F2,\n'
        '    KEY_EN_F3,\n'
        '    KEY_EN_F4,\n'
        '    KEY_EN_F5,\n'
        '    KEY_EN_F6,\n'
        '    KEY_EN_F7,\n'
        '    KEY_EN_F8,\n'
        '    KEY_EN_F9,\n'
        '    KEY_EN_F10,\n'
        '    KEY_EN_F11,\n'
        '    KEY_EN_F12,\n'
        '    KEY_EN_DELETE,\n'
        '    KEY_EN_BACK_TICK,\n'
        '    KEY_EN_1,\n'
        '    KEY_EN_2,\n'
        '    KEY_EN_3,\n'
        '    KEY_EN_4,\n'
        '    KEY_EN_5,\n'
        '    KEY_EN_6,\n'
        '    KEY_EN_7,\n'
        '    KEY_EN_8,\n'
        '    KEY_EN_9,\n'
        '    KEY_EN_0,\n'
        '    KEY_EN_MINUS,\n'
        '    KEY_EN_PLUS,\n'
        '    KEY_EN_BACKSPACE,\n'
        '    KEY_EN_INSERT,\n'
        '    KEY_EN_NUMPAD_LOCK,\n'
        '    KEY_EN_NUMPAD_DIVIDE,\n'
        '    KEY_EN_NUMPAD_TIMES,\n'
        '    KEY_EN_NUMPAD_MINUS,\n'
        '    KEY_EN_TAB,\n'
        '    KEY_EN_Q,\n'
        '    KEY_EN_W,\n'
        '    KEY_EN_E,\n'
        '    KEY_EN_R,\n'
        '    KEY_EN_T,\n'
        '    KEY_EN_Y,\n'
        '    KEY_EN_U,\n'
        '    KEY_EN_I,\n'
        '    KEY_EN_O,\n'
        '    KEY_EN_P,\n'
        '    KEY_EN_LEFT_BRACKET,\n'
        '    KEY_EN_RIGHT_BRACKET,\n'
        '    KEY_EN_BACK_SLASH,\n'
        '    KEY_EN_PAGE_UP,\n'
        '    KEY_EN_NUMPAD_7,\n'
        '    KEY_EN_NUMPAD_8,\n'
        '    KEY_EN_NUMPAD_9,\n'
        '    KEY_EN_NUMPAD_PLUS,\n'
        '    KEY_EN_CAPS_LOCK,\n'
        '    KEY_EN_A,\n'
        '    KEY_EN_S,\n'
        '    KEY_EN_D,\n'
        '    KEY_EN_F,\n'
        '    KEY_EN_G,\n'
        '    KEY_EN_H,\n'
        '    KEY_EN_J,\n'
        '    KEY_EN_K,\n'
        '    KEY_EN_L,\n'
        '    KEY_EN_SEMICOLON,\n'
        '    KEY_EN_QUOTE,\n'
        '    KEY_EN_ANSI_ENTER,\n'
        '    KEY_EN_PAGE_DOWN,\n'
        '    KEY_EN_NUMPAD_4,\n'
        '    KEY_EN_NUMPAD_5,\n'
        '    KEY_EN_NUMPAD_6,\n'
        '    KEY_EN_LEFT_SHIFT,\n'
        '    KEY_EN_Z,\n'
        '    KEY_EN_X,\n'
        '    KEY_EN_C,\n'
        '    KEY_EN_V,\n'
        '    KEY_EN_B,\n'
        '    KEY_EN_N,\n'
        '    KEY_EN_M,\n'
        '    KEY_EN_COMMA,\n'
        '    KEY_EN_PERIOD,\n'
        '    KEY_EN_FORWARD_SLASH,\n'
        '    KEY_EN_RIGHT_SHIFT,\n'
        '    KEY_EN_UP_ARROW,\n'
        '    KEY_EN_NUMPAD_1,\n'
        '    KEY_EN_NUMPAD_2,\n'
        '    KEY_EN_NUMPAD_3,\n'
        '    KEY_EN_NUMPAD_ENTER,\n'
        '    KEY_EN_LEFT_CONTROL,\n'
        '    KEY_EN_LEFT_WINDOWS,\n'
        '    KEY_EN_LEFT_ALT,\n'
        '    KEY_EN_SPACE,\n'
        '    KEY_EN_RIGHT_ALT,\n'
        '    KEY_EN_RIGHT_FUNCTION,\n'
        '    KEY_EN_RIGHT_CONTROL,\n'
        '    KEY_EN_LEFT_ARROW,\n'
        '    KEY_EN_DOWN_ARROW,\n'
        '    KEY_EN_RIGHT_ARROW,\n'
        '    KEY_EN_NUMPAD_0,\n'
        '    KEY_EN_NUMPAD_PERIOD\n'
        '};',
        'static const char *led_names[] =\n'
        '{\n'
        '    KEY_EN_ESCAPE, KEY_EN_F1, KEY_EN_F2, KEY_EN_F3, KEY_EN_F4, KEY_EN_F5, KEY_EN_F6,\n'
        '    KEY_EN_F7, KEY_EN_F8, KEY_EN_F9, KEY_EN_F10, KEY_EN_F11, KEY_EN_F12,\n'
        '    KEY_EN_BACK_TICK, KEY_EN_1, KEY_EN_2, KEY_EN_3, KEY_EN_4, KEY_EN_5, KEY_EN_6,\n'
        '    KEY_EN_7, KEY_EN_8, KEY_EN_9, KEY_EN_0, KEY_EN_MINUS, KEY_EN_PLUS,\n'
        '    KEY_EN_BACKSPACE, KEY_EN_DELETE,\n'
        '    KEY_EN_TAB, KEY_EN_Q, KEY_EN_W, KEY_EN_E, KEY_EN_R, KEY_EN_T, KEY_EN_Y,\n'
        '    KEY_EN_U, KEY_EN_I, KEY_EN_O, KEY_EN_P, KEY_EN_LEFT_BRACKET,\n'
        '    KEY_EN_RIGHT_BRACKET, KEY_EN_BACK_SLASH, KEY_EN_HOME,\n'
        '    KEY_EN_CAPS_LOCK, KEY_EN_A, KEY_EN_S, KEY_EN_D, KEY_EN_F, KEY_EN_G, KEY_EN_H,\n'
        '    KEY_EN_J, KEY_EN_K, KEY_EN_L, KEY_EN_SEMICOLON, KEY_EN_QUOTE,\n'
        '    KEY_EN_ANSI_ENTER, KEY_EN_PAGE_UP,\n'
        '    KEY_EN_LEFT_SHIFT, KEY_EN_Z, KEY_EN_X, KEY_EN_C, KEY_EN_V, KEY_EN_B, KEY_EN_N,\n'
        '    KEY_EN_M, KEY_EN_COMMA, KEY_EN_PERIOD, KEY_EN_FORWARD_SLASH,\n'
        '    KEY_EN_RIGHT_SHIFT, KEY_EN_UP_ARROW, KEY_EN_PAGE_DOWN,\n'
        '    KEY_EN_LEFT_CONTROL, KEY_EN_LEFT_WINDOWS, KEY_EN_LEFT_ALT, KEY_EN_SPACE,\n'
        '    KEY_EN_RIGHT_ALT, KEY_EN_RIGHT_FUNCTION, KEY_EN_RIGHT_CONTROL,\n'
        '    KEY_EN_LEFT_ARROW, KEY_EN_DOWN_ARROW, KEY_EN_RIGHT_ARROW\n'
        '};',
        "Monka 3075 Pro V2 led_names",
    )
    replace_exact(
        valk_rgb,
        '    vendor              = "Valkyrie";\n'
        '    type                = DEVICE_TYPE_KEYBOARD;\n'
        '    description         = "Valkyrie Keyboard Device";',
        '    vendor              = "Monka";\n'
        '    type                = DEVICE_TYPE_KEYBOARD;\n'
        '    description         = "Monka Keyboard Device";',
        "Monka 3075 Pro V2 vendor/description",
    )
    replace_exact(
        valk_rgb,
        '            case PRO_LAYOUT:\n'
        '                zone_size               = zone_sizes[zone_idx];\n'
        '                matrix_width            = 22;\n'
        '                matrix_map_ptr          = (unsigned int *)&matrix_map;\n'
        '                break;',
        '            case PRO_LAYOUT:\n'
        '                zone_size               = zone_sizes[zone_idx];\n'
        '                matrix_width            = 16;\n'
        '                matrix_map_ptr          = (unsigned int *)&matrix_map;\n'
        '                break;',
        "Monka 3075 Pro V2 matrix_width=16",
    )

    # ------------------------------------------------------------------
    # 3. Logitech G735 Gaming Headset (046D:0AD8, Centurion 0xF2 / 0x0635)
    # ------------------------------------------------------------------
    g735_files = [
        "LogitechG735Controller.h",
        "LogitechG735Controller.cpp",
        "RGBController_LogitechG735.h",
        "RGBController_LogitechG735.cpp",
    ]
    dst_g735 = repo / "Controllers/LogitechController/LogitechG735Controller"
    if dst_g735.exists():
        shutil.rmtree(dst_g735)
    dst_g735.mkdir(parents=True, exist_ok=True)
    for fname in g735_files:
        src = patches_dir / fname
        if not src.exists():
            src = patches_dir / "Controllers/LogitechController/LogitechG735Controller" / fname
        shutil.copy2(src, dst_g735 / fname)
    print(f"  OK: Copied LogitechG735Controller to {dst_g735}")

    logi_det = repo / "Controllers/LogitechController/LogitechControllerDetect.cpp"
    replace_exact(
        logi_det,
        '#include "LogitechG933Controller.h"\n',
        '#include "LogitechG735Controller.h"\n'
        '#include "LogitechG933Controller.h"\n',
        "LogitechG735Controller.h include",
    )
    replace_exact(
        logi_det,
        '#include "RGBController_LogitechG933.h"\n',
        '#include "RGBController_LogitechG735.h"\n'
        '#include "RGBController_LogitechG933.h"\n',
        "RGBController_LogitechG735.h include",
    )
    replace_exact(
        logi_det,
        '#define LOGITECH_G733_3_PID                         0x0B1F\n',
        '#define LOGITECH_G733_3_PID                         0x0B1F\n'
        '#define LOGITECH_G735_PID                           0x0AD8\n',
        "LOGITECH_G735_PID define",
    )
    replace_exact(
        logi_det,
        'DetectedControllers DetectLogitechG933(hid_device_info* info, const std::string& name)\n',
        'DetectedControllers DetectLogitechG735(hid_device_info* info, const std::string& name)\n'
        '{\n'
        '    DetectedControllers detected_controllers;\n'
        '    hid_device*         dev;\n'
        '\n'
        '    dev = hid_open_path(info->path);\n'
        '\n'
        '    if(dev)\n'
        '    {\n'
        '        LogitechG735Controller*     controller     = new LogitechG735Controller(dev, info->path, name);\n'
        '        RGBController_LogitechG735* rgb_controller = new RGBController_LogitechG735(controller);\n'
        '\n'
        '        detected_controllers.push_back(rgb_controller);\n'
        '    }\n'
        '\n'
        '    return(detected_controllers);\n'
        '}\n'
        '\n'
        'DetectedControllers DetectLogitechG933(hid_device_info* info, const std::string& name)\n',
        "DetectLogitechG735 function",
    )
    replace_exact(
        logi_det,
        'REGISTER_HID_DETECTOR_IPU("Logitech G733 Gaming Headset",                       DetectLogitechWired,        LOGITECH_VID, LOGITECH_G733_3_PID,                          3, 0xFF43, 514);\n',
        'REGISTER_HID_DETECTOR_IPU("Logitech G733 Gaming Headset",                       DetectLogitechWired,        LOGITECH_VID, LOGITECH_G733_3_PID,                          3, 0xFF43, 514);\n'
        'REGISTER_HID_DETECTOR_IPU("Logitech G735 Gaming Headset",                       DetectLogitechG735,         LOGITECH_VID, LOGITECH_G735_PID,                            0, 0xFF03, 0x0001);\n',
        "Logitech G735 detector registration",
    )

    print("All 3 patches applied cleanly!")


if __name__ == "__main__":
    main()
