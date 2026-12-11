# plotterbot

A hanging (polargraph / V-plotter) drawing robot, with a web sketch interface and AI prompt-to-plot.

## Architecture

```
Browser ──HTTP──> Raspberry Pi (Python)            ──USB serial──> Arduino Uno + CNC Shield v3
                  - web UI (sketch / upload / AI)                  - GRBL with servo pen lift
                  - SVG -> paths (vpype)                           - X axis = left belt length (mm)
                  - polargraph kinematics (x,y -> belt lengths)    - Y axis = right belt length (mm)
                  - G-code streaming, job queue                    - M3 S<n> / M5 = pen down / up
```

GRBL is not told it is driving a hanging plotter. It moves two independent "axes" that are really
belt lengths. All geometry lives on the Pi, so changing the machine never needs a reflash.

## Status

| Step | What | State |
|---|---|---|
| 1 | Firmware, wiring, calibration | docs + PlatformIO project, untested on hardware |
| 2 | Pi controller (kinematics, streaming, CLI) | not started |
| 3 | Web sketch interface | not started |
| 4 | AI prompt pipeline | not started |

## Docs

- [Hardware and wiring](docs/hardware.md)
- [Flashing GRBL](firmware/README.md)
- [GRBL settings](firmware/grbl-settings.txt)
- [Calibration](docs/calibration.md)
- [Machine config](config/machine.example.yaml)
