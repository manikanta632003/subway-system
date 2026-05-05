"""
Launcher script - starts the Streamlit dashboard.
No separate API server needed; the dashboard calls core functions directly.
"""
import subprocess
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Start Streamlit (blocks until stopped)
try:
    st_proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "dashboard/app.py",
         "--server.port", "8501", "--server.headless", "true",
         "--server.address", "0.0.0.0"],
        cwd=BASE_DIR,
    )
    st_proc.wait()
except KeyboardInterrupt:
    pass
finally:
    print("Server stopped.")
