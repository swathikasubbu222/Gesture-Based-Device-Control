"""
config.py — Central configuration for AI Hand Gesture Recognition System.
All constants, gesture class definitions, serial settings, and thresholds.
"""

import os

# ─── Project Paths ───────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
PROCESSED_DIR = os.path.join(BASE_DIR, "processed_data")
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "gesture_model.h5")
LABEL_MAP_PATH = os.path.join(MODEL_DIR, "label_map.json")

# ─── Gesture Classes ─────────────────────────────────────────────────────────
GESTURE_CLASSES = [
    "open_palm",
    "closed_fist",
    "two_fingers",
    "three_fingers",
    "thumb_up",
    "thumb_down",
    "pinch",
    "two_finger_pinch",
]

NUM_CLASSES = len(GESTURE_CLASSES)
LABEL_TO_INDEX = {name: idx for idx, name in enumerate(GESTURE_CLASSES)}
INDEX_TO_LABEL = {idx: name for idx, name in enumerate(GESTURE_CLASSES)}

# ─── Model / LSTM Settings ───────────────────────────────────────────────────
IMG_SIZE = 224                  # MobileNetV2 input size
FEATURE_DIM = 1280              # MobileNetV2 output feature dimension
SEQ_LEN = 5                     # Number of frames in LSTM sequence
BATCH_SIZE = 32
EPOCHS = 30
LEARNING_RATE = 0.001

# ─── Camera ───────────────────────────────────────────────────────────────────
CAMERA_INDEX = 0
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# ─── Confidence & Stability ──────────────────────────────────────────────────
CONFIDENCE_THRESHOLD = 0.70     # Minimum prediction confidence to act
COOLDOWN_SECONDS = 1.5          # Delay between consecutive actions
MODE_SWITCH_HOLD_SEC = 3.0      # Hold open-palm this long to switch mode

# ─── Serial / Arduino ────────────────────────────────────────────────────────
SERIAL_PORT = "COM3"            # Change to match your system
SERIAL_BAUD = 9600
SERIAL_TIMEOUT = 1              # seconds

# ─── Modes ────────────────────────────────────────────────────────────────────
MODES = ["IOT", "SYSTEM", "MOUSE"]

# ─── Gesture → Action Maps (per mode) ────────────────────────────────────────
IOT_GESTURE_MAP = {
    "open_palm":     "LIGHT_ON",
    "closed_fist":   "LIGHT_OFF",
    "two_fingers":   "FAN_ON",
    "three_fingers": "FAN_OFF",
}

SYSTEM_GESTURE_MAP = {
    "thumb_up":      "VOLUME_UP",
    "thumb_down":    "VOLUME_DOWN",
    "two_fingers":   "PLAY_PAUSE",
    "closed_fist":   "LOCK",
    "three_fingers": "OPEN_CHROME",
}

MOUSE_GESTURE_MAP = {
    "pinch":             "LEFT_CLICK",
    "two_finger_pinch":  "RIGHT_CLICK",
    "thumb_up":          "SCROLL_UP",
    "thumb_down":        "SCROLL_DOWN",
}

# ─── Virtual Mouse Tuning ────────────────────────────────────────────────────
MOUSE_SMOOTHING = 0.4           # Exponential smoothing factor (0 = no move, 1 = instant)
CLICK_DISTANCE_THRESHOLD = 40   # Pixel distance between thumb & index for pinch
SCROLL_SPEED = 3                # Lines per scroll event
