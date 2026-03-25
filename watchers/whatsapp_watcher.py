import asyncio
from playwright.async_api import async_playwright
import time
import os
from datetime import datetime
import yaml

async def whatsapp_watcher():
    """Monitor WhatsApp Web for unread messages with specified keywords."""
    print("Starting WhatsApp Watcher...")
    
    # Ensure Needs_Action directory exists
    if not os.path.exists('Needs_Action'):
        os.makedirs('Needs_Action')
    
    async with async_playwright() as p:
        # Use persistent context to maintain session
        browser = await p.chromium.launch_persistent_context(
            user_data_dir='./session/whatsapp',
            headless=False,  # Set to True if you want to run in background
            viewport={'width': 1280, 'height': 800}
        )
        
        # Navigate to WhatsApp Web
        page = await browser.new_page()
        await page.goto('https://web.whatsapp.com/')
        
        print("Please scan the QR code to log in to WhatsApp Web...")
        print("After logging in, leave the browser open.")
        
        # Wait for user to log in (this could be improved with detection of successful login)
        await page.wait_for_timeout(10000)
        
        keywords = ['urgent', 'invoice', 'payment', 'sales']
        
        while True:
            try:
                # Refresh the page to get latest messages
                await page.reload(wait_until='domcontentloaded')
                
                # Wait for messages to load
                await page.wait_for_timeout(3000)
                
                # Find unread chats
                unread_chats_selector = '[data-testid="default-message"] [role="button"][aria-label*="unread"]'
                unread_chats = await page.query_selector_all(unread_chats_selector)
                
                for chat in unread_chats:
                    # Click on the chat to open it
                    await chat.click()
                    
                    # Wait for messages to load
                    await page.wait_for_timeout(2000)
                    
                    # Get the chat title (contact/group name)
                    chat_title_selector = '[data-testid="conversation-info-title"]'
                    chat_title_element = await page.query_selector(chat_title_selector)
                    chat_title = await chat_title_element.text_content() if chat_title_element else "Unknown"
                    
                    # Get all message texts in the chat
                    message_selectors = [
                        '[data-testid="conversation-chat-messages-container"] [data-testid="msg-container"] span[dir="ltr"]',
                        '[data-testid="conversation-chat-messages-container"] [data-testid="msg"] span[dir="ltr"]',
                        '.copyable-text span'
                    ]
                    
                    message_text_elements = []
                    for selector in message_selectors:
                        elements = await page.query_selector_all(selector)
                        if elements:
                            message_text_elements = elements
                            break
                    
                    # Extract message texts
                    message_texts = []
                    for element in message_text_elements:
                        text = await element.text_content()
                        message_texts.append(text)
                    
                    # Combine all messages for keyword checking
                    combined_messages = ' '.join(message_texts).lower()
                    
                    # Check if any keyword exists in the messages
                    if any(keyword in combined_messages for keyword in keywords):
                        # Determine priority based on keywords
                        priority = 'high' if any(kw in combined_messages for kw in ['urgent']) else 'medium'
                        
                        # Create YAML metadata
                        yaml_metadata = {
                            'type': 'whatsapp',
                            'from': chat_title,
                            'subject': f'WhatsApp from {chat_title}',
                            'received': datetime.now().isoformat(),
                            'priority': priority,
                            'status': 'pending'
                        }
                        
                        # Create markdown content with YAML front matter
                        md_content = f"""---
{yaml.dump(yaml_metadata, default_flow_style=False)}
---

# WhatsApp Message from: {chat_title}

## Type: WhatsApp Message

### Received: {datetime.now().isoformat()}

Messages in chat:
{chr(10).join(message_texts)}

"""
                        
                        # Save to Needs_Action folder with unique filename
                        filename = f"whatsapp_{int(time.time())}_{chat_title.replace(' ', '_')}.md"
                        filepath = os.path.join('Needs_Action', filename)
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(md_content)
                        
                        print(f"Saved WhatsApp message: {filename}")
                
                print(f"Checked WhatsApp at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                await page.wait_for_timeout(30000)  # Wait 30 seconds before next check
                
            except Exception as e:
                print(f"Error in WhatsApp watcher: {str(e)}")
                await page.wait_for_timeout(30000)  # Wait before retrying even if there's an error

def main():
    """Run the WhatsApp watcher."""
    asyncio.run(whatsapp_watcher())

if __name__ == "__main__":
    main()

"""
INSTRUCTIONS:

1. HOW TO RUN WITH PM2:
   - Install PM2: npm install -g pm2
   - Install required packages: pip install playwright
   - Install browsers for Playwright: playwright install chromium
   - Navigate to the watchers directory: cd watchers
   - Start the script: pm2 start whatsapp_watcher.py --name whatsapp-watcher
   - View logs: pm2 logs whatsapp-watcher
   - Stop the script: pm2 stop whatsapp-watcher

2. HOW TO TEST:
   - Have someone send you a WhatsApp message containing one of the keywords (urgent, invoice, payment, sales)
   - Make sure the message appears as unread in WhatsApp Web
   - Check the Needs_Action folder for the generated .md file
   - Note: On first run, you'll need to scan the QR code to log in to WhatsApp Web
"""