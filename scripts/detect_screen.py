"""Detect the TDS2024 blue LCD screen, find its 4 corners, rectify it, and save
debug overlays so we can visually verify the geometry before extracting traces.

Run: uv run scripts/detect_screen.py 0 14 48
"""
import sys
from pathlib import Path
import cv2
import numpy as np

SRC = Path("/tmp/tiempo_vida/Tiempo de vida que salió bien")
OUT = Path("/home/ieqr/Desktop/research/Daniel/debug")
OUT.mkdir(parents=True, exist_ok=True)
files = sorted(SRC.glob("*.jpg"))


def order_corners(pts):
    pts = pts.reshape(-1, 2).astype(np.float32)
    s = pts.sum(1)
    d = np.diff(pts, axis=1).reshape(-1)
    return np.array([
        pts[np.argmin(s)],   # tl
        pts[np.argmin(d)],   # tr
        pts[np.argmax(s)],   # br
        pts[np.argmax(d)],   # bl
    ], dtype=np.float32)


def trace_mask(img):
    """Cream/yellow CH1 trace: bright, and NOT blue-dominant (R,G >= B)."""
    b, g, r = img[..., 0].astype(int), img[..., 1].astype(int), img[..., 2].astype(int)
    m = ((r > 130) & (g > 120) & (r >= b - 5) & (g >= b - 5) &
         ((r + g) - 2 * b > 30)).astype(np.uint8) * 255
    return m


def detect_screen(img):
    H, W = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    # the LCD is a VIVID blue/purple: hue ~ 105-140, fairly saturated & bright.
    # (background window blinds are also bluish but duller -> higher S/V cutoff.)
    mask = ((h >= 100) & (h <= 142) & (s >= 90) & (v >= 70)).astype(np.uint8) * 255
    mask[int(0.72 * H):, :] = 0
    # Strong close to bridge gaps where the cream trace / menu split the blue field.
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
    k2 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k2)
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None, mask
    # The TDS2024 LCD is ~4:3 -> aspect ~1.3. Window blinds form long strips (ar>2.5)
    # and get rejected by aspect. A plain blue panel can still sneak in by area, so we
    # PREFER candidates that contain the cream trace (real screens do; panels don't).
    tm = trace_mask(img)
    cand = []
    for c in cnts:
        a = cv2.contourArea(c)
        if a < 0.025 * H * W:
            continue
        x, y, w, hh = cv2.boundingRect(c)
        ar = w / hh
        if ar < 1.05 or ar > 1.9:
            continue
        comp = a / (w * hh)
        tcount = int((tm[y:y + hh, x:x + w] > 0).sum())
        cand.append((c, a * comp, tcount))
    if not cand:
        return None, mask
    with_trace = [t for t in cand if t[2] >= 40]
    pool = with_trace if with_trace else cand
    best = max(pool, key=lambda t: t[1])[0]
    c = best
    # Use the CONVEX HULL so internal concavities (where the cream trace / menu split
    # the blue field) don't corrupt the polygon approximation.
    hull = cv2.convexHull(c)
    peri = cv2.arcLength(hull, True)
    quad = None
    for eps in np.linspace(0.01, 0.10, 16):
        ap = cv2.approxPolyDP(hull, eps * peri, True)
        if len(ap) == 4 and cv2.isContourConvex(ap):
            quad = ap
            break
    if quad is not None:
        corners = order_corners(quad)
        # validate: 4 distinct corners (reject collapsed quads)
        d = [np.linalg.norm(corners[i] - corners[j])
             for i in range(4) for j in range(i + 1, 4)]
        if min(d) < 0.15 * max(d):
            quad = None
    if quad is None:
        rect = cv2.minAreaRect(c)
        quad = cv2.boxPoints(rect).reshape(-1, 1, 2)
    return order_corners(quad), mask


def main(idxs):
    for i in idxs:
        f = files[i]
        img = cv2.imread(str(f))
        corners, mask = detect_screen(img)
        ov = img.copy()
        if corners is not None:
            cv2.polylines(ov, [corners.astype(int)], True, (0, 0, 255), 8)
            for p in corners:
                cv2.circle(ov, tuple(p.astype(int)), 18, (0, 255, 0), -1)
            # rectify: screen aspect ~ 4:3 LCD (320x240) -> 800x600
            dst = np.array([[0, 0], [800, 0], [800, 600], [0, 600]], np.float32)
            M = cv2.getPerspectiveTransform(corners, dst)
            warp = cv2.warpPerspective(img, M, (800, 600))
            cv2.imwrite(str(OUT / f"warp_{i:02d}.png"), warp)
        ov = cv2.resize(ov, None, fx=0.33, fy=0.33)
        cv2.imwrite(str(OUT / f"ov_{i:02d}.jpg"), ov)
        print(f"{i:02d}: corners={'OK' if corners is not None else 'FAIL'}")


if __name__ == "__main__":
    idxs = [int(a) for a in sys.argv[1:]] or [0, 14, 48]
    main(idxs)
