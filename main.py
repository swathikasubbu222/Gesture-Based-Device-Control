"""
main.py — Entry point for AI Hand Gesture Recognition System.

Captures webcam, detects gestures via MobileNet + LSTM, manages modes,
and routes actions to IoT / System / Mouse controllers.

Usage:
    python main.py
    python main.py --no-arduino   (skip serial connection)
"""

import sys
import time
import cv2
import config
from gesture_recognizer import GestureRecognizer
from mode_manager import ModeManager
from iot_controller import IoTController
from system_controller import SystemController
from virtual_mouse import VirtualMouse


def draw_hud(frame, mode, gesture, confidence, action, fps, switch_progress):
    """Draw heads-up display on the frame."""
    h, w, _ = frame.shape

    # ─── Semi-transparent top bar ─────────────────────────────────────
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 110), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

    # ─── Mode badge ───────────────────────────────────────────────────
    mode_colors = {"IOT": (0, 200, 100), "SYSTEM": (255, 150, 0), "MOUSE": (0, 150, 255)}
    mode_color = mode_colors.get(mode, (255, 255, 255))
    cv2.putText(frame, f"MODE: {mode}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, mode_color, 2)

    # ─── Gesture & confidence ─────────────────────────────────────────
    cv2.putText(frame, f"Gesture: {gesture}", (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(frame, f"Conf: {confidence:.0%}", (10, 90),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

    # ─── FPS ──────────────────────────────────────────────────────────
    cv2.putText(frame, f"FPS: {fps:.0f}", (w - 120, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 255, 100), 2)

    # ─── Action feedback ──────────────────────────────────────────────
    if action:
        cv2.putText(frame, action, (10, h - 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)

    # ─── Mode switch progress bar ─────────────────────────────────────
    if switch_progress > 0:
        bar_w = int((w - 40) * switch_progress)
        cv2.rectangle(frame, (20, h - 15), (20 + bar_w, h - 5), (0, 200, 255), -1)
        cv2.rectangle(frame, (20, h - 15), (w - 20, h - 5), (100, 100, 100), 1)
        cv2.putText(frame, "Switching mode...", (w // 2 - 80, h - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)


def main():
    use_arduino = "--no-arduino" not in sys.argv

    print("=" * 60)
    print("  AI HAND GESTURE RECOGNITION SYSTEM")
    print("=" * 60)
    print(f"  Arduino: {'Enabled' if use_arduino else 'Disabled'}")
    print("  Press 'q' to quit.")
    print("=" * 60)

    # ─── Initialise components ────────────────────────────────────────
    recognizer = GestureRecognizer()
    mode_mgr = ModeManager()
    iot = IoTController(enabled=use_arduino)
    sys_ctrl = SystemController()
    mouse = VirtualMouse()

    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)

    prev_time = time.time()
    last_action = None
    action_display_until = 0

    print("[MAIN] System ready. Starting webcam loop...")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)

        # ─── Gesture recognition ─────────────────────────────────────
        gesture, confidence, landmarks = recognizer.process_frame(frame)
        recognizer.draw_landmarks(frame)

        # ─── Mode switching check ────────────────────────────────────
        switched = mode_mgr.update(gesture, confidence)
        action = None

        if switched:
            action = f"🔄 Mode → {mode_mgr.current_mode}"
        elif not mode_mgr.is_switching and gesture != "no_gesture":
            # Route to active module
            mode = mode_mgr.current_mode

            if mode == "IOT":
                action = iot.execute(gesture)
            elif mode == "SYSTEM":
                action = sys_ctrl.execute(gesture)
            elif mode == "MOUSE":
                action = mouse.execute(gesture, landmarks, frame.shape)

        # Track action display time
        if action:
            last_action = action
            action_display_until = time.time() + 2.0

        display_action = last_action if time.time() < action_display_until else None

        # ─── FPS ─────────────────────────────────────────────────────
        now = time.time()
        fps = 1.0 / (now - prev_time + 1e-6)
        prev_time = now

        # ─── HUD ─────────────────────────────────────────────────────
        draw_hud(frame, mode_mgr.current_mode, gesture, confidence,
                 display_action, fps, mode_mgr.switch_progress)

        cv2.imshow("Gesture Recognition System", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    # ─── Cleanup ──────────────────────────────────────────────────────
    cap.release()
    cv2.destroyAllWindows()
    recognizer.release()
    iot.release()
    print("[MAIN] System shut down.")


if __name__ == "__main__":
    main()
