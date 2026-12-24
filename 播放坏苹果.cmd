@echo off
chcp 65001 >nul
cd /d "%~dp0"
:: 播放坏苹果（桌面图标版）
:: Esc 退出；点一下画面也能退出
:: 可加参数：--cell 44（改格子大小）  --seconds 20（只播 20 秒）
py -3 badapple_play.py %*
if errorlevel 1 pause
