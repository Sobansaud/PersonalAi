import subprocess
import time
import os
import sys
from pathlib import Path

PROCESSES = {
    'master_orchestrator': 'master_orchestrator.py'
}

def check_and_restart():
    for name, script in PROCESSES.items():
        print(f"[WATCHDOG] Checking {name}...")
        # Check if process is running (simple PID check or similar)
        # For simplicity in this hackathon, we'll try to start it and 
        # assume it handles its own persistence if not already running.
        try:
            # Look for running processes with the script name
            # This is platform dependent (Linux/macOS focus in many docs, but we are on Windows)
            # On Windows: tasklist
            output = subprocess.check_output(['tasklist'], text=True)
            if 'python.exe' in output and script in output:
                print(f"[OK] {name} is running.")
            else:
                print(f"[RESTART] {name} is not found. Launching...")
                subprocess.Popen([sys.executable, script])
        except Exception as e:
            print(f"[ERROR] Watchdog check failed: {e}")

if __name__ == "__main__":
    while True:
        check_and_restart()
        time.sleep(300) # Check every 5 minutes
