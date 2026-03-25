import asyncio
from playwright.async_api import async_playwright
from pathlib import Path
import yaml
import sys
import os

class SocialMediaPoster:
    def __init__(self, vault_path):
        self.vault = Path(vault_path)
        self.session_dir = self.vault / 'session'
        self.logs_dir = self.vault / 'Logs'
        self.session_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)

    async def post_to_twitter(self, content, image_path=None):
        print(f"[TWITTER] Starting fast post attempt...")
        async with async_playwright() as p:
            context = await p.chromium.launch_persistent_context(
                user_data_dir=str(self.session_dir / 'twitter'),
                headless=False,
                args=["--disable-blink-features=AutomationControlled"]
            )
            page = await context.new_page()
            await page.goto('https://twitter.com/compose/tweet', wait_until="domcontentloaded")
            
            try:
                if image_path and os.path.exists(image_path):
                    print(f"[TWITTER] Uploading image...")
                    file_input = await page.wait_for_selector('input[type="file"][data-testid="fileInput"]', timeout=5000)
                    await file_input.set_input_files(image_path)
                    await page.wait_for_timeout(1000)

                textbox = await page.wait_for_selector('[data-testid="tweetTextarea_0"]', timeout=10000)
                await textbox.click(force=True)
                await page.keyboard.type(content)
                
                submit = await page.wait_for_selector('[data-testid="tweetButtonInline"]')
                await submit.click(force=True)
                await page.wait_for_timeout(4000)
                print("[TWITTER] Post successful!")
            except Exception as e:
                print(f"[ERROR] Twitter post failed: {e}")
                await page.screenshot(path="Logs/twitter_error.png")
                raise e
            finally:
                await context.close()

    async def post_to_linkedin(self, content, image_path=None):
        print(f"[LINKEDIN] Starting verified post attempt...")
        async with async_playwright() as p:
            context = await p.chromium.launch_persistent_context(
                user_data_dir=str(self.session_dir / 'linkedin'),
                headless=False,
                args=["--disable-blink-features=AutomationControlled"]
            )
            page = await context.new_page()
            
            try:
                await page.goto('https://www.linkedin.com/feed/', wait_until="domcontentloaded", timeout=45000)
                await page.wait_for_timeout(4000)

                # 1. Trigger post box
                trigger_selectors = [
                    'button:has-text("Start a post")',
                    '[aria-label="Start a post"]',
                    '.share-mbw-trigger'
                ]
                trigger_found = False
                for sel in trigger_selectors:
                    try:
                        btn = await page.wait_for_selector(sel, state="visible", timeout=10000)
                        await btn.click(force=True)
                        trigger_found = True
                        print(f"[LINKEDIN] Post dialog opened via: {sel}")
                        break
                    except: continue
                if not trigger_found: raise Exception("LinkedIn trigger not found")

                # 2. Handle Image
                if image_path and os.path.exists(image_path):
                    print(f"[LINKEDIN] Attempting surgical image upload: {image_path}")
                    try:
                        # Direct input search to avoid explorer popup
                        file_input = await page.query_selector('input[type="file"]')
                        if not file_input:
                            media_btn = await page.wait_for_selector('button[aria-label="Add media"], .share-promoted-detour-button', timeout=5000)
                            await media_btn.click(force=True)
                            file_input = await page.wait_for_selector('input[type="file"]', state="attached", timeout=5000)
                        
                        await file_input.set_input_files(image_path)
                        print("[LINKEDIN] Image files set. Processing media editor...")
                        
                        # Wait for the media editor's 'Next' button
                        next_btn = await page.wait_for_selector('button:has-text("Next"), .share-box-footer__primary-btn', state="visible", timeout=10000)
                        await next_btn.click(force=True)
                        print("[LINKEDIN] Media processing confirmed.")
                        await page.wait_for_timeout(3000)
                    except Exception as e:
                        print(f"[LINKEDIN] Image upload error: {e}")

                # 3. Fill text
                print("[LINKEDIN] Entering text content...")
                editor = await page.wait_for_selector('div[role="textbox"], .ql-editor', state="visible", timeout=10000)
                await editor.click(force=True)
                await page.keyboard.type(content, delay=50)
                await page.wait_for_timeout(2000)

                # 4. Post Submission & Verification
                print("[LINKEDIN] Submitting post...")
                post_sels = [
                    'button:has-text("Post")',
                    '.share-actions__primary-action',
                    'button[role="button"]:has-text("Post")'
                ]
                
                post_confirmed = False
                for sel in post_sels:
                    try:
                        btn = await page.query_selector(sel)
                        if btn and await btn.is_visible():
                            await btn.click(force=True)
                            print(f"[LINKEDIN] Clicked Post button: {sel}")
                            # Verify dialog disappears
                            await page.wait_for_selector('div[role="dialog"]', state="hidden", timeout=15000)
                            post_confirmed = True
                            break
                    except: continue

                if post_confirmed:
                    print("[LINKEDIN] SUCCESS: Post confirmed (Dialog closed).")
                    await page.wait_for_timeout(3000)
                else:
                    await page.screenshot(path="Logs/linkedin_final_fail.png")
                    raise Exception("Final 'Post' action failed to close the dialog.")

            except Exception as e:
                print(f"[ERROR] LinkedIn failed: {e}")
                await page.screenshot(path="Logs/linkedin_last_error.png")
                raise e
            finally:
                await context.close()

    async def post_to_facebook(self, content, image_path=None):
        print(f"[FACEBOOK] Starting verified post attempt...")
        async with async_playwright() as p:
            context = await p.chromium.launch_persistent_context(
                user_data_dir=str(self.session_dir / 'facebook'),
                headless=False,
                args=["--disable-blink-features=AutomationControlled"]
            )
            page = await context.new_page()
            
            try:
                # 1. Open Facebook & Verify
                await page.goto('https://www.facebook.com/', wait_until="domcontentloaded", timeout=45000)
                await page.wait_for_timeout(4000)
                
                # Check for login
                if "login" in page.url or await page.query_selector('input[name="email"]'):
                    print("[FACEBOOK] Login page detected. Please log in manually.")
                    await page.wait_for_timeout(5000)

                # 2. Trigger Post Dialog
                trigger_selectors = [
                    'span:has-text("What\'s on your mind?")',
                    'div[role="button"]:has-text("What\'s on your mind?")',
                    'div[aria-label^="What\'s on your mind?"]'
                ]
                trigger_found = False
                for sel in trigger_selectors:
                    try:
                        btn = await page.wait_for_selector(sel, state="visible", timeout=10000)
                        await btn.click(force=True)
                        trigger_found = True
                        print(f"[FACEBOOK] Trigger found: {sel}")
                        break
                    except: continue
                
                if not trigger_found:
                    print("[FACEBOOK] Feed trigger failed, navigating to PROFILE page...")
                    await page.goto('https://www.facebook.com/me', wait_until="domcontentloaded")
                    await page.wait_for_timeout(4000)
                    btn = await page.wait_for_selector('div[role="button"]:has-text("What\'s on your mind?"), span:has-text("What\'s on your mind?")', state="visible", timeout=10000)
                    await btn.click(force=True)
                    print("[FACEBOOK] Profile trigger clicked.")

                # Wait for dialog to be ready
                await page.wait_for_selector('div[role="dialog"]', state="visible", timeout=10000)
                print("[FACEBOOK] Post dialog is open.")

                # 3. Handle Image (Upload First)
                if image_path and os.path.exists(image_path):
                    print(f"[FACEBOOK] Attempting surgical image upload: {image_path}")
                    try:
                        # Find ANY hidden file input in the dialog first to avoid explorer popup
                        file_input = await page.query_selector('div[role="dialog"] input[type="file"]')
                        if not file_input:
                            print("[FACEBOOK] Media icon fallback...")
                            media_btn = await page.wait_for_selector('div[role="dialog"] div[aria-label="Photo/video"]', state="visible", timeout=5000)
                            await media_btn.click()
                            file_input = await page.wait_for_selector('div[role="dialog"] input[type="file"]', state="attached", timeout=5000)
                        
                        await file_input.set_input_files(image_path)
                        print("[FACEBOOK] Image files set. Verifying preview...")
                        await page.wait_for_selector('div[aria-label="Remove Photo"], div[aria-label="Remove"], [aria-label="Remove"]', timeout=8000)
                        print("[FACEBOOK] Image preview confirmed.")
                    except Exception as e:
                        print(f"[FACEBOOK] Image upload warned: {e}")
                await page.wait_for_timeout(2000)

                # 4. Fill Content
                print("[FACEBOOK] Entering text content...")
                editor = await page.wait_for_selector('div[role="dialog"] div[role="textbox"]', state="visible", timeout=10000)
                await editor.click(force=True)
                await page.keyboard.type(content, delay=40)
                await page.wait_for_timeout(2000)

                # 5. Final 4-Step Post Sequence (Next -> Back -> Next -> Post)
                print("[FACEBOOK] Starting confirmed 4-step sequence...")
                
                # Step 1: Click 'Next' (to open audience/group menu)
                next_btn = await page.query_selector('div[role="dialog"] div[aria-label="Next"][role="button"], div[role="dialog"] span:has-text("Next")')
                if next_btn and await next_btn.is_visible():
                    print("[FACEBOOK] Step 1: Clicking 'Next' to trigger menu...")
                    await next_btn.click(force=True)
                    await page.wait_for_timeout(4000)
                    
                    # Step 2: Click 'Back' (to return from 'Add to your post' menu)
                    print("[FACEBOOK] Step 2: Checking for 'Back' arrow to bypass menu...")
                    back_sels = [
                        '[aria-label="Back"]',
                        'div[aria-label="Back"][role="button"]',
                        'div[role="button"]:has(i[class*="x1b96yi2"])',
                        'div[role="button"] .x1b96yi2',
                        '.x1i10hfl[role="button"] i'
                    ]
                    for bsel in back_sels:
                        try:
                            back_arrow = await page.wait_for_selector(bsel, state="visible", timeout=3000)
                            if back_arrow:
                                print(f"[FACEBOOK] Back arrow found, clicking to return...")
                                await back_arrow.click(force=True)
                                await page.wait_for_timeout(4000)
                                break
                        except: continue

                # Step 3: Click 'Next' AGAIN (if it reappears on the cleaned dialog)
                next_btn_again = await page.query_selector('span:has-text("Next"), div[aria-label="Next"][role="button"]')
                if next_btn_again and await next_btn_again.is_visible():
                    print("[FACEBOOK] Step 3: Clicking 'Next' again to proceed to final stage...")
                    await next_btn_again.click(force=True)
                    await page.wait_for_timeout(4000)

                # Step 4: Click 'Post'
                print("[FACEBOOK] Step 4: Locating final Post button...")
                is_done = False
                post_sels = [
                    'div[role="dialog"] div[aria-label="Post"][role="button"]:not([disabled])',
                    'div[role="dialog"] div[role="button"]:has-text("Post"):not([disabled])',
                    'div[role="dialog"] span:has-text("Post")',
                    '[aria-label="Post"]'
                ]
                
                for attempt in range(2):
                    for sel in post_sels:
                        try:
                            btn = await page.query_selector(sel)
                            if btn and await btn.is_visible():
                                print(f"[FACEBOOK] Clicking Final Post: {sel}")
                                await btn.click(force=True)
                                # Success proof: dialog disappears
                                await page.wait_for_selector('div[role="dialog"]', state="hidden", timeout=15000)
                                is_done = True
                                break
                        except: continue
                    if is_done: break

                if is_done:
                    print("[FACEBOOK] SUCCESS: Post confirmed (Dialog closed).")
                    await page.wait_for_timeout(3000)
                else:
                    await page.screenshot(path="Logs/fb_final_error.png")
                    print("[FACEBOOK] ERROR: Could not confirm post completion.")
                    raise Exception("Final 'Post' action failed to close the dialog.")

            except Exception as e:
                print(f"[ERROR] Facebook operation failed: {e}")
                await page.screenshot(path="Logs/fb_last_error.png")
                raise e
            finally:
                await context.close()

    async def post_to_whatsapp(self, content, target, image_path=None):
        print(f"[WHATSAPP] Starting post attempt to {target}...")
        async with async_playwright() as p:
            context = await p.chromium.launch_persistent_context(
                user_data_dir=str(self.session_dir / 'whatsapp'),
                headless=False,
                args=["--disable-blink-features=AutomationControlled"]
            )
            page = await context.new_page()
            
            try:
                await page.goto('https://web.whatsapp.com/', wait_until="domcontentloaded", timeout=60000)
                
                # Wait for WhatsApp to load (search box is a good indicator)
                print("[WHATSAPP] Waiting for login/load...")
                search_selector = 'div[contenteditable="true"][data-tab="3"]'
                try:
                    await page.wait_for_selector(search_selector, timeout=45000)
                except:
                    print("[WHATSAPP] Search box not found. Might need QR scan.")
                    await page.wait_for_timeout(10000) # Give user time if QR is on screen
                    await page.wait_for_selector(search_selector, timeout=60000)

                # 1. Search for contact
                print(f"[WHATSAPP] Searching for: {target}")
                search_box = await page.wait_for_selector(search_selector)
                await search_box.click()
                await page.keyboard.type(target)
                await page.wait_for_timeout(3000)
                
                # Click the contact in results
                # Look for span with title matching target
                contact_selector = f'span[title="{target}"]'
                await page.click(contact_selector)
                await page.wait_for_timeout(2000)

                # 2. Handle Image
                if image_path and os.path.exists(image_path):
                    print(f"[WHATSAPP] Uploading image: {image_path}")
                    # Click attach (plus icon or paperclip)
                    attach_btns = ['span[data-icon="plus"]', 'span[data-icon="attach-menu-plus"]', 'div[aria-label="Attach"]']
                    attached = False
                    for btn in attach_btns:
                        try:
                            await page.click(btn, timeout=5000)
                            attached = True
                            break
                        except: continue
                    
                    if attached:
                        # Click Photos & Videos (input type file is usually nearby)
                        file_input = await page.wait_for_selector('input[type="file"][accept*="image"]', state="attached")
                        await file_input.set_input_files(image_path)
                        
                        # Wait for preview send button
                        send_media_btn = await page.wait_for_selector('span[data-icon="send"], div[aria-label="Send"]', timeout=15000)
                        await send_media_btn.click()
                        await page.wait_for_timeout(2000)
                
                # 3. Type Content
                print("[WHATSAPP] Entering message...")
                # The message box usually has data-tab="10" when in a chat
                message_box_selector = 'div[contenteditable="true"][data-tab="10"]'
                message_box = await page.wait_for_selector(message_box_selector)
                await message_box.click()
                await page.keyboard.type(content)
                await page.keyboard.press("Enter")
                
                await page.wait_for_timeout(3000)
                print("[WHATSAPP] Message sent successfully!")

            except Exception as e:
                print(f"[ERROR] WhatsApp failed: {e}")
                await page.screenshot(path="Logs/whatsapp_error.png")
                raise e
            finally:
                await context.close()

    async def execute_from_file(self, approved_file):
        with open(approved_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        import re
        meta_match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
        if not meta_match: return
        
        metadata = yaml.safe_load(meta_match.group(1))
        platform = metadata.get('platform', '').lower()
        post_content = metadata.get('content')
        image_path = metadata.get('image')
        
        if platform in ['twitter', 'x']:
            await self.post_to_twitter(post_content, image_path)
        elif platform == 'linkedin':
            await self.post_to_linkedin(post_content, image_path)
        elif platform == 'facebook':
            await self.post_to_facebook(post_content, image_path)
        elif platform == 'whatsapp':
            target = metadata.get('target')
            if target:
                await self.post_to_whatsapp(post_content, target, image_path)
            else:
                print("[ERROR] WhatsApp post requires a 'target' in metadata.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        poster = SocialMediaPoster('.')
        asyncio.run(poster.execute_from_file(sys.argv[1]))
