"""
start.py — Universal launcher for Subway Ridership Forecasting Prediction System
Works on Windows, macOS, and Linux.

Usage:
    python start.py
"""

import subprocess
import sys
import os

# Fix Windows terminal Unicode issues
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REQ_FILE = os.path.join(BASE_DIR, "requirements.txt")

# ── Step 1: Auto-install all dependencies ─────────────────────────────────────
print("=" * 60)
print("  Subway Ridership Forecasting Prediction System")
print("=" * 60)
print("\n[*] Installing / verifying dependencies...")

result = subprocess.run(
    [sys.executable, "-m", "pip", "install", "-r", REQ_FILE, "-q"],
)

if result.returncode != 0:
    print("[!] Failed to install dependencies. Check your internet connection.")
    sys.exit(1)

print("[OK] All dependencies ready.\n")

# ── Step 2: Launch Streamlit dashboard ────────────────────────────────────────
PORT = "8501"

print("[*] Starting dashboard...\n")
print("=" * 60)
print(f"  Server link  -->  http://localhost:{PORT}")
print(f"  (Press Ctrl+C to stop the server)")
print("=" * 60 + "\n")

try:
    subprocess.run(
        [
            sys.executable, "-m", "streamlit", "run",
            os.path.join(BASE_DIR, "dashboard", "app.py"),
            "--server.port", PORT,
            "--server.headless", "true",
            "--server.address", "0.0.0.0",
        ],
        cwd=BASE_DIR,
    )
except KeyboardInterrupt:
    print("\n\n[STOPPED] Server stopped. Goodbye!")
