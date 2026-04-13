# AI-Based Hand Gesture Recognition System

Build a real-time gesture recognition system using MobileNet + LSTM that integrates **IoT Home Automation** (Arduino + Relay), **Computer System Control** (volume, media, lock), and **Virtual Mouse** (cursor, click, scroll) — all controlled via a mode-switching mechanism with no gesture overlap.

---

## Proposed Changes

### Configuration & Dependencies

#### [NEW] [requirements.txt](file:///c:/Users/yashi/hand1/requirements.txt)
Dependencies: `opencv-python`, `tensorflow`, `numpy`, `pyserial`, `pyautogui`, `Pillow`, `scikit-learn`, `mediapipe`

#### [NEW] [config.py](file:///c:/Users/yashi/hand1/config.py)
Central configuration: gesture class names, label map, serial port settings, confidence threshold (0.80), cooldown delay (1.5 s), mode-switch hold time (3 s), frame sequence length for LSTM, camera index.

---

### Dataset Collection

#### [NEW] [collect_dataset.py](file:///c:/Users/yashi/hand1/collect_dataset.py)
OpenCV webcam script to capture hand gesture images per class into `dataset/<class_name>/` directories. Uses MediaPipe Hands for ROI extraction. Captures ~200 images per gesture with keyboard-driven class switching. Classes: `open_palm`, `closed_fist`, `two_fingers`, `three_fingers`, `thumb_up`, `thumb_down`, `pinch`, `two_finger_pinch`, `swipe_left`, `swipe_right`, `no_gesture`.

---

### Model Training Pipeline

#### [NEW] [preprocess.py](file:///c:/Users/yashi/hand1/preprocess.py)
Loads images from `dataset/`, resizes to 224×224, normalises to [0,1], extracts features via MobileNetV2 (frozen, `imagenet` weights, `include_top=False`, global average pooling). Saves features + labels as `.npy` files in `processed_data/`. Groups consecutive features into sequences of length `SEQ_LEN` (default 10) for LSTM input.

#### [NEW] [train_model.py](file:///c:/Users/yashi/hand1/train_model.py)
Builds an LSTM head on top of MobileNetV2 feature vectors:
```
Input(SEQ_LEN, 1280) → LSTM(128) → Dropout(0.3) → Dense(64, relu) → Dropout(0.3) → Dense(NUM_CLASSES, softmax)
```
Trains with Adam optimizer, categorical cross-entropy, 30 epochs. Saves model to `models/gesture_model.h5` and class labels to `models/label_map.json`.

---

### Core Inference Engine

#### [NEW] [gesture_recognizer.py](file:///c:/Users/yashi/hand1/gesture_recognizer.py)
- Uses MediaPipe Hands for landmark detection
- Extracts hand ROI → resizes → MobileNetV2 features
- Maintains a sliding window of `SEQ_LEN` feature vectors
- Feeds sequence to LSTM for gesture classification
- Returns predicted gesture + confidence
- Filters predictions below confidence threshold

---

### Mode Management

#### [NEW] [mode_manager.py](file:///c:/Users/yashi/hand1/mode_manager.py)
Three modes: `IOT`, `SYSTEM`, `MOUSE`. Detects open-palm held for 3 s to cycle modes. Shows current mode as an on-screen overlay. Prevents gesture actions during mode-switch transition.

---

### Action Modules

#### [NEW] [iot_controller.py](file:///c:/Users/yashi/hand1/iot_controller.py)
Active in IOT mode only. Gesture → serial command mapping:

| Gesture | Serial Command | Relay Action |
|---------|---------------|-------------|
| Open Palm | `LIGHT_ON` | Relay 1 HIGH |
| Closed Fist | `LIGHT_OFF` | Relay 1 LOW |
| Two Fingers | `FAN_ON` | Relay 2 HIGH |
| Three Fingers | `FAN_OFF` | Relay 2 LOW |

Uses PySerial at 9600 baud. Includes cooldown to prevent repeated triggers.

#### [NEW] [system_controller.py](file:///c:/Users/yashi/hand1/system_controller.py)
Active in SYSTEM mode only. Gesture → action mapping:

| Gesture | Action |
|---------|--------|
| Thumb Up | Volume Up |
| Thumb Down | Volume Down |
| Two Fingers (Victory) | Play/Pause |
| Closed Fist | Lock System |
| Three Fingers | Open Chrome |

Uses `pyautogui.hotkey` / `subprocess` / `ctypes`.

#### [NEW] [virtual_mouse.py](file:///c:/Users/yashi/hand1/virtual_mouse.py)
Active in MOUSE mode only. Uses MediaPipe hand landmarks directly (index finger tip for cursor, pinch detection via distance thresholds). Applies exponential smoothing for smooth cursor. Gesture mapping:

| Gesture | Action |
|---------|--------|
| Index finger movement | Cursor move |
| Pinch (thumb+index) | Left click |
| Two-finger pinch | Right click |
| Swipe up/down | Scroll |

---

### Main Application

#### [NEW] [main.py](file:///c:/Users/yashi/hand1/main.py)
Entry point:
1. Opens webcam via OpenCV
2. Initialises `GestureRecognizer`, `ModeManager`, and all 3 action controllers
3. Per frame: detect gesture → check mode switch → route to active module
4. Displays: video feed, current mode, detected gesture, confidence, FPS
5. Press `q` to quit

---

### Arduino

#### [NEW] [arduino/gesture_relay_control.ino](file:///c:/Users/yashi/hand1/arduino/gesture_relay_control.ino)
Reads newline-terminated serial commands at 9600 baud. Maps commands to relay pins:
- Pin 7 → Relay 1 (Light)
- Pin 8 → Relay 2 (Fan)

Sends acknowledgment back over serial.

---

### Documentation

#### [NEW] [hardware_connections.md](file:///c:/Users/yashi/hand1/hardware_connections.md)
Wiring diagrams (ASCII), pin mappings, relay module connections, safety precautions (optocoupler isolation, flyback diodes, separate power supply for relay coils, enclosure for mains wiring).

#### [NEW] [README.md](file:///c:/Users/yashi/hand1/README.md)
Project overview, setup instructions, architecture diagram (Mermaid), gesture-action mapping tables for all 3 modes, usage guide.

---

## Verification Plan

### Automated Checks
```powershell
# 1. Verify all imports resolve (syntax + dependency check)
cd c:\Users\yashi\hand1
python -c "import config; import gesture_recognizer; import mode_manager; import iot_controller; import system_controller; import virtual_mouse; print('All imports OK')"

# 2. Verify Arduino sketch compiles (if Arduino CLI is installed)
arduino-cli compile --fqbn arduino:avr:uno arduino/gesture_relay_control.ino
```

### Manual Verification (User)
1. **Dataset collection** — Run `python collect_dataset.py`, press keys 0–9 to switch classes, verify images saved to `dataset/<class>/`.
2. **Training** — Run `python preprocess.py` then `python train_model.py`, verify `models/gesture_model.h5` is created.
3. **Live demo** — Run `python main.py`, verify:
   - Video feed shows with gesture overlay
   - Mode label displayed (starts in IOT)
   - Hold open palm 3 s → mode cycles
   - Each gesture triggers correct action in the active mode
4. **Arduino** — Upload sketch, connect relay module, verify serial commands toggle relays.
