import sys
import os
import asyncio
import argparse
from pathlib import Path

# Add project root to sys.path
root_path = Path(__file__).parent.absolute()
if str(root_path) not in sys.path:
    sys.path.append(str(root_path))

from skills.social_media_executor_v2 import SocialMediaPoster

async def launch(platform):
    poster = SocialMediaPoster(".")
    print(f"[SYSTEM] Launching {platform} for manual login...")
    
    # We use the internal 'browser' instance or just launch a playwright instance
    # For simplicity, we can use the skills' setup but force headless=False
    from playwright.async_api import async_playwright
    
    async with async_playwright() as p:
        browser_type = p.chromium
        user_data_dir = os.path.join(os.getcwd(), 'session', f'{platform}_user_data')
        
        context = await browser_type.launch_persistent_context(
            user_data_dir,
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        page = await context.new_page()
        
        url_map = {
            "facebook": "https://www.facebook.com",
            "linkedin": "https://www.linkedin.com",
            "twitter": "https://www.twitter.com"
        }
        
        await page.goto(url_map.get(platform, "https://google.com"))
        print(f"[LOGIN] Please log in to {platform}. The session will be saved when you close the browser.")
        
        try:
            # Keep it open until the user manually closes it
            while len(context.pages) > 0:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            print("[SYSTEM] Session launch interrupted.")
        finally:
            await context.close()
            print(f"[SYSTEM] Session for {platform} saved and closed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("platform", choices=["facebook", "linkedin", "twitter"])
    args = parser.parse_args()
    
    asyncio.run(launch(args.platform))
