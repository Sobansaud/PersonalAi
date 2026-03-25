import os
import time
import shutil
import csv
import yaml
from datetime import datetime
from pathlib import Path

class FinanceWatcher:
    def __init__(self, vault_path: str, incoming_csv_path: str):
        self.vault_path = Path(vault_path)
        self.incoming_csv_path = Path(incoming_csv_path)
        self.accounting_dir = self.vault_path / 'Accounting'
        self.needs_action = self.vault_path / 'Needs_Action'
        
        # Ensure directories exist
        self.accounting_dir.mkdir(exist_ok=True)
        self.incoming_csv_path.mkdir(exist_ok=True)
        self.needs_action.mkdir(exist_ok=True)

    def process_csv(self, csv_file: Path):
        print(f"Processing transaction file: {csv_file.name}")
        transactions = []
        try:
            with open(csv_file, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    transactions.append(row)
            
            # Update Current_Month.md
            month_str = datetime.now().strftime("%Y-%m")
            accounting_file = self.accounting_dir / f"Transactions_{month_str}.md"
            
            with open(accounting_file, mode='a', encoding='utf-8') as f:
                if not accounting_file.stat().st_size:
                    f.write(f"# Transactions for {month_str}\n\n")
                    f.write("| Date | Description | Amount | Category |\n")
                    f.write("|------|-------------|--------|----------|\n")
                
                for tx in transactions:
                    f.write(f"| {tx.get('Date')} | {tx.get('Description')} | {tx.get('Amount')} | {tx.get('Category', 'Uncategorized')} |\n")
            
            # Create a Needs_Action file for Claude to audit
            self.create_audit_trigger(csv_file.name, len(transactions))
            
            # Archive the processed CSV
            archive_dir = self.incoming_csv_path / 'Archive'
            archive_dir.mkdir(exist_ok=True)
            shutil.move(str(csv_file), str(archive_dir / csv_file.name))
            
            print(f"Successfully processed {len(transactions)} transactions.")
            
        except Exception as e:
            print(f"Error processing CSV: {e}")

    def create_audit_trigger(self, source_file: str, count: int):
        yaml_metadata = {
            'type': 'finance_audit',
            'source': source_file,
            'transaction_count': count,
            'received': datetime.now().isoformat(),
            'priority': 'medium',
            'status': 'pending'
        }
        
        md_content = f"""---
{yaml.dump(yaml_metadata, default_flow_style=False)}
---

# New Transactions Detected
Source: {source_file}
Number of transactions: {count}

## Task
Audit these transactions against Business_Goals.md and flag any unusual activity or subscription costs.
"""
        trigger_path = self.needs_action / f"FINANCE_AUDIT_{int(time.time())}.md"
        with open(trigger_path, 'w', encoding='utf-8') as f:
            f.write(md_content)

    def run(self):
        print(f"Starting Finance Watcher monitoring {self.incoming_csv_path}...")
        while True:
            try:
                for csv_file in self.incoming_csv_path.glob('*.csv'):
                    self.process_csv(csv_file)
            except Exception as e:
                print(f"Error: {e}")
            time.sleep(60)

if __name__ == "__main__":
    # In a real setup, this would be configured via .env or CLI
    PROJECT_ROOT = Path(__file__).parent.parent
    VAULT_PATH = PROJECT_ROOT
    INCOMING_PATH = PROJECT_ROOT / 'Inbox' / 'Finance'
    
    watcher = FinanceWatcher(VAULT_PATH, INCOMING_PATH)
    watcher.run()
