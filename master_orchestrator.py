import subprocess
import time
import os
import signal
import sys
import shutil
from datetime import datetime
from pathlib import Path

class MasterOrchestrator:
    def __init__(self):
        self.project_root = Path(os.getcwd())
        self.watchers_dir = self.project_root / 'watchers'
        self.skills_dir = self.project_root / 'skills'
        self.processes = {}
        self.watchers = [
            'gmail_watcher.py',
            'whatsapp_watcher.py',
            'linkedin_watcher.py',
            'finance_watcher.py',
            'filesystem_watcher.py'
        ]

    def start_watcher(self, watcher_name):
        watcher_path = self.watchers_dir / watcher_name
        if not watcher_path.exists():
            print(f"[REJECT] Watcher not found: {watcher_name}")
            return

        print(f"[START] Launching {watcher_name}...")
        # Use sys.executable to ensure we use the same python environment
        process = subprocess.Popen(
            [sys.executable, str(watcher_path)],
            cwd=str(self.project_root),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        self.processes[watcher_name] = process

    def stop_all(self):
        print("\n[STOP] Shutting down all watchers...")
        for name, proc in self.processes.items():
            print(f"Stopping {name}...")
            proc.terminate()
        print("[DONE] All processes stopped.")

    def process_approvals(self):
        approved_dir = self.project_root / 'Approved'
        done_dir = self.project_root / 'Done'
        approved_dir.mkdir(exist_ok=True)
        done_dir.mkdir(exist_ok=True)

        # Track failures to avoid infinite looping
        if not hasattr(self, 'failed_tasks'):
            self.failed_tasks = {}

        for approved_file in approved_dir.glob('*.md'):
            # Skip if failed too many times recently
            if self.failed_tasks.get(approved_file.name, 0) >= 3:
                continue

            print(f"[ACTION] Found approved file: {approved_file.name}")
            
            # Use social media executor for POST files
            if approved_file.name.startswith('POST_'):
                print(f"[EXECUTE] Running Social Media Executor for {approved_file.name}...")
                try:
                    subprocess.run([sys.executable, "skills/social_media_executor_v2.py", str(approved_file)], check=True)
                    # Move to Done
                    shutil.move(str(approved_file), str(done_dir / approved_file.name))
                    print(f"[SUCCESS] Task completed and moved to Done.")
                    if approved_file.name in self.failed_tasks:
                        del self.failed_tasks[approved_file.name]
                except Exception as e:
                    self.failed_tasks[approved_file.name] = self.failed_tasks.get(approved_file.name, 0) + 1
                    print(f"[ERROR] Execution failed for {approved_file.name} (Attempt {self.failed_tasks[approved_file.name]}): {e}")

    def run_scheduled_tasks(self):
        # Existing scheduled logic...
        pass

    def monitor(self, start_watchers=True):
        print("--- Personal AI Employee Master Orchestrator ---")
        print(f"Project Root: {self.project_root}")
        
        if start_watchers:
            for w in self.watchers:
                self.start_watcher(w)

        restart_counts = {w: 0 for w in self.watchers}
        
        try:
            while True:
                self.process_approvals()
                # self.run_scheduled_tasks()
                
                # Check health of processes only if we started them
                if start_watchers:
                    for name, proc in list(self.processes.items()):
                        if proc.poll() is not None:
                            if restart_counts[name] < 3:
                                print(f"[RESTART] {name} has stopped. Restarting (Attempt {restart_counts[name]+1})...")
                                self.start_watcher(name)
                                restart_counts[name] += 1
                            else:
                                if restart_counts[name] == 3:
                                    print(f"[CRITICAL] {name} failed 3 times. Disabling to prevent log spam.")
                                    restart_counts[name] += 1
                
                time.sleep(5) # Check approvals frequently
        except KeyboardInterrupt:
            self.stop_all()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-watchers', action='store_true', help='Do not start watchers internally (use if managed by PM2)')
    args = parser.parse_args()
    
    orchestrator = MasterOrchestrator()
    orchestrator.monitor(start_watchers=not args.no_watchers)
