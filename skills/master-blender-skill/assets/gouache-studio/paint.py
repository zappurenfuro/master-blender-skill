"""Palette-locked gouache painter.
  python paint.py <pass_dir> [--wire left|right|top|bottom|none] [--seed N] [--palette palette.json] [--out painted.jpg]
<pass_dir> holds shade.png (lit clay), id.png (flat class colours), wire.png (RGBA, optional) from render_passes.py.
Blur and noise fields run on the GPU (torch CUDA); stroke drawing is cv2 on the CPU."""
import argparse, json, math
from pathlib import Path
import numpy as np, cv2, torch
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("pass_dir"); ap.add_argument("--wire", default="none", choices=["left", "right", "top", "bottom", "none"])
ap.add_argument("--seed", type=int, default=7); ap.add_argument("--palette", default=str(Path(__file__).with_name("palette.json")))
ap.add_argument("--out"); a = ap.parse_args()
D = Path(a.pass_dir); out_path = Path(a.out) if a.out else D / "painted.jpg"
dev = "cuda" if torch.cuda.is_available() else "cpu"
print("device:", dev)
rng = np.random.default_rng(a.seed)
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
P = json.load(open(a.palette))
BG, WIRE, UNBUILT = hx(P["bg"]), hx(P["wire"]), [hx(c) for c in P["unbuilt"]]
RAMPS = {int(k): [hx(c) for c in v] for k, v in P["ramps"].items()}
Q = {int(k): v for k, v in P["quantiles"].items()}

shade = np.asarray(Image.open(D / "shade.png").convert("RGB"), dtype=np.float32) / 255
H, W = shade.shape[:2]; S = W / 1800.0  # stroke sizes are tuned for 1800 px wide


def T(x): return torch.from_numpy(np.ascontiguousarray(x)).float().to(dev)
def blur(x, s):
    t = T(x)[None, None]; k = int(s * 3) * 2 + 1
    g = torch.exp(-(torch.arange(k, device=dev) - k // 2).float() ** 2 / (2 * s * s)); g /= g.sum()
    t = torch.nn.functional.conv2d(torch.nn.functional.pad(t, (k // 2, k // 2, 0, 0), mode="reflect"), g.view(1, 1, 1, k))
    t = torch.nn.functional.conv2d(torch.nn.functional.pad(t, (0, 0, k // 2, k // 2), mode="reflect"), g.view(1, 1, k, 1))
    return t[0, 0].cpu().numpy()
def noise(s, seed): return blur(np.random.default_rng(seed).standard_normal((H, W)).astype(np.float32), s * S)


L = blur(shade.mean(-1), 2.0 * S)
idimg = np.asarray(Image.open(D / "id.png").convert("RGB"), dtype=np.float32) / 255
cols = np.array([(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (0, 1, 1), (1, 0, 1)], np.float32)
cls = np.argmin(((idimg[:, :, None, :] - cols[None, None]) ** 2).sum(-1), -1).astype(np.uint8)
wp = D / "wire.png"
wal = np.asarray(Image.open(wp).convert("RGBA"))[..., 3].astype(np.float32) / 255 if wp.exists() else np.zeros((H, W), np.float32)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
cls = cv2.remap(cls, xx + noise(5, 1) * 22 * S, yy + noise(5, 2) * 22 * S, cv2.INTER_NEAREST)  # uneven edges
subject = np.isin(cls, [1, 2, 4, 5, 6])
ys, xs = np.nonzero(subject)
cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2

nz = noise(18, 3) * 90 * S
side = {"left": ((xx - cx) + 0.3 * (yy - cy), -10), "right": (-(xx - cx) + 0.2 * (yy - cy), -20),
        "top": ((yy - cy) + 0.25 * (xx - cx), 10), "bottom": (-(yy - cy) + 0.25 * (xx - cx), 10), "none": (np.ones((H, W)), -1e9)}[a.wire]
unbuilt = (side[0] + nz) < side[1] * S

def qmap(c):
    m = cls == c
    return np.digitize(L, np.quantile(L[m] if m.any() else L.ravel(), Q[c]))
QM = {c: qmap(c) for c in RAMPS}
gy, gx = np.gradient(blur(L, 3.0 * S))


def stroke_layer(c, ramp, qm, mask, n_scale=1.0):
    ramp = np.array(ramp, np.uint8); img = ramp[np.clip(qm, 0, len(ramp) - 1)].copy()
    area = int(mask.sum())
    if area == 0: return img
    py, px = np.nonzero(mask)
    passes = [(70, 130, 16, 0.55), (36, 66, 8, 0.7), (16, 30, 4, 0.9)] if c != 0 else [(90, 190, 34, 0.5)]
    for lo, hi, t, cover in passes:
        lo, hi, t = lo * S, hi * S, t * S
        for i in rng.integers(0, area, int(area * cover / (0.5 * (lo + hi) * t * 0.7) * n_scale)):
            x, y = int(px[i]), int(py[i]); ln = rng.uniform(lo, hi)
            if c == 0: th = rng.normal(-0.5, 0.18)                           # background: big diagonal swipes
            elif c == 3: th = rng.normal(0.0, 0.12)                          # floor: along the floor
            else: th = math.atan2(gx[y, x], -gy[y, x]) + rng.normal(0, 0.3)  # form: across the gradient
            dx, dy = math.cos(th) * ln / 2, math.sin(th) * ln / 2
            k = int(qm[y, x]) + (rng.choice([-1, 1]) if rng.random() < 0.14 else 0)
            col = tuple(int(v) for v in ramp[int(np.clip(k, 0, len(ramp) - 1))])
            if c == 0:
                f = 1 + rng.uniform(-0.04, 0.04); col = tuple(int(np.clip(v * f, 0, 255)) for v in col)
            tt = max(2, int(t * rng.uniform(0.75, 1.15)))
            cv2.line(img, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), col, tt, cv2.LINE_8)  # LINE_8: no AA, so no blended (purple) edges
            if tt >= 8 * S and rng.random() < 0.7:  # bristle streaks
                nxv, nyv = -math.sin(th), math.cos(th)
                for o in (-0.3, 0.25):
                    c2 = tuple(int(v) for v in ramp[int(np.clip(k + rng.choice([-1, 1]), 0, len(ramp) - 1))])
                    ox, oy = nxv * tt * o, nyv * tt * o
                    cv2.line(img, (int(x - dx * .9 + ox), int(y - dy * .9 + oy)), (int(x + dx * .9 + ox), int(y + dy * .9 + oy)), c2, 2, cv2.LINE_8)
    return img


out = stroke_layer(0, [BG], np.zeros((H, W), int), np.ones((H, W), bool))
for c in range(1, 7):
    m = cls == c
    if not m.any(): continue
    er = cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    lay = stroke_layer(c, RAMPS[c], QM[c], er)
    if c in (1, 2, 4, 5):  # unbuilt half: flat blue steps (red keeps two dark steps)
        ub = stroke_layer(c, UNBUILT if c != 2 else RAMPS[2][1:3], np.digitize(L, np.quantile(L[m], [.35, .7])), er & unbuilt, 0.8)
        lay = np.where(unbuilt[..., None], ub, lay)
    out = np.where(m[..., None], lay, out)

wsoft = blur((wal > 0.25).astype(np.float32), 1.6 * S)  # inked wireframe, jittered width, unbuilt side only
out[(wsoft > (0.3 + 0.22 * np.clip(noise(4, 4) * 6, -1, 1))) & unbuilt] = WIRE

g = 1 + 0.035 * noise(0.8, 5) / noise(0.8, 5).std() + 0.02 * noise(3, 6) / noise(3, 6).std()  # paper grain, equal-channel multiply
out = np.clip(out.astype(np.float32) * g[..., None], 0, 255).astype(np.uint8)
Image.fromarray(out).save(out_path, quality=92, subsampling=0)  # subsampling=0: chroma smear would turn red/blue edges purple
Image.fromarray(cls * 36).save(D / "cls.png")
print("saved", out_path)
