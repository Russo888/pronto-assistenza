@echo off
cd /d "%~dp0"
python main.py
if errorlevel 1 (
  echo.
  echo Il gioco non si e' avviato. Verifica Python e il componente Tcl/Tk.
  echo Puoi anche provare: py main.py
  pause
)
