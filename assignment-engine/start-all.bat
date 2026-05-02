@echo off
setlocal

REM Start backend in a new PowerShell window
REM If .env exists, use it; otherwise run without --env-file
start "Assignment Backend" powershell -NoExit -Command "Set-Location '%~dp0'; if (Test-Path '.venv\\Scripts\\Activate.ps1') { . '.venv\\Scripts\\Activate.ps1' }; if (Test-Path '.env') { python -m uvicorn app.main:app --reload --env-file .env } else { python -m uvicorn app.main:app --reload }"

REM Start frontend in a new PowerShell window
start "Assignment Frontend" powershell -NoExit -Command "Set-Location '%~dp0frontend'; npm install; npm run dev"

echo Backend:  http://127.0.0.1:8000
echo Frontend: http://127.0.0.1:3000
echo Swagger:  http://127.0.0.1:8000/docs
echo.
echo Two terminals have been opened.

endlocal
