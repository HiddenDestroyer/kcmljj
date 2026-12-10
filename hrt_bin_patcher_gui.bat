@echo off
setlocal
title HRT Bin Patcher - GUI Starter

set "SCRIPT_DIR=%~dp0"
set "PY_SCRIPT=%SCRIPT_DIR%hrt_bin_patcher_gui.py"

echo Suche Python...
echo.

if not exist "%PY_SCRIPT%" (
    echo [FEHLER] hrt_bin_patcher_gui.py wurde nicht im selben Ordner gefunden:
    echo          %PY_SCRIPT%
    echo.
    echo Bitte diese .bat-Datei in denselben Ordner legen wie hrt_bin_patcher_gui.py
    echo.
    pause
    exit /b 1
)

set "PYCMD="

where python >nul 2>nul
if %errorlevel%==0 (
    set "PYCMD=python"
    goto :found
)

where py >nul 2>nul
if %errorlevel%==0 (
    set "PYCMD=py"
    goto :found
)

echo [FEHLER] Python wurde nicht gefunden ^(weder "python" noch "py" im PATH^).
echo.
echo Bitte Python installieren: https://www.python.org/downloads/
echo Wichtig: Beim Setup unten "Add Python to PATH" ankreuzen!
echo.
pause
exit /b 1

:found
echo Python gefunden: %PYCMD%
echo Starte GUI...
echo.

rem Wichtig: OHNE pythonw und OHNE "start", damit Fehler/Tracebacks
rem in diesem Fenster sichtbar bleiben.
%PYCMD% "%PY_SCRIPT%"
set "EXITCODE=%errorlevel%"

echo.
if not "%EXITCODE%"=="0" (
    echo ============================================================
    echo  Das Programm wurde mit einem Fehler beendet ^(Code %EXITCODE%^).
    echo  Siehe Fehlermeldung/Traceback oben.
    echo ============================================================
) else (
    echo Programm normal beendet.
)

echo.
pause
