@echo off
title AI CropGuard Frontend — port 5175
cd /d "%~dp0frontend"

echo Starting AI CropGuard frontend on http://localhost:5175
echo API base URL: http://127.0.0.1:8002
npm run dev -- --host 127.0.0.1 --port 5175 --strictPort

pause
