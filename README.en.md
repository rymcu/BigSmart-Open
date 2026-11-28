# RYMCU BigSmart AI Assistant

[中文](README.md) | **English**

RYMCU BigSmart is a smart voice interaction development board based on **ESP32-S3-WROOM-1-N16R8**. It integrates audio, display, camera, sensors, MicroSD storage, battery power, and other peripherals.

> **Recommended Open-Source OS Firmware — [RodakOS](https://github.com/rymcu/rodakos)**: RYMCU's flagship ESP32-S3 touch "Phone OS" firmware built specifically for BigSmart (ESP-IDF 6.0.2 + LVGL 9.3 + Espressif Board Manager), featuring a multi-page Home screen, Lock Screen, Control Center, local wake-word + AEC realtime voice assistant, media/camera/smart apps, SD Recovery OTA, and early-boot USB MSC mode.

## Key Features

- **MCU**: ESP32-S3-WROOM-1-N16R8 (16 MB Flash + 8 MB PSRAM)
- **Audio**: ES8311 DAC + ES7210 four-channel ADC + NS4150B power amplifier
- **Display**: 2.8" ST7789 LCD (320 x 240) + GT911 capacitive touch panel
- **Camera**: GC0308 (640 x 480 @ 16 FPS)
- **Sensor**: QMI8658 six-axis accelerometer/gyroscope
- **Storage**: MicroSD card slot
- **Battery**: 2500mAh 3.7V lithium-ion battery
- **Other**: WS2812B RGB LED, battery charging management, button input

## Showcase

| Home | Xiaozhi |
|------|---------|
| ![BigSmart Home](images/home.jpg) | ![BigSmart Xiaozhi](images/xiaozhi.jpg) |

| Page 1 | Tetris |
|--------|--------|
| ![BigSmart Page 1](images/page1.jpg) | ![BigSmart Tetris](images/tetris.jpg) |

## Third-party Support

RYMCU BigSmart has been merged into the following official open source projects, making it easier to build firmware and validate applications on top of their upstream ecosystems.

| Xiaozhi AI Official | Espressif Official |
|---------------------|--------------------|
| [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32)<br>[PR #1958](https://github.com/78/xiaozhi-esp32/pull/1958) | [espressif/esp-brookesia](https://github.com/espressif/esp-brookesia)<br>[PR #94](https://github.com/espressif/esp-brookesia/pull/94) |
| ![RYMCU BigSmart in xiaozhi-esp32](images/xiaozhi-esp32.jpg) | ![RYMCU BigSmart in esp-brookesia](images/espressif.jpg) |

## Open Source Hardware PCB Project

The BigSmart hardware consists of a mainboard and a microphone/button daughter board. Complete open source hardware project files are provided in the hardware folder. Import the corresponding project into LCSC EDA Professional to use it.

| Mainboard | Microphone/Button Board |
|-----------|-------------------------|
| ![BigSmart mainboard PCB](images/mainboard.png) | ![BigSmart microphone/button board PCB](images/mics-keys.png) |

## Open Source Enclosure Project

### Recommended: V6.0 Parametric Enclosure (`enclosure/v6_parametric/`)

A fully parametric Python `build123d` enclosure verified with automated B-rep interference checks for `3D_MainBoard-V6.0` + `mics-keys_2026-06-15` (see [v6_parametric/README.md](enclosure/v6_parametric/README.md)):

- **Standalone handheld + detachable 15° desktop cradle** (`106.0 × 86.0 × 33.2 mm` body; leaves front buttons/mics/RGB, left USB-C/TF card, rear speaker, and camera completely unobstructed).
- **Support-free FDM printing & 2-SKU fasteners**: 6 print-oriented [STLs](enclosure/v6_parametric/out/stl/) and [STEPs](enclosure/v6_parametric/out/step/) ready to slice; all 19 fasteners use only **M2×5** and **M3×6** pan-head self-tapping screws.
- **Acoustic echo isolation & glare-free RGB**: `~80%`-open finger-safe oval window for the `3525` speaker matching its factory peel-and-stick foam gasket + `9.6 mm` isolation bay, trimmed dual-mic sound ducts (`1.09 mm` gap for single thin foam seal, clearing `LED1`), seamless `0.60 mm` hidden diffuser pocket for the RGB LED, and corrected wide-bezel-right LCD orientation.

| Multi-View Preview | Acoustic & Detail Close-ups |
|--------------------|-----------------------------|
| ![BigSmart V6 parametric enclosure views](enclosure/v6_parametric/out/renders/01_front_rear_left_views.png) | ![BigSmart V6 acoustic and detail close-ups](enclosure/v6_parametric/out/renders/04_detail_fixes.png) |

### Legacy Fusion 360 Enclosure & Website Reference STEPs (`enclosure/` root)

The original Fusion 360 design files (`box.f3d`, `top.f3d`) remain in `enclosure/` for direct 3D printing:

| Top Cover | Bottom Shell |
|-----------|--------------|
| <img src="images/top.png" alt="BigSmart top cover" width="549"> | <img src="images/bottom.png" alt="BigSmart bottom shell" width="601"> |

The `enclosure/` directory also includes STEP models for the mainboard and the microphone/button daughter board:

- `3D_BigSmart_2026-01-15.step`: Mainboard model and source for the website's interactive 3D board model.
- `3D_bs-mic_2026-02-01.step`: Microphone/button daughter board model.
- `v6_parametric/refs/`: V6.0 mainboard (`3D_MainBoard-V6.0_2026-08-25.step`), microphone/button board (`mics-keys_2026-06-15.step`), and 2.8" screen reference STEPs.

After modifying the mainboard STEP file, run `pnpm model:build` from `site/` to regenerate `site/public/models/bigsmart-mainboard.glb` and its metadata.

## Repository Layout

```text
BigSmart-Open/
├── hardware/
│   ├── mainboard/          # Mainboard EDA project and schematics
│   └── mics-keys/          # Microphone/button board EDA project and schematics
├── enclosure/
│   ├── v6_parametric/      # V6.0 parametric enclosure (build123d + STL/STEP/renders)
│   └── *.f3d / *.step      # Legacy Fusion 360 files & website 3D model source STEP
├── docs/
│   ├── zh/                 # Chinese documentation
│   └── en/                 # English documentation
├── firmware/               # Prebuilt merged firmware images
├── images/                 # Images referenced by documentation
├── tools/
│   └── video-converter/    # BigSmart video converter
└── README.md
```

## Documentation

| English | 中文 |
|---------|------|
| [Quick Start Guide](docs/en/quick-start.md) | [快速使用指南](docs/zh/quick-start.md) |
| [Product Brief](docs/en/product-brief.md) | [产品介绍书](docs/zh/product-brief.md) |
| [User Manual](docs/en/user-manual.md) | [用户详细使用手册](docs/zh/user-manual.md) |
| [Hardware Configuration](docs/en/hardware.md) | [硬件配置说明](docs/zh/hardware.md) |
| [Video Converter User Guide](docs/en/video-converter.md) | [视频转换器使用说明](docs/zh/video-converter.md) |

## Firmware & Operating System

### Recommended: RodakOS (Open-Source System Firmware)

**[RodakOS (`rymcu/rodakos`)](https://github.com/rymcu/rodakos)** is RYMCU's open-source ESP32-S3 OS firmware designed specifically for BigSmart and is the primary recommended firmware for developers and makers:

- **Touch-First Phone OS Shell**: Built on ESP-IDF 6.0.2, LVGL 9.3, and Espressif Board Manager with multi-page Home screen, folders, Lock Screen, Control Center, and signed appearance/theme packages.
- **Built-in Apps & On-Demand Hardware Services**: Includes Assistant, Smart, Music, Photos, Camera, Recorder, Files, Clock, Calendar, Gyro, Wake, and System apps; heavy peripherals (codec, camera, voice) open on demand rather than at boot.
- **Realtime Voice & Connected IoT**: Local wake word with AEC and barge-in, WSS realtime voice sessions, MQTT device control, WebRTC camera/display streaming, immutable Recovery + SD-staged OTA, and early-boot USB MSC mode.
- **Get Started**: See the [RodakOS repository](https://github.com/rymcu/rodakos) and [Firmware Build & Flash Guide](https://github.com/rymcu/rodakos/blob/main/docs/firmware-download.md).

### Prebuilt Demo Images (Archived in This Repo)

- [RYMCU official firmware](firmware/rymcu-V2.3.28-merged.bin)
- [Xiaozhi AI official firmware](firmware/xiaozhi-esp32-merged.bin)
- [Espressif official firmware](firmware/espressif-brookesia-merged.bin)
- [Firmware flashing guide](firmware/README.en.md)

For quick prebuilt demo flashing, `rymcu-V2.3.28-merged.bin` is provided alongside `rymcu-V2.3.19-merged.bin` as a legacy fallback image.

## Feature Showcase

Tap the `Music app` and `Video app` on the screen to play `mp3` music and videos from the `SD` card.

| Music Playback | Video Playback |
|----------------|----------------|
| <img src="images/music1.png" alt="Music playback screen" width="526"> | <img src="images/video1.png" alt="Video playback screen" width="537"> |

## License

- **Personal DIY / non-commercial use**: licensed under [Apache-2.0](LICENSE).
- **Commercial use**: requires commercial authorization from RYMCU. Contact [RYMCU](mailto:hugh@rymcu.com) for licensing details.
