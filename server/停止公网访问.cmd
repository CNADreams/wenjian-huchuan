@echo off
title public-access-stop
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0public-tunnel.ps1" -Stop
pause
