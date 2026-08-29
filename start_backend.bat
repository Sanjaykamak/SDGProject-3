@echo off
title AI CropGuard Backend — port 8002
cd /d "%~dp0backend"

if exist ".venv\Scripts\python.exe" (
  echo Starting AI CropGuard backend on http://127.0.0.1:8002
  echo Swagger: http://127.0.0.1:8002/docs
  ".venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8002
) else (
  echo Virtual environment not found at backend\.venv
  echo Using system Python. For a local venv, run: python -m venv .venv
  echo Starting AI CropGuard backend on http://127.0.0.1:8002
  python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8002
)

pause
