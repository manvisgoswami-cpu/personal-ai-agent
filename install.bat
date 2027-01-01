@echo off
title Agent 47 - Install
echo ==========================================
echo   Agent 47 install ho raha hai...
echo ==========================================
echo.
echo [1/5] Python check...
python --version >nul 2>&1
if errorlevel 1 (
  echo Python nahi mila. Browser khul raha hai - python.org se install karo,
  echo install karte samay "Add Python to PATH" par tick zaroor lagana.
  start https://www.python.org/downloads/
  pause
  exit /b
)
python --version
echo.
echo [2/5] Zaroori libraries install ho rahi hain...
python -m pip install --upgrade pip
python -m pip install edge-tts SpeechRecognition requests
echo.
echo [3/5] Ollama (agent ka dimaag) check...
ollama --version >nul 2>&1
if errorlevel 1 (
  echo Ollama nahi mila. Browser khul raha hai - ollama.com se install karo,
  echo phir ye install.bat dobara chalao.
  start https://ollama.com/download
  pause
  exit /b
)
echo.
echo [4/5] AI model download ho raha hai (llama3.1, lagbhag 5 GB, samay lagega)...
ollama pull llama3.1
echo.
echo [5/5] Setup check...
python agent.py --check
echo.
echo ==========================================
echo   Install pura! Agent chalane ke liye:
echo   start.bat par double-click karo
echo   ya: python agent.py --web
echo ==========================================
pause
