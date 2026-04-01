"""
Data Academy — Desktop Launcher
Starts the Flask server and opens Edge in app mode (no URL bar, no tabs).
"""

import sys
import os
import subprocess
import threading
import urllib.request

# Ensure the project directory is the working directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app

PORT = 5000
URL = f"http://127.0.0.1:{PORT}"

EDGE_PATH = (
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
)


def open_edge():
    """Open Edge in app mode once the server is ready."""
    import time
    for _ in range(50):
        try:
            urllib.request.urlopen(URL, timeout=1)
            break
        except Exception:
            time.sleep(0.2)
    subprocess.Popen([EDGE_PATH, f"--app={URL}", "--new-window"])


if __name__ == "__main__":
    # Launch Edge in a background thread once the server is up
    threading.Thread(target=open_edge, daemon=True).start()

    # Run Flask on the main thread so the process stays alive
    flask_app = create_app()
    flask_app.run(host="127.0.0.1", port=PORT, debug=False, use_reloader=False)
