# RYMCU BigSmart AI助手

**中文** | [English](README.en.md)

基于 **ESP32-S3-WROOM-1-N16R8** 的智能语音交互开发板，集成音频系统、显示系统、摄像头、传感器、MicroSD 存储和电池供电等多种外设。

> **推荐使用官方开源系统固件 [RodakOS](https://github.com/rymcu/rodakos)**：面向 RYMCU BigSmart 打造的 ESP32-S3 触控「Phone OS」系统固件（ESP-IDF 6.0.2 + LVGL 9.3 + Espressif Board Manager），开箱提供多页触控桌面、控制中心、锁屏、语音助手（本地唤醒词 + AEC 回声消除 + 实时语音）、媒体/相机/智能家居应用、SD Recovery OTA 与 USB 读卡模式。

## 主要特性

- **主控**: ESP32-S3-WROOM-1-N16R8 (16 MB Flash + 8 MB PSRAM)
- **音频**: ES8311 DAC + ES7210 四通道 ADC + NS4150B 功放
- **显示**: 2.8" ST7789 LCD (320 x 240) + GT911 电容触摸屏
- **摄像头**: GC0308 (640 x 480 @ 16 FPS)
- **传感器**: QMI8658 六轴加速度计/陀螺仪
- **存储**: MicroSD 卡槽
- **电池**: 2500mAh 3.7V 锂离子电池
- **其他**: WS2812B RGB LED、电池充电管理、按键输入

## 实物展示

| Home | Xiaozhi |
|------|---------|
| ![BigSmart Home](images/home.jpg) | ![BigSmart Xiaozhi](images/xiaozhi.jpg) |

| Page 1 | Tetris |
|--------|--------|
| ![BigSmart Page 1](images/page1.jpg) | ![BigSmart Tetris](images/tetris.jpg) |

## 第三方支持

RYMCU BigSmart 已合并到以下官方开源项目，方便用户基于主线生态进行固件开发和应用验证。

| 小智 AI 官方 | 乐鑫科技 Espressif 官方 |
|--------------|--------------------------|
| [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32)<br>[PR #1958](https://github.com/78/xiaozhi-esp32/pull/1958) | [espressif/esp-brookesia](https://github.com/espressif/esp-brookesia)<br>[PR #94](https://github.com/espressif/esp-brookesia/pull/94) |
| ![RYMCU BigSmart in xiaozhi-esp32](images/xiaozhi-esp32.jpg) | ![RYMCU BigSmart in esp-brookesia](images/espressif.jpg) |

## 开源硬件 PCB 工程

`BigSmart` 硬件由主板和麦克风按键副板组成。硬件文件夹下提供了完整开源工程文件，只需将对应工程导入立创 `EDA` 专业版即可使用。

| 主板 | 麦克风按键副板 |
|------|----------------|
| ![BigSmart 主板 PCB](images/mainboard.png) | ![BigSmart 麦克风按键副板 PCB](images/mics-keys.png) |

## 开源外壳工程

### 推荐：V6.0 全参数化外壳工程（`enclosure/v6_parametric/`）

基于 Python `build123d` 全参数化构建并经全量 B-rep 干涉校验的新版外壳（适配 `3D_MainBoard-V6.0` + `mics-keys_2026-06-15`，详见 [v6_parametric/README.md](enclosure/v6_parametric/README.md)）：

- **独立平板主机 + 可分离 15° 桌面底座**（机身 `106.0 × 86.0 × 33.2 mm`，不遮挡正面按键/麦/RGB、左侧 USB-C/TF 卡、背面喇叭与摄像头）。
- **免支撑 FDM 打印 + 仅用两款螺丝**：预导出 6 个最佳摆放朝向 [STL](enclosure/v6_parametric/out/stl/) 与 [STEP](enclosure/v6_parametric/out/step/)，全机统一 19 颗 **M2×5 / M3×6** 盘头自攻螺丝。
- **声学防回音 & 细节优化**：`3525` 喇叭 `~80%` 开孔率防戳大窗 + 原厂泡棉密封台阶 + `9.6 mm` 独立隔音仓、双麦切边导声台（避让 RGB 灯）、无直射穿孔 `0.60 mm` 隐形柔光 RGB 盲槽、宽黑边朝右校准。

| 多视角预览 | 声学与结构特写 |
|------------|----------------|
| ![BigSmart V6 参数化外壳多视角](enclosure/v6_parametric/out/renders/01_front_rear_left_views.png) | ![BigSmart V6 声学与细节特写](enclosure/v6_parametric/out/renders/04_detail_fixes.png) |

### 经典 Fusion 360 外壳与站点参考 STEP（`enclosure/` 根目录）

原有 Fusion 360 工程（`box.f3d`、`top.f3d`）仍保留在 `enclosure/` 根目录，直接 3D 打印即可：

| 外壳上盖 | 外壳底壳 |
|----------|----------|
| <img src="images/top.png" alt="BigSmart 外壳上盖" width="549"> | <img src="images/bottom.png" alt="BigSmart 外壳底壳" width="601"> |

`enclosure/` 同时提供主板与麦克风按键副板的 STEP 结构模型：

- `3D_BigSmart_2026-01-15.step`：主板结构模型，也是网站 3D 主板模型的生成源。
- `3D_bs-mic_2026-02-01.step`：麦克风按键副板结构模型。
- `v6_parametric/refs/`：V6.0 主控板（`3D_MainBoard-V6.0_2026-08-25.step`）、按键麦板（`mics-keys_2026-06-15.step`）及 2.8" 屏幕参考 STEP 模型。

修改主板 STEP 后，可在 `site/` 目录运行 `pnpm model:build`，重新生成 `site/public/models/bigsmart-mainboard.glb` 及其元数据。

## 目录结构

```text
BigSmart-Open/
├── hardware/
│   ├── mainboard/          # 主板 EDA 工程及原理图
│   └── mics-keys/          # 麦克风按键板 EDA 工程及原理图
├── enclosure/
│   ├── v6_parametric/      # V6.0 全参数化外壳工程 (build123d + STL/STEP/校验图)
│   └── *.f3d / *.step      # 经典 Fusion 360 外壳与网站 3D 模型源 STEP
├── docs/
│   ├── zh/                 # 中文文档
│   └── en/                 # English documentation
├── firmware/               # 预编译合并固件
├── images/                 # 文档引用图片
├── tools/
│   └── video-converter/    # BigSmart 视频转换器
└── README.md
```

## 文档

| 中文 | English |
|------|---------|
| [快速使用指南](docs/zh/quick-start.md) | [Quick Start Guide](docs/en/quick-start.md) |
| [产品介绍书](docs/zh/product-brief.md) | [Product Brief](docs/en/product-brief.md) |
| [用户详细使用手册](docs/zh/user-manual.md) | [User Manual](docs/en/user-manual.md) |
| [硬件配置说明](docs/zh/hardware.md) | [Hardware Configuration](docs/en/hardware.md) |
| [视频转换器使用说明](docs/zh/video-converter.md) | [Video Converter User Guide](docs/en/video-converter.md) |

## 固件与操作系统

### 首选推荐：RodakOS（开源系统固件）

**[RodakOS (`rymcu/rodakos`)](https://github.com/rymcu/rodakos)** 是 RYMCU 专为 BigSmart 硬件打造的下一代开源 ESP32-S3 系统固件，推荐开发者与 DIY 用户优先使用：

- **触控 Phone OS 体验**：基于 ESP-IDF 6.0.2 + LVGL 9.3 + Espressif Board Manager，提供多页主屏幕、文件夹整理、锁屏、下拉控制中心与主题外观包。
- **丰富的内置应用与按需硬件服务**：内置语音助手、智能控制、音乐、相册、相机、录音机、文件管理、时钟、日历、陀螺仪、唤醒与系统信息等应用；音频、相机与语音按需打开以降低待机功耗。
- **完整实时语音与云端能力**：支持本地唤醒词、AEC 回声消除与随时打断、WSS 实时语音、MQTT 远程设备控制、WebRTC 音视频通话、SD 卡 Recovery OTA 升级及开机 USB MSC 读卡模式。
- **快速上手**：参考 [RodakOS 仓库首页](https://github.com/rymcu/rodakos) 与 [固件编译烧录指南](https://github.com/rymcu/rodakos/blob/main/docs/firmware-download.md) 构建并烧录到 BigSmart。

### 预编译演示固件（本仓库归档）

- [RYMCU 官方固件](firmware/rymcu-V2.3.28-merged.bin)
- [小智 AI 官方固件](firmware/xiaozhi-esp32-merged.bin)
- [乐鑫科技官方固件](firmware/espressif-brookesia-merged.bin)
- [固件烧录说明](firmware/README.md)

如需免编译直接刷入传统演示固件，可使用 `rymcu-V2.3.28-merged.bin`（`rymcu-V2.3.19-merged.bin` 作为旧版回退保留）。

## 功能展示

点击屏幕的`Music app`和`Video app`即可播放`SD`卡`mp3`音乐和视频。

| 音乐播放 | 视频播放 |
|----------|----------|
| <img src="images/music1.png" alt="音乐播放界面" width="526"> | <img src="images/video1.png" alt="视频播放界面" width="537"> |

## 许可证

- **个人 DIY / 非商业用途**：遵循 [Apache-2.0](LICENSE) 开源许可证。
- **商业用途**：需取得 RYMCU 商用授权，请联系 [RYMCU 官方](mailto:hugh@rymcu.com) 获取授权详情。
