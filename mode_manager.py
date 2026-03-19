"""
mode_manager.py — Manages IOT / SYSTEM / MOUSE operating modes.

Mode switching: Hold 'open_palm' gesture for MODE_SWITCH_HOLD_SEC seconds
to cycle to the next mode.
"""

import time
import config


class ModeManager:
    """Handles mode cycling and mode-switch detection."""

    def __init__(self):
        self.modes = config.MODES
        self.current_index = 0
        self._palm_start_time = None
        self._switching = False
        self._last_switch_time = 0

    @property
    def current_mode(self):
        return self.modes[self.current_index]

    def update(self, gesture, confidence):
        """
        Call every frame with the detected gesture.
        Returns True if a mode switch just happened.
        """
        now = time.time()

        # Prevent rapid double-switching — cooldown of 2 s after a switch
        if now - self._last_switch_time < 2.0:
            self._palm_start_time = None
            self._switching = False
            return False

        if gesture == "open_palm" and confidence >= config.CONFIDENCE_THRESHOLD:
            if self._palm_start_time is None:
                self._palm_start_time = now
                self._switching = True

            held_duration = now - self._palm_start_time
            if held_duration >= config.MODE_SWITCH_HOLD_SEC:
                # Cycle to next mode
                self.current_index = (self.current_index + 1) % len(self.modes)
                self._palm_start_time = None
                self._switching = False
                self._last_switch_time = now
                print(f"[MODE] Switched to: {self.current_mode}")
                return True
        else:
            self._palm_start_time = None
            self._switching = False

        return False

    @property
    def is_switching(self):
        """True while the user is holding open palm (switch in progress)."""
        return self._switching

    @property
    def switch_progress(self):
        """Returns 0.0–1.0 progress toward mode switch, or 0 if not switching."""
        if self._palm_start_time is None:
            return 0.0
        elapsed = time.time() - self._palm_start_time
        return min(1.0, elapsed / config.MODE_SWITCH_HOLD_SEC)
