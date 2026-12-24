# -*- coding: utf-8 -*-
"""离线合成 GIF 预览（不开窗口）：py -3 gif_preview.py 88 4 20"""
import ctypes
import json
import os
import sys

from PIL import Image

import badapple_play as P
import icons as iconsmod

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    start_t = float(sys.argv[1]) if len(sys.argv) > 1 else 88.0
    dur = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
    out_fps = int(sys.argv[3]) if len(sys.argv) > 3 else 20

    meta = json.load(open(os.path.join(HERE, "frames.json"), encoding="utf-8"))
    cols, rows, fps = meta["cols"], meta["rows"], meta["fps"]
    data = open(os.path.join(HERE, "frames.bin"), "rb").read()
    nbytes = (cols * rows + 7) // 8
    total = len(data) // nbytes

    wa = P.RECT()
    P.u32.SystemParametersInfoW(0x0030, 0, ctypes.byref(wa), 0)
    sw, sh = wa.right - wa.left, wa.bottom - wa.top
    cell = min(sw // cols, sh // rows)
    grid_w, grid_h = cols * cell, rows * cell
    ox, oy = (sw - grid_w) // 2, (sh - grid_h) // 2

    icons = [im for _, im in iconsmod.load_icons()]
    sprites, base = P.build_sprite_images(icons, cell)
    plan = P.plan_cells(cols, rows, len(sprites), cell)
    im = P.we_wallpaper_image()
    if im is not None:
        bg = P.fill_cover(im, sw, sh)
        print('  背景：壁纸原图（未虚化）')
    else:
        _, _, bg = P.build_background(sw, sh)
        print('  背景：壁纸文件')
    bg = bg.convert("RGBA")

    W = int(sys.argv[4]) if len(sys.argv) > 4 else 900
    H = int(round(W * sh / sw))
    scale = W / sw
    frames = []
    n = max(1, int(dur * out_fps))
    for k in range(n):
        fi = int((start_t + k / out_fps) * fps) % total
        frame = bg.copy()
        mask = int.from_bytes(data[fi * nbytes:(fi + 1) * nbytes], "little")
        for c in range(cols * rows):
            if not (mask >> c) & 1:
                continue
            sp, dx, dy, sc = plan[c]
            w = int(base * sc)
            spr = sprites[sp].resize((w, w), Image.LANCZOS)
            x = ox + (c % cols) * cell + cell // 2 + int(dx) - w // 2
            y = oy + (c // cols) * cell + cell // 2 + int(dy) - w // 2
            frame.alpha_composite(spr, (x, y))
        frames.append(frame.convert("RGB").resize((W, H), Image.LANCZOS))
        if k % 10 == 0:
            print("  frame %d/%d" % (k, n))

    pal = frames[0].quantize(colors=200, method=Image.MEDIANCUT)
    pframes = [f.quantize(palette=pal, dither=Image.FLOYDSTEINBERG) for f in frames]
    out = os.path.join(HERE, "preview.gif")
    pframes[0].save(out, save_all=True, append_images=pframes[1:], duration=int(1000 / out_fps),
                    loop=0, optimize=True)
    print("saved %s  %d frames  %.1f MB" % (out, len(pframes), os.path.getsize(out) / 1e6))


main()
