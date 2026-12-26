# OpenRGB Custom Build: Logitech G735 + LEOBOG Hi75C + Monka 3075 Pro V2

Custom OpenRGB v1.1 (`8e16de27`) Windows 64-bit (Qt 6.8.3 / MSVC 2022) build and source patches adding native RGB support for:

1. **Logitech G735 LIGHTSPEED Gaming Headset (`046D:0AD8`)**
   - Communicates directly over the LIGHTSPEED dongle (`MI_00&Col04`, Usage Page `0xFF03`, Usage `0x0001`) using Logitech Centurion 271-byte `0xF2` vendor reports — **no Logitech G HUB required**.
   - Dynamically resolves Centurion features via IRoot: `0x0634` (`CENTURION_ONBOARD_PROFILES`), `0x0600` (`HEADSET_RGB_EFFECTS`), and `0x0635` (`HEADSET_RGB_STREAMING`).
   - Exposes both Dual-Zone LIGHTSYNC earcup zones (`Zone 1`, `Zone 2`) with `Direct` (~11.5 FPS pipelined streaming), `Off`, and `Onboard` modes, plus automatic wake/reconnect recovery and clean onboard restore on shutdown.
2. **LEOBOG Hi75C (`258A:010C`, model ID `0x9B`)**
   - Full 81-key ANSI per-key RGB matrix via `SinowealthKeyboard10cController`.
3. **Monka 3075 Pro V2 (`05AC:024F`, `MI_03`, `UP=0xFF13`)**
   - 81-key `6x16` layout with bounds-safe `SendColors`.

## Build
Automatically built via GitHub Actions (`.github/workflows/build-openrgb-win64.yml`) against exact OpenRGB commit `8e16de27858cf2be6af54a33ce003df74cb9fd3e` using Qt `6.8.3` + MSVC 2022 x64 so the resulting `OpenRGB.exe` is ABI-compatible with existing OpenRGB v1.1 DLLs and plugins (`OpenRGBEffectsPlugin`, `OpenRGBVisualMapPlugin`).
