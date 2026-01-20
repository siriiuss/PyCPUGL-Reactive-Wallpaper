# PyCPUGL

A GPU-accelerated live wallpaper for Windows that dynamically changes colors based on real-time CPU temperature. 

It renders a smooth metaball animation using OpenGL (ModernGL) and embeds itself behind desktop icons.

<img width="1903" height="1079" alt="image" src="https://github.com/user-attachments/assets/a25d2d64-55fd-40f8-9668-f384305ba583" />

## Features

* **Reactive Visuals:** Transitions from Cold Blue (<40°C) to Blood Red (>85°C).
* **Smooth Interpolation:** No stuttering or instant jumps; temperature and time are interpolated for fluid movement.
* **System Tray Integration:** Control the program directly from the taskbar.
* **Desktop Integration:** Renders directly to the Windows desktop (WorkerW), sitting behind your icons.
* **Efficient:** Uses GPU shaders for rendering to keep CPU usage minimal.

## Prerequisites

This application requires hardware sensor data.
1. Download **[Open Hardware Monitor](https://openhardwaremonitor.org/)**.
2. Run the application.
3. Enable the web server from: `Options` -> `Remote Web Server` -> `Run`.
4. Ensure it is running on Port 8085 (Its default).

## Installation

1. Clone the repository.
2. Install the required Python packages:

```bash
pip install -r requirements.txt
```
