# Flashing GRBL (servo pen-lift build)

Firmware: [vankesteren/grbl-servo](https://github.com/vankesteren/grbl-servo), a fork of
[gnea/grbl](https://github.com/gnea/grbl) **1.1h** (the last GRBL release for the Uno). The only
change from stock GRBL is in `spindle_control.c` / `cpu_map.h`: the spindle PWM on D11 runs at
~61 Hz with servo-length pulses, so `M3 S<n>` positions a servo and `M5` returns it to "up".

Checked 2026-12-11: last commit 2021-12-29 (GRBL itself has not changed since 2019).

## Option A: VS Code + PlatformIO (recommended)

`firmware/platformio.ini` builds the fork as a plain AVR project (no Arduino framework).

```bash
cd plotterbot/firmware
git clone https://github.com/vankesteren/grbl-servo   # tested against commit 478583c
```

(`firmware/grbl-servo/` is git-ignored, so it stays out of this repo.)

1. In VS Code, open the **`firmware/`** folder as the PlatformIO project (File > Open Folder).
2. PlatformIO: Build, then Upload (env `uno`).
3. PlatformIO: Serial Monitor (115200). You should see `Grbl 1.1h ['$' for help]`.

To change the servo range, edit `firmware/grbl-servo/grbl/spindle_control.c` (see below). If you
want that edit version-controlled, fork grbl-servo and clone your fork instead.

## Option B: Arduino IDE (desktop PC)

1. Download the fork as a ZIP (Code > Download ZIP) and unzip it.
2. Arduino IDE > Sketch > Include Library > Add .ZIP Library... and pick the **`grbl` folder**
   inside the unzipped fork (not the top-level folder). Zip just that folder first if the IDE
   insists on a ZIP.
3. File > Examples > grbl > **grblUpload**.
4. Board: Arduino Uno. Port: the Uno's port. Click Upload.
5. Open Serial Monitor at **115200 baud**, line ending "Newline". You should see `Grbl 1.1h ['$' for help]`.

## Option C: from the Pi (no desktop needed)

```bash
sudo apt install arduino-cli   # or install from arduino.github.io/arduino-cli
arduino-cli core install arduino:avr
git clone --depth 1 https://github.com/vankesteren/grbl-servo ~/grbl-servo
mkdir -p ~/Arduino/libraries && cp -r ~/grbl-servo/grbl ~/Arduino/libraries/
arduino-cli compile -b arduino:avr:uno ~/Arduino/libraries/grbl/examples/grblUpload
arduino-cli upload  -b arduino:avr:uno -p /dev/ttyACM0 ~/Arduino/libraries/grbl/examples/grblUpload
```

(Clone Unos with a CH340 chip appear as `/dev/ttyUSB0` instead of `/dev/ttyACM0`.)

## After flashing

1. Send `$RST=$` to reset settings to defaults.
2. Paste the lines from [grbl-settings.txt](grbl-settings.txt) one at a time (wait for `ok`).
3. Check with `$$`.

## Servo range

Pulse width is set at compile time in `grbl/spindle_control.c`:

```c
#define RC_SERVO_SHORT 7    // ~0.5 ms  -> M5 / S0   (pen up)
#define RC_SERVO_LONG  17   // ~1.1 ms  -> S255      (pen down)
// #define RC_SERVO_INVERT 1  // uncomment to swap directions
```

Each unit is 64 µs, so the default travel is about 45° on an SG90. That is usually enough for a pen
lift. If you need more, raise `RC_SERVO_LONG` (31 ≈ 2 ms ≈ 180°) and reflash. To fine-tune without
reflashing, use intermediate values, e.g. `M3 S180`. The Pi controller's `pen_down_s` / `pen_up_s`
config values pick these.

Servo control only works with laser mode off (`$32=0`, set in grbl-settings.txt).
