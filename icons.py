# -*- coding: utf-8 -*-
"""提取桌面文件/应用的高清图标（RGBA）以及当前壁纸。"""
import ctypes
import os
from ctypes import wintypes as wt

from PIL import Image

ole32 = ctypes.oledll.ole32
shell32 = ctypes.windll.shell32
user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
u32 = ctypes.windll.user32


class GUID(ctypes.Structure):
    _fields_ = [("Data1", wt.DWORD), ("Data2", wt.WORD), ("Data3", wt.WORD),
                ("Data4", ctypes.c_ubyte * 8)]


def guid(s):
    g = GUID()
    ole32.CLSIDFromString(ctypes.c_wchar_p(s), ctypes.byref(g))
    return g


IID_IShellItemImageFactory = guid("{BCC18B79-BA16-442F-80C4-8A59C30C463B}")


class SIZE(ctypes.Structure):
    _fields_ = [("cx", ctypes.c_long), ("cy", ctypes.c_long)]


class BITMAP(ctypes.Structure):
    _fields_ = [("bmType", ctypes.c_long), ("bmWidth", ctypes.c_long), ("bmHeight", ctypes.c_long),
                ("bmWidthBytes", ctypes.c_long), ("bmPlanes", wt.WORD), ("bmBitsPixel", wt.WORD),
                ("bmBits", ctypes.c_void_p)]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wt.DWORD), ("biWidth", ctypes.c_long), ("biHeight", ctypes.c_long),
                ("biPlanes", wt.WORD), ("biBitCount", wt.WORD), ("biCompression", wt.DWORD),
                ("biSizeImage", wt.DWORD), ("biXPelsPerMeter", ctypes.c_long),
                ("biYPelsPerMeter", ctypes.c_long), ("biClrUsed", wt.DWORD), ("biClrImportant", wt.DWORD)]


def hbitmap_to_pil(hbm):
    bm = BITMAP()
    gdi32.GetObjectW(hbm, ctypes.sizeof(bm), ctypes.byref(bm))
    w, h = bm.bmWidth, bm.bmHeight
    bi = BITMAPINFOHEADER()
    bi.biSize = ctypes.sizeof(bi)
    bi.biWidth = w
    bi.biHeight = -h
    bi.biPlanes = 1
    bi.biBitCount = 32
    bi.biCompression = 0
    buf = ctypes.create_string_buffer(w * h * 4)
    hdc = gdi32.CreateCompatibleDC(None)
    gdi32.GetDIBits(hdc, hbm, 0, h, buf, ctypes.byref(bi), 0)
    gdi32.DeleteDC(hdc)
    return Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1)


def get_shell_image(path, size=96):
    p = ctypes.c_void_p()
    hr = shell32.SHCreateItemFromParsingName(ctypes.c_wchar_p(path), None,
                                             ctypes.byref(IID_IShellItemImageFactory),
                                             ctypes.byref(p))
    if hr != 0 or not p:
        return None
    vt = ctypes.cast(p, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
    vt[2]  # placeholder
    release = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(vt[2])
    fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, SIZE, ctypes.c_int,
                            ctypes.POINTER(ctypes.c_void_p))(vt[3])
    hbm = ctypes.c_void_p()
    hr = fn(p, SIZE(size, size), 0x1 | 0x4, ctypes.byref(hbm))  # BIGGERSIZEOK|ICONONLY
    img = None
    if hr == 0 and hbm:
        img = hbitmap_to_pil(hbm)
        gdi32.DeleteObject(hbm)
    release(p)
    return img


def desktop_paths():
    out = []
    for d in (os.path.join(os.path.expanduser("~"), "Desktop"),
              os.path.join(os.environ.get("PUBLIC", r"C:\Users\Public"), "Desktop")):
        out.append(d)
    # 中文系统桌面可能被重定向
    buf = ctypes.create_unicode_buffer(260)
    shell32.SHGetSpecialFolderPathW(None, buf, 0, False)
    out.append(buf.value)
    seen, res = set(), []
    for d in out:
        if not d or not os.path.isdir(d) or d.lower() in seen:
            continue
        seen.add(d.lower())
        for n in sorted(os.listdir(d)):
            res.append(os.path.join(d, n))
    return res


def load_icons(limit=999, size=96):
    try:
        ole32.CoInitializeEx(None, 2)  # STA
    except Exception:
        pass
    icons = []
    for path in desktop_paths()[:limit]:
        try:
            img = get_shell_image(path, size)
        except Exception:
            img = None
        if img and img.size[0] >= 16:
            icons.append((os.path.basename(path), img))
    return icons


if __name__ == "__main__":
    ic = load_icons()
    print("desktop_items=%d icons=%d" % (len(desktop_paths()), len(ic)))
    for name, im in ic[:10]:
        print("  %-40s %s" % (name[:40], im.size))
    big = sorted(ic, key=lambda t: -t[1].size[0])
    print("max_icon=%s size=%s" % (big[0][0][:30], big[0][1].size) if big else "none")
