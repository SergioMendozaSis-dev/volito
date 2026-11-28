@echo off
title VoloBot - Vision Artificial y Aforo
cd /d "%~dp0"
echo ========================================================
echo   VoloBot - Vision Artificial y Control de Aforo
echo ========================================================
echo Iniciando camara y seguimiento en tiempo real...
python run_camera.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] El detector se cerro o fallo con codigo %ERRORLEVEL%.
    pause
)
