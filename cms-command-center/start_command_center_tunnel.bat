@echo off
chcp 65001 >nul
title Eureka Command Center - Remote Tunnel (erkcheck.netlify.app)
cd /d "%~dp0"
"C:\Users\thuyn\AppData\Local\Programs\Python\Python311\python.exe" "%~dp0start_tunnel.py"
pause
