import sys
import os
import asyncio
from pathlib import Path

# Add project root to sys.path
root_path = Path(__file__).parent.absolute()
if str(root_path) not in sys.path:
    sys.path.append(str(root_path))

from skills.social_media_executor_v2 import SocialMediaPoster
from skills.audit_logger import AuditLogger

async def trigger_post():
    vault_path = "."
    logger = AuditLogger(vault_path)
    poster = SocialMediaPoster(vault_path)
    
    # Generic AI content for testing
    content = "CodeVerse AI is officially launching! 🚀 Experience the next generation of autonomous business automation. #CodeVerseAI #AI #Innovation"
    
    # Save a temporary plan file for the executor
    plan_path = Path("Approved/POST_TWITTER_AUTO.md")
    plan_path.parent.mkdir(exist_ok=True)
    
    with open(plan_path, "w", encoding="utf-8") as f:
        f.write(f"---\nplatform: twitter\ncontent: \"{content}\"\n---")
    
    try:
        print(f"[TRIGGER] Posting to Twitter: {content[:30]}...")
        await poster.post_to_twitter(content)
        logger.log("Twitter Post", "trigger_twitter_post.py", "success", content[:50])
        # Cleanup
        if plan_path.exists(): os.remove(plan_path)
    except Exception as e:
        logger.log("Twitter Post", "trigger_twitter_post.py", "error", str(e))
        print(f"[ERROR] {e}")

if __name__ == "__main__":
    asyncio.run(trigger_post())
