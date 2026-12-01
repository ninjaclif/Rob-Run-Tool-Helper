"""
ROB RUN Tool Hub - desktop companion
------------------------------------
Opens the Tool Hub in its own window and lets it start/stop the roulette
logger (roulette_logger.py in the folder above this one). New spins the
logger writes to spins.csv show up in the hub's Roulette tab by themselves.

Only uses Python's standard library. Runs on this PC only (127.0.0.1).
It quits by itself a minute after the hub window is closed.
"""

import csv
import json
import os
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PORT = 8765                      # fixed, so the hub's saved data stays in one place
HERE = os.path.dirname(os.path.abspath(__file__))
ROBRUN = os.path.dirname(HERE)   # Documents\RobRun
PAGE = os.path.join(HERE, "ROB RUN Tool Hub.html")
LOGGER = os.path.join(ROBRUN, "roulette_logger.py")
CSV_FILE = os.path.join(ROBRUN, "spins.csv")
IDLE_QUIT_S = 60                 # quit this long after the hub window stops checking in
URL = f"http://127.0.0.1:{PORT}/"

state = {"proc": None, "last_ping": time.time()}


def python_for_logger():
    """pythonw.exe next to this Python (no console window), else this Python."""
    exe = sys.executable
    w = os.path.join(os.path.dirname(exe), "pythonw.exe")
    return w if os.path.exists(w) else exe


def logger_running():
    p = state["proc"]
    return p is not None and p.poll() is None


def start_logger(pick=False):
    if logger_running():
        return True, "already running"
    if not os.path.exists(LOGGER):
        return False, f"roulette_logger.py not found in {ROBRUN}"
    args = [python_for_logger(), LOGGER] + (["--pick"] if pick else [])
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    state["proc"] = subprocess.Popen(args, cwd=ROBRUN, creationflags=flags)
    return True, "started"


def stop_logger():
    p = state["proc"]
    if p is not None and p.poll() is None:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()
    state["proc"] = None


def read_spins():
    rows = []
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, newline="") as f:
            for r in csv.DictReader(f):
                try:
                    rows.append({"t": r.get("timestamp", ""), "n": int(r["number"]),
                                 "src": r.get("source", "")})
                except (KeyError, ValueError):
                    pass
    return rows


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        state["last_ping"] = time.time()
        if u.path in ("/", "/index.html"):
            with open(PAGE, "rb") as f:
                return self.send(200, f.read(), "text/html; charset=utf-8")
        if u.path == "/api/status":
            return self.send(200, {"companion": True, "logger": logger_running(),
                                   "loggerFound": os.path.exists(LOGGER)})
        if u.path == "/api/spins":
            q = parse_qs(u.query)
            since = int(q.get("since", ["0"])[0] or 0)
            rows = read_spins()
            return self.send(200, {"total": len(rows), "spins": rows[since:] if since <= len(rows) else []})
        self.send(404, {"error": "not found"})

    def do_POST(self):
        u = urlparse(self.path)
        state["last_ping"] = time.time()
        # Only accept requests from the hub page itself.
        if self.headers.get("X-Hub") != "1":
            return self.send(403, {"error": "forbidden"})
        if u.path == "/api/logger/start":
            ok, msg = start_logger(pick=False)
            return self.send(200 if ok else 500, {"ok": ok, "msg": msg, "logger": logger_running()})
        if u.path == "/api/logger/pick":
            stop_logger()
            ok, msg = start_logger(pick=True)
            return self.send(200 if ok else 500, {"ok": ok, "msg": msg, "logger": logger_running()})
        if u.path == "/api/logger/stop":
            stop_logger()
            return self.send(200, {"ok": True, "logger": False})
        self.send(404, {"error": "not found"})


def port_in_use():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def open_window():
    try:
        subprocess.Popen(["cmd", "/c", "start", "", "msedge", f"--app={URL}", "--window-size=560,940"],
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except Exception:
        webbrowser.open(URL)


def idle_watch(server):
    while True:
        time.sleep(10)
        if time.time() - state["last_ping"] > IDLE_QUIT_S:
            server.shutdown()      # the logger keeps running on its own if it was started
            return


if __name__ == "__main__":
    if port_in_use():              # already running: just open another window
        open_window()
        sys.exit(0)
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=idle_watch, args=(server,), daemon=True).start()
    open_window()
    server.serve_forever()
