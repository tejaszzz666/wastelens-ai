@echo off
start "WasteLens Backend" cmd /k "%~dp0start_backend.bat"
start "WasteLens Frontend" cmd /k "%~dp0start_frontend.bat"
