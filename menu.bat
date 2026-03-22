@echo off
REM ========================================
REM   Menu Utama - Penilaian Kinerja 360
REM ========================================

:MENU
cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                                                            ║
echo ║        PENILAIAN KINERJA 360° - CONTROL PANEL             ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo   1. Start Aplikasi
echo   2. Stop Aplikasi
echo   3. Restart Aplikasi
echo   4. Check Status
echo   5. View Database
echo   6. Open Browser
echo   7. View Logs
echo   8. Backup Database
echo   0. Exit
echo.
echo ════════════════════════════════════════════════════════════
echo.

set /p CHOICE="Pilih menu (0-8): "

if "%CHOICE%"=="1" goto START
if "%CHOICE%"=="2" goto STOP
if "%CHOICE%"=="3" goto RESTART
if "%CHOICE%"=="4" goto STATUS
if "%CHOICE%"=="5" goto DATABASE
if "%CHOICE%"=="6" goto BROWSER
if "%CHOICE%"=="7" goto LOGS
if "%CHOICE%"=="8" goto BACKUP
if "%CHOICE%"=="0" goto EXIT

echo.
echo ❌ Pilihan tidak valid!
timeout /t 2 /nobreak >nul
goto MENU

:START
cls
echo.
echo ════════════════════════════════════════════════════════════
echo   STARTING APPLICATION...
echo ════════════════════════════════════════════════════════════
echo.
call start.bat
goto MENU

:STOP
cls
echo.
echo ════════════════════════════════════════════════════════════
echo   STOPPING APPLICATION...
echo ════════════════════════════════════════════════════════════
echo.
call stop.bat
goto MENU

:RESTART
cls
echo.
echo ════════════════════════════════════════════════════════════
echo   RESTARTING APPLICATION...
echo ════════════════════════════════════════════════════════════
echo.
call restart.bat
goto MENU

:STATUS
cls
echo.
echo ════════════════════════════════════════════════════════════
echo   APPLICATION STATUS
echo ════════════════════════════════════════════════════════════
echo.
call status.bat
goto MENU

:DATABASE
cls
echo.
echo ════════════════════════════════════════════════════════════
echo   DATABASE VIEWER
echo ════════════════════════════════════════════════════════════
echo.
python db_viewer.py
pause
goto MENU

:BROWSER
cls
echo.
echo ════════════════════════════════════════════════════════════
echo   OPENING BROWSER...
echo ════════════════════════════════════════════════════════════
echo.
start http://localhost:5001
echo ✓ Browser opened!
timeout /t 2 /nobreak >nul
goto MENU

:LOGS
cls
echo.
echo ════════════════════════════════════════════════════════════
echo   APPLICATION LOGS
echo ════════════════════════════════════════════════════════════
echo.
echo Cek window "Penilaian Kinerja 360" untuk melihat logs.
echo.
echo Jika window tidak ada, aplikasi mungkin tidak berjalan.
echo Jalankan "Start Aplikasi" terlebih dahulu.
echo.
pause
goto MENU

:BACKUP
cls
echo.
echo ════════════════════════════════════════════════════════════
echo   BACKUP DATABASE
echo ════════════════════════════════════════════════════════════
echo.

REM Create backup folder if not exists
if not exist backups mkdir backups

REM Generate backup filename with timestamp
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set BACKUP_FILE=backups\backup_%datetime:~0,8%_%datetime:~8,6%.db

REM Copy database
copy instance\penilaian_360.db "%BACKUP_FILE%" >nul 2>&1

if errorlevel 0 (
    echo ✓ Backup berhasil!
    echo.
    echo File: %BACKUP_FILE%
    echo.
    dir "%BACKUP_FILE%" | findstr /V "Volume Directory"
) else (
    echo ❌ Backup gagal!
    echo Pastikan database file ada di instance\penilaian_360.db
)

echo.
pause
goto MENU

:EXIT
cls
echo.
echo ════════════════════════════════════════════════════════════
echo   Terima kasih!
echo ════════════════════════════════════════════════════════════
echo.
timeout /t 2 /nobreak >nul
exit
