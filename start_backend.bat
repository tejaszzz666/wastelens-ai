@echo off
set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
"%PYTHON_EXE%" -c "import torch, ultralytics" >nul 2>&1
if errorlevel 1 set "PYTHON_EXE=python"
cd backend
echo Using Python runtime: %PYTHON_EXE%
"%PYTHON_EXE%" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
