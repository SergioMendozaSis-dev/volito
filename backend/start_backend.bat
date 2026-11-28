@echo off
title VoloBot IoT Backend Server
cd /d "%~dp0"
echo ========================================================
echo   Iniciando VoloBot IoT Server (FastAPI + RAG + Dashboard)
echo ========================================================
python -m uvicorn main:app --host 0.0.0.0 --port 8001
