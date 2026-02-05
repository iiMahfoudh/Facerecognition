# Anti-Intrusion System (ESP32 + Arduino + Python AI)

This repository contains three parts of the anti-intrusion system:

- **ESP32-CAM firmware**: streams MJPEG video over HTTP.
- **Arduino Uno firmware**: detects motion (PIR sensor) and drives alarm outputs.
- **Python backend**: listens for motion events, checks face recognition, and signals the Arduino.

> Note: This example uses MJPEG streaming (commonly supported by ESP32-CAM). If you need a different codec, adapt the ESP32 stream server accordingly.

## Wiring overview

### Arduino Uno
- PIR sensor output -> **D2**
- Buzzer -> **D8** (with transistor if needed)
- Alert lamp (red) -> **D9**
- Allow lamp (green) -> **D10**
- GNDs shared with power supply

### ESP32-CAM
- Flash the sketch in `esp32_cam/esp32_cam.ino`.
- Configure the correct **camera model** and **Wi-Fi credentials**.

## Python backend setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Update constants in `backend/app.py` for:
- `ESP32_STREAM_URL`
- `SERIAL_PORT`
- Known faces directory (`KNOWN_FACES_DIR`)

## Directory structure

```
.
├── arduino_uno
│   └── arduino_uno.ino
├── backend
│   ├── app.py
│   └── requirements.txt
└── esp32_cam
    └── esp32_cam.ino
```
