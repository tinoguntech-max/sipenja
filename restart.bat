@echo off
REM ========================================
REM   Restart Aplikasi Penilaian Kinerja 360
REM ========================================

echo.
echo ========================================
echo   RESTART APLIKASI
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

echo [1/3] Stopping existing application...
echo.

REM Kill any existing Python process running app.py on port 5001
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5001 ^| findstr LISTENING') do (
    echo   Killing process ID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

REM Also try to kill by process name if running in cmd window
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Penilaian Kinerja 360*" >nul 2>&1

echo   ✓ Stopped existing processes
timeout /t 2 /nobreak >nul

echo.
echo [2/3] Cleaning up...
REM Clean up any temporary files or cache if needed
if exist __pycache__ (
    rmdir /s /q __pycache__ >nul 2>&1
)
echo   ✓ Cleanup complete

echo.
echo [3/3] Starting application...
echo.

REM Start the application in a new window
start "Penilaian Kinerja 360" cmd /k "python app.py"

timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo   APPLICATION RESTARTED!
echo ========================================
echo.
echo Aplikasi berjalan di: http://localhost:5001
echo.
echo Untuk melihat log, cek window "Penilaian Kinerja 360"
echo Untuk menghentikan, tutup window tersebut atau tekan Ctrl+C
echo.

REM Ask if user wants to open browser
set /p OPEN_BROWSER="Buka browser? (Y/N): "
if /i "%OPEN_BROWSER%"=="Y" (
    echo.
    echo Membuka browser...
    start http://localhost:5001
    timeout /t 2 /nobreak >nul
)

echo.
echo Selesai!
echo.
pause
