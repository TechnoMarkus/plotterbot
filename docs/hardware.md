# Hardware and wiring

## Parts

| Part | Notes |
|---|---|
| Arduino Uno (R1/R3 compatible) | Runs GRBL |
| CNC Shield v3 | Use only the X and Y driver slots |
| 2x A4988 drivers | X = left motor, Y = right motor |
| 2x NEMA 17 steppers | Mounted at the top-left and top-right corners |
| 2x GT2 20-tooth pulleys + GT2 belt | Or spools with string; see steps/mm below |
| Counterweights | Hang on the free belt ends (~100-200 g each) |
| SG90 / MG90S servo | Pen lift |
| Gondola (pen holder) | Belts join here; pen tip should sit where the belt lines meet |
| 12 V supply, 2 A or more | Shield power input (12-35 V; A4988 max is 35 V) |
| Raspberry Pi Zero 2 W + USB OTG cable | Talks to the Uno over USB |

## Driver setup (A4988)

1. **Microstepping:** fit all three jumpers (MS1, MS2, MS3) under both X and Y driver slots = 1/16 step.
2. **Orientation:** the potentiometer on the A4988 faces away from the power terminal on most
   shields; the EN pin on the driver lines up with EN on the shield. Inserting a driver backwards
   destroys it. Never plug/unplug a driver or motor with 12 V on.
3. **Current limit (Vref):** `I_max = Vref / (8 x Rs)`.
   - Read the sense resistors next to the chip: `R100` = 0.1 Ω (most clones), `R050` = 0.05 Ω, `R200` = 0.2 Ω.
   - Aim for ~70% of the motor's rated phase current. Example: 1.5 A motor, Rs = 0.1 Ω
     -> I = 1.05 A -> Vref = 1.05 x 8 x 0.1 = **0.84 V**.
   - Measure between the pot wiper and GND with 12 V connected and USB connected, motors idle.
   - Fit heatsinks. If a motor misses steps under load, raise Vref in small steps; if drivers get
     too hot to touch, lower it.

## Wiring

| What | Shield connection |
|---|---|
| Left motor | X motor header |
| Right motor | Y motor header |
| Servo signal | **Z+ end-stop pin** (Arduino D11, spindle PWM in GRBL 1.1) |
| Servo +5 V / GND | 5 V and GND pins on the shield end-stop row |
| 12 V supply | Shield screw terminal (check polarity) |
| Pi | Uno USB port, via the Pi's micro-USB OTG data port |

Notes:
- If the servo jitters or the Uno resets when the pen moves, power the servo from a separate
  5 V regulator (common GND with the Uno).
- If a motor runs the wrong way, flip the direction in GRBL (`$3`) rather than rewiring.
  "Positive" must mean **belt gets longer** (gondola moves away from that motor).
- No limit switches are used. Homing is done by placing the gondola at a known point
  (see [calibration](calibration.md)).
- Leave the Z driver slot empty.

## Frame geometry

Measure and record in `config/machine.yaml`:
- `motor_spacing_mm`: horizontal distance between the two pulley contact points.
- Drawing area: keep the paper below the motors by at least ~25% of motor spacing, and away from
  the outer edges. Near the top line and the corners belt tension drops and accuracy suffers.
