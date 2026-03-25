import json
import asyncio
import os
import sys
from pathlib import Path

# Add project root to sys.path
root_path = Path(__file__).parent.absolute()
if str(root_path) not in sys.path:
    sys.path.append(str(root_path))

from skills.social_media_executor_v2 import SocialMediaPoster
from skills.audit_logger import AuditLogger

async def main():
    draft_file = Path("Approved/DASHBOARD_DRAFT.json")
    if not draft_file.exists():
        print("[ERROR] No dashboard draft found.")
        return

    with open(draft_file, "r") as f:
        data = json.load(f)

    platform = data.get("platform")
    content = data.get("content")
    image = data.get("image")
    target = data.get("target")

    print(f"[SYSTEM] Executing Dashboard Post for {platform}...")
    poster = SocialMediaPoster(".")
    logger = AuditLogger(".")

    try:
        if platform == "facebook":
            await poster.post_to_facebook(content, image)
        elif platform == "linkedin":
            await poster.post_to_linkedin(content, image)
        elif platform == "twitter":
            await poster.post_to_twitter(content, image)
        elif platform == "whatsapp":
            if not target:
                raise Exception("WhatsApp requires a target contact/group.")
            await poster.post_to_whatsapp(content, target, image)
        
        logger.log(f"Manual Post - {platform.upper()}", "dashboard", "success", f"Content: {content[:50]}...")
        print("[SUCCESS] Post completed successfully via Dashboard.")
    except Exception as e:
        logger.log(f"Manual Post - {platform.upper()}", "dashboard", "failed", str(e))
        print(f"[ERROR] Post failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
