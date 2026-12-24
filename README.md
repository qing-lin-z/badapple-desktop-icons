# Bad Apple!! on Desktop Icons · 桌面图标坏苹果

用你自己桌面上真实的文件图标，拼出 **Bad Apple!!** 的每一帧。

图标保留自身形状、随机旋转、随机缩放、互相压边压角地重叠堆叠，靠图标的边和空隙拼出画面——
不是规整的方格马赛克。图标大小取自系统真实值（`IconSize` × DPI 缩放），
和你在桌面上看到的图标一模一样；背景直接用你当前的壁纸原图，不虚化。

![preview](docs/preview.png)

## 它怎么做到不弄乱桌面

程序**从不移动、隐藏、改名或删除任何真实图标，也不改系统任何设置**。

它只做一件事：开一个自己的窗口（`WS_POPUP` + 置顶 + 不抢焦点）盖在桌面上，
先铺一张壁纸背景把真实图标盖住，再在上面画图标的副本。窗口随进程消失：

- 正常退出、程序报错、任务管理器结束、断电——桌面都是原样；
- 没有任何"需要恢复"的残留，也不需要重启资源管理器。

> 这个思路参考了 [jiafufang63-cpu/DesktopDance](https://github.com/jiafufang63-cpu/DesktopDance)
> 的实现方式（自绘窗口而非移动真实图标），代码为独立实现。

## 用法

### 方式一：下载 exe（免安装）

从 Releases 下载 `BadAppleDesktopIcons.exe`，双击运行。

- `Esc` 或点一下画面 → 退出
- 默认随画面播放音轨，`--mute` 静音

### 方式二：跑源码

```cmd
py -3 -m pip install pillow
py -3 build_frames.py "你的视频.mp4" --fps 20
py -3 badapple_play.py
```

第一次运行会把音轨转成 `badapple_audio.wav` 缓存在同目录。

## 参数

```cmd
badapple_play.py                      默认 48x27 网格，图标 = 桌面真实尺寸
badapple_play.py --cell 64            格子更大（画面更粗）
badapple_play.py --cell 36            格子更小（画面更细）
badapple_play.py --icon-px 60         手动指定图标像素大小（默认自动读系统值）
badapple_play.py --sprite 1.2         图标放大到 1.2 格宽（重叠更狠）
badapple_play.py --dim 0.8            壁纸压暗到 80%（默认 1.0 原样）
badapple_play.py --blur               把背景改成"抓屏虚化"
badapple_play.py --mute               不放声音
badapple_play.py --seconds 20         只播 20 秒
badapple_play.py --small              开 640x360 小窗口（调试用）
badapple_play.py --dump 95            离线合成第 95 秒的画面成 PNG，不开窗
```

## 背景从哪来

1. Wallpaper Engine：读它配置里当前壁纸，视频壁纸就用 ffmpeg 抽一帧原画；
2. 否则读系统桌面壁纸文件，按"填充"方式铺满；
3. 都失败才退化成纯色底。

播放期间壁纸是定格的（动态壁纸不会跟着动），退出后恢复正常。

## 文件说明

| 文件 | 作用 |
|---|---|
| `badapple_play.py` | 播放器：取桌面图标 → 建精灵 → 铺窗口 → 按帧合成 |
| `icons.py` | 用 Shell 接口（`IShellItemImageFactory`）取桌面文件的高清图标 |
| `build_frames.py` | 把视频抽成 cols×rows 的二值帧（`frames.bin` + `frames.json`） |
| `preview.py` / `gif_preview.py` | 离线合成静帧 / GIF 预览，不开窗口 |
| `build_exe.cmd` | 用 PyInstaller 打包单文件 exe |

`frames.bin`、`frames.json`、`badapple_audio.wav` **不随仓库提供**，
用 `build_frames.py` 从你自己的视频生成。

## 打包 exe

```cmd
py -3 -m pip install pyinstaller pillow
build_exe.cmd
```

## 实现要点

- 合成缓冲用 `CreateDIBSection`（32bpp 顶朝下）而不是 `CreateCompatibleBitmap`——
  后者在无窗口 DC 上可能拿到 1bpp 单色位图，画面会变成纯黑白块。
- 图标用 `AlphaBlend`（`AC_SRC_ALPHA`，源图预乘 alpha）贴到缓冲，每格固定精灵与偏移，逐帧不抖动。
- 进程内声明 per-monitor DPI 感知（`SetProcessDpiAwarenessContext(-4)`），保证和 Explorer 坐标一致。
- 窗口 `WM_ERASEBKGND` 直接返回 1、`WM_PAINT` 重绘后 `ValidateRect`，避免重绘消息风暴把主循环饿死。
- 音轨用进程内 `winsound` 异步播放，关窗口/杀进程声音立刻停（不用外部播放器进程，避免孤儿进程）。

## 已知限制

- 只在主显示器播放；
- 播放期间动态壁纸定格；
- 图标数量受桌面现有文件数限制，会循环取用，同一图标会在多处出现；
- 20fps 播放（合成耗时约 35ms/帧）。

## 版权

代码以 MIT 协议开源。视频、音乐《Bad Apple!!》版权归原作者/版权方所有，
仓库中不提供视频源；若要再分发带内容的版本，请自行确认授权。
