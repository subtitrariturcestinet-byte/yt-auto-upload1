@echo off
setlocal enabledelayedexpansion
title YouTube Auto Upload Agent - Installer Builder

echo ============================================
echo   YouTube Auto Upload Agent - Installer Builder
echo ============================================
echo.

if not exist "dist\YTAutoUploader.exe" (
    echo [ERROR] dist\YTAutoUploader.exe nahi mili.
    echo Pehle build_exe.bat chalao, phir ye script chalao.
    echo.
    pause
    exit /b 1
)

REM --- Try to find Inno Setup's compiler (ISCC.exe) in common install locations ---
set "ISCC="
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles(x86)%\Inno Setup 5\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 5\ISCC.exe"

if "%ISCC%"=="" (
    echo [ERROR] Inno Setup nahi mila is computer par.
    echo.
    echo Inno Setup ek FREE tool hai jo asal Windows installer banata hai.
    echo Isse yahan se install karo (ek baar ka kaam^):
    echo     https://jrsoftware.org/isdl.php
    echo ^("Inno Setup" — sabse latest stable version download karo^)
    echo.
    echo Install karne ke baad ye script dobara chalao.
    echo.
    pause
    exit /b 1
)

echo Inno Setup mil gaya: %ISCC%
echo.
echo Installer ban raha hai...
"%ISCC%" "installer.iss"

if errorlevel 1 (
    echo.
    echo [ERROR] Installer build fail ho gaya. Upar wala error dekho.
    pause
    exit /b 1
)

echo.
echo ============================================
echo   DONE!
echo   Aapka asal installer yahan hai:
echo   installer_output\YTAutoUploader_Setup.exe
echo.
echo   Isi file ko double-click karo — normal software jaisa
echo   install wizard khulega (Next -^> Next -^> Install),
echo   Start Menu shortcut banega, aur Control Panel se
echo   "Add or Remove Programs" mein bhi dikhega/uninstall ho sakega.
echo.
echo   Ye "YTAutoUploader_Setup.exe" hi wo file hai jo aap
echo   doston/team ko share kar sakte ho — unhe Python ya
echo   koi build step nahi karna padega, seedha install karenge.
echo ============================================
echo.
pause
