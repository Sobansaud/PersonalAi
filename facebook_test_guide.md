# 🌐 Facebook Automation Test Guide

Facebook automation is now ready for testing. Follow these steps for "Easy Mode" testing.

---

## Step 1: Login (Only First Time)
Since we use real browser automation (Playwright), you need to log in manually once so the AI can save your session.
1. Run the executor manually to open a browser window:
   ```bash
   python -c "import asyncio; from skills.social_media_executor_v2 import SocialMediaPoster; p = SocialMediaPoster('.'); asyncio.run(p.post_to_facebook('Login check'))"
   ```
2. Log in to Facebook and wait for your homepage to load.
3. Once logged in, you can close the browser window. Your login session is now saved in `./session/facebook`.

---

## Step 2: Create a Facebook Post Draft
To post something, the AI first creates a draft for you to check.
1. Run this special test script:
   ```bash
   python trigger_facebook_post.py
   ```
2. This will create a file in the folder: `/Pending_Approval`.

---

## Step 3: Approve to Publish
The AI will **never** post without your explicit permission.
1. Open the `/Pending_Approval` folder.
2. Find the file starting with `POST_FACEBOOK_...`.
3. **Move** that file into the `/Approved` folder.

---

## Step 4: Watch the Automation
Once you move the file to `/Approved`, the AI "Muscle" will take over.
1. Ensure the `master_orchestrator.py` is running in a terminal.
2. The orchestrator will detect the file, open a browser, navigate to Facebook, type your post, and click "Post"!

---

## Troubleshooting
- If it fails, check `/Logs/facebook_error.png` to see what went wrong.
- Make sure your login session is active.
