# Bring-up and calibration

Do these in order. Use the Arduino IDE Serial Monitor (115200 baud, "Newline"), or any GRBL sender
such as Universal Gcode Sender. Have a hand near the power switch for the first moves.

## 1. Smoke test (belts off the pulleys)

1. Flash GRBL and load the settings ([firmware/README.md](../firmware/README.md)).
2. Connect 12 V, then USB. Send `$$` and check that `$100=80`, `$32=0` and `$1=255`.
3. Send `G91` (relative mode), then `G1 X10 F600`. The left motor should turn a little and stay
   locked afterwards. Repeat with `G1 Y10 F600` for the right motor.
4. No movement? Check the 12 V polarity, that the drivers sit the right way round, and the Vref.
   Buzzing without turning usually means a motor coil pair is swapped or the current is too low.

## 2. Direction

With the belts on and counterweights hanging, send `G91` then `G1 X20 F600`. The **left belt must
get longer**, which moves the gondola down and to the right. Do the same with Y for the right belt.
If one is backwards, set `$3` (`1` = flip X, `2` = flip Y, `3` = both) and test again.

## 3. Steps/mm

1. Put a tape mark on the belt level with a fixed reference on the frame.
2. `G91` then `G1 X200 F1000`. Measure how far the mark actually moved (`measured`).
3. New value: `$100 = 80 x 200 / measured`. Do the same for `$101`.
   GT2 belts with 20-tooth pulleys should come out within about 1% of 80.

## 4. Pen lift

`M3 S255` puts the pen down and `M5` lifts it. Adjust the servo horn or the holder so that "up"
clears the paper by 2 to 3 mm. If "down" presses too hard, try a lower value such as `M3 S200`
and record it as `pen.down_cmd` in `config/machine.yaml`. To get more travel, see the servo
section in the firmware README.

## 5. Geometry

1. Measure `motor_spacing_mm` between the points where the belts leave the two pulleys.
2. Choose a home point, normally centred (`x = spacing / 2`) and around 0.6 x spacing below the
   motor line. Mark it on the board with tape.
3. Set the drawing area box with a margin of at least 150 mm from the motor line and from the sides.
4. Copy `config/machine.example.yaml` to `config/machine.yaml` and fill in these values.

## 6. Test square

Park the pen tip on the home mark, then run:

```bash
pip install pyserial
python3 tools/test_pattern.py --spacing <spacing> --home <hx> <hy> --size 150 --port /dev/ttyACM0
```

This draws a 150 mm square with both diagonals, centred on home, and the pen returns to home.

| What you see | Likely cause | Fix |
|---|---|---|
| Square is too big or too small overall | steps/mm | Repeat step 3 |
| Top edge wider than the bottom (trapezoid) | `motor_spacing_mm` wrong | Too-wide top means the real spacing is larger than configured |
| Square drifts or skews | Home mark not where you said | Re-measure the home x/y |
| Diagonals bow outward | Pen tip offset from where the belts meet | Move the pen in the gondola. A software correction can come in step 2 |
| Steps lost (shape doesn't close) | Too fast or current too low | Lower `$110`/`$120` or raise Vref |
| Wobbly lines | Gondola swinging | Lower the acceleration, add weight to the gondola |

When the square closes cleanly and measures 150 mm ±1 mm, bring-up is finished and step 2 (the Pi
controller) can use `config/machine.yaml` as it is.

## Every session

The machine cannot sense where the pen is. Before every session, park the pen on the home mark
with the motors unpowered or loose. The controller sends `G92` to set the belt lengths. If you
power-cycle mid-drawing, re-home before continuing.
