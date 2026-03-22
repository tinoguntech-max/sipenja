@echo off
REM ========================================
REM   Start Aplikasi Penilaian Kinerja 360
REM ========================================

echo.
echo ========================================
echo   START APLIKASI
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH!
    echo Please install Python first.
    pause
    exit /b 1
)

echo Memeriksa port 5001...
netstat -aon | findstr :5001 | findstr LISTENING >nul 2>&1
if errorlevel 0 (
    echo.
    echo ⚠️  WARNING: Port 5001 sudah digunakan!
    echo.
    set /p KILL_EXISTING="Hentikan aplikasi yang ada? (Y/N): "
    if /i "%KILL_EXISTING%"=="Y" (
        echo.
        echo Menghentikan aplikasi yang ada...
        for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5001 ^| findstr LISTENING') do (
            taskkill /F /PID %%a >nul 2>&1
        )
        timeout /t 2 /nobreak >nul
        echo ✓ Aplikasi lama dihentikan
        echo.
    ) else (
        echo.
        echo Dibatalkan. Silakan hentikan aplikasi yang ada terlebih dahulu.
        pause
        exit /b 1
    )
)

echo Starting aplikasi...
echo.

REM Start the application in a new window
start "Penilaian Kinerja 360" cmd /k "python app.py"

timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo   APLIKASI BERJALAN!
echo ========================================
echo.
echo URL: http://localhost:5001
echo.
echo Untuk melihat log, cek window "Penilaian Kinerja 360"
echo Untuk menghentikan, tutup window tersebut atau jalankan stop.bat
echo.

REM Ask if user wants to open browser
set /p OPEN_BROWSER="Buka browser? (Y/N): "
if /i "%OPEN_BROWSER%"=="Y" (
    echo.
    echo Membuka browser...
    start http://localhost:5001
)

echo.
pause
