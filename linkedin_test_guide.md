# 👔 LinkedIn Automation Test Guide

LinkedIn automation is part of your Silver and Gold Tier features. Here is how to test it in "Easy Mode".

---

## Step 1: Login (Only First Time)
Since we use real browser automation (Playwright), you need to log in manually once so the AI can save your session.
1. Running the watcher once will open a browser:
   ```bash
   python watchers/linkedin_watcher.py
   ```
2. Log in to LinkedIn and wait for your homepage to load.
3. Close the browser. Your login is now saved in `./session/linkedin`.

---

## Step 2: Create a Post Draft
To post something, the AI first creates a draft for you to check.
1. Run this special test script I created for you:
   ```bash
   python trigger_linkedin_post.py
   ```
2. This will create a file in the folder: `/Pending_Approval`.

---

## Step 3: Approve to Publish
The AI will **never** post without your permission.
1. Open the `/Pending_Approval` folder.
2. Find the file starting with `POST_LINKEDIN_...`.
3. **Move** that file into the `/Approved` folder.

---

## Step 4: Watch the Automation
Once you move the file to `/Approved`, the AI "Muscle" will take over.
1. If you have the `master_orchestrator.py` running, it will automatically detect the file.
2. A browser will open, navigate to LinkedIn, type your post, and click "Post"!

---

## Summary of Folders
- **Pending_Approval**: AI's suggestion.
- **Approved**: Your "Green Light" to post.
- **Done**: Audit log showing it was successful.
