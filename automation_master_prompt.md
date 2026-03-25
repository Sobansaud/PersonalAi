# 🤖 AI Social Media Automation: Master Implementation Prompt

Give the following prompt to an AI assistant (like Claude or GPT) to replicate this exact system.

---

## 📝 The Prompt

"I want to build a **Semi-Autonomous AI Social Media Manager** that uses a 'Human-in-the-Loop' (HITL) architecture. The system should be built using Python and Playwright. Here is the core specifications:

### 1. Unified Folder Architecture
Create a folder structure to manage task flow:
- `/Pending_Approval`: AI saves drafted posts here (Markdown with YAML meta).
- `/Approved`: Human moves files here to give permission to post.
- `/Done`: AI moves files here after successful posting.
- `/session`: Stores browser session data for persistent logins (Login once, save forever).
- `/Logs`: For error screenshots and event logging.

### 2. The Muscle (Social Media Executor)
Implement `social_media_executor_v2.py`:
- Use **Playwright** with `launch_persistent_context` directed at the `/session` folder.
- **LinkedIn Logic**: Handle 'Start a post' button detection and editor filling.
- **Facebook Logic**: Handle multi-step posting (Next -> Post/Share). Use `keyboard.type` for reliability.
- **Robustness**: Take screenshots to `/Logs` on any failure.

### 3. The Brain (Master Orchestrator)
Implement `master_orchestrator.py`:
- Continuously monitor `/Approved` folder.
- When it sees a `POST_...` file, it triggers the Executor.
- If successful, move to `/Done`. If fail, retry up to 3 times then cooldown.

### 4. Trigger Scripts (Draft Generation)
Implement `trigger_posts.py` scripts that:
- Generate a Markdown post with metadata (`platform`, `content`).
- Save it directly into `/Pending_Approval`.

### 5. Full Workflow (The 24/7 Loop)
1. **Login Session**: Run the script once manually to log in to LinkedIn/FB. The session is saved in `/session`.
2. **Perception/Generation**: Run a trigger script to generate a draft in `/Pending_Approval`.
3. **HITL Approval**: Manually review and move the file to `/Approved`.
4. **Execution**: The Master Orchestrator detects the file and performs the actual browser automation to post it."

---

## 🚀 How to use this
1. Copy the text above and give it to your AI assistant.
2. Ask it to "Generate the Python code for this entire system."
3. It will create the watchers, triggers, and executors we built!"
