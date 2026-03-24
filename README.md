# System Monitor

A lightweight always-on-top desktop overlay for Windows that displays real-time CPU, RAM, GPU, and VRAM usage.

![System Monitor](https://github.com/3eyesgarfield/SystemMonitor/raw/main/preview.png)

## Features

- Real-time CPU, RAM, GPU, and VRAM monitoring
- Horizontal progress bars with color-coded thresholds (green / yellow / red)
- HiDPI / multi-monitor aware — crisp on any display scaling
- Draggable, always-on-top overlay with adjustable transparency
- Does not steal keyboard focus
- Zero CPU overhead when values are unchanged

## Requirements

- Windows 10 / 11
- Python 3.8+
- NVIDIA GPU (optional — GPU/VRAM rows show N/A without one)

## Installation

```bash
pip install psutil pynvml
```

## Usage

```bash
pythonw monitor.py
```

Or double-click `start.bat` to launch silently in the background.

**Auto-start on boot:** Press `Win + R`, type `shell:startup`, and place a shortcut to `start.bat` in that folder.

## Download

A pre-built `monitor.exe` is available on the [Releases](https://github.com/3eyesgarfield/SystemMonitor/releases/latest) page — no Python installation required.

## Build from source

```bash
pip install pyinstaller
pyinstaller --onefile --windowed monitor.py
```

The output will be at `dist/monitor.exe`.

## Controls

| Action | How |
|---|---|
| Move window | Drag the title bar |
| Toggle always-on-top | Click the 📌 pin button |
| Adjust transparency | Right-click → select opacity |
| Close | Click ✕ or right-click → Exit |

## About

<img src="https://github.com/3eyesgarfield.png" width="80" style="border-radius:50%"/>

**3eyesgarfield**
[github.com/3eyesgarfield](https://github.com/3eyesgarfield)
