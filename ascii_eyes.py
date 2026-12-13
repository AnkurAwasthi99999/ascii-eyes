"""
ascii_eyes.py - play a video as ASCII art in your terminal.

Install:   pip install opencv-python numpy
Run:       python ascii_eyes.py                (plays eyes.mp4 in same folder)
           python ascii_eyes.py other.mp4 --invert

The picture auto-fits your terminal size and auto-crops black bars.
For the best result: maximize the terminal panel (or use a full-screen
PowerShell / Windows Terminal window) and zoom the font OUT (Ctrl + minus).
"""
import argparse
import os
import shutil
import sys
import time

import cv2
import numpy as np

RAMP = np.array(list(" .:-=+*#%@"))  # dark -> bright


def find_box(path, samples=30, thresh=25):
    """Bounding box of the non-black area (removes black bars)."""
    cap = cv2.VideoCapture(path)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    best = None
    for i in np.linspace(0, n - 1, min(samples, n)).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, f = cap.read()
        if not ok:
            continue
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        best = g if best is None else np.maximum(best, g)
    cap.release()
    if best is None:
        return None
    ys, xs = np.where(best > thresh)
    if len(xs) == 0:
        return None
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def load_frames(path, max_cols, max_rows):
    box = find_box(path)
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        sys.exit(f"Could not open video: {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30

    frames = []
    cols = rows = None
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if box:
            x0, y0, x1, y1 = box
            f = f[y0:y1, x0:x1]
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if cols is None:
            h, w = g.shape
            cols = max_cols
            rows = int(cols * h / w * 0.5)  # chars are ~2x taller than wide
            if rows > max_rows:  # too tall -> fit by height instead
                rows = max_rows
                cols = max(1, int(rows * 2 * w / h))
        small = cv2.resize(g, (cols, rows), interpolation=cv2.INTER_AREA)
        frames.append(small.astype(np.float32))
    cap.release()
    if not frames:
        sys.exit("No frames were read from the video.")
    return frames, fps


def to_ascii(frames, invert=False):
    stack = np.stack(frames)
    lo, hi = np.percentile(stack, 2), np.percentile(stack, 98)
    hi = max(hi, lo + 1)
    out = []
    for fr in frames:
        norm = np.clip((fr - lo) / (hi - lo), 0, 1)
        if invert:
            norm = 1 - norm
        idx = (norm * (len(RAMP) - 1)).astype(int)
        out.append("\n".join("".join(r) for r in RAMP[idx]))
    return out


def play(ascii_frames, fps, loop=True):
    os.system("")  # enables ANSI escape codes on Windows terminals
    delay = 1.0 / fps
    sys.stdout.write("\033[2J\033[?25l")
    try:
        while True:
            for text in ascii_frames:
                t0 = time.time()
                sys.stdout.write("\033[H" + text)
                sys.stdout.flush()
                time.sleep(max(0, delay - (time.time() - t0)))
            if not loop:
                break
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[?25h\033[0m\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video", nargs="?", default="eyes.mp4")
    p.add_argument("--cols", type=int, default=0, help="force width in chars")
    p.add_argument("--invert", action="store_true")
    p.add_argument("--once", action="store_true")
    a = p.parse_args()

    size = shutil.get_terminal_size((100, 30))
    max_cols = a.cols or size.columns - 1
    max_rows = size.lines - 2

    print(f"Terminal fit: {max_cols} x {max_rows}. Loading...")
    frames, fps = load_frames(a.video, max_cols, max_rows)
    play(to_ascii(frames, a.invert), fps, loop=not a.once)


if __name__ == "__main__":
    main()