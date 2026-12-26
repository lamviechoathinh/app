@echo off
cd /d %~dp0
py -m pip install -r requirements.txt
py -m PyInstaller --noconfirm --clean --onefile --windowed --name PCScreenConnect pc_host.py
echo.
echo EXE is in dist\PCScreenConnect.exe
pause
