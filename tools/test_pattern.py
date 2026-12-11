#!/usr/bin/env python3
"""Bring-up test for plotterbot: draws a square (and its diagonals) using hanging-plotter maths.

Stdlib only for G-code generation. Streaming to the Arduino needs pyserial (`pip install pyserial`).

Before running: park the pen at the home mark, power the motors, and make sure GRBL is idle.

  python3 tools/test_pattern.py --spacing 1000 --home 500 600 --size 150 -o square.gcode
  python3 tools/test_pattern.py --spacing 1000 --home 500 600 --size 150 --port /dev/ttyACM0
"""
import argparse
import math
import sys
import time


def belts(x, y, spacing):
    """Cartesian point (origin at left pulley, y down) -> (left, right) belt lengths in mm."""
    return math.hypot(x, y), math.hypot(spacing - x, y)


def line(p0, p1, step):
    """Points along a straight line, every `step` mm, excluding p0, including p1."""
    n = max(1, math.ceil(math.dist(p0, p1) / step))
    return [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(1, n + 1)]


def generate(spacing, home, size, step, draw_f, travel_f, pen_down, pen_up, settle_ms):
    hx, hy = home
    h = size / 2
    corners = [(hx - h, hy - h), (hx + h, hy - h), (hx + h, hy + h), (hx - h, hy + h)]
    out = ["G21", "G90", pen_up, f"G4 P{settle_ms / 1000:.2f}"]
    l, r = belts(hx, hy, spacing)
    out.append(f"G92 X{l:.3f} Y{r:.3f}")  # tell GRBL where the pen is now

    def move_to(pt, feed):
        l, r = belts(*pt, spacing)
        out.append(f"G1 X{l:.3f} Y{r:.3f} F{feed}")

    def stroke(path):
        move_to(path[0], travel_f)
        out.extend([pen_down, f"G4 P{settle_ms / 1000:.2f}"])
        for a, b in zip(path, path[1:]):
            for pt in line(a, b, step):
                move_to(pt, draw_f)
        out.extend([pen_up, f"G4 P{settle_ms / 1000:.2f}"])

    stroke(corners + [corners[0]])
    stroke([corners[0], corners[2]])
    stroke([corners[1], corners[3]])
    move_to(home, travel_f)
    return out


def stream(lines, port, baud):
    import serial  # pyserial

    with serial.Serial(port, baud, timeout=2) as s:
        s.write(b"\r\n\r\n")
        time.sleep(2)  # Uno resets on connect
        s.reset_input_buffer()
        for i, ln in enumerate(lines, 1):
            s.write((ln + "\n").encode())
            while True:
                resp = s.readline().decode(errors="replace").strip()
                if resp == "ok":
                    break
                if resp.startswith(("error", "ALARM")):
                    sys.exit(f"line {i} '{ln}': {resp}")
            print(f"\r{i}/{len(lines)}", end="", flush=True)
    print("\ndone")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spacing", type=float, required=True, help="motor spacing mm")
    ap.add_argument("--home", type=float, nargs=2, required=True, metavar=("X", "Y"), help="home point mm")
    ap.add_argument("--size", type=float, default=100, help="square side mm")
    ap.add_argument("--step", type=float, default=1.0, help="segment length mm")
    ap.add_argument("--draw-feed", type=int, default=2000)
    ap.add_argument("--travel-feed", type=int, default=3000)
    ap.add_argument("--pen-down", default="M3 S255")
    ap.add_argument("--pen-up", default="M5")
    ap.add_argument("--settle-ms", type=int, default=250)
    ap.add_argument("-o", "--output", help="write G-code to this file")
    ap.add_argument("--port", help="stream directly to GRBL on this serial port")
    ap.add_argument("--baud", type=int, default=115200)
    a = ap.parse_args()

    g = generate(a.spacing, a.home, a.size, a.step, a.draw_feed, a.travel_feed,
                 a.pen_down, a.pen_up, a.settle_ms)
    if a.output:
        with open(a.output, "w") as f:
            f.write("\n".join(g) + "\n")
        print(f"wrote {len(g)} lines to {a.output}")
    if a.port:
        stream(g, a.port, a.baud)
    if not (a.output or a.port):
        print("\n".join(g))


if __name__ == "__main__":
    main()
