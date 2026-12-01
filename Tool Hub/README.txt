ROB RUN Tool Hub

Double-click "Open Tool Hub.bat". The hub opens in its own window.

Auto roulette tracker
- On the Roulette tab, press "Start auto tracker". It starts roulette_logger.py
  (from the RobRun folder) in the background.
- Every spin the logger reads shows up in the hub by itself.
- "Pick new box" restarts the logger so you can drag a new box around the result diamond.
- "Import past spins" adds the spins already in spins.csv as an earlier run.
- The logger's own small window still shows what it reads; you can teach it there.

Good to know
- Works offline. Your data is saved on this PC.
- Data here is separate from the online version on claude.ai.
- Alerts (beep, banner) work while the hub window is open.
- The companion (hub_server.py) quits by itself about a minute after you close the hub.
  A running logger keeps going until you stop it or close its window.
- To update, replace the files in this folder with new versions.
