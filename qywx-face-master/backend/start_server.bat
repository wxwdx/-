@echo off
title Face Recognition Server

echo ================================================
echo Face Recognition WeChat Mini-Program Server
echo ================================================
echo.

cd /d %~dp0

echo Checking Python environment...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

echo.
echo Starting server...
python app.py

echo.
echo Press any key to exit...
pause >nul