"""Gate a painted cover. python check.py <painted.jpg> <pass_dir> [--size 1800x1080] [--subject-max 1200x720] [--quiet 1620x972]
Exit 1 if any check fails. Pass_dir needs cls.png (written by paint.py)."""
import argparse, sys, numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument("jpg"); ap.add_argument("pass_dir")
ap.add_argument("--size", default="1800x1080"); ap.add_argument("--subject-max", default="1200x720"); ap.add_argument("--quiet", default="1620x972")
a = ap.parse_args(); P = lambda s: tuple(int(v) for v in s.split("x"))
im = Image.open(a.jpg); ok = True
def rep(name, good, msg):
    global ok; ok &= bool(good); print(("PASS " if good else "FAIL ") + name + ": " + msg)
rep("size", im.size == P(a.size), f"{im.size}")
hsv = np.asarray(im.convert("HSV"), np.float32); h = hsv[..., 0] / 255 * 360; s = hsv[..., 1] / 255; v = hsv[..., 2] / 255
pur = ((h >= 260) & (h <= 320) & (s > 0.25) & (v > 0.15)).mean() * 100
rep("purple", pur < 0.1, f"{pur:.4f}% of pixels hue 260-320")
rgb = np.asarray(im.convert("RGB"), np.float32); H, W = rgb.shape[:2]
corners = [rgb[20:120, 20:120], rgb[20:120, W - 120:W - 20], rgb[H - 120:H - 20, 20:120], rgb[H - 120:H - 20, W - 120:W - 20]]
sp = np.ptp(np.array([c.mean((0, 1)) for c in corners]), axis=0).max()
rep("flat background", sp < 3, f"corner means differ by {sp:.1f}/255")
cls = np.asarray(Image.open(a.pass_dir + "/cls.png")) // 36; ys, xs = np.nonzero(np.isin(cls, [1, 2, 4, 5, 6]))
mx, my = P(a.subject_max); qx, qy = P(a.quiet)
rep("subject in top-left", xs.max() < mx and ys.max() < my, f"x<={xs.max()} (max {mx}), y<={ys.max()} (max {my})")
fy, fx = np.nonzero(cls == 3)
allx = max(xs.max(), fx.max() if len(fx) else 0); ally = max(ys.max(), fy.max() if len(fy) else 0)
rep("quiet right/bottom", allx < qx and ally < qy, f"subject+floor reach x={allx} (<{qx}), y={ally} (<{qy})")
sys.exit(0 if ok else 1)
