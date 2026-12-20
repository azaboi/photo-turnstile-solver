@echo off
chcp 65001 >nul
cd /d "%~dp0core"
py ocr_api.py
echo.
pause
