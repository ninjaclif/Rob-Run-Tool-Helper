@echo off
rem Opens the ROB RUN Tool Hub. With Python installed it also runs the companion,
rem which lets the hub start the auto roulette tracker.
cd /d "%~dp0"
where pythonw >nul 2>nul && (start "" pythonw "%~dp0hub_server.py" & exit /b)
where pyw >nul 2>nul && (start "" pyw "%~dp0hub_server.py" & exit /b)
where python >nul 2>nul && (start "" /min python "%~dp0hub_server.py" & exit /b)
rem No Python found: open the hub on its own (no auto tracker).
start "" msedge --app="%~dp0ROB RUN Tool Hub.html" --window-size=560,940
