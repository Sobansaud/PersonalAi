# WhatsApp Responder Skill

## Description
This skill allows the AI Employee to send replies to WhatsApp messages using the active Playwright session. This is triggered after a human moves a suggested reply to the `/Approved` folder.

## Functionality
- Reads approved message files from `/Approved`.
- Uses Playwright to navigate to the specific chat or search for the contact.
- Types and sends the approved message.
- Moves the request to `/Done` and logs the action.

## Implementation Plan (Script)

```python
import asyncio
from playwright.async_api import async_playwright
from pathlib import Path
import yaml
import shutil
import os

async def send_whatsapp_reply(vault_path, approved_file):
    vault = Path(vault_path)
    file_path = Path(approved_file)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Simple YAML extraction
    import re
    meta_match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
    if not meta_match: return False
    
    metadata = yaml.safe_load(meta_match.group(1))
    if metadata.get('type') != 'whatsapp_reply': return False
    
    recipient = metadata.get('to')
    message = metadata.get('message')

    async with async_playwright() as p:
        browser = await p.chromium.launch_persistent_context(
            user_data_dir='./session/whatsapp',
            headless=True
        )
        page = await browser.new_page()
        await page.goto('https://web.whatsapp.com/')
        
        # Wait for chat list
        await page.wait_for_selector('[data-testid="chat-list"]')
        
        # Search for contact
        search_box = await page.wait_for_selector('[data-testid="chat-list-search"]')
        await search_box.click()
        await search_box.fill(recipient)
        await page.keyboard.press("Enter")
        
        # Wait for chat to open and type message
        await page.wait_for_timeout(2000)
        message_box = await page.wait_for_selector('[data-testid="conversation-compose-box-input"]')
        await message_box.fill(message)
        await page.keyboard.press("Enter")
        
        await page.wait_for_timeout(2000)
        await browser.close()
        
    return True

if __name__ == "__main__":
    # Logic to monitor /Approved for whatsapp_reply types
    pass
```

## Usage
`@WhatsApp Responder send to "Contact Name" message "Your reply here"`
