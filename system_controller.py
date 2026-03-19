"""
system_controller.py — Computer System Control via gestures.

Controls volume, media playback, system lock, and application launch.
"""

import time
import subprocess
import platform
import config

try:
    import pyautogui
    pyautogui.FAILSAFE = False  # Disable corner failsafe for gesture control
except ImportError:
    pyautogui = None
    print("[SystemCtrl] WARNING: pyautogui not installed.")


class SystemController:
    """Executes system-level actions based on gestures."""

    def __init__(self):
        self._last_action_time = 0
        self._last_action = None
        self._os = platform.system()

    def execute(self, gesture):
        """
        Execute system action for the given gesture.
        Returns action description string or None.
        """
        if gesture not in config.SYSTEM_GESTURE_MAP:
            return None

        action = config.SYSTEM_GESTURE_MAP[gesture]

        # Cooldown
        now = time.time()
        if (action == self._last_action and
                now - self._last_action_time < config.COOLDOWN_SECONDS):
            return None

        self._last_action = action
        self._last_action_time = now

        # Dispatch
        handler = {
            "VOLUME_UP":    self._volume_up,
            "VOLUME_DOWN":  self._volume_down,
            "PLAY_PAUSE":   self._play_pause,
            "LOCK":         self._lock_system,
            "OPEN_CHROME":  self._open_chrome,
        }.get(action)

        if handler:
            return handler()
        return None

    # ─── Action handlers ──────────────────────────────────────────────

    def _volume_up(self):
        if pyautogui:
            pyautogui.hotkey("volumeup")
        desc = "🔊 Volume Up"
        print(f"[System] {desc}")
        return desc

    def _volume_down(self):
        if pyautogui:
            pyautogui.hotkey("volumedown")
        desc = "🔉 Volume Down"
        print(f"[System] {desc}")
        return desc

    def _play_pause(self):
        if pyautogui:
            pyautogui.hotkey("playpause")
        desc = "⏯️ Play/Pause"
        print(f"[System] {desc}")
        return desc

    def _lock_system(self):
        desc = "🔒 Lock System"
        print(f"[System] {desc}")
        if self._os == "Windows":
            import ctypes
            ctypes.windll.user32.LockWorkStation()
        elif self._os == "Linux":
            subprocess.Popen(["loginctl", "lock-session"])
        elif self._os == "Darwin":
            subprocess.Popen([
                "osascript", "-e",
                'tell application "System Events" to keystroke "q" '
                'using {command down, control down}'
            ])
        return desc

    def _open_chrome(self):
        desc = "🌐 Open Chrome"
        print(f"[System] {desc}")
        try:
            if self._os == "Windows":
                subprocess.Popen(["start", "chrome"], shell=True)
            elif self._os == "Linux":
                subprocess.Popen(["google-chrome"])
            elif self._os == "Darwin":
                subprocess.Popen(["open", "-a", "Google Chrome"])
        except FileNotFoundError:
            print("[System] Chrome not found on this system.")
        return desc
