@echo off
chcp 65001 >nul
cd /d "%~dp0"

:: 需要同目录已有 frames.bin / frames.json（用 build_frames.py 生成）
if not exist frames.bin (
    echo 缺少 frames.bin，请先运行： py -3 build_frames.py "你的视频.mp4" --fps 20
    pause
    exit /b 1
)

set EXTRA=
if exist badapple_audio.wav set EXTRA=--add-data "badapple_audio.wav;."

py -3 -m PyInstaller --noconfirm --onefile --noconsole ^
    --name BadAppleDesktopIcons ^
    --add-data "frames.bin;." ^
    --add-data "frames.json;." ^
    %EXTRA% ^
    badapple_play.py
if errorlevel 1 (
    echo 打包失败
    pause
    exit /b 1
)

echo.
echo 完成： dist\BadAppleDesktopIcons.exe
pause
