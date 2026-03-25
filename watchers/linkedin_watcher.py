import asyncio
from playwright.async_api import async_playwright
import time
import os
from datetime import datetime
import yaml

async def linkedin_watcher():
    """Monitor LinkedIn for messages and notifications with business lead keywords."""
    print("Starting LinkedIn Watcher...")
    
    # Ensure Needs_Action directory exists
    if not os.path.exists('Needs_Action'):
        os.makedirs('Needs_Action')
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=False)  # Set to True if you want to run in background
        page = await browser.new_page()
        
        # Navigate to LinkedIn
        await page.goto('https://www.linkedin.com/login')
        
        print("Please log in to LinkedIn...")
        print("After logging in, leave the browser open.")
        
        # Wait for user to log in manually
        input("Press Enter after you have logged in to LinkedIn and reached the homepage...")
        
        keywords = ['sales', 'client', 'project']
        
        while True:
            try:
                # Navigate to messages page
                await page.goto('https://www.linkedin.com/messaging/')
                await page.wait_for_timeout(5000)
                
                # Look for unread messages
                unread_message_selectors = [
                    '[data-test-is-read="false"]',
                    '.msg-thread__event-listitem--is-unread',
                    '[data-test-discussion-is-unread="true"]',
                    '.unread'
                ]
                
                unread_messages = []
                for selector in unread_message_selectors:
                    elements = await page.query_selector_all(selector)
                    if elements:
                        unread_messages = elements
                        break
                
                # Process unread messages
                for message in unread_messages:
                    # Get message details
                    try:
                        # Try different selectors for message content
                        message_content_selectors = [
                            '.msg-s-event-listitem__body',
                            '.msg-thread__event-listitem-content',
                            '[data-test-single-message]'
                        ]
                        
                        message_content = ""
                        for content_selector in message_content_selectors:
                            content_element = await message.query_selector(content_selector)
                            if content_element:
                                message_content = await content_element.text_content()
                                break
                        
                        # Get sender information
                        sender_selectors = [
                            '.msg-s-message-group__participant-name',
                            '.msg-thread__participant-names',
                            '[data-test-sender-name]'
                        ]
                        
                        sender = "Unknown"
                        for sender_selector in sender_selectors:
                            sender_element = await message.query_selector(sender_selector)
                            if sender_element:
                                sender = await sender_element.text_content()
                                break
                        
                        # Check if message contains any of the keywords
                        if any(keyword in message_content.lower() for keyword in keywords):
                            # Determine priority based on keywords
                            priority = 'high' if any(kw in message_content.lower() for kw in ['urgent', 'immediate']) else 'medium'
                            
                            # Create YAML metadata
                            yaml_metadata = {
                                'type': 'linkedin_message',
                                'from': sender.strip(),
                                'subject': f'LinkedIn message from {sender}',
                                'received': datetime.now().isoformat(),
                                'priority': priority,
                                'status': 'pending'
                            }
                            
                            # Create markdown content with YAML front matter
                            md_content = f"""---
{yaml.dump(yaml_metadata, default_flow_style=False)}
---

# LinkedIn Message from: {sender}

## Type: LinkedIn Message

### Received: {datetime.now().isoformat()}

Message content:
{message_content}

"""
                            
                            # Save to Needs_Action folder with unique filename
                            filename = f"linkedin_msg_{int(time.time())}_{sender.replace(' ', '_')}.md"
                            filepath = os.path.join('Needs_Action', filename)
                            with open(filepath, 'w', encoding='utf-8') as f:
                                f.write(md_content)
                            
                            print(f"Saved LinkedIn message: {filename}")
                    except Exception as e:
                        print(f"Error processing message: {str(e)}")
                
                # Also check notifications page
                await page.goto('https://www.linkedin.com/notifications/')
                await page.wait_for_timeout(5000)
                
                # Look for unread notifications
                notification_selectors = [
                    '[data-test-notification-unread="true"]',
                    '.notification-card.unread',
                    '.notifications-list .unread'
                ]
                
                notifications = []
                for selector in notification_selectors:
                    elements = await page.query_selector_all(selector)
                    if elements:
                        notifications = elements
                        break
                
                # Process notifications
                for notification in notifications:
                    try:
                        # Get notification text
                        notification_text_selectors = [
                            '.notification-body',
                            '.notification-text',
                            '.feed-shared-announcement-card__text',
                            '.notification-item__description'
                        ]
                        
                        notification_text = ""
                        for text_selector in notification_text_selectors:
                            text_element = await notification.query_selector(text_selector)
                            if text_element:
                                notification_text = await text_element.text_content()
                                break
                        
                        # Check if notification contains any of the keywords
                        if any(keyword in notification_text.lower() for keyword in keywords):
                            # Determine priority based on keywords
                            priority = 'high' if any(kw in notification_text.lower() for kw in ['urgent', 'immediate']) else 'medium'
                            
                            # Create YAML metadata
                            yaml_metadata = {
                                'type': 'linkedin_notification',
                                'from': 'LinkedIn Notification',
                                'subject': f'LinkedIn notification: {notification_text[:50]}...',
                                'received': datetime.now().isoformat(),
                                'priority': priority,
                                'status': 'pending'
                            }
                            
                            # Create markdown content with YAML front matter
                            md_content = f"""---
{yaml.dump(yaml_metadata, default_flow_style=False)}
---

# LinkedIn Notification

## Type: LinkedIn Notification

### Received: {datetime.now().isoformat()}

Notification:
{notification_text}

"""
                            
                            # Save to Needs_Action folder with unique filename
                            filename = f"linkedin_notif_{int(time.time())}.md"
                            filepath = os.path.join('Needs_Action', filename)
                            with open(filepath, 'w', encoding='utf-8') as f:
                                f.write(md_content)
                            
                            print(f"Saved LinkedIn notification: {filename}")
                    except Exception as e:
                        print(f"Error processing notification: {str(e)}")
                
                print(f"Checked LinkedIn at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                await page.wait_for_timeout(60000)  # Wait 60 seconds before next check
                
            except Exception as e:
                print(f"Error in LinkedIn watcher: {str(e)}")
                await page.wait_for_timeout(60000)  # Wait before retrying even if there's an error
        
        await browser.close()

def main():
    """Run the LinkedIn watcher."""
    asyncio.run(linkedin_watcher())

if __name__ == "__main__":
    main()

"""
INSTRUCTIONS:

1. HOW TO RUN WITH PM2:
   - Install PM2: npm install -g pm2
   - Install required packages: pip install playwright
   - Install browsers for Playwright: playwright install chromium
   - Navigate to the watchers directory: cd watchers
   - Start the script: pm2 start linkedin_watcher.py --name linkedin-watcher
   - View logs: pm2 logs linkedin-watcher
   - Stop the script: pm2 stop linkedin-watcher

2. HOW TO TEST:
   - Have someone send you a LinkedIn message containing one of the keywords (sales, client, project)
   - Or receive a LinkedIn notification with one of these keywords
   - Make sure you're logged in to LinkedIn before starting the script
   - Check the Needs_Action folder for the generated .md file
   - Note: On first run, you'll need to manually log in to LinkedIn
"""