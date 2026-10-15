@echo off
title J.A.R.V.I.S. Protocol - Stark Industries
color 0B
echo =======================================================
echo          STARK INDUSTRIES // J.A.R.V.I.S. MARK VII
echo =======================================================
echo [INIT] Calibrating subroutines and neural voice...
echo [INIT] Starting tactical server on http://localhost:8000
echo.

cd /d "%~dp0"

start "" http://localhost:8000
python main.py

pause
