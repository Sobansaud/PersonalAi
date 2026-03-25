import os
from datetime import datetime
from pathlib import Path

class AuditLogger:
    def __init__(self, vault_path):
        self.vault = Path(vault_path)
        self.logs_dir = self.vault / 'Logs'
        self.logs_dir.mkdir(exist_ok=True)
        self.audit_file = self.logs_dir / 'Audit_Log.md'
        
        # Initialize file if it doesn't exist
        if not self.audit_file.exists():
            with open(self.audit_file, 'w', encoding='utf-8') as f:
                f.write("# AI Employee Audit Log\n\n")
                f.write("| Timestamp | Domain | Action | Source | Status | Details |\n")
                f.write("|-----------|--------|--------|--------|--------|---------|\n")

    def log(self, action, source, status="info", details="", domain="local"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Escape pipe characters for markdown table
        details = str(details).replace('|', '\\|')
        
        log_entry = f"| {timestamp} | {domain} | {action} | {source} | {status} | {details} |\n"
        
        with open(self.audit_file, 'a', encoding='utf-8') as f:
            f.write(log_entry)
        
        print(f"[AUDIT] {action} ({status}): {details}")

if __name__ == "__main__":
    # Test logger
    logger = AuditLogger('.')
    logger.log("Startup", "audit_logger.py", "success", "Audit system initialized")
