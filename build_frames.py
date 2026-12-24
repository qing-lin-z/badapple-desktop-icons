# -*- coding: utf-8 -*-
"""把坏苹果视频抽成 48x27 的二值帧，写入 frames.bin。

用法：py -3 build_frames.py "视频路径" [--cols 48] [--rows 27] [--fps 15]
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    args = sys.argv[1:]
    video = args[0]
    cols, rows, fps = 48, 27, 15
    i = 1
    while i < len(args):
        if args[i] == "--cols":
            cols = int(args[i + 1]); i += 2
        elif args[i] == "--rows":
            rows = int(args[i + 1]); i += 2
        elif args[i] == "--fps":
            fps = int(args[i + 1]); i += 2
        else:
            i += 1

    gray_path = os.path.join(HERE, "frames.gray")
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-i", video,
        "-vf", "fps=%d,scale=%d:%d:flags=area,format=gray" % (fps, cols, rows),
        "-f", "rawvideo", "-pix_fmt", "gray", gray_path,
    ]
    subprocess.run(cmd, check=True)

    cell = cols * rows
    with open(gray_path, "rb") as f:
        raw = f.read()
    total = len(raw) // cell
    print("frames=%d grid=%dx%d fps=%d" % (total, cols, rows, fps))

    th = 128
    bits = bytearray()
    frac_hi = []
    for fi in range(total):
        base = fi * cell
        b = 0
        n_hi = 0
        for p in range(cell):
            if raw[base + p] >= th:
                b |= 1 << p
                n_hi += 1
        bits += b.to_bytes((cell + 7) // 8, "little")
        frac_hi.append(n_hi / cell)

    n = len(frac_hi)
    srt = sorted(frac_hi)
    print("bright_frac median=%.3f mean=%.3f p10=%.3f p90=%.3f" % (
        srt[n // 2], sum(frac_hi) / n, srt[n // 10], srt[n * 9 // 10]))

    # 选映射：让“亮起的格子”占比中位数落在 0.10~0.40
    invert = 1 if srt[n // 2] > 0.55 else 0
    print("invert=%d  (1=暗处点亮)" % invert)
    if invert:
        mask_all = (1 << cell) - 1
        out = bytearray()
        nbytes = (cell + 7) // 8
        for fi in range(total):
            v = int.from_bytes(bits[fi * nbytes:(fi + 1) * nbytes], "little")
            out += (v ^ mask_all).to_bytes(nbytes, "little")
        bits = out

    with open(os.path.join(HERE, "frames.bin"), "wb") as f:
        f.write(bits)

    with open(os.path.join(HERE, "frames.json"), "w", encoding="utf-8") as f:
        json.dump({"cols": cols, "rows": rows, "fps": fps, "frames": total,
                   "invert": invert, "src": os.path.basename(video),
                   "dir": os.path.dirname(os.path.abspath(video))}, f, ensure_ascii=False)

    os.remove(gray_path)
    print("frames.bin bytes=%d" % len(bits))


main()
