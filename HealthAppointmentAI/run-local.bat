@echo off
REM Start Django dev server bound to localhost in a persistent window
cd /d %~dp0
python manage.py runserver 127.0.0.1:8000
pause
