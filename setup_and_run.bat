@echo off
setlocal
echo ===================================================
echo Real-Time Safety Helmet Detection System Setup
echo ===================================================

set PYTHON_CMD=python

:: Check if standard python command exists
python --version >nul 2>&1
if not errorlevel 1 goto env_check

:: Try 'py' launcher (common on Windows)
py --version >nul 2>&1
if not errorlevel 1 (
    set PYTHON_CMD=py
    goto env_check
)

echo [ERROR] Python is not installed or not added to PATH.
echo Please install Python 3.7+ from python.org and try again.
pause
exit /b 1

:env_check
:: Check if virtual environment already exists
if exist "venv\Scripts\activate" (
    echo Virtual environment already exists. Skipping installation!
    call venv\Scripts\activate
    goto run_app
)

echo Creating virtual environment for the first time...
%PYTHON_CMD% -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment. 
    echo This usually means your Python installation is corrupted or missing "ensurepip".
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing requirements...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [WARNING] Failed to install requirements normally. 
    echo Trying alternative installation method...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install requirements. Please check your internet connection.
        pause
        exit /b 1
    )
)

:run_app
echo ===================================================
echo Starting Detection System... (Press 'q' to quit)
echo ===================================================
python Helmet_Detection.py

echo.
echo Closing environment...
call deactivate
pause
