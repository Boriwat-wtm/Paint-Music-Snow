@echo off
title AutoHeart Main Launcher
color 0B
echo ==================================================
echo       🎹 AutoHeart Bot Collection 🎹
echo ==================================================
echo.
echo Starting Modern Launcher...
echo.
cd /d "%~dp0"
python src\main_launcher_modern.py
echo.
echo ==================================================
echo ❌ Program closed or crashed.
echo See error message above (if any).
echo ==================================================
pause
