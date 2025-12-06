@echo off
REM run.bat - activates venv, installs deps if needed, installs playwright and runs server
SET PY=python
IF EXIST .venv (
  echo Activating existing virtualenv...
) ELSE (
  echo Creating virtualenv...
  %PY% -m venv .venv
)

call .\.venv\Scripts\activate

echo Upgrading pip...
%PY% -m pip install --upgrade pip

echo Installing requirements...
pip install -r requirements.txt

echo Installing Playwright browsers (if not already installed)...
%PY% -m playwright install

echo Starting server (no reload) at http://127.0.0.1:8000
uvicorn main:app --port 8000

pause
