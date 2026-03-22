@echo off
echo ========================================
echo MySQL Database Restore
echo ========================================
echo.

if "%1"=="" (
    echo List available backups:
    echo.
    python restore_mysql.py
) else (
    python restore_mysql.py %1
)

echo.
pause
