from skills.social_media_executor import SocialMediaExecutor
import os

def trigger_test():
    # Content of your test post
    content = "This is a test post for Facebook from my Personal AI Employee! #AI #Automation"
    
    # Initialize the executor
    executor = SocialMediaExecutor('.')
    
    # Create the draft
    draft_path = executor.create_draft('facebook', content)
    
    print("\n" + "="*50)
    print("🚀 Facebook Draft Created Successfully!")
    print(f"📄 File: {draft_path}")
    print("="*50)
    print("\nNext Steps:")
    print("1. Go to the 'Pending_Approval' folder.")
    print("2. Move this file to the 'Approved' folder.")
    print("3. Ensure 'master_orchestrator.py' is running to see the browser post it!")

if __name__ == "__main__":
    trigger_test()
