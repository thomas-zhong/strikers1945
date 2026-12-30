#!/usr/bin/env python3
"""Post-process all 16 Blender ORTHO Boss renders into crisp pixel-art sprites + shadows on the 224x320 grid."""
import os
from PIL import Image, ImageDraw

TMP = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/tmp_all8_bosses"
OUT = "/home/thomas/Workspaces/helloworld/strikers1945-godot/assets/sprites"
CMP = "/home/thomas/Workspaces/helloworld/strikers1945-godot/reference/compare"
os.makedirs(OUT, exist_ok=True)
os.makedirs(CMP, exist_ok=True)

# Target pixel boxes matching striker2.mp4 exact iconic silhouettes!
SPECS = [
    ("boss1_form1", "boss1_form1.png",       "boss1_form1_shadow.png", (196, 90)),
    ("boss1_form2", "boss1_form2_mecha.png", "boss1_form2_shadow.png", (164, 108)),
    ("boss2_form1", "boss2_form1.png",       "boss2_form1_shadow.png", (108, 162)),
    ("boss2_form2", "boss2_form2.png",       "boss2_form2_shadow.png", (146, 112)),
    ("boss3_form1", "boss3_form1.png",       "boss3_form1_shadow.png", (98,  164)),
    ("boss3_form2", "boss3_form2.png",       "boss3_form2_shadow.png", (150, 112)),
    ("boss4_form1", "boss4_form1.png",       "boss4_form1_shadow.png", (116, 162)),
    ("boss4_form2", "boss4_form2.png",       "boss4_form2_shadow.png", (148, 112)),
    ("boss5_form1", "boss5_form1.png",       "boss5_form1_shadow.png", (156, 118)),
    ("boss5_form2", "boss5_form2.png",       "boss5_form2_shadow.png", (152, 114)),
    ("boss6_form1", "boss6_form1.png",       "boss6_form1_shadow.png", (130, 152)),
    ("boss6_form2", "boss6_form2.png",       "boss6_form2_shadow.png", (146, 126)),
    ("boss7_form1", "boss7_form1.png",       "boss7_form1_shadow.png", (156, 124)),
    ("boss7_form2", "boss7_form2.png",       "boss7_form2_shadow.png", (154, 116)),
    ("boss8_form1", "boss8_form1.png",       "boss8_form1_shadow.png", (156, 134)),
    ("boss8_form2", "boss8_form2.png",       "boss8_form2_shadow.png", (166, 144)),
]


def pixelize_boss(src_path, target_size):
    raw = Image.open(src_path).convert("RGBA")
    bbox = raw.getbbox()
    if bbox:
        raw = raw.crop(bbox)
    tw, th = target_size
    # Preserve aspect ratio cleanly inside (tw-2, th-2) leaving room for 1px dark steel outline
    scale = min((tw - 2) / raw.width, (th - 2) / raw.height)
    nw, nh = max(8, int(round(raw.width * scale))), max(8, int(round(raw.height * scale)))
    small = raw.resize((nw, nh), Image.Resampling.BOX)

    # Quantize RGB cleanly to 18 adaptive colors per boss (preserves crisp military/gold/crimson sub-palettes!)
    rgb_q = small.convert("RGB").quantize(colors=18, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    qpx = rgb_q.load()
    spx = small.load()

    out = Image.new("RGBA", (nw + 2, nh + 2), (0, 0, 0, 0))
    opx = out.load()
    mask = [[False] * (nw + 2) for _ in range(nh + 2)]
    for y in range(nh):
        for x in range(nw):
            if spx[x, y][3] >= 90:
                opx[x + 1, y + 1] = (*qpx[x, y], 255)
                mask[y + 1][x + 1] = True

    oc = (16, 20, 26, 255)
    for y in range(nh + 2):
        for x in range(nw + 2):
            if mask[y][x]:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < nw + 2 and 0 <= ny < nh + 2 and mask[ny][nx]:
                    opx[x, y] = oc
                    break

    # 50% silhouette shadow
    sw, sh = max(8, (nw + 2) // 2), max(8, (nh + 2) // 2)
    shad_src = out.resize((sw, sh), Image.Resampling.NEAREST)
    shad = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    shpx, srcpx = shad.load(), shad_src.load()
    for y in range(sh):
        for x in range(sw):
            if srcpx[x, y][3] >= 128:
                shpx[x, y] = (0, 0, 0, 255)
    return out, shad


# Build contact sheet of all 8 Bosses (Form 1 top, Form 2 bottom)
cw, ch, pad, hdr = 196, 170, 12, 22
prev = Image.new("RGB", (pad + 8 * (cw + pad), pad + 2 * (hdr + ch + pad)), (14, 18, 28))
dr = ImageDraw.Draw(prev)

for idx, (src_key, out_fn, shad_fn, tsz) in enumerate(SPECS):
    sp, sh = pixelize_boss(os.path.join(TMP, f"{src_key}.png"), tsz)
    sp.save(os.path.join(OUT, out_fn))
    sh.save(os.path.join(OUT, shad_fn))
    col_i = idx // 2
    row_i = idx % 2
    x = pad + col_i * (cw + pad)
    y = pad + row_i * (hdr + ch + pad)
    dr.text((x + 4, y + 4), f"1-{col_i+1} F{row_i+1} {sp.width}x{sp.height}", fill=(250, 232, 148))
    prev.paste(sp, (x + (cw - sp.width) // 2, y + hdr + (ch - sp.height) // 2), sp)
    print(f"Saved {out_fn} ({sp.width}x{sp.height}, {sp.width/224*100:.1f}%W)")

prev_path = os.path.join(CMP, "v4_all8_bosses_preview.png")
prev.save(prev_path)
print("Saved 8-Boss preview:", prev_path)
