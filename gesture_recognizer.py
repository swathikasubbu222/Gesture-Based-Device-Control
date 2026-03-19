"""
gesture_recognizer.py — Real-time gesture recognition using MobileNetV2 + LSTM.

Maintains a sliding window of feature vectors and predicts gesture classes
using the trained LSTM model.
"""

import numpy as np
import cv2
import mediapipe as mp
from collections import Counter
from tensorflow.keras.models import load_model
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.models import Model
import config


class GestureRecognizer:
    """Real-time gesture recognition engine."""

    def __init__(self):
        # ─── MediaPipe Hands ──────────────────────────────────────────
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5,
        )

        # ─── MobileNetV2 feature extractor ────────────────────────────
        print("[GestureRecognizer] Loading MobileNetV2...")
        base = MobileNetV2(
            weights="imagenet",
            include_top=False,
            input_shape=(config.IMG_SIZE, config.IMG_SIZE, 3),
            pooling="avg",
        )
        base.trainable = False
        self.feature_extractor = Model(inputs=base.input, outputs=base.output)

        # ─── LSTM classifier ─────────────────────────────────────────
        print("[GestureRecognizer] Loading LSTM model...")
        self.lstm_model = load_model(config.MODEL_PATH)

        # ─── Sliding window buffer ────────────────────────────────────
        self.feature_buffer = []
        self.prediction_history = []
        self.wrist_history = []
        self.current_gesture = "no_gesture"
        self.confidence = 0.0
        self.hand_landmarks = None

    def _get_hand_roi(self, frame, hand_landmarks, margin=40):
        """Extract square ROI around the hand."""
        h, w, _ = frame.shape
        x_coords = [lm.x * w for lm in hand_landmarks.landmark]
        y_coords = [lm.y * h for lm in hand_landmarks.landmark]

        x_min = max(0, int(min(x_coords)) - margin)
        y_min = max(0, int(min(y_coords)) - margin)
        x_max = min(w, int(max(x_coords)) + margin)
        y_max = min(h, int(max(y_coords)) + margin)

        side = max(x_max - x_min, y_max - y_min)
        cx, cy = (x_min + x_max) // 2, (y_min + y_max) // 2
        x_min = max(0, cx - side // 2)
        y_min = max(0, cy - side // 2)
        x_max = min(w, x_min + side)
        y_max = min(h, y_min + side)

        roi = frame[y_min:y_max, x_min:x_max]
        return roi if roi.size > 0 else None

    def _extract_features(self, roi):
        """Resize ROI, preprocess, and extract MobileNetV2 features."""
        roi_resized = cv2.resize(roi, (config.IMG_SIZE, config.IMG_SIZE))
        rgb = cv2.cvtColor(roi_resized, cv2.COLOR_BGR2RGB)
        img_array = np.expand_dims(rgb.astype(np.float32), axis=0)
        img_array = preprocess_input(img_array)
        features = self.feature_extractor.predict(img_array, verbose=0)
        return features[0]  # shape: (1280,)

    def process_frame(self, frame):
        """
        Process a single frame and return (gesture, confidence, landmarks).
        The gesture is only updated when SEQ_LEN frames have been buffered.
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)
        self.hand_landmarks = None

        if results.multi_hand_landmarks:
            hand_lms = results.multi_hand_landmarks[0]
            self.hand_landmarks = hand_lms

            # Track wrist for algorithmic swiping
            wrist = hand_lms.landmark[0]
            self.wrist_history.append((wrist.x, wrist.y))
            if len(self.wrist_history) > 10:
                self.wrist_history.pop(0)

            # Draw skeleton on black background to eliminate real-world noise
            black_frame = np.zeros_like(frame)
            self.mp_draw.draw_landmarks(black_frame, hand_lms, self.mp_hands.HAND_CONNECTIONS)
            
            roi_skeleton = self._get_hand_roi(black_frame, hand_lms)
            if roi_skeleton is not None:
                features = self._extract_features(roi_skeleton)
                self.feature_buffer.append(features)

                # Keep buffer at SEQ_LEN (sliding window)
                if len(self.feature_buffer) > config.SEQ_LEN:
                    self.feature_buffer.pop(0)

                # Predict when buffer is full
                if len(self.feature_buffer) == config.SEQ_LEN:
                    sequence = np.array(self.feature_buffer, dtype=np.float32)
                    sequence = np.expand_dims(sequence, axis=0)  # (1, SEQ_LEN, 1280)
                    prediction = self.lstm_model.predict(sequence, verbose=0)[0]
                    class_idx = int(np.argmax(prediction))
                    self.confidence = float(prediction[class_idx])

                    if self.confidence >= config.CONFIDENCE_THRESHOLD:
                        raw_gesture = config.INDEX_TO_LABEL[class_idx]
                    else:
                        raw_gesture = "no_gesture"

                    self.prediction_history.append(raw_gesture)
                    if len(self.prediction_history) > 3:
                        self.prediction_history.pop(0)

                    # Majority vote
                    most_common = Counter(self.prediction_history).most_common(1)[0][0]
                    self.current_gesture = most_common
        else:
            # No hand detected → do not clear buffer entirely, just emit no_gesture
            # This prevents 1-frame glitches from ruining the sequence
            self.current_gesture = "no_gesture"
            self.confidence = 0.0
            
        # ─── Algorithmic Swipe Override ──────────────────────────────
        if len(self.wrist_history) >= 5:
            dx = self.wrist_history[-1][0] - self.wrist_history[0][0]
            if dx < -0.15:
                self.current_gesture = "swipe_left"
                self.confidence = 1.0
            elif dx > 0.15:
                self.current_gesture = "swipe_right"
                self.confidence = 1.0

        return self.current_gesture, self.confidence, self.hand_landmarks

    def draw_landmarks(self, frame):
        """Draw hand landmarks on the frame."""
        if self.hand_landmarks is not None:
            self.mp_draw.draw_landmarks(
                frame, self.hand_landmarks, self.mp_hands.HAND_CONNECTIONS
            )

    def release(self):
        """Release resources."""
        self.hands.close()
