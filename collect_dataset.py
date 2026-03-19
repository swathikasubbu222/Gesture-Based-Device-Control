"""
collect_dataset.py — Capture hand gesture images for training.

Usage:
    python collect_dataset.py

Controls:
    0-9  : Switch to gesture class (see on-screen list)
    SPACE: Start / stop capturing
    q    : Quit

Images are saved to  dataset/<class_name>/img_XXXX.jpg
"""

import os
import cv2
import mediapipe as mp
import numpy as np
import config

# ─── MediaPipe Hands setup ───────────────────────────────────────────────────
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5,
)

# ─── Ensure dataset directories exist ────────────────────────────────────────
for cls in config.GESTURE_CLASSES:
    os.makedirs(os.path.join(config.DATASET_DIR, cls), exist_ok=True)


def get_hand_roi(frame, hand_landmarks, margin=40):
    """Extract a square ROI around detected hand landmarks."""
    h, w, _ = frame.shape
    x_coords = [lm.x * w for lm in hand_landmarks.landmark]
    y_coords = [lm.y * h for lm in hand_landmarks.landmark]

    x_min = max(0, int(min(x_coords)) - margin)
    y_min = max(0, int(min(y_coords)) - margin)
    x_max = min(w, int(max(x_coords)) + margin)
    y_max = min(h, int(max(y_coords)) + margin)

    # Make square
    side = max(x_max - x_min, y_max - y_min)
    cx, cy = (x_min + x_max) // 2, (y_min + y_max) // 2
    x_min = max(0, cx - side // 2)
    y_min = max(0, cy - side // 2)
    x_max = min(w, x_min + side)
    y_max = min(h, y_min + side)

    return frame[y_min:y_max, x_min:x_max]


def main():
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)

    current_class_idx = 0
    capturing = False
    frame_count = 0

    # Count existing images per class so we don't overwrite
    img_counters = {}
    for cls in config.GESTURE_CLASSES:
        cls_dir = os.path.join(config.DATASET_DIR, cls)
        img_counters[cls] = len(os.listdir(cls_dir))

    print("=" * 60)
    print("  GESTURE DATASET COLLECTOR")
    print("=" * 60)
    print("  Keys 0-9 : switch class  |  SPACE : start/stop  |  q : quit")
    print()
    for i, cls in enumerate(config.GESTURE_CLASSES):
        print(f"  [{i}] {cls}")
    print("=" * 60)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)  # Mirror
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        current_class = config.GESTURE_CLASSES[current_class_idx]
        roi = None

        if results.multi_hand_landmarks:
            for hand_lms in results.multi_hand_landmarks:
                mp_draw.draw_landmarks(frame, hand_lms, mp_hands.HAND_CONNECTIONS)
                roi = get_hand_roi(frame, hand_lms)

            if capturing and roi is not None and roi.size > 0:
                roi_resized = cv2.resize(roi, (config.IMG_SIZE, config.IMG_SIZE))
                counter = img_counters[current_class]
                save_path = os.path.join(
                    config.DATASET_DIR, current_class, f"img_{counter:04d}.jpg"
                )
                cv2.imwrite(save_path, roi_resized)
                img_counters[current_class] += 1
                frame_count += 1

        # ─── On-screen HUD ───────────────────────────────────────────
        status = "CAPTURING" if capturing else "PAUSED"
        color = (0, 0, 255) if capturing else (0, 200, 0)
        cv2.putText(frame, f"Class: {current_class}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        cv2.putText(frame, f"Status: {status}", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        cv2.putText(frame, f"Saved: {img_counters[current_class]}", (10, 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        cv2.imshow("Gesture Dataset Collector", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord(" "):
            capturing = not capturing
            frame_count = 0
        elif ord("0") <= key <= ord("9"):
            idx = key - ord("0")
            if idx < len(config.GESTURE_CLASSES):
                current_class_idx = idx
                capturing = False
                print(f"  → Switched to class: {config.GESTURE_CLASSES[idx]}")

    cap.release()
    cv2.destroyAllWindows()
    hands.close()

    print("\nDataset collection complete.")
    for cls in config.GESTURE_CLASSES:
        count = img_counters[cls]
        print(f"  {cls}: {count} images")


if __name__ == "__main__":
    main()
