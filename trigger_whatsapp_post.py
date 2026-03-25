from skills.social_media_executor_v2 import SocialMediaPoster
import asyncio
import os

async def trigger_whatsapp_test():
    # Content of your test post
    content = "Hello! This is a test message from my Personal AI Employee! 🚀"
    target = "My Notes"  # Changed this to a common self-chat or specific contact
    
    # Initialize the poster
    poster = SocialMediaPoster('.')
    
    print("\n" + "="*50)
    print(f"🚀 WhatsApp Post Initiated for {target}!")
    print("="*50)
    
    try:
        await poster.post_to_whatsapp(content, target)
        print("\n[SUCCESS] WhatsApp message sent!")
    except Exception as e:
        print(f"\n[ERROR] Failed to send WhatsApp message: {e}")

if __name__ == "__main__":
    asyncio.run(trigger_whatsapp_test())
