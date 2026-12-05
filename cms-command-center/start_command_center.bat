@echo off
chcp 65001 >nul
title Eureka Command Center (http://127.0.0.1:8787)
cd /d "%~dp0"

echo ============================================================
echo   EUREKA COMMAND CENTER - Dang khoi dong tren 127.0.0.1:8787
echo ============================================================
start "" http://127.0.0.1:8787
"C:\Users\thuyn\AppData\Local\Programs\Python\Python311\python.exe" "%~dp0server.py"
pause
