"""
virtual_mouse.py — Virtual Mouse control using hand landmarks.

Uses MediaPipe landmark positions for cursor movement, pinch for clicks,
and swipe gestures for scrolling. Applies exponential smoothing for
smooth, low-latency cursor control.
"""

import time
import math
import pyautogui
import config

pyautogui.FAILSAFE = False
SCREEN_W, SCREEN_H = pyautogui.size()


class VirtualMouse:
    """Hand-landmark-driven virtual mouse."""

    def __init__(self):
        self._prev_x = SCREEN_W // 2
        self._prev_y = SCREEN_H // 2
        self._last_click_time = 0
        self._last_scroll_time = 0
        self._click_cooldown = 0.5   # seconds between clicks
        self._scroll_cooldown = 0.3  # seconds between scrolls

    # ─── Landmark helpers ─────────────────────────────────────────────

    @staticmethod
    def _landmark_px(landmark, frame_w, frame_h):
        """Convert normalised landmark to pixel coordinates."""
        return int(landmark.x * frame_w), int(landmark.y * frame_h)

    @staticmethod
    def _distance(p1, p2):
        """Euclidean distance between two (x, y) tuples."""
        return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

    # ─── Core ─────────────────────────────────────────────────────────

    def execute(self, gesture, hand_landmarks, frame_shape):
        """
        Process hand landmarks for mouse control.
        Returns action description or None.
        """
        if hand_landmarks is None:
            return None

        h, w, _ = frame_shape

        # Key landmarks
        index_tip = self._landmark_px(hand_landmarks.landmark[8], w, h)
        thumb_tip = self._landmark_px(hand_landmarks.landmark[4], w, h)
        middle_tip = self._landmark_px(hand_landmarks.landmark[12], w, h)

        # ─── Cursor movement (index finger) ──────────────────────────
        # Define a smaller active area (margin) in the center of the camera frame
        # This maps a small hand movement to the full screen, making edges reachable!
        margin_x = 100
        margin_y = 100
        active_w = max(1, w - 2 * margin_x)
        active_h = max(1, h - 2 * margin_y)

        # Clamp raw camera coordinates into the active box
        x_clamped = max(margin_x, min(w - margin_x, index_tip[0]))
        y_clamped = max(margin_y, min(h - margin_y, index_tip[1]))

        # Map active box to full screen
        raw_x = int((x_clamped - margin_x) / active_w * SCREEN_W)
        raw_y = int((y_clamped - margin_y) / active_h * SCREEN_H)

        # Exponential smoothing
        smooth_x = int(self._prev_x + config.MOUSE_SMOOTHING * (raw_x - self._prev_x))
        smooth_y = int(self._prev_y + config.MOUSE_SMOOTHING * (raw_y - self._prev_y))

        # Clamp to screen bounds
        smooth_x = max(0, min(SCREEN_W - 1, smooth_x))
        smooth_y = max(0, min(SCREEN_H - 1, smooth_y))

        pyautogui.moveTo(smooth_x, smooth_y, _pause=False)
        self._prev_x = smooth_x
        self._prev_y = smooth_y

        now = time.time()

        # ─── Clicks & Scrolls (LSTM-Driven) ──────────────────────────
        if gesture == "pinch" and now - self._last_click_time > self._click_cooldown:
            pyautogui.click(_pause=False)
            self._last_click_time = now
            desc = "🖱️ Left Click"
            print(f"[Mouse] {desc}")
            return desc

        elif gesture == "two_finger_pinch" and now - self._last_click_time > self._click_cooldown:
            pyautogui.rightClick(_pause=False)
            self._last_click_time = now
            desc = "🖱️ Right Click"
            print(f"[Mouse] {desc}")
            return desc

        elif gesture == "thumb_up" and now - self._last_scroll_time > self._scroll_cooldown:
            pyautogui.scroll(config.SCROLL_SPEED * 15, _pause=False)
            self._last_scroll_time = now
            desc = "⬆️ Scroll Up"
            print(f"[Mouse] {desc}")
            return desc

        elif gesture == "thumb_down" and now - self._last_scroll_time > self._scroll_cooldown:
            pyautogui.scroll(-config.SCROLL_SPEED * 15, _pause=False)
            self._last_scroll_time = now
            desc = "⬇️ Scroll Down"
            print(f"[Mouse] {desc}")
            return desc

        return None
