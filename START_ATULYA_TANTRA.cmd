@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"
set "ROOT=%~dp0"
set "VENDOR=%ROOT%GITHUB_IMPORT\Atulya-Tantra"
set "PY=%ROOT%esprieaether\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"

if not exist "%VENDOR%\atulya\server.py" (
  echo [ESPRIEATHER] Atulya vendor is missing.
  exit /b 1
)

set "ATULYA_HOST=127.0.0.1"
set "ATULYA_PORT=8501"
set "ATULYA_DATA_DIR=%ROOT%esprieaether\state\atulya"
set "PYTHONPATH=%VENDOR%"
set "ATULYA_MODEL_PROVIDER=openai-compatible"
set "ATULYA_MODEL_NAME=openset-llm"
set "ATULYA_MODEL_BASE_URL=http://127.0.0.1:8080/v1"
set "ATULYA_MODEL_TIMEOUT=120"
set "ATULYA_FORCE_DARIJA=1"
set "ATULYA_LANDING_URL=http://127.0.0.1:3860/jarvis.html"
set "HF_HUB_DISABLE_SYMLINKS_WARNING=1"

"%PY%" -c "import fastapi, uvicorn, dotenv" >nul 2>&1
if errorlevel 1 (
  echo [ESPRIEATHER] Atulya dependencies are not installed in the local venv.
  echo [ESPRIEATHER] Install locally with: pip install -r GITHUB_IMPORT\Atulya-Tantra\requirements.lock.txt
  exit /b 1
)

"%PY%" -c "import mcp" >nul 2>&1
if errorlevel 1 echo [ESPRIEATHER] Optional MCP dependency missing: pip install mcp==2.3.0
"%PY%" -c "import faster_whisper" >nul 2>&1
if errorlevel 1 echo [ESPRIEATHER] Optional voice dependencies missing: see requirements.lock.txt

curl -s -m 2 http://127.0.0.1:3860/v1/health >nul 2>&1
if errorlevel 1 (
  set "NODE=%ROOT%\.tools\node-v26.13.1\node.exe"
  if not exist "!NODE!" set "NODE=node"
  start "" /min "!NODE!" "%ROOT%\esprieaether\scripts\serve_g0dm0d3.mjs"
  timeout /t 2 /nobreak >nul
)
start "" http://127.0.0.1:3860/jarvis.html
echo [ESPRIEATHER] Atulya-Tantra loopback on http://127.0.0.1:8501 (model openset-llm on 127.0.0.1:8080; router decisions on 127.0.0.1:11435)
echo [ESPRIEATHER] Startup page: http://127.0.0.1:3860/jarvis.html
"%PY%" -m atulya.cli serve
exit /b !errorlevel!
