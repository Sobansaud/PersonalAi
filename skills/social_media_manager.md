# Social Media Manager Skill

## Description
This skill manages multi-platform social media presence. It can draft posts, schedule content, and execute posts to LinkedIn, X (Twitter), Facebook, and Instagram after HITL approval.

## Functionality
- Unified interface for `linkedin`, `twitter`, `facebook`, `instagram`.
- Creates draft files in `/Plans/social_[platform]_[date].md`.
- Requests approval via the `HITL Approval Handler`.
- Executes posts via specialized sub-scripts or Browser-MCP.
- Logs all engagement and posts to `/Logs/social_activity.md`.

## Implementation

```python
from datetime import datetime
from pathlib import Path
import yaml

class SocialMediaManager:
    def __init__(self, vault_path):
        self.vault = Path(vault_path)
        self.plans_dir = self.vault / 'Plans'
        self.pending_dir = self.vault / 'Pending_Approval'
        self.plans_dir.mkdir(exist_ok=True)
        self.pending_dir.mkdir(exist_ok=True)

    def draft_post(self, platform, content, media_path=None):
        date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"social_{platform}_{date_str}.md"
        filepath = self.pending_dir / filename
        
        metadata = {
            'type': 'social_post',
            'platform': platform,
            'content': content,
            'media': str(media_path) if media_path else None,
            'status': 'pending_approval',
            'created_at': datetime.now().isoformat(),
            'approval_required': True
        }
        
        md_content = f"""---
{yaml.dump(metadata, default_flow_style=False)}
---

# Social Media Draft: {platform.title()}

## Content
{content}

## Media
{f"![Media]({media_path})" if media_path else "No media attached."}

## Instructions
Review the content and move this file to `/Approved` to publish.
"""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        return str(filepath)

if __name__ == "__main__":
    manager = SocialMediaManager('.')
    # Example: manager.draft_post('twitter', 'Excited to announce our new AI Employee! #AI #Innovation')
```

## Usage
`@Social Media Manager draft twitter post "Content here"`
`@Social Media Manager draft linkedin post "Content here"`
