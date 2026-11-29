@echo off
setlocal
cd /d "%~dp0"
title Password Hash Generator

if exist ".venv\Scripts\python.exe" goto dependencies

py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 (
    set "PYTHON_CMD=py -3"
    goto setup
)
python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 (
    set "PYTHON_CMD=python"
    goto setup
)
echo Error: Python 3.10 or later is required.
echo Install Python from https://www.python.org/downloads/ and enable PATH.
goto failure

:setup
%PYTHON_CMD% -m venv .venv
if errorlevel 1 goto failure

:dependencies
".venv\Scripts\python.exe" -c "import bcrypt" >nul 2>&1
if not errorlevel 1 goto run
choice /C YN /M "Install the bcrypt dependency in the local virtual environment"
if errorlevel 2 goto failure
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failure

:run
".venv\Scripts\python.exe" password_hash_generator.py
set "RESULT=%errorlevel%"
echo.
pause
exit /b %RESULT%

:failure
echo.
echo Setup or execution was not completed.
pause
exit /b 1
