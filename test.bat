@echo off
chcp 65001 >nul
cd /d "%~dp0core"
call captcha_env\Scripts\activate
py test_solve.py %*
echo.
pause
