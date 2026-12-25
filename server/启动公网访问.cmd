@echo off
title public-access-start
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0public-tunnel.ps1"
