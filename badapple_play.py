# -*- coding: utf-8 -*-
"""坏苹果 · 桌面图标版

在桌面之上铺一层窗口，用你自己的桌面文件图标（保留图标形状、随机旋转/缩放、
互相重叠）拼出 Bad Apple!! 的每一帧。不改动任何真实桌面文件与图标位置，
退出即恢复原样。

按键：Esc 退出（点一下画面也能退出）
"""
import ctypes
import io
import json
import os
import random
import sys
import time
from ctypes import wintypes as wt

from PIL import Image, ImageChops

import icons as iconsmod

HERE = os.path.dirname(os.path.abspath(__file__))
FROZEN = bool(getattr(sys, "frozen", False))
# 打包成 exe 后：资源在 _MEIPASS（只读），可写数据放 LOCALAPPDATA
ASSET = getattr(sys, "_MEIPASS", HERE) if FROZEN else HERE
DATA = os.path.join(os.environ.get("LOCALAPPDATA", HERE), "BadAppleDesktopIcons") if FROZEN else HERE
try:
    os.makedirs(DATA, exist_ok=True)
except Exception:
    pass
u32 = ctypes.WinDLL("user32", use_last_error=True)
g32 = ctypes.WinDLL("gdi32", use_last_error=True)
msimg = ctypes.WinDLL("msimg32")

u32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))


class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [("cbSize", wt.UINT), ("style", wt.UINT), ("lpfnWndProc", ctypes.c_void_p),
                ("cbClsExtra", ctypes.c_int), ("cbWndExtra", ctypes.c_int),
                ("hInstance", wt.HINSTANCE), ("hIcon", wt.HICON), ("hCursor", wt.HANDLE),
                ("hbrBackground", wt.HBRUSH), ("lpszMenuName", wt.LPCWSTR),
                ("lpszClassName", wt.LPCWSTR), ("hIconSm", wt.HICON)]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wt.DWORD), ("biWidth", ctypes.c_long), ("biHeight", ctypes.c_long),
                ("biPlanes", wt.WORD), ("biBitCount", wt.WORD), ("biCompression", wt.DWORD),
                ("biSizeImage", wt.DWORD), ("biXPelsPerMeter", ctypes.c_long),
                ("biYPelsPerMeter", ctypes.c_long), ("biClrUsed", wt.DWORD),
                ("biClrImportant", wt.DWORD)]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", wt.DWORD * 3)]


class BLENDFUNCTION(ctypes.Structure):
    _fields_ = [("BlendOp", ctypes.c_ubyte), ("BlendFlags", ctypes.c_ubyte),
                ("SourceConstantAlpha", ctypes.c_ubyte), ("AlphaFormat", ctypes.c_ubyte)]


class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


class MSG(ctypes.Structure):
    _fields_ = [("hwnd", wt.HWND), ("message", wt.UINT), ("wParam", wt.WPARAM),
                ("lParam", wt.LPARAM), ("time", wt.DWORD), ("pt_x", ctypes.c_long),
                ("pt_y", ctypes.c_long)]


H = ctypes.c_void_p
u32.DefWindowProcW.restype = ctypes.c_ssize_t
u32.DefWindowProcW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
u32.CreateWindowExW.restype = wt.HWND
u32.CreateWindowExW.argtypes = [wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, ctypes.c_int,
                                ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.HWND, wt.HMENU,
                                wt.HINSTANCE, H]
u32.RegisterClassExW.restype = wt.ATOM
u32.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
u32.GetDC.restype = wt.HDC
u32.GetDC.argtypes = [wt.HWND]
u32.PrintWindow.argtypes = [wt.HWND, wt.HDC, wt.UINT]
u32.FindWindowW.restype = wt.HWND
u32.ValidateRect.argtypes = [wt.HWND, ctypes.c_void_p]
u32.ReleaseDC.argtypes = [wt.HWND, wt.HDC]
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.GetModuleHandleW.restype = wt.HMODULE
k32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
u32.GetModuleHandleW = k32.GetModuleHandleW
u32.GetModuleHandleW.restype = wt.HMODULE
u32.LoadCursorW.restype = wt.HANDLE
u32.LoadCursorW.argtypes = [wt.HINSTANCE, H]
u32.ShowWindow.argtypes = [wt.HWND, ctypes.c_int]
u32.UpdateWindow.argtypes = [wt.HWND]
u32.DestroyWindow.argtypes = [wt.HWND]
u32.SetForegroundWindow.argtypes = [wt.HWND]
u32.SystemParametersInfoW.argtypes = [wt.UINT, wt.UINT, H, wt.UINT]
u32.PeekMessageW.argtypes = [ctypes.POINTER(MSG), wt.HWND, wt.UINT, wt.UINT, wt.UINT]
u32.TranslateMessage.argtypes = [ctypes.POINTER(MSG)]
u32.DispatchMessageW.argtypes = [ctypes.POINTER(MSG)]
u32.GetAsyncKeyState.restype = ctypes.c_short
u32.GetAsyncKeyState.argtypes = [ctypes.c_int]
_ENUMCB = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
u32.FindWindowW.restype = wt.HWND
u32.FindWindowW.argtypes = [wt.LPCWSTR, wt.LPCWSTR]
u32.FindWindowExW.restype = wt.HWND
u32.FindWindowExW.argtypes = [wt.HWND, wt.HWND, wt.LPCWSTR, wt.LPCWSTR]
u32.EnumWindows.argtypes = [_ENUMCB, wt.LPARAM]
u32.IsWindowVisible.argtypes = [wt.HWND]
u32.SendMessageW.restype = ctypes.c_ssize_t
u32.SendMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
g32.CreateDIBSection.restype = wt.HBITMAP
g32.CreateDIBSection.argtypes = [wt.HDC, ctypes.POINTER(BITMAPINFO), wt.UINT,
                                 ctypes.POINTER(H), wt.HANDLE, wt.DWORD]
g32.CreateCompatibleDC.restype = wt.HDC
g32.CreateCompatibleDC.argtypes = [wt.HDC]
g32.CreateCompatibleBitmap.restype = wt.HBITMAP
g32.CreateCompatibleBitmap.argtypes = [wt.HDC, ctypes.c_int, ctypes.c_int]
g32.SelectObject.restype = wt.HGDIOBJ
g32.SelectObject.argtypes = [wt.HDC, wt.HGDIOBJ]
g32.DeleteObject.argtypes = [wt.HGDIOBJ]
g32.DeleteDC.argtypes = [wt.HDC]
g32.BitBlt.argtypes = [wt.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                       wt.HDC, ctypes.c_int, ctypes.c_int, wt.DWORD]
g32.GetStockObject.restype = wt.HGDIOBJ
g32.GetStockObject.argtypes = [ctypes.c_int]
g32.SetBkMode.argtypes = [wt.HDC, ctypes.c_int]
g32.SetTextColor.argtypes = [wt.HDC, wt.DWORD]
g32.TextOutW.argtypes = [wt.HDC, ctypes.c_int, ctypes.c_int, wt.LPCWSTR, ctypes.c_int]
msimg.AlphaBlend.argtypes = [wt.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                             wt.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                             BLENDFUNCTION]

WM_DESTROY, WM_PAINT, WM_ERASEBKGND = 0x0002, 0x000F, 0x0014
WM_LBUTTONDOWN, WM_RBUTTONDOWN, WM_KEYDOWN = 0x0201, 0x0204, 0x0100
VK_ESCAPE = 0x1B
SW_SHOWNOACTIVATE = 4
PM_REMOVE = 0x0001
SRCCOPY = 0x00CC0020


def make_dib(width, height):
    """返回 (hdc, hbitmap, bits指针) 的 32bpp 顶朝下 DIB。"""
    bi = BITMAPINFO()
    bi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bi.bmiHeader.biWidth = width
    bi.bmiHeader.biHeight = -height
    bi.bmiHeader.biPlanes = 1
    bi.bmiHeader.biBitCount = 32
    bi.bmiHeader.biCompression = 0
    bits = H()
    hdc = g32.CreateCompatibleDC(None)
    hbm = g32.CreateDIBSection(hdc, ctypes.byref(bi), 0, ctypes.byref(bits), None, 0)
    g32.SelectObject(hdc, hbm)
    return hdc, hbm, bits


def pil_to_dib(img):
    """RGBA PIL 图 -> 预乘 alpha 的 DIB（AlphaBlend 可直接用）。"""
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    a = img.split()[3]
    prem = ImageChops.multiply(img.convert("RGB"), Image.merge("RGB", (a, a, a)))
    out = Image.merge("RGBA", (*prem.split(), a))
    w, h = img.size
    hdc, hbm, bits = make_dib(w, h)
    ctypes.memmove(bits, out.tobytes("raw", "BGRA"), w * h * 4)
    return hdc, hbm, (w, h)


def current_wallpaper():
    """尽量取到"屏幕上真实显示的那张壁纸"：优先 TranscodedImageCache。"""
    import io
    import winreg
    img, style = None, "10"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop") as k:
            try:
                style = str(winreg.QueryValueEx(k, "WallpaperStyle")[0])
            except OSError:
                pass
            try:
                raw = bytes(winreg.QueryValueEx(k, "TranscodedImageCache")[0])
                for magic in (b"\xff\xd8\xff", b"\x89PNG"):
                    i = raw.find(magic)
                    if i >= 0:
                        img = Image.open(io.BytesIO(raw[i:])).convert("RGB")
                        break
            except Exception:
                img = None
            if img is None:
                try:
                    p = winreg.QueryValueEx(k, "WallPaper")[0]
                    if p and os.path.isfile(p):
                        img = Image.open(p).convert("RGB")
                except Exception:
                    img = None
    except OSError:
        pass
    return img, style


def capture_stage(w, h, ox, oy, blur=26, bright=0.5):
    """抓当前屏幕，做轻度虚化+压暗，当成"舞台背景"。

    真实桌面图标被虚化掉，天然变成氛围底色；不改动系统任何设置。
    """
    from PIL import ImageFilter, ImageEnhance
    hdc, hbm, bits = make_dib(w, h)
    src = u32.GetDC(None)
    ok = g32.BitBlt(hdc, 0, 0, w, h, src, ox, oy, SRCCOPY)
    u32.ReleaseDC(None, src)
    if not ok:
        return hdc, hbm, False
    raw = ctypes.string_at(bits, w * h * 4)
    img = Image.frombuffer("RGBA", (w, h), raw, "raw", "BGRA", 0, 1)
    bg = img.convert("RGB").filter(ImageFilter.GaussianBlur(blur))
    bg = ImageEnhance.Brightness(bg).enhance(bright)
    ctypes.memmove(bits, bg.convert("RGBA").tobytes("raw", "BGRA"), w * h * 4)
    return hdc, hbm, True


def build_background(w, h):
    img, style = current_wallpaper()
    bg = Image.new("RGB", (w, h), (12, 12, 14))
    if img:
        iw, ih = img.size
        if style in ("10", "6", "2"):
            if style == "10":
                scale = max(w / iw, h / ih)
            elif style == "6":
                scale = min(w / iw, h / ih)
            else:
                scale = None
            if scale is None:
                rs = img.resize((w, h), Image.LANCZOS)
            else:
                rs = img.resize((max(1, int(iw * scale)), max(1, int(ih * scale))), Image.LANCZOS)
            left = (rs.size[0] - w) // 2
            top = (rs.size[1] - h) // 2
            bg.paste(rs.crop((left, top, left + w, top + h)), (0, 0))
        elif style == "22":
            for y in range(0, h, ih):
                for x in range(0, w, iw):
                    bg.paste(img, (x, y))
        else:
            bg.paste(img, ((w - iw) // 2, (h - ih) // 2))
    hdc, hbm, bits = make_dib(w, h)
    ctypes.memmove(bits, bg.convert("RGBA").tobytes("raw", "BGRA"), w * h * 4)
    return hdc, hbm, bg


def audio_source():
    """找出 Bad Apple 的原视频（用来播音轨）。"""
    try:
        with open(os.path.join(ASSET, "frames.json"), "r", encoding="utf-8") as f:
            meta = json.load(f)
    except Exception:
        return None
    name = meta.get("src") or ""
    if not name:
        return None
    cands = []
    if meta.get("dir"):
        cands.append(os.path.join(meta["dir"], name))
    try:
        import icons as _ic
        for d in _ic.desktop_paths():
            cands.append(os.path.join(d, name))
    except Exception:
        pass
    cands.append(os.path.join(ASSET, name))
    for c in cands:
        try:
            if os.path.isfile(c):
                return c
        except Exception:
            pass
    return None


def ensure_audio_wav():
    """把原视频音轨转成 wav 缓存（进程内播放，关窗口即停）。"""
    import shutil
    import subprocess
    src = audio_source()
    if not src:
        return None
    if src.lower().endswith(".wav"):
        return src
    wav = os.path.join(DATA, "badapple_audio.wav")
    if os.path.isfile(wav) and os.path.getsize(wav) > 200000:
        return wav
    bundled = os.path.join(ASSET, "badapple_audio.wav")
    if os.path.isfile(bundled) and os.path.getsize(bundled) > 200000:
        return bundled
    ff = shutil.which("ffmpeg")
    if not ff:
        return None
    try:
        subprocess.run([ff, "-v", "error", "-y", "-i", src, "-vn",
                        "-ac", "2", "-ar", "22050", "-c:a", "pcm_s16le", wav],
                       capture_output=True, timeout=180)
    except Exception:
        return None
    return wav if os.path.isfile(wav) else None


def start_audio(path):
    """在进程内异步播 wav；进程一死声音就停，不会残留。"""
    if not path or not path.lower().endswith(".wav"):
        return None
    try:
        import winsound
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        return "winsound"
    except Exception:
        return None


def stop_audio(proc):
    if proc is None:
        return
    if proc == "winsound":
        try:
            import winsound
            winsound.PlaySound(None, 0)
        except Exception:
            pass
        return
    try:
        proc.terminate()
    except Exception:
        pass


def _cls(h):
    b = ctypes.create_unicode_buffer(256)
    u32.GetClassNameW(h, b, 256)
    return b.value


def find_wallpaper_hwnd():
    """找壁纸渲染层（Wallpaper Engine 的 WPEVideoWallpaper 等）。"""
    EnumProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    hits = []

    def pick(h):
        r = RECT()
        u32.GetWindowRect(h, ctypes.byref(r))
        if r.right - r.left > 200 and r.bottom - r.top > 200:
            hits.append(h)

    def cb(h, lp):
        if "wallpaper" in _cls(h).lower():
            pick(h)
        return True

    def cb2(h, lp):
        if "wallpaper" in _cls(h).lower():
            pick(h)
        return True

    u32.EnumWindows(EnumProc(cb), 0)
    if not hits:
        pm = u32.FindWindowW("Progman", None)
        if pm:
            u32.EnumChildWindows(pm, EnumProc(cb2), 0)
    return hits[0] if hits else None


def grab_window(hwnd, w, h):
    """抓某个窗口的画面（不虚化），失败返回 None。"""
    r = RECT()
    u32.GetWindowRect(hwnd, ctypes.byref(r))
    ww, hh = r.right - r.left, r.bottom - r.top
    hdc, hbm, bits = make_dib(w, h)
    ok = u32.PrintWindow(hwnd, hdc, 2)
    if not ok:
        sdc = u32.GetDC(hwnd)
        ok = g32.BitBlt(hdc, 0, 0, min(ww, w), min(hh, h), sdc, 0, 0, SRCCOPY)
        u32.ReleaseDC(hwnd, sdc)
    img = None
    if ok:
        raw = ctypes.string_at(bits, w * h * 4)
        img = Image.frombuffer("RGBA", (w, h), raw, "raw", "BGRA", 0, 1).convert("RGB")
        if img.resize((8, 8), Image.BOX).getextrema()[1][1] < 4:
            img = None  # 全黑说明没抓到
    g32.DeleteObject(hbm)
    g32.DeleteDC(hdc)
    return img


def we_wallpaper_image():
    """Wallpaper Engine：从它的配置里找到当前壁纸文件，视频就抽一帧。"""
    import glob
    import shutil
    import subprocess
    import winreg
    inst = None
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\WallpaperEngine") as k:
            exe = winreg.QueryValueEx(k, "installPath")[0]
        inst = os.path.dirname(exe)
    except Exception:
        for cand in glob.glob(r"C:\Program Files (x86)\Steam\steamapps\common\wallpaper_engine") + \
                    glob.glob(r"D:\*\steamapps\common\wallpaper_engine") + \
                    glob.glob(r"E:\*\steamapps\common\wallpaper_engine"):
            if os.path.isdir(cand):
                inst = cand
                break
    if not inst:
        return None
    cfg = os.path.join(inst, "config.json")
    if not os.path.isfile(cfg):
        return None
    try:
        import json as _json
        with open(cfg, "r", encoding="utf-8") as f:
            data = _json.load(f)
    except Exception:
        return None
    path = None
    for _user, u in data.items():
        try:
            sel = u["general"]["wallpaperconfig"]["selectedwallpapers"]
            for mon in sel.values():
                f = mon.get("file")
                if f and os.path.isfile(f):
                    path = f
                    break
            if path:
                break
        except Exception:
            continue
    if not path:
        return None
    low = path.lower()
    if low.endswith((".mp4", ".webm", ".mov", ".avi", ".mkv")):
        exe = shutil.which("ffmpeg") or "ffmpeg"
        for ss in ("1", "0"):
            try:
                r = subprocess.run([exe, "-v", "error", "-ss", ss, "-i", path, "-frames:v", "1",
                                    "-f", "image2pipe", "-vcodec", "png", "-"],
                                   capture_output=True, timeout=25)
            except Exception:
                continue
            if r.returncode == 0 and r.stdout:
                return Image.open(io.BytesIO(r.stdout)).convert("RGB")
        return None
    if low.endswith((".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")):
        try:
            return Image.open(path).convert("RGB")
        except Exception:
            return None
    for name in ("preview.jpg", "preview.png", "preview.gif"):
        pv = os.path.join(os.path.dirname(path), name)
        if os.path.isfile(pv):
            try:
                return Image.open(pv).convert("RGB")
            except Exception:
                pass
    return None


def fill_cover(img, w, h):
    iw, ih = img.size
    scale = max(w / iw, h / ih)
    rs = img.resize((max(1, int(iw * scale + 0.5)), max(1, int(ih * scale + 0.5))), Image.LANCZOS)
    left, top = (rs.size[0] - w) // 2, (rs.size[1] - h) // 2
    return rs.crop((left, top, left + w, top + h))


def stage_from_wallpaper(w, h, dim=1.0):
    """背景 = 桌面壁纸原图（不虚化）。优先抓壁纸层，其次用壁纸文件。"""
    from PIL import ImageEnhance
    img, src = we_wallpaper_image(), ""
    if img is not None:
        src = "Wallpaper Engine 壁纸原图（未虚化）"
    hwnd = None if img is not None else find_wallpaper_hwnd()
    if hwnd:
        img = grab_window(hwnd, w, h)
        if img is not None:
            src = "壁纸层原图（未虚化）"
    if img is None:
        img, style = current_wallpaper()
        if img is not None:
            iw, ih = img.size
            scale = max(w / iw, h / ih) if style == "10" else min(w / iw, h / ih)
            rs = img.resize((max(1, int(iw * scale)), max(1, int(ih * scale))), Image.LANCZOS)
            left, top = (rs.size[0] - w) // 2, (rs.size[1] - h) // 2
            img = rs.crop((left, top, left + w, top + h))
            src = "壁纸文件（未虚化）"
    if img is None:
        return build_background(w, h)[0], build_background(w, h)[1], True, "纯色兜底"
    if img.size != (w, h):
        img = fill_cover(img, w, h)
    if dim != 1.0:
        img = ImageEnhance.Brightness(img).enhance(dim)
    hdc, hbm, bits = make_dib(w, h)
    ctypes.memmove(bits, img.convert("RGBA").tobytes("raw", "BGRA"), w * h * 4)
    return hdc, hbm, True, src


def real_icon_px():
    """读取资源管理器里桌面图标的实际像素尺寸（含 DPI 缩放）。"""
    import winreg
    size = 48
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\Shell\Bags\1\Desktop") as k:
            size = int(winreg.QueryValueEx(k, "IconSize")[0])
    except OSError:
        pass
    dpi = 96
    try:
        u32.GetDpiForWindow.restype = wt.UINT
        u32.GetDpiForWindow.argtypes = [wt.HWND]
        d = u32.GetDpiForWindow(u32.GetDesktopWindow())
        if d:
            dpi = d
    except Exception:
        pass
    return max(24, int(round(size * dpi / 96.0)))


ANGLES = (0.0, 16.0, -16.0, 33.0, -33.0)


def build_sprite_images(icon_imgs, cell, mult=0.95):
    base = max(24, int(round(cell * mult)))
    inner = max(18, int(round(base * 0.95)))
    out = []
    for img in icon_imgs:
        for ang in ANGLES:
            im = img.resize((inner, inner), Image.LANCZOS)
            if ang:
                im = im.rotate(ang, resample=Image.BICUBIC, expand=False)
            canvas = Image.new("RGBA", (base, base), (0, 0, 0, 0))
            canvas.paste(im, ((base - inner) // 2, (base - inner) // 2), im)
            out.append(canvas)
    return out, base


def build_sprites(icon_imgs, cell, mult=0.95):
    pil_sprites, base = build_sprite_images(icon_imgs, cell, mult)
    return [pil_to_dib(c) for c in pil_sprites], base


def plan_cells(cols, rows, n_sprites, cell):
    """每格固定一个精灵、偏移与缩放，避免逐帧闪烁。"""
    plan = []
    for c in range(cols * rows):
        rnd = random.Random(0x9E3779B1 ^ (c * 2654435761))
        sp = rnd.randrange(n_sprites) if n_sprites else 0
        dx = rnd.uniform(-0.30, 0.30) * cell
        dy = rnd.uniform(-0.30, 0.30) * cell
        sc = rnd.uniform(0.92, 1.08)
        plan.append((sp, dx, dy, sc))
    return plan


def main():
    test_seconds = None
    if "--hidden" in sys.argv:
        test_seconds = float(sys.argv[sys.argv.index("--hidden") + 1]) if sys.argv[-1] != "--hidden" else 1.5
    if "--seconds" in sys.argv:
        test_seconds = float(sys.argv[sys.argv.index("--seconds") + 1])
    cell_arg = int(sys.argv[sys.argv.index("--cell") + 1]) if "--cell" in sys.argv else 0
    icon_px = int(sys.argv[sys.argv.index("--icon-px") + 1]) if "--icon-px" in sys.argv else 0

    with open(os.path.join(ASSET, "frames.json"), "r", encoding="utf-8") as f:
        meta = json.load(f)
    cols, rows, fps = meta["cols"], meta["rows"], meta["fps"]
    with open(os.path.join(ASSET, "frames.bin"), "rb") as f:
        data = f.read()
    nbytes = (cols * rows + 7) // 8
    total = len(data) // nbytes

    wa = RECT()
    u32.SystemParametersInfoW(0x0030, 0, ctypes.byref(wa), 0)
    sw, sh = wa.right - wa.left, wa.bottom - wa.top
    cell = cell_arg or min(sw // cols, sh // rows)
    grid_w, grid_h = cols * cell, rows * cell
    ox = wa.left + (sw - grid_w) // 2
    oy = wa.top + (sh - grid_h) // 2
    print("grid %dx%d cell=%d window=%dx%d frames=%d fps=%d"
          % (cols, rows, cell, sw, sh, total, fps))

    icon_list = iconsmod.load_icons()
    if not icon_list:
        print("没有取到桌面图标，退出")
        return
    print("icons=%d" % len(icon_list))
    if "--sprite" in sys.argv:
        sprite_mult = float(sys.argv[sys.argv.index("--sprite") + 1])
    else:
        px = icon_px or real_icon_px()
        sprite_mult = px / float(cell)
        print("icon_px=%d（与桌面图标同尺寸）" % px)
    sprites, base = build_sprites([im for _, im in icon_list], cell, sprite_mult)
    plan = plan_cells(cols, rows, len(sprites), cell)
    print("sprites=%d base=%d" % (len(sprites), base))

    dim = float(sys.argv[sys.argv.index("--dim") + 1]) if "--dim" in sys.argv else 1.0
    if "--blur" in sys.argv:
        bg_hdc, bg_hbm, ok_bg = capture_stage(sw, sh, wa.left, wa.top)
        print("背景：抓屏虚化" if ok_bg else "背景：抓屏失败，改用壁纸文件")
        if not ok_bg:
            bg_hdc, bg_hbm, _ = build_background(sw, sh)
    else:
        bg_hdc, bg_hbm, ok_bg, bg_src = stage_from_wallpaper(sw, sh, dim)
        print("背景：%s" % bg_src)
    hdc_win, hbm_win, bits_win = make_dib(sw, sh)
    hfont = g32.GetStockObject(17)
    g32.SelectObject(hdc_win, hfont)

    if "--dump" in sys.argv:
        bfd = BLENDFUNCTION(0, 0, 255, 1)
        fi = int(float(sys.argv[sys.argv.index("--dump") + 1]) * fps) % total
        okb = g32.BitBlt(hdc_win, 0, 0, sw, sh, bg_hdc, 0, 0, SRCCOPY)
        mask = int.from_bytes(data[fi * nbytes:(fi + 1) * nbytes], "little")
        n_lit, n_ok = 0, 0
        for c in range(cols * rows):
            if not (mask >> c) & 1:
                continue
            n_lit += 1
            sp, dx, dy, sc = plan[c]
            sdc, _sb, (bw, bh) = sprites[sp]
            w = int(base * sc)
            x = ox + (c % cols) * cell + cell // 2 + int(dx) - w // 2
            y = oy + (c // cols) * cell + cell // 2 + int(dy) - w // 2
            n_ok += 1 if msimg.AlphaBlend(hdc_win, x, y, w, w, sdc, 0, 0, bw, bh, bfd) else 0
        raw = ctypes.string_at(bits_win, sw * sh * 4)
        im = Image.frombuffer("RGBA", (sw, sh), raw, "raw", "BGRA", 0, 1).convert("RGB")
        im.resize((sw // 2, sh // 2), Image.LANCZOS).save(os.path.join(DATA, "dump.png"))
        print("dump frame=%d lit=%d blend_ok=%d bitblt=%d" % (fi, n_lit, n_ok, okb))
        return

    small = "--small" in sys.argv
    vw, vh = (640, 360) if small else (sw, sh)

    WNDPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)
    state = {"done": False}

    def blit(hwnd):
        hdc_dst = u32.GetDC(hwnd)
        g32.BitBlt(hdc_dst, 0, 0, vw, vh, hdc_win, 0, 0, SRCCOPY)
        u32.ReleaseDC(hwnd, hdc_dst)

    def wndproc(hwnd, msg, wp, lp):
        if msg == WM_ERASEBKGND:
            return 1
        if msg == WM_PAINT:
            blit(hwnd)
            u32.ValidateRect(hwnd, None)
            return 0
        if msg in (WM_LBUTTONDOWN, WM_RBUTTONDOWN):
            state["done"] = True
            return 0
        if msg == WM_KEYDOWN and wp == VK_ESCAPE:
            state["done"] = True
            return 0
        if msg == WM_DESTROY:
            u32.PostQuitMessage(0)
            return 0
        return u32.DefWindowProcW(hwnd, msg, wp, lp)

    wproc = WNDPROC(wndproc)
    hinst = u32.GetModuleHandleW(None)
    clsname = "BadAppleIconStage"
    wc = WNDCLASSEXW()
    wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wc.lpfnWndProc = ctypes.cast(wproc, ctypes.c_void_p)
    wc.hInstance = hinst
    wc.hCursor = u32.LoadCursorW(None, H(32512))
    wc.lpszClassName = clsname
    if not u32.RegisterClassExW(ctypes.byref(wc)):
        print("RegisterClass 失败 err=%d" % ctypes.get_last_error())
        return

    WS_POPUP = 0x80000000
    if small:
        exstyle, style, wx, wy = 0, 0x00CF0000, 100, 100
    else:
        exstyle, style, wx, wy = 0x00000008 | 0x00000080, WS_POPUP, wa.left, wa.top
    hwnd = u32.CreateWindowExW(exstyle, clsname, "Bad Apple on Desktop", style,
                               wx, wy, vw, vh, None, None, hinst, None)
    if not hwnd:
        print("CreateWindow 失败 err=%d" % ctypes.get_last_error())
        return
    g32.BitBlt(hdc_win, 0, 0, sw, sh, bg_hdc, 0, 0, SRCCOPY)

    hidden = "--hidden" in sys.argv
    if not hidden:
        u32.ShowWindow(hwnd, SW_SHOWNOACTIVATE)
    u32.UpdateWindow(hwnd)

    bf = BLENDFUNCTION(0, 0, 255, 1)
    msg = MSG()
    audio = None
    if hidden:
        pass
    elif "--mute" in sys.argv:
        print("音轨：静音（--mute）")
    else:
        wav = ensure_audio_wav()
        audio = start_audio(wav)
        print("音轨：%s" % ("已开启" if audio else "开启失败（缺 ffmpeg 或源文件）"))
    start = time.perf_counter()
    last_frame = -1
    frames_drawn = 0

    try:
        while not state["done"]:
            while u32.PeekMessageW(ctypes.byref(msg), None, 0, 0, PM_REMOVE):
                if msg.message == 0x0012:
                    state["done"] = True
                    break
                u32.TranslateMessage(ctypes.byref(msg))
                u32.DispatchMessageW(ctypes.byref(msg))
            if state["done"]:
                break

            elapsed = time.perf_counter() - start
            if test_seconds is not None and elapsed > test_seconds:
                break
            if elapsed > 0.35 and (u32.GetAsyncKeyState(VK_ESCAPE) & 0x8000):
                break

            fi = int(elapsed * fps) % total
            if fi == last_frame:
                time.sleep(0.002)
                continue
            last_frame = fi
            frames_drawn += 1

            g32.BitBlt(hdc_win, 0, 0, sw, sh, bg_hdc, 0, 0, SRCCOPY)

            mask = int.from_bytes(data[fi * nbytes:(fi + 1) * nbytes], "little")
            for c in range(cols * rows):
                if not (mask >> c) & 1:
                    continue
                sp, dx, dy, sc = plan[c]
                sdc, _shbm, (bw, bh) = sprites[sp]
                w = int(base * sc)
                h = w
                x = ox + (c % cols) * cell + cell // 2 + int(dx) - w // 2
                y = oy + (c // cols) * cell + cell // 2 + int(dy) - h // 2
                msimg.AlphaBlend(hdc_win, x, y, w, h, sdc, 0, 0, bw, bh, bf)

            if elapsed < 6.0:
                hint = "Bad Apple!!  ·  Esc 退出"
                g32.SetBkMode(hdc_win, 1)
                g32.SetTextColor(hdc_win, 0x00FFFFFF)
                g32.TextOutW(hdc_win, ox + 10, oy + grid_h - 26, hint, len(hint))

            hdc_dst = u32.GetDC(hwnd)
            g32.BitBlt(hdc_dst, 0, 0, vw, vh, hdc_win, 0, 0, SRCCOPY)
            u32.ReleaseDC(hwnd, hdc_dst)

    finally:
        stop_audio(audio)
        if hidden:
            hdc_w = u32.GetDC(hwnd)
            hdc_chk, hbm_chk, bits_chk = make_dib(sw, sh)
            okc = g32.BitBlt(hdc_chk, 0, 0, sw, sh, hdc_w, 0, 0, SRCCOPY)
            u32.ReleaseDC(hwnd, hdc_w)
            rawc = ctypes.string_at(bits_chk, sw * sh * 4)
            imc = Image.frombuffer("RGBA", (sw, sh), rawc, "raw", "BGRA", 0, 1).convert("RGB")
            px = imc.resize((1, 1), Image.LANCZOS).getpixel((0, 0))
            print("winDC blit ok=%d mean=%s" % (okc, px))
            imc.resize((sw // 2, sh // 2), Image.LANCZOS).save(os.path.join(DATA, "window.png"))
            g32.DeleteObject(hbm_chk)
            g32.DeleteDC(hdc_chk)
            raw = ctypes.string_at(bits_win, sw * sh * 4)
            Image.frombuffer("RGBA", (sw, sh), raw, "raw", "BGRA", 0, 1) \
                .convert("RGB").resize((sw // 2, sh // 2), Image.LANCZOS) \
                .save(os.path.join(DATA, "hidden.png"))
            print("hidden dump saved")
        u32.DestroyWindow(hwnd)
        for sdc, shbm, _ in sprites:
            g32.DeleteObject(shbm)
            g32.DeleteDC(sdc)
        g32.DeleteObject(hbm_win)
        g32.DeleteDC(hdc_win)
        g32.DeleteObject(bg_hbm)
        g32.DeleteDC(bg_hdc)
        print("frames_drawn=%d  用时 %.1fs" % (frames_drawn, time.perf_counter() - start))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        try:
            with open(os.path.join(DATA, "error.log"), "w", encoding="utf-8") as f:
                f.write(traceback.format_exc())
        except Exception:
            pass
        raise

