@echo off
echo Installing dependencies...
pip install -r requirements.txt
pip install pyinstaller

echo Building JARVIS for Windows...
python -m PyInstaller --onefile --add-data "config;config" --name "jarvis_win" main.py

echo Build complete! Check the 'dist' folder.
pause
