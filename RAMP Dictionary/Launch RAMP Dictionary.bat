@echo off
title RAMP Reports Dictionary

cd /d "%~dp0"

python --version >nul 2>&1

if errorlevel 1 (
    cls
    echo ============================================================
    echo                Welcome to RAMP Reports Dictionary
    echo ============================================================
    echo.
    echo It looks like Python is not installed on this computer.
    echo.
    echo Don't worry, we'll help you get set up.
    echo.
    echo 1. Download and install Python using the link below.
    echo 2. During installation, tick:
    echo.
    echo    [x] Add Python to PATH
    echo.
    echo 3. Once installed, run this launcher again.
    echo.
    echo Python Download:
    echo https://www.python.org/ftp/python/3.14.7/python-3.14.7-amd64.exe
    echo.
    echo Thank you for using the RAMP Reports Dictionary!
    echo ============================================================
    echo.

    start "" "https://www.python.org/ftp/python/3.14.7/python-3.14.7-amd64.exe"

    pause
    exit /b
)

echo.
echo ============================================================
echo           Starting RAMP Reports Dictionary...
echo ============================================================
echo.

python -m pip install --quiet pandas openpyxl streamlit

python -m streamlit run app.py