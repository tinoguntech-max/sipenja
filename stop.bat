@echo off
REM ========================================
REM   Stop Aplikasi Penilaian Kinerja 360
REM ========================================

echo.
echo ========================================
echo   STOP APLIKASI
echo ========================================
echo.

echo Menghentikan aplikasi...
echo.

REM Kill any existing Python process running on port 5001
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5001 ^| findstr LISTENING') do (
    echo   Stopping process ID: %%a
    taskkill /F /PID %%a >nul 2>&1
    if errorlevel 0 (
        echo   ✓ Process %%a stopped
    )
)

REM Also try to kill by window title
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Penilaian Kinerja 360*" >nul 2>&1

timeout /t 1 /nobreak >nul

echo.
echo ========================================
echo   APLIKASI DIHENTIKAN
echo ========================================
echo.
pause
