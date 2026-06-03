"""Full pipeline: detect TDS2024 screen -> rectify -> calibrate px/div -> extract
the cream CH1 trace -> save (t_us, V) per image + a verification overlay.

Calibration: 250 us/div, 1.00 V/div. px/div found per-image by autocorrelation of
the graticule grid (sanity ~62.5 px in the 800x600 warp), fallback 62.5.

Run: uv run scripts/extract_trace.py            # all
     uv run scripts/extract_trace.py 0 14 48    # subset (also writes overlays)
"""
import sys, json
from pathlib import Path
import cv2
import numpy as np

from detect_screen import files, detect_screen, trace_mask  # noqa

ROOT = Path("/home/ieqr/Desktop/research/Daniel")
OUTD = ROOT / "data" / "traces"
OVD = ROOT / "debug" / "trace_ov"
OUTD.mkdir(parents=True, exist_ok=True)
OVD.mkdir(parents=True, exist_ok=True)

WARP_W, WARP_H = 800, 600
US_PER_DIV = 250.0
V_PER_DIV = 1.00
# graticule sub-window inside the 800x600 warp (exclude top/bottom bars, right menu,
# and the left ground-ref marker). Generous; trace lives here.
GX0, GX1 = 32, 560
GY0, GY1 = 56, 548


def grid_period(gray):
    """Median of x/y grid period (px per division) via Sobel-profile autocorrelation."""
    band = gray[GY0:GY1, GX0:GX1]
    out = []
    for axis, ksx, ksy in [("x", 1, 0), ("y", 0, 1)]:
        sob = np.abs(cv2.Sobel(band, cv2.CV_64F, ksx, ksy, ksize=3))
        prof = sob.mean(0 if axis == "x" else 1)
        prof = prof - prof.mean()
        ac = np.correlate(prof, prof, "full")[len(prof) - 1:]
        best, bestv = None, 0
        for L in range(45, 85):           # expect ~62.5
            if ac[L] > ac[L - 1] and ac[L] > ac[L + 1] and ac[L] > bestv:
                best, bestv = L, ac[L]
        out.append(best if best else 62.5)
    return out  # [px_per_div_x, px_per_div_y]


def warp_screen(img):
    corners, _ = detect_screen(img)
    if corners is None:
        return None
    dst = np.array([[0, 0], [WARP_W, 0], [WARP_W, WARP_H], [0, WARP_H]], np.float32)
    M = cv2.getPerspectiveTransform(corners, dst)
    return cv2.warpPerspective(img, M, (WARP_W, WARP_H))


def extract_one(idx, save_overlay=True):
    img = cv2.imread(str(files[idx]))
    warp = warp_screen(img)
    if warp is None:
        print(f"{idx:02d}: screen FAIL")
        return None
    gray = cv2.cvtColor(warp, cv2.COLOR_BGR2GRAY).astype(float)
    ppd_x, ppd_y = grid_period(gray)
    tm = trace_mask(warp)
    # "cream score" = how yellow/white-vs-blue a pixel is. Captures the dim decay tail
    # that the hard threshold misses.
    b, g, r = (warp[..., 0].astype(float), warp[..., 1].astype(float),
               warp[..., 2].astype(float))
    cream = np.clip((r + g) - 2 * b, 0, None)
    cream[:GY0, :] = 0; cream[GY1:, :] = 0
    cream[:, :GX0] = 0; cream[:, GX1:] = 0
    # restrict hard mask to graticule window
    sub = np.zeros_like(tm)
    sub[GY0:GY1, GX0:GX1] = tm[GY0:GY1, GX0:GX1]
    xs, ys = [], []
    prev_y = None
    for x in range(GX0, GX1):
        rows = np.where(sub[:, x] > 0)[0]
        if len(rows) > 0:
            y = float(rows.mean())               # strong trace: centroid of cream rows
        else:
            # dim tail: brightest cream pixel near the previous y (continuity)
            col = cream[:, x].copy()
            if prev_y is not None:
                win = np.zeros_like(col)
                lo, hi = int(prev_y - 45), int(prev_y + 45)
                win[max(GY0, lo):min(GY1, hi)] = 1
                col = col * win
            if col.max() < 18:                   # nothing cream-ish here
                continue
            y = float(np.argmax(col))
        xs.append(x); ys.append(y); prev_y = y
    if len(xs) < 30:
        print(f"{idx:02d}: too few trace cols ({len(xs)})")
        return None
    xs = np.array(xs, float)
    ys = np.array(ys, float)
    # light smoothing
    if len(ys) >= 7:
        k = np.ones(5) / 5
        ys = np.convolve(ys, k, "same")
    # calibrate. x->time (us): scale by us/px. y->volts: up is higher V.
    us_per_px = US_PER_DIV / ppd_x
    v_per_px = V_PER_DIV / ppd_y
    t_us = (xs - xs.min()) * us_per_px
    volts = (ys.max() - ys) * v_per_px        # baseline at bottom -> 0, plateau positive
    # save data
    np.savez(OUTD / f"{idx:02d}.npz", t_us=t_us, volts=volts,
             ppd_x=ppd_x, ppd_y=ppd_y, us_per_px=us_per_px, v_per_px=v_per_px,
             xs=xs, ys=ys)
    if save_overlay:
        ov = warp.copy()
        cv2.rectangle(ov, (GX0, GY0), (GX1, GY1), (0, 255, 0), 1)
        for x, y in zip(xs.astype(int), ys.astype(int)):
            cv2.circle(ov, (x, y), 1, (0, 0, 255), -1)
        cv2.putText(ov, f"ppd=({ppd_x:.0f},{ppd_y:.0f}) {us_per_px:.2f}us/px",
                    (40, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        cv2.imwrite(str(OVD / f"{idx:02d}.png"), ov)
    print(f"{idx:02d}: cols={len(xs)} ppd=({ppd_x:.0f},{ppd_y:.0f}) "
          f"us/px={us_per_px:.2f} Vspan={volts.max():.2f}")
    return True


if __name__ == "__main__":
    idxs = [int(a) for a in sys.argv[1:]]
    ov = True
    if not idxs:
        idxs = list(range(len(files)))
        ov = True
    for i in idxs:
        extract_one(i, save_overlay=ov)
