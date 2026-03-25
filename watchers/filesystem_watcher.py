"""
File System Watcher for Bronze Tier AI Employee Project

Monitors the /Inbox folder and moves new files to /Needs_Action with metadata.

Installation:
    pip install watchdog

Run:
    python watchers/filesystem_watcher.py

Test:
    Drop any file in /Inbox folder
"""

import os
import time
import shutil
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class InboxHandler(FileSystemEventHandler):
    def __init__(self, inbox_dir, needs_action_dir):
        self.inbox_dir = inbox_dir
        self.needs_action_dir = needs_action_dir

    def on_created(self, event):
        if event.is_directory:
            return
        
        file_path = event.src_path
        if os.path.isfile(file_path):
            self.process_new_file(file_path)

    def process_new_file(self, file_path):
        try:
            # Get file information
            original_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            
            # Copy file to Needs_Action with FILE_ prefix
            file_extension = os.path.splitext(original_name)[1]
            new_filename = f"FILE_{original_name}"
            new_file_path = os.path.join(self.needs_action_dir, new_filename)
            
            shutil.copy2(file_path, new_file_path)
            print(f"[INFO] Copied {original_name} to {new_file_path}")
            
            # Create metadata .md file with YAML frontmatter
            metadata_filename = f"FILE_{os.path.splitext(original_name)[0]}_metadata.md"
            metadata_path = os.path.join(self.needs_action_dir, metadata_filename)
            
            with open(metadata_path, 'w') as meta_file:
                meta_file.write("---\n")
                meta_file.write(f"type: file_drop\n")
                meta_file.write(f"original_name: {original_name}\n")
                meta_file.write(f"size: {file_size}\n")
                meta_file.write(f"status: pending\n")
                meta_file.write("---\n")
                meta_file.write(f"# Metadata for {original_name}\n")
                meta_file.write(f"- Type: file_drop\n")
                meta_file.write(f"- Original Name: {original_name}\n")
                meta_file.write(f"- Size: {file_size} bytes\n")
                meta_file.write(f"- Status: pending\n")
                meta_file.write(f"- Date Processed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            print(f"[INFO] Created metadata file: {metadata_path}")
            
            # Optionally remove the original file from Inbox after processing
            # os.remove(file_path)
            # print(f"[INFO] Removed original file: {file_path}")
            
        except Exception as e:
            print(f"[ERROR] Failed to process file {file_path}: {str(e)}")


def main():
    # Define directory paths
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    inbox_dir = os.path.join(project_root, "Inbox")
    needs_action_dir = os.path.join(project_root, "Needs_Action")
    
    # Verify directories exist
    if not os.path.exists(inbox_dir):
        print(f"[ERROR] Inbox directory does not exist: {inbox_dir}")
        return
    
    if not os.path.exists(needs_action_dir):
        print(f"[ERROR] Needs_Action directory does not exist: {needs_action_dir}")
        return
    
    # Create the event handler and observer
    event_handler = InboxHandler(inbox_dir, needs_action_dir)
    observer = Observer()
    observer.schedule(event_handler, inbox_dir, recursive=False)
    
    print(f"[INFO] Starting file system watcher...")
    print(f"[INFO] Monitoring: {inbox_dir}")
    print(f"[INFO] Destination: {needs_action_dir}")
    print(f"[INFO] Press Ctrl+C to stop.")
    
    observer.start()
    
    try:
        while True:
            time.sleep(5)  # Check every 5 seconds
    except KeyboardInterrupt:
        observer.stop()
        print("\n[INFO] Stopping file system watcher...")
    
    observer.join()
    print("[INFO] File system watcher stopped.")


if __name__ == "__main__":
    main()