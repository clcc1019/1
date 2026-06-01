@echo off
chcp 65001 >nul
title 购物返利系统
cd /d "%~dp0"
echo 正在启动购物返利系统...
start http://localhost:5000
node server.js
pause
