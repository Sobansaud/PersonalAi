import os
import yaml
from datetime import datetime
from pathlib import Path

class SocialMediaExecutor:
    def __init__(self, vault_path):
        self.vault = Path(vault_path)
        self.pending_dir = self.vault / 'Pending_Approval'
        self.approved_dir = self.vault / 'Approved'
        self.done_dir = self.vault / 'Done'
        self.logs_dir = self.vault / 'Logs'
        
        for d in [self.pending_dir, self.approved_dir, self.done_dir, self.logs_dir]:
            d.mkdir(exist_ok=True)

    def create_draft(self, platform, content, media=None):
        """Create a draft in Pending_Approval."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"POST_{platform.upper()}_{timestamp}.md"
        filepath = self.pending_dir / filename
        
        metadata = {
            'type': 'social_post',
            'platform': platform.lower(),
            'content': content,
            'media': media,
            'status': 'pending',
            'requested_at': datetime.now().isoformat()
        }
        
        content_md = f"""---
{yaml.dump(metadata, default_flow_style=False)}
---

# Social Media Post Request: {platform.title()}

## Message
{content}

{f"## Media\\n{media}" if media else ""}

## Action
Move to `/Approved` to post via AI Employee.
"""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content_md)
        return str(filepath)

    def log_action(self, message):
        log_file = self.logs_dir / f"social_{datetime.now().strftime('%Y%m')}.log"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{datetime.now().isoformat()}] {message}\n")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2:
        platform = sys.argv[1]
        content = sys.argv[2]
        executor = SocialMediaExecutor('.')
        print(f"Draft created: {executor.create_draft(platform, content)}")
    else:
        print("Usage: python social_media_executor.py [platform] [content]")
