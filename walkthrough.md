# Walkthrough — AI Hand Gesture Recognition System

## What Was Built

A complete, production-quality gesture recognition system with **3 operational modes** controlled via MobileNet + LSTM, integrated with an Arduino relay module for IoT home automation.

## Files Created (14 total)

| File | Purpose |
|------|---------|
| [config.py](file:///c:/Users/yashi/hand1/config.py) | Central constants, gesture maps, thresholds |
| [collect_dataset.py](file:///c:/Users/yashi/hand1/collect_dataset.py) | OpenCV + MediaPipe dataset capture tool |
| [preprocess.py](file:///c:/Users/yashi/hand1/preprocess.py) | MobileNetV2 feature extraction + sequence creation |
| [train_model.py](file:///c:/Users/yashi/hand1/train_model.py) | LSTM training with early stopping |
| [gesture_recognizer.py](file:///c:/Users/yashi/hand1/gesture_recognizer.py) | Real-time inference engine (sliding window) |
| [mode_manager.py](file:///c:/Users/yashi/hand1/mode_manager.py) | IOT / SYSTEM / MOUSE mode cycling |
| [iot_controller.py](file:///c:/Users/yashi/hand1/iot_controller.py) | PySerial relay commands + simulation fallback |
| [system_controller.py](file:///c:/Users/yashi/hand1/system_controller.py) | Volume, media, lock, **Open Chrome** |
| [virtual_mouse.py](file:///c:/Users/yashi/hand1/virtual_mouse.py) | Smooth cursor, pinch clicks, swipe scroll |
| [main.py](file:///c:/Users/yashi/hand1/main.py) | Entry point with HUD overlay |
| [requirements.txt](file:///c:/Users/yashi/hand1/requirements.txt) | Python dependencies |
| [gesture_relay_control.ino](file:///c:/Users/yashi/hand1/arduino/gesture_relay_control/gesture_relay_control.ino) | Arduino serial → relay sketch |
| [hardware_connections.md](file:///c:/Users/yashi/hand1/hardware_connections.md) | Wiring diagrams + safety guide |
| [README.md](file:///c:/Users/yashi/hand1/README.md) | Project overview + quick start |

## Architecture

```mermaid
flowchart LR
    CAM["Webcam"] --> MP["MediaPipe Hands"]
    MP --> MN["MobileNetV2"]
    MN --> LSTM["LSTM Classifier"]
    LSTM --> MODE{"Mode Manager"}
    MODE -->|IOT| RELAY["Arduino + Relay"]
    MODE -->|SYSTEM| SYS["OS Controls"]
    MODE -->|MOUSE| MOUSE["Virtual Mouse"]
```

## Key Design Decisions

1. **Three Fingers → Open Chrome** added to SYSTEM mode per user request
2. **Simulation fallback** — [iot_controller.py](file:///c:/Users/yashi/hand1/iot_controller.py) works without Arduino connected (prints commands to console)
3. **`--no-arduino` flag** — [main.py](file:///c:/Users/yashi/hand1/main.py) accepts this to skip serial entirely
4. **Active-low relay logic** — Arduino pins are HIGH by default (relay OFF), LOW to activate

## Verification

- ✅ Python imports verified — `config`, `mode_manager` load without errors
- ✅ All 11 gesture classes defined, 3 modes configured
- ✅ Arduino sketch follows standard [.ino](file:///c:/Users/yashi/hand1/arduino/gesture_relay_control/gesture_relay_control.ino) structure for Arduino IDE upload

## Next Steps for User

1. `pip install -r requirements.txt`
2. `python collect_dataset.py` — capture ~200 images per gesture
3. `python preprocess.py` → `python train_model.py`
4. Upload [.ino](file:///c:/Users/yashi/hand1/arduino/gesture_relay_control/gesture_relay_control.ino) to Arduino, wire relay module
5. `python main.py` — run the live system
