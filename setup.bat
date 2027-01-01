@echo off
cd /d %~dp0
echo === Agent 47 Setup ===
where python >nul 2>nul
if errorlevel 1 (
  echo [X] Python nahi mila. python.org se install karo, "Add to PATH" tick karna.
  pause & exit /b
)
echo [OK] Python mil gaya
where ollama >nul 2>nul
if errorlevel 1 (
  echo [X] Ollama nahi mila. ollama.com se install karo, phir ye setup dobara chalao.
  pause & exit /b
)
echo [OK] Ollama mil gaya
echo Model download ho raha hai (pehli baar ~5GB, time lagega)...
ollama pull llama3.1
echo.
python agent.py --check
echo.
echo Sab OK dikhe to start.bat double-click karo.
pause
