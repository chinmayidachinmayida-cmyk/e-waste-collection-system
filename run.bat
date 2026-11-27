@echo off
title EcoCycle - E-Waste Collection System
echo ========================================================
echo   EcoCycle: E-Waste Collection System (College Project)
echo ========================================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not found in PATH!
    echo Trying direct path C:\Python314\python.exe ...
    if exist "C:\Python314\python.exe" (
        set "PY_CMD=C:\Python314\python.exe"
    ) else (
        echo Please ensure Python 3 is installed and added to PATH.
        pause
        exit /b 1
    )
) else (
    set "PY_CMD=python"
)

echo Starting Flask Application...
echo Open your browser at: http://127.0.0.1:5000
echo Admin Portal: http://127.0.0.1:5000/admin/login
echo.
%PY_CMD% app.py
pause
