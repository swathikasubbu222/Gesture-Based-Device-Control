"""
iot_controller.py — IoT Home Automation via Arduino + Relay Module.

Sends serial commands to Arduino to control appliances.
"""

import time
import serial
import config


class IoTController:
    """Controls appliances through Arduino relay module via serial."""

    def __init__(self, enabled=True):
        self.enabled = enabled
        self.serial_conn = None
        self._last_action_time = 0
        self._last_command = None

        if self.enabled:
            try:
                self.serial_conn = serial.Serial(
                    port=config.SERIAL_PORT,
                    baudrate=config.SERIAL_BAUD,
                    timeout=config.SERIAL_TIMEOUT,
                )
                time.sleep(2)  # Wait for Arduino reset
                print(f"[IoT] Connected to Arduino on {config.SERIAL_PORT}")
            except serial.SerialException as e:
                print(f"[IoT] WARNING: Could not connect to Arduino: {e}")
                print("[IoT] Running in simulation mode (no serial).")
                self.serial_conn = None

    def execute(self, gesture):
        """
        Execute IoT action for the given gesture.
        Returns action description string or None.
        """
        if gesture not in config.IOT_GESTURE_MAP:
            return None

        command = config.IOT_GESTURE_MAP[gesture]

        # Cooldown: don't repeat the same command too fast
        now = time.time()
        if (command == self._last_command and
                now - self._last_action_time < config.COOLDOWN_SECONDS):
            return None

        self._last_command = command
        self._last_action_time = now

        # Send to Arduino
        self._send_command(command)

        action_desc = {
            "LIGHT_ON":  "💡 Light ON",
            "LIGHT_OFF": "💡 Light OFF",
            "FAN_ON":    "🌀 Fan ON",
            "FAN_OFF":   "🌀 Fan OFF",
        }
        desc = action_desc.get(command, command)
        print(f"[IoT] {desc}")
        return desc

    def _send_command(self, command):
        """Send a newline-terminated command to Arduino."""
        if self.serial_conn and self.serial_conn.is_open:
            try:
                self.serial_conn.write(f"{command}\n".encode("utf-8"))
                self.serial_conn.flush()
            except serial.SerialException as e:
                print(f"[IoT] Serial write error: {e}")
        else:
            print(f"[IoT] (SIM) Would send: {command}")

    def release(self):
        """Close serial connection."""
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.close()
            print("[IoT] Serial connection closed.")
