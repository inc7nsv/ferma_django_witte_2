@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3 -m venv .venv
    if errorlevel 1 goto failed
)
set "FARM_PY=.venv\Scripts\python.exe"
"%FARM_PY%" -m pip install -r requirements.txt
if errorlevel 1 goto failed
"%FARM_PY%" manage.py migrate
if errorlevel 1 goto failed
"%FARM_PY%" manage.py seed_farm --demo-users
if errorlevel 1 goto failed
"%FARM_PY%" manage.py collectstatic --noinput
if errorlevel 1 goto failed
echo Open http://127.0.0.1:8000/ in your browser.
"%FARM_PY%" manage.py runserver 127.0.0.1:8000
if errorlevel 1 goto failed
exit /b 0
:failed
echo Setup failed. Check the error above and see README.md.
pause
exit /b 1
