#!/usr/bin/env python3
"""Gera hero_desktop.mp4 e hero_mobile.mp4 em sgea/src/frontend/static/."""
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "sgea" / "src" / "frontend"
PHOTOS = FRONTEND / "assets" / "photos"
OUT = FRONTEND / "static"
TMP = ROOT / "scripts" / "_tmp_video"

FPS = 30
SCENE_SEC = 5.0
TD = 1.0
N = int(SCENE_SEC * FPS)

SCENES = [
    ("01-vista-aerea-campus.webp", "in", "cover", "card"),
    ("02-fachada.webp", "out", "card", "card"),
    ("03-estatua.webp", "in", "card", "cover"),
    ("04-predio-vista-superior.webp", "out", "card", "card"),
]
TRANSITIONS = ["smoothleft", "circleopen", "smoothup", "fade"]
FORMATS = {"desktop": (1280, 720), "mobile": (720, 1280)}


def cover(im, cw, ch, fx=0.5, fy=0.5):
    s = max(cw / im.width, ch / im.height)
    r = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((r.width - cw) * fx)
    y = round((r.height - ch) * fy)
    return r.crop((x, y, x + cw, y + ch))


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, fill=255)
    return m


def compose(path, cw, ch, layout):
    im = Image.open(path).convert("RGB")
    if layout == "cover":
        out = cover(im, cw, ch, 0.5, 0.4)
        return out.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))

    small = cover(im, cw // 8, ch // 8)
    bg = small.filter(ImageFilter.GaussianBlur(5)).resize((cw, ch), Image.BICUBIC)
    bg = ImageEnhance.Color(bg).enhance(1.45)
    bg = ImageEnhance.Brightness(bg).enhance(0.68)

    s = min(cw * 0.88 / im.width, ch * 0.84 / im.height)
    fw, fh = round(im.width * s), round(im.height * s)
    fg = im.resize((fw, fh), Image.LANCZOS).filter(
        ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2)
    )
    x, y = (cw - fw) // 2, (ch - fh) // 2
    shadow = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(shadow).rounded_rectangle((x, y + 28, x + fw, y + fh + 28), 40, fill=150)
    shadow = shadow.filter(ImageFilter.GaussianBlur(36))
    bg.paste(Image.new("RGB", (cw, ch), (0, 0, 0)), (0, 0), shadow)
    bg.paste(fg, (x, y), rounded_mask((fw, fh), 40))
    return bg


def render_scene(png, kind, w, h, out_path):
    canvas = cv2.imread(str(png))
    base = cv2.resize(canvas, (int(w * 1.25), int(h * 1.25)), interpolation=cv2.INTER_AREA)
    bh, bw = base.shape[:2]
    enc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
         "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "ffv1", str(out_path)],
        stdin=subprocess.PIPE,
    )
    for i in range(N):
        t = i / (N - 1)
        zoom = 1.0 + 0.10 * t if kind == "in" else 1.10 - 0.10 * t
        vw, vh = bw / zoom, bh / zoom
        s = w / vw
        x0, y0 = (bw - vw) / 2, (bh - vh) / 2
        M = np.array([[s, 0, -x0 * s], [0, s, -y0 * s]], dtype=np.float64)
        frame = cv2.warpAffine(base, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        enc.stdin.write(frame.tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError("ffmpeg falhou ao gravar a cena")


def render(name, w, h):
    TMP.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    idx = 2 if name == "desktop" else 3
    clips = []
    for i, scene in enumerate(SCENES):
        png = TMP / f"{name}_{i}.png"
        compose(PHOTOS / scene[0], w * 2, h * 2, scene[idx]).save(png)
        clip = TMP / f"{name}_{i}.mkv"
        render_scene(png, scene[1], w, h, clip)
        clips.append(clip)

    norm = f"fps={FPS},format=yuv420p,setsar=1"
    f = [
        f"[0:v]{norm},split[c1][c2]",
        f"[c1]trim=start_frame={int(TD * FPS)},setpts=PTS-STARTPTS[cmain]",
        f"[c2]trim=end_frame={int(TD * FPS)},setpts=PTS-STARTPTS[ctail]",
    ] + [f"[{i}:v]{norm}[s{i}]" for i in range(1, len(SCENES))]

    labels = ["cmain"] + [f"s{i}" for i in range(1, len(SCENES))] + ["ctail"]
    acc = labels[0]
    length = SCENE_SEC - TD
    for i, t in enumerate(TRANSITIONS):
        nxt = labels[i + 1]
        offset = length - TD
        out = f"x{i}"
        f.append(f"[{acc}][{nxt}]xfade=transition={t}:duration={TD}:offset={offset}[{out}]")
        length = length + (SCENE_SEC if nxt != "ctail" else TD) - TD
        acc = out
    f.append(f"[{acc}]eq=contrast=1.04:saturation=1.08[v]")

    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for c in clips:
        cmd += ["-i", str(c)]
    cmd += [
        "-filter_complex", ";".join(f), "-map", "[v]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an",
    ]
    tmp_out = OUT / f"hero_{name}.tmp.mp4"
    cmd.append(str(tmp_out))
    subprocess.run(cmd, check=True)
    final = OUT / f"hero_{name}.mp4"
    tmp_out.replace(final)

    poster = OUT / f"hero_{name}_poster.jpg"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(final), "-frames:v", "1", "-q:v", "3", str(poster)],
        check=True,
    )
    print(f"ok: {final} ({length:.1f}s)")


if __name__ == "__main__":
    for fmt, (w, h) in FORMATS.items():
        render(fmt, w, h)
