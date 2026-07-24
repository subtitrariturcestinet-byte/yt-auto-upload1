@echo off
setlocal enabledelayedexpansion
title YouTube Auto Upload Agent - EXE Builder

echo ============================================
echo   YouTube Auto Upload Agent - EXE Builder
echo ============================================
echo.

REM --- Check Python is installed ---
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python nahi mila.
    echo Pehle https://python.org se Python install karo.
    echo Install karte waqt "Add Python to PATH" checkbox zaroor tick karna.
    echo.
    pause
    exit /b 1
)

echo [1/4] Python mil gaya. Version:
python --version
echo.

REM --- Install project dependencies ---
echo [2/4] Dependencies install ho rahi hain (thoda time lagega)...
python -m pip install --upgrade pip >nul
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Dependencies install nahi ho paayin. Upar wala error dekho.
    pause
    exit /b 1
)

REM --- Install PyInstaller ---
echo.
echo [3/4] PyInstaller install ho raha hai...
python -m pip install pyinstaller
if errorlevel 1 (
    echo [ERROR] PyInstaller install nahi ho saka.
    pause
    exit /b 1
)

REM --- Build the .exe ---
echo.
echo [4/4] .exe ban rahi hai (5-10 minute lag sakte hain)...
echo.

python -m PyInstaller ^
    --noconfirm ^
    --onefile ^
    --windowed ^
    --name YTAutoUploader ^
    --icon=assets\icon.ico ^
    --collect-submodules googleapiclient ^
    --collect-submodules google_auth_oauthlib ^
    --collect-submodules google.auth ^
    --hidden-import=PIL._tkinter_finder ^
    --hidden-import=gtts ^
    --hidden-import=pydub ^
    --hidden-import=moviepy.editor ^
    --hidden-import=whisper ^
    --hidden-import=cv2 ^
    gui_app.py

if errorlevel 1 (
    echo.
    echo [ERROR] Build fail ho gaya. Upar wala error dekho.
    pause
    exit /b 1
)

echo.
echo ============================================
echo   DONE!
echo   Standalone exe yahan hai: dist\YTAutoUploader.exe
echo.
echo   Ye abhi ek single .exe file hai. Ise ek asal
echo   "install karke use karo" software banane ke liye,
echo   ab build_installer.bat chalao.
echo ============================================
echo.
pause
