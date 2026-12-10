@echo off
setlocal EnableExtensions
title HRT Bin Patcher - EXE Build

cd /d "%~dp0"

set "PY_SCRIPT=%~dp0hrt_bin_patcher_gui.py"
set "LOGO=%~dp0hrt_logo.png"
set "ICON=%~dp0hrt_logo.ico"
set "DIST=%~dp0dist"
set "BUILD=%~dp0build"
set "EXE=%DIST%\HRT_Bin_Patcher.exe"

echo ============================================================
echo   HRT Bin Patcher - EXE Build
echo ============================================================
echo.

if not exist "%PY_SCRIPT%" (
    echo [FEHLER] hrt_bin_patcher_gui.py nicht gefunden.
    echo.
    pause
    exit /b 1
)

if not exist "%LOGO%" (
    echo [FEHLER] hrt_logo.png nicht gefunden.
    echo.
    pause
    exit /b 1
)

if not exist "%ICON%" (
    echo [FEHLER] hrt_logo.ico nicht gefunden.
    echo.
    pause
    exit /b 1
)

echo [1/3] Pruefe Python...
where py >nul 2>nul
if %errorlevel%==0 (
    set "PYCMD=py"
    goto :python_ok
)

where python >nul 2>nul
if %errorlevel%==0 (
    set "PYCMD=python"
    goto :python_ok
)

echo [FEHLER] Python wurde nicht gefunden.
echo Bitte Python installieren und "Add Python to PATH" aktivieren.
echo.
pause
exit /b 1

:python_ok
echo Python gefunden: %PYCMD%
echo.

echo [2/3] Installiere/aktualisiere PyInstaller...
%PYCMD% -m pip install --upgrade pyinstaller
if errorlevel 1 (
    echo.
    echo [FEHLER] PyInstaller konnte nicht installiert/aktualisiert werden.
    echo.
    pause
    exit /b 1
)

echo.
echo [3/3] Erstelle Onefile-EXE...
if exist "%BUILD%" rmdir /s /q "%BUILD%"
if exist "%DIST%" rmdir /s /q "%DIST%"

%PYCMD% -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onefile ^
    --windowed ^
    --name "HRT_Bin_Patcher" ^
    --icon "%ICON%" ^
    --add-data "%LOGO%;." ^
    "%PY_SCRIPT%"

if errorlevel 1 (
    echo.
    echo ============================================================
    echo [FEHLER] Der Build ist fehlgeschlagen.
    echo ============================================================
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo   BUILD ERFOLGREICH
echo ============================================================
echo.
echo EXE:
echo %EXE%
echo.
echo Das PNG-Logo wurde mit --add-data in die Onefile-EXE eingebettet.
echo Du brauchst neben der EXE keinen assets-Ordner.
echo.
echo Hinweis: hrt_logo.ico wird nur als Windows-EXE-Symbol verwendet.
echo.
pause
exit /b 0
