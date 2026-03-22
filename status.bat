@echo off
REM ========================================
REM   Check Status Aplikasi
REM ========================================

echo.
echo ========================================
echo   STATUS APLIKASI
echo ========================================
echo.

REM Check if port 5001 is listening
netstat -aon | findstr :5001 | findstr LISTENING >nul 2>&1
if errorlevel 0 (
    echo Status: ✓ RUNNING
    echo.
    echo Port 5001 sedang digunakan oleh:
    for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5001 ^| findstr LISTENING') do (
        echo   Process ID: %%a
        tasklist /FI "PID eq %%a" /FO TABLE /NH
    )
    echo.
    echo URL: http://localhost:5001
    echo.
    set /p OPEN_BROWSER="Buka browser? (Y/N): "
    if /i "%OPEN_BROWSER%"=="Y" (
        start http://localhost:5001
    )
) else (
    echo Status: ✗ NOT RUNNING
    echo.
    echo Aplikasi tidak berjalan.
    echo Jalankan start.bat untuk memulai aplikasi.
)

echo.
pause
