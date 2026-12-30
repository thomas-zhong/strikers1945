#!/usr/bin/env python3
"""Extract 10x dense (fps=1/2, every 2s) Loop-1 storyboards + per-stage audio clips from striker2.mp4."""
import glob
import os
import subprocess
from PIL import Image, ImageDraw

VIDEO = "strikers1945-godot/reference/striker2.mp4"
DENSE_DIR = "strikers1945-godot/reference/frames2_dense"
BOARD_DIR = "strikers1945-godot/reference/storyboards"
BGM_REF_DIR = "strikers1945-godot/reference/bgm_ref"
for d in (DENSE_DIR, BOARD_DIR, BGM_REF_DIR):
    os.makedirs(d, exist_ok=True)

# 1. Extract Loop 1 (00:00 - 16:36 = 996s) at fps=1/2 (1 frame every 2 seconds = ~498 frames, 10x vs 20s!)
if len(glob.glob(os.path.join(DENSE_DIR, "d_*.png"))) < 450:
    subprocess.run([
        "ffmpeg", "-y", "-i", VIDEO, "-t", "996",
        "-vf", "fps=1/2", os.path.join(DENSE_DIR, "d_%04d.png"), "-v", "error"
    ], check=True)

frames = sorted(glob.glob(os.path.join(DENSE_DIR, "d_*.png")))
print(f"Dense Loop-1 frames (2s interval): {len(frames)}")

# 2. Build stage-scoped annotated storyboard sheets (2s resolution per frame!)
# Stage ranges verified from contact2.png (00:00-08:50 covers Stages 1-1 through 1-4; 08:50-16:36 archives 1-5..1-8)
STAGES = [
    ("stage_1-1", 0,   120, "Stage 1-1 (00:00-02:00): Cloud Ocean & Sky Fortress"),
    ("stage_1-2", 118, 260, "Stage 1-2 (01:58-04:20): Arctic Sea & Naval Fleet"),
    ("stage_1-3", 258, 390, "Stage 1-3 (04:18-06:30): Industrial Railway & Armored Train"),
    ("stage_1-4", 388, 530, "Stage 1-4 (06:28-08:50): Desert Canyon & Super-Tank"),
    ("stage_1-5_to_1-8", 530, 994, "Stages 1-5..1-8 Archive (08:50-16:34)"),
]

for tag, s_start, s_end, title in STAGES:
    # Frame index i corresponds to timestamp ~(i*2 + 1) seconds
    idxs = [i for i in range(len(frames)) if s_start <= (i * 2 + 1) <= s_end]
    if tag == "stage_1-5_to_1-8":
        idxs = idxs[::3]  # 6s stride for archive overview
    cols = 10
    rows = (len(idxs) + cols - 1) // cols
    tw, th, lh = 144, 192, 18
    hdr = 28
    sheet = Image.new("RGB", (cols * tw, hdr + rows * (th + lh)), (14, 16, 22))
    dr = ImageDraw.Draw(sheet)
    dr.rectangle([0, 0, cols * tw - 1, hdr - 1], fill=(24, 32, 48))
    dr.text((10, 8), f"{title}  [{len(idxs)} frames @ 2s]", fill=(120, 240, 255))
    for k, fi in enumerate(idxs):
        r, c = divmod(k, cols)
        im = Image.open(frames[fi]).resize((tw, th), Image.Resampling.BILINEAR)
        x0, y0 = c * tw, hdr + r * (th + lh)
        sheet.paste(im, (x0, y0 + lh))
        sec = fi * 2 + 1
        dr.rectangle([x0, y0, x0 + tw - 1, y0 + lh - 1], fill=(22, 26, 36))
        dr.text((x0 + 5, y0 + 3), f"#{fi+1:03d} {sec//60:02d}:{sec%60:02d}", fill=(255, 225, 95))
    out_p = os.path.join(BOARD_DIR, f"{tag}.png")
    sheet.save(out_p, optimize=True)
    print(f"Saved {out_p}: {sheet.size} ({len(idxs)} frames)")

# 3. Extract crisp 35-second per-stage original audio clips for empirical BGM tempo/key/groove analysis
AUDIO_CLIPS = [
    ("stage_1-1.mp3", "00:00:12", "35"),
    ("stage_1-2.mp3", "00:02:15", "35"),
    ("stage_1-3.mp3", "00:04:30", "35"),
    ("stage_1-4.mp3", "00:06:40", "35"),
    ("boss_theme.mp3", "00:01:12", "35"),
    ("stage_clear.mp3", "00:01:54", "10"),
]
for fname, ss, dur in AUDIO_CLIPS:
    out_a = os.path.join(BGM_REF_DIR, fname)
    subprocess.run([
        "ffmpeg", "-y", "-ss", ss, "-t", dur, "-i", VIDEO,
        "-vn", "-ar", "22050", "-ac", "1", "-b:a", "64k", out_a, "-v", "error"
    ], check=True)
print("Extracted 6 per-stage audio reference clips in", BGM_REF_DIR)
