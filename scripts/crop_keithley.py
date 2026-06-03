"""Locate the cyan Keithley 2182A VFD display in each photo and crop+upscale it.

The VFD is bright cyan (~ hue 90 in OpenCV's 0-179 scale) on a black panel, which
is very distinctive vs. the blue/purple scope screen and the grey room. We threshold
for bright cyan, find the dominant cluster in the lower half of the frame, and crop a
generous box around it.
"""
import sys
from pathlib import Path
import cv2
import numpy as np

SRC = Path("/tmp/tiempo_vida/Tiempo de vida que salió bien")
OUT = Path("/home/ieqr/Desktop/research/Daniel/crops/keithley")
OUT.mkdir(parents=True, exist_ok=True)

files = sorted(SRC.glob("*.jpg"))


def cyan_mask(hsv):
    # cyan: hue ~80-100, decent saturation, bright
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = ((h >= 78) & (h <= 105) & (s >= 60) & (v >= 110)).astype(np.uint8) * 255
    return m


for idx, f in enumerate(files):
    img = cv2.imread(str(f))
    H, W = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m = cyan_mask(hsv)
    # The scope's bright-blue screen also reads as cyan and sits in the upper-middle.
    # The Keithley VFD lives in the lower third. Zero out everything above 0.60*H.
    m[: int(0.60 * H), :] = 0
    # The VFD is a WIDE, SHORT horizontal strip of digits on a black panel; the scope
    # remnants are blobby. Close horizontally to merge digits into one strip.
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (81, 15))
    mc = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    cnts, _ = cv2.findContours(mc, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        print(f"{idx:02d} {f.name}: NO CYAN FOUND")
        continue
    # pick the WIDE strip: prefer large width and aspect ratio typical of a digit row
    best, best_score = None, -1
    for c in cnts:
        x, y, w, h = cv2.boundingRect(c)
        if w < 300 or h < 40 or w / h < 1.8:
            continue
        score = w * np.clip(cv2.contourArea(c) / (w * h), 0.05, 1.0)
        if score > best_score:
            best_score, best = score, (x, y, w, h)
    if best is None:
        print(f"{idx:02d} {f.name}: no wide strip")
        continue
    x, y, w, h = best
    # expand box to capture whole readout incl. minus sign and °C unit
    pad_x = int(0.30 * w)
    pad_y = int(1.1 * h)
    x0 = max(0, x - pad_x)
    y0 = max(0, y - pad_y)
    x1 = min(W, x + w + pad_x)
    y1 = min(H, y + h + pad_y)
    crop = img[y0:y1, x0:x1]
    # upscale to readable width
    scale = 1500 / crop.shape[1]
    crop = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(str(OUT / f"{idx:02d}.jpg"), crop)
    print(f"{idx:02d} {f.name}: box=({x0},{y0},{x1},{y1})")

print("done")
