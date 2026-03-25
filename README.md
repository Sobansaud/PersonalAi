# 🤖 Personal AI Employee - Gold Tier README

This project transforms your local environment into an autonomous "Digital FTE" (Full-Time Equivalent). It uses Claude Code as the reasoning engine, Obsidian as the dashboard, and Python Sentinels as the "senses" (Watchers).

---

## 📂 Project Structure & Folders

| Folder | Purpose |
|--------|---------|
| `/Inbox` | Generic entry point for new files. |
| `/Inbox/Finance` | Drop bank transaction CSVs here. |
| `/Needs_Action` | AI "To-Do" list. Watchers drop files here. |
| `/Pending_Approval` | All sensitive drafts (Emails, Social Posts) wait here. |
| `/Approved` | Move files here to grant the AI permission to act. |
| `/Done` | Audit trail of completed tasks. |
| `/Accounting` | Monthly transaction logs. |
| `/Briefings` | Weekly CEO Business Audits. |

---

## 👁️ The "Senses": Watchers Guide

Each watcher monitors a specific input and creates a `.md` task in `/Needs_Action`.

### 1. Gmail Watcher (`watchers/gmail_watcher.py`)
- **Real-World Case**: Monitors for "Urgent" or "Invoice" emails from clients.
- **How to Test**:
    1. Send an email to yourself with the subject: `Urgent: Invoice for Project X`.
    2. Run: `pm2 start watchers/gmail_watcher.py`.
    3. Check `/Needs_Action` for a `gmail_[id].md` file.

### 2. WhatsApp Watcher (`watchers/whatsapp_watcher.py`)
- **Real-World Case**: Captures client requests via WhatsApp web automation.
- **How to Test**:
    1. Run: `python watchers/whatsapp_watcher.py`.
    2. Scan the QR code on the browser that pops up.
    3. Have a friend send you: `Hi, I need payment details for the last invoice`.
    4. Check `/Needs_Action` for the captured message.

### 3. LinkedIn Watcher (`watchers/linkedin_watcher.py`)
- **Real-World Case**: Scans for business leads in your LinkedIn messages.
- **How to Test**:
    1. Log in to LinkedIn manually in the browser opened by the script.
    2. Wait for a message containing keywords like `sales`, `client`, or `project`.
    3. Check `/Needs_Action` for the new lead.

### 4. Finance Watcher (`watchers/finance_watcher.py`)
- **Real-World Case**: Audits bank statements for revenue tracking and subscription costs.
- **How to Test**:
    1. Create a `test.csv` file with columns: `Date,Description,Amount,Category`.
    2. Drop it into `/Inbox/Finance/`.
    3. Run: `python watchers/finance_watcher.py`.
    4. Check `/Accounting/` for the log and `/Briefings/` for the audit report.

### 5. Filesystem Watcher (`watchers/filesystem_watcher.py`)
- **Real-World Case**: Processes documents you manually drop into the system.
- **How to Test**:
    1. Drop any PDF or TXT file into the `/Inbox` folder.
    2. Check `/Needs_Action` for a `FILE_[name]_metadata.md` file.

---

## 🧠 Reasoning & Actions

### CEO Briefing (`skills/ceo_briefing_skill.md`)
- **Logic**: Combines your `Business_Goals.md` with current `Accounting` logs.
- **Execution**: Run `python skills/ceo_briefing_analyzer.py` to generate your "Monday Morning CEO Briefing".

### Social Media Manager (`skills/social_media_manager.md`)
- **Logic**: Drafts posts for X, FB, and Instagram.
- **Workflow**:
    1. AI drafts a post in `/Pending_Approval`.
    2. You edit/review the markdown.
    3. Move the file to `/Approved`.
    4. AI (via MCP) publishes the post.

---

## 🚀 Orchestration & Automation (The "Master Mind")

To run your AI Employee with full automation, use the central orchestrator:

1. **Master Orchestrator**: Manages all watchers and scheduled tasks.
   - Run: `python master_orchestrator.py`
   - This will launch Gmail, WhatsApp, LinkedIn, Finance, and Filesystem watchers in the background.

2. **Watchdog**: Ensures the system stays alive.
   - Run: `python watchdog.py`
   - This monitors the orchestrator and restarts it if it crashes.

3. **Ralph Wiggum Loop**: Keeps Claude active for reasoning.
   - Run: `.\ralph-loop.bat`

---

## 🛠️ Performance & Actions

- **Social Media**: Actions moved to `/Approved` are executed via `skills/social_media_executor_v2.py`.
- **WhatsApp Replies**: Approving a `whatsapp_reply` type file triggers `skills/whatsapp_responder.md`.
- **Invoicing**: Use the `@CEO Briefing` skill to generate financial reports.

---
> [!IMPORTANT]
> **Privacy First**: All data remains local in your Obsidian vault. Only summaries and actions are sent to the AI via API.