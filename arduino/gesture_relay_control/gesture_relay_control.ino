/*
 * gesture_relay_control.ino
 * ─────────────────────────────────────────────────────────────
 * AI Hand Gesture Recognition — Arduino Relay Controller
 *
 * Reads newline-terminated serial commands from Python and
 * toggles relay channels to control appliances.
 *
 * Wiring:
 *   Pin 7  → Relay Module IN1 (Light)
 *   Pin 8  → Relay Module IN2 (Fan)
 *   5V     → Relay VCC
 *   GND    → Relay GND
 *
 * Serial: 9600 baud
 * ─────────────────────────────────────────────────────────────
 */

// ─── Pin Definitions ─────────────────────────────────────────
#define RELAY_LIGHT  7   // Relay channel 1 — Light
#define RELAY_FAN    8   // Relay channel 2 — Fan
#define LED_STATUS   13  // Built-in LED for status

// ─── State ───────────────────────────────────────────────────
String inputBuffer = "";
bool lightState = false;
bool fanState    = false;

void setup() {
  Serial.begin(9600);

  // Relay pins — HIGH = OFF on most relay modules (active-low)
  pinMode(RELAY_LIGHT, OUTPUT);
  pinMode(RELAY_FAN,   OUTPUT);
  pinMode(LED_STATUS,  OUTPUT);

  // Start with everything OFF
  digitalWrite(RELAY_LIGHT, HIGH);
  digitalWrite(RELAY_FAN,   HIGH);
  digitalWrite(LED_STATUS,  LOW);

  Serial.println("READY");
}

void loop() {
  // Read serial data
  while (Serial.available() > 0) {
    char c = Serial.read();

    if (c == '\n' || c == '\r') {
      inputBuffer.trim();
      if (inputBuffer.length() > 0) {
        processCommand(inputBuffer);
        inputBuffer = "";
      }
    } else {
      inputBuffer += c;
    }
  }
}

void processCommand(String cmd) {
  // Blink status LED on every command
  digitalWrite(LED_STATUS, HIGH);

  if (cmd == "LIGHT_ON") {
    digitalWrite(RELAY_LIGHT, LOW);  // Active-low relay
    lightState = true;
    Serial.println("ACK:LIGHT_ON");
  }
  else if (cmd == "LIGHT_OFF") {
    digitalWrite(RELAY_LIGHT, HIGH);
    lightState = false;
    Serial.println("ACK:LIGHT_OFF");
  }
  else if (cmd == "FAN_ON") {
    digitalWrite(RELAY_FAN, LOW);
    fanState = true;
    Serial.println("ACK:FAN_ON");
  }
  else if (cmd == "FAN_OFF") {
    digitalWrite(RELAY_FAN, HIGH);
    fanState = false;
    Serial.println("ACK:FAN_OFF");
  }
  else {
    Serial.print("ERR:UNKNOWN_CMD:");
    Serial.println(cmd);
  }

  delay(50);
  digitalWrite(LED_STATUS, LOW);
}
