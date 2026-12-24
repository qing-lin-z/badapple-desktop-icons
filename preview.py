# -*- coding: utf-8 -*-
"""离线预览：把指定时间点的帧合成成 PNG，检查构图与壁纸是否正确。

用法：py -3 preview.py 12 40 90
"""
import json
import os
import sys

from PIL import Image

import badapple_play as P
import icons as iconsmod

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    times = [float(t) for t in sys.argv[1:]] or [20.0]
    meta = json.load(open(os.path.join(HERE, "frames.json"), encoding="utf-8"))
    cols, rows, fps = meta["cols"], meta["rows"], meta["fps"]
    data = open(os.path.join(HERE, "frames.bin"), "rb").read()
    nbytes = (cols * rows + 7) // 8
    total = len(data) // nbytes

    wa = P.RECT()
    P.u32.SystemParametersInfoW(0x0030, 0, __import__("ctypes").byref(wa), 0)
    sw, sh = wa.right - wa.left, wa.bottom - wa.top
    cell = min(sw // cols, sh // rows)
    grid_w, grid_h = cols * cell, rows * cell
    ox, oy = (sw - grid_w) // 2, (sh - grid_h) // 2

    wp, style = P.current_wallpaper()
    print("wallpaper:", "none" if wp is None else "%dx%d" % wp.size, "style=", style)

    icon_list = iconsmod.load_icons()
    sprites, base = P.build_sprite_images([im for _, im in icon_list], cell)
    plan = P.plan_cells(cols, rows, len(sprites), cell)
    print("icons=%d sprites=%d cell=%d" % (len(icon_list), len(sprites), cell))

    _, _, bg = P.build_background(sw, sh)

    for t in times:
        fi = int(t * fps) % total
        frame = bg.convert("RGBA")
        mask = int.from_bytes(data[fi * nbytes:(fi + 1) * nbytes], "little")
        lit = 0
        for c in range(cols * rows):
            if not (mask >> c) & 1:
                continue
            lit += 1
            sp, dx, dy, sc = plan[c]
            spr = sprites[sp]
            w = int(base * sc)
            spr = spr.resize((w, w), Image.LANCZOS)
            x = ox + (c % cols) * cell + cell // 2 + int(dx) - w // 2
            y = oy + (c // cols) * cell + cell // 2 + int(dy) - w // 2
            frame.alpha_composite(spr, (x, y))
        out = os.path.join(HERE, "preview_%05.1f.png" % t)
        frame.convert("RGB").resize((sw // 2, sh // 2), Image.LANCZOS).save(out)
        print("t=%5.1f frame=%d lit=%d -> %s" % (t, fi, lit, os.path.basename(out)))


main()
