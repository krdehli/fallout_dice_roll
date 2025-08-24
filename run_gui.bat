@echo off
set VENV_DIR=venv

REM Check if python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH. Please install Python.
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist %VENV_DIR% (
    echo Creating virtual environment...
    python -m venv %VENV_DIR%
)

REM Install requirements
echo Installing requirements...
call %VENV_DIR%\Scripts\pip.exe install -r requirements.txt

REM Run the application
echo Starting Fallout Dice Roller...
call %VENV_DIR%\Scripts\python.exe fallout_gui.py
