# AI-Based Hand Gesture Recognition System

> **Smart Home Automation · Computer Control · Virtual Mouse**
> Final-Year Project — MobileNet + LSTM · OpenCV · Arduino Uno · Relay Module

---

## System Architecture

```mermaid
flowchart LR
    CAM["📷 Webcam"] --> OCV["OpenCV\nCapture & Flip"]
    OCV --> MP["MediaPipe\nHand Detection"]
    MP --> MN["MobileNetV2\nFeature Extraction"]
    MN --> LSTM["LSTM\nSequence Classifier"]
    LSTM --> MM{"Mode Manager"}
    MM -->|IOT Mode| IOT["🏠 IoT Controller\nPySerial → Arduino"]
    MM -->|SYSTEM Mode| SYS["💻 System Controller\npyautogui / subprocess"]
    MM -->|MOUSE Mode| MOUSE["🖱️ Virtual Mouse\nCursor / Click / Scroll"]
    IOT --> ARD["Arduino Uno\n+ Relay Module"]
    ARD --> APP["💡 Light  &  🌀 Fan"]
```

---

## Gesture → Action Mapping

### Mode Switching
| Gesture | Action |
|---------|--------|
| Hold **Open Palm** for 3 seconds | Cycle: IOT → SYSTEM → MOUSE → IOT |

### 🏠 IOT Mode
| Gesture | Action |
|---------|--------|
| Open Palm | Light ON |
| Closed Fist | Light OFF |
| Two Fingers | Fan ON |
| Three Fingers | Fan OFF |

### 💻 SYSTEM Mode
| Gesture | Action |
|---------|--------|
| Thumb Up | Volume Up |
| Thumb Down | Volume Down |
| Two Fingers (Victory ✌️) | Play / Pause |
| Closed Fist | Lock System |
| Three Fingers | Open Chrome |

### 🖱️ MOUSE Mode
| Gesture | Action |
|---------|--------|
| Hand Movement | Cursor Move |
| Pinch (thumb + index) | Left Click |
| Two-Finger Pinch | Right Click |
| Swipe Up / Down | Scroll |

---

## Project Structure

```
hand1/
├── config.py                  # Central configuration
├── collect_dataset.py         # Dataset capture tool
├── preprocess.py              # MobileNetV2 feature extraction
├── train_model.py             # LSTM model training
├── gesture_recognizer.py      # Real-time inference engine
├── mode_manager.py            # IOT / SYSTEM / MOUSE modes
├── iot_controller.py          # Arduino serial controller
├── system_controller.py       # OS-level actions
├── virtual_mouse.py           # Cursor / click / scroll
├── main.py                    # Entry point
├── requirements.txt           # Python dependencies
├── hardware_connections.md    # Wiring & safety guide
├── arduino/
│   └── gesture_relay_control/
│       └── gesture_relay_control.ino
├── dataset/                   # (generated) captured images
├── processed_data/            # (generated) feature arrays
└── models/                    # (generated) trained model
```

---

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Collect Dataset
```bash
python collect_dataset.py
```
- Press `0-9` to switch gesture classes
- Press `SPACE` to start/stop capture
- Aim for **200+ images per class**

### 3. Preprocess & Train
```bash
python preprocess.py
python train_model.py
```

### 4. Upload Arduino Sketch
Open `arduino/gesture_relay_control/gesture_relay_control.ino` in Arduino IDE and upload to Arduino Uno.

### 5. Run the System
```bash
python main.py                # With Arduino connected
python main.py --no-arduino   # Without Arduino (simulation)
```
Press **q** to quit.

---

## Stability Features

| Feature | Details |
|---------|---------|
| Confidence threshold | Actions only fire when prediction confidence ≥ 80% |
| Cooldown delay | 1.5 s between repeated actions |
| Mode-switch guard | 3 s hold required; 2 s cooldown after switch |
| Smoothed cursor | Exponential moving average for mouse control |
| Sequence-based prediction | LSTM over 10-frame windows reduces false positives |

---

## Hardware

See **[hardware_connections.md](hardware_connections.md)** for detailed wiring diagrams, pin mappings, and safety precautions.

---

## Technologies

| Component | Technology |
|-----------|-----------|
| Hand detection | MediaPipe Hands |
| Feature extraction | MobileNetV2 (ImageNet, frozen) |
| Sequence classification | LSTM (Keras) |
| Computer vision | OpenCV |
| IoT communication | PySerial → Arduino Uno |
| System control | pyautogui, subprocess, ctypes |
| Microcontroller | Arduino Uno + 2-Ch Relay Module |
