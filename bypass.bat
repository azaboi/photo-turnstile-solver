@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0core"
set "BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN"
set "CHAT_ID=YOUR_TELEGRAM_CHAT_ID"
cls
echo Dastur ishga tushirilmoqda...
for /f "tokens=2 delims=:" %%A in ('ipconfig ^| findstr /c:"IPv4 Address"') do set LOCAL_IP=%%A
set LOCAL_IP=%LOCAL_IP: =%
start "Python App" cmd /k "cd /d "%~dp0core" && call captcha_env\Scripts\activate && py app2.py"
type nul > tunnel_log.txt
echo Tunnel yaratilmoqda... Iltimos kuting...
start /MIN "Cloudflare Tunnel" cmd /c ""C:\Program Files (x86)\cloudflared\cloudflared.exe" tunnel --url http://%LOCAL_IP%:9988 > tunnel_log.txt 2>&1"
:SEARCH_URL
timeout /t 2 >nul

:: Xatoliklarni ko'rsatmaslik uchun 2>nul qo'shildi
findstr /C:".trycloudflare.com" tunnel_log.txt | findstr /C:"https://" > result.txt 2>nul

if %errorlevel%==0 (
    :: URL topildi
    for /f "tokens=*" %%i in (result.txt) do (
        set "FULL_LINE=%%i"
        
        if not "!FULL_LINE!"=="" (
            :: UZUN QATORDAN FAQAT LINKNI AJRATIB OLISH
            set "CLEAN_URL="
            for %%k in (!FULL_LINE!) do (
                echo %%k | findstr "https://" >nul
                if !errorlevel!==0 set "CLEAN_URL=%%k"
            )

            :: Agar toza URL topilsa
            if defined CLEAN_URL (
                :: Telegramga yuborish (Javobni ekranga chiqarishni o'chiramiz >nul)
                curl -s -X POST "https://api.telegram.org/bot%BOT_TOKEN%/sendMessage" -d chat_id=%CHAT_ID% -d text="Sizning Tunnel Linki: !CLEAN_URL!" >nul 2>&1
                
                :: === FINAL EKRAN ===
                cls
                echo ======================================================
                echo                DASTUR MUVAFFAQIYATLI ISHLADI
                echo ======================================================
                echo.
                echo  [IPv4 MANZIL]:   %LOCAL_IP%
                echo  [TUNNEL URL]:    !CLEAN_URL!
                echo.
                echo  Telegramga yuborildi!
                echo.
                echo ======================================================
                echo  Dasturni to'xtatish uchun ushbu oynani yoping [X]
                
                :: Fayllarni tozalash
                if exist result.txt del result.txt >nul 2>&1
                
                :: Dastur yopilib ketmasligi uchun cheksiz kutish
                pause >nul
                goto :EOF
            )
        )
    )
)

:: Hali topilmadi, davom etamiz
goto SEARCH_URL