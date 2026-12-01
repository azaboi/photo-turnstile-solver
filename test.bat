@echo off
chcp 65001 >nul
cd /d "%~dp0"
call captcha_env\Scripts\activate
py test_solve.py %*
echo.
pause
