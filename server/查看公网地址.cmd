@echo off
title public-access-show
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0public-tunnel.ps1" -Show
