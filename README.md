# Bad Apple!! on Desktop Icons

用桌面图标拼出 **Bad Apple!!**。图标保留形状、随机旋转、互相重叠，靠边角拼成画面，不是方格马赛克。

![preview](docs/preview.png)

图标大小 = 桌面真实大小（`IconSize` × DPI），背景 = 你当前的壁纸原图。

**不动任何真实图标，不改系统设置**：只是在桌面上盖一个自绘窗口，关掉就没了。

## 用法

下载 [Releases](../../releases) 里的 `BadAppleDesktopIcons.exe`，双击运行。`Esc` 或点一下退出。

跑源码：

```cmd
py -3 -m pip install pillow
py -3 build_frames.py "你的视频.mp4" --fps 20
py -3 badapple_play.py
```

## 参数

```cmd
--cell 36        更细的网格（默认 48x27）
--icon-px 60     手动指定图标像素大小
--sprite 1.2     图标叠得更狠
--dim 0.8        壁纸压暗
--blur           背景改成抓屏虚化
--mute           静音
--seconds 20     只播 20 秒
--dump 95        离线导出第 95 秒的画面，不开窗
```

## 文件

| 文件 | 作用 |
|---|---|
| `badapple_play.py` | 播放器（取图标 → 合成 → 铺窗口） |
| `icons.py` | 取桌面文件的高清图标 |
| `build_frames.py` | 视频抽成二值帧（`frames.bin` + `frames.json`） |
| `preview.py` / `gif_preview.py` | 离线静帧 / GIF |
| `build_exe.cmd` | PyInstaller 打包 |

`frames.bin`、`badapple_audio.wav` 不进仓库，自己用 `build_frames.py` 生成。

## 注意

- 仅 Windows、仅主显示器、20fps
- 播放期间动态壁纸定格
- 代码 MIT；《Bad Apple!!》版权归原作者，仓库不含视频源
