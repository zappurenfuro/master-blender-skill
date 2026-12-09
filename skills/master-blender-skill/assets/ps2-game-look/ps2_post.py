"""PS2 post on the GPU: black lift, lamp bloom, 5-bit colour with ordered dither, bilinear upscale, optional pixel-font text.
  python ps2_post.py <frames_dir> <out.mp4|out.png> [--size 1080x1920] [--fps 24] [--text "2:14 AM"] [--bloom 0.35] [--lift 0.04]
Video is encoded with h264_nvenc (RTX GPU). A single-frame directory with a .png/.jpg output writes a still."""
import argparse, subprocess, sys
from pathlib import Path
import numpy as np, torch, torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser(); ap.add_argument("frames"); ap.add_argument("out")
ap.add_argument("--size", default="1080x1920"); ap.add_argument("--fps", type=int, default=24)
ap.add_argument("--text"); ap.add_argument("--bloom", type=float, default=0.35); ap.add_argument("--lift", type=float, default=0.04)
ap.add_argument("--bits", type=int, default=5)
a = ap.parse_args()
dev = "cuda" if torch.cuda.is_available() else "cpu"
print("device:", dev)
OW, OH = (int(v) for v in a.size.split("x"))
files = sorted(Path(a.frames).glob("*.png")); assert files, "no frames"
BAYER = torch.tensor([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], device=dev).float() / 16 - 0.5


def gauss(t, s):
    k = int(s * 3) * 2 + 1; g = torch.exp(-(torch.arange(k, device=dev) - k // 2).float() ** 2 / (2 * s * s)); g /= g.sum()
    t = F.conv2d(F.pad(t, (k // 2, k // 2, 0, 0), mode="reflect"), g.view(1, 1, 1, k).repeat(3, 1, 1, 1), groups=3)
    return F.conv2d(F.pad(t, (0, 0, k // 2, k // 2), mode="reflect"), g.view(1, 1, k, 1).repeat(3, 1, 1, 1), groups=3)


def text_mask(w, h):  # drawn at internal resolution, 1-bit, so it upscales into chunky pixels
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); d.fontmode = "1"
    d.text((w // 2, max(2, h // 40)), a.text, fill=255, font=ImageFont.load_default(size=max(8, h // 38)), anchor="ma")
    return torch.from_numpy(np.asarray(im) > 0).to(dev)


def process(path, mask):
    x = torch.from_numpy(np.asarray(Image.open(path).convert("RGB"))).to(dev).permute(2, 0, 1)[None].float() / 255
    x = x * (1 - a.lift) + a.lift                                              # lifted blacks
    if a.bloom > 0:
        br = torch.clamp(x - 0.65, min=0) * 2.5; x = x + a.bloom * gauss(br, max(2.0, x.shape[2] * 0.012))
    if mask is not None: x = torch.where(mask[None, None], torch.ones_like(x) * 0.95, x)
    h, w = x.shape[2:]; levels = 2 ** a.bits - 1
    th = BAYER.repeat(h // 4 + 1, w // 4 + 1)[:h, :w]
    x = torch.clamp(torch.round(torch.clamp(x, 0, 1) * levels + th * 0.9) / levels, 0, 1)  # 15-bit colour, ordered dither
    x = F.interpolate(x, size=(OH, OW), mode="bilinear", align_corners=False)
    return (x[0].permute(1, 2, 0) * 255).byte().cpu().numpy()


h0, w0 = np.asarray(Image.open(files[0])).shape[:2]
mask = text_mask(w0, h0) if a.text else None
if a.out.lower().endswith((".png", ".jpg", ".jpeg")):
    img = Image.fromarray(process(files[len(files) // 2] if len(files) > 1 else files[0], mask))
    img.save(a.out, quality=92, subsampling=0) if a.out.lower().endswith((".jpg", ".jpeg")) else img.save(a.out); print("saved", a.out)
else:
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(a.fps), "-i", "-",
           "-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "18", "-b:v", "0", "-pix_fmt", "yuv420p", a.out]
    print("encoder: h264_nvenc"); p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in files: p.stdin.write(process(f, mask).tobytes())
    p.stdin.close(); assert p.wait() == 0, "ffmpeg failed"; print("saved", a.out, len(files), "frames")
