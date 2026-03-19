# Hardware Connections Guide

## Overview

```
┌──────────┐      USB       ┌─────────────┐     Relay IN    ┌──────────────┐
│  Python  │ ──────────── → │ Arduino Uno │ ─────────────→ │ Relay Module │
│  (PC)    │    Serial      │             │                 │  (2-Channel) │
└──────────┘    9600 baud   └─────────────┘                 └──────────────┘
                                                                   │
                                                            ┌──────┴──────┐
                                                            │  Appliances │
                                                            │ (Light/Fan) │
                                                            └─────────────┘
```

---

## Arduino → Relay Module

| Arduino Pin | Relay Module Pin | Function     |
|-------------|-----------------|--------------|
| Pin 7       | IN1             | Light relay  |
| Pin 8       | IN2             | Fan relay    |
| 5V          | VCC             | Relay power  |
| GND         | GND             | Common ground|

> Most relay modules are **active-low**: setting the Arduino pin LOW turns the relay ON.

---

## Relay Module → Appliances

Each relay channel has 3 terminals:

| Terminal | Full Name       | Usage                      |
|----------|----------------|----------------------------|
| **COM**  | Common          | Connect to AC Live wire    |
| **NO**   | Normally Open   | Connect to appliance Live  |
| **NC**   | Normally Closed | Not used (leave empty)     |

### Wiring Diagram

```
AC Mains (220V/110V)
  ┌────── Live ──────┐
  │                  │
  │     ┌────────────┤
  │     │   Relay 1  │
  │     │  ┌───┐     │
  │     └──│COM│     │
  │        │ NO│──── Light ──── Neutral
  │        │ NC│
  │        └───┘
  │
  │     ┌────────────┤
  │     │   Relay 2  │
  │     │  ┌───┐     │
  │     └──│COM│     │
  │        │ NO│──── Fan ────── Neutral
  │        │ NC│
  │        └───┘
  │                  │
  └──── Neutral ─────┘
```

---

## ⚠️ Safety Precautions

> [!CAUTION]
> **MAINS VOLTAGE (110V/220V AC) IS LETHAL. Follow ALL precautions below.**

1. **NEVER** work with live mains wires. Always disconnect power before wiring.
2. **Use an optocoupler-isolated relay module** — the relay board should have optical isolation between the low-voltage (Arduino) side and the high-voltage (mains) side.
3. **Use a separate 5V power supply** for the relay coils if your Arduino USB cannot supply enough current (>200 mA per relay).
4. **Add a flyback diode** (1N4007) across each relay coil if not already built into the module.
5. **Enclose all mains wiring** in an insulated junction box. Never leave exposed wires.
6. **Use appropriately rated wire** (at least 1.5 mm² for household appliances).
7. **Add a fuse** (5A) on the live line before the relay for overcurrent protection.
8. **Test with low-voltage DC** (e.g., a 12V LED) before connecting mains appliances.
9. **Ground the enclosure** if using a metal junction box.
10. **Have a qualified electrician review your setup** before connecting to mains power.

---

## Bill of Materials

| # | Component              | Qty | Notes                          |
|---|------------------------|-----|--------------------------------|
| 1 | Arduino Uno R3         | 1   | Or compatible clone            |
| 2 | 2-Channel Relay Module | 1   | 5V, optocoupler-isolated       |
| 3 | USB-B Cable            | 1   | Arduino ↔ PC                   |
| 4 | Jumper Wires (M-F)     | 4   | Arduino → Relay                |
| 5 | AC Power Cord          | 1   | For mains connection           |
| 6 | Light Bulb + Socket    | 1   | Test appliance                 |
| 7 | DC Fan (or AC Fan)     | 1   | Test appliance                 |
| 8 | Junction Box           | 1   | Insulated enclosure for wiring |
| 9 | Fuse (5A)              | 1   | Overcurrent protection         |
