"""
Launcher script - starts the Streamlit dashboard.
No separate API server needed; the dashboard calls core functions directly.
"""
import subprocess
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def install_requirements():
    marker_path = os.path.join(BASE_DIR, ".setup_complete")
    if os.path.exists(marker_path):
        return  # Dependencies already verified

    print("Checking and installing dependencies...")
    req_path = os.path.join(BASE_DIR, "requirements.txt")
    if os.path.exists(req_path):
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_path])
        with open(marker_path, "w") as f:
            f.write("done")
        print("Dependencies installed successfully.\n")

# Auto-install requirements
install_requirements()

# Start Streamlit (blocks until stopped)
try:
    print("Starting server...")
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
