import streamlit as st
import subprocess
import pandas as pd
import os
import json
import time
from datetime import datetime
from pathlib import Path

# --- Configuration & Branding ---
st.set_page_config(
    page_title="CodeVerse AI By Soban | Executive Control",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for Premium Executive Look
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: #E2E8F0;
    }
    
    .main { 
        background-color: #080A0F; 
    }
    
    /* Global Card/Container Hover Effect */
    div.stVerticalBlock > div {
        transition: transform 0.2s ease-in-out;
    }

    /* Elegant Metric Cards */
    .metric-container {
        background: linear-gradient(145deg, #131722 0%, #0D1117 100%);
        padding: 1.5rem;
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    
    .metric-container:hover {
        border-color: rgba(99, 102, 241, 0.4);
        transform: translateY(-5px);
    }
    
    /* Platform Command Headers */
    .platform-header {
        background: rgba(23, 28, 38, 0.8);
        backdrop-filter: blur(10px);
        padding: 1.25rem 1.75rem;
        border-radius: 14px 14px 0 0;
        border-top: 1px solid rgba(255, 255, 255, 0.08);
        border-left: 1px solid rgba(255, 255, 255, 0.08);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
        margin-top: 1.5rem;
        display: flex;
        align-items: center;
        gap: 15px;
    }

    .platform-header span.platform-name {
        font-size: 1.3rem;
        font-weight: 800;
        letter-spacing: 0.5px;
        color: #FFFFFF;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }

    /* Content Area for Platforms */
    .platform-body {
        background: #10141D;
        padding: 1.5rem;
        border-radius: 0 0 14px 14px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        border-left: 1px solid rgba(255, 255, 255, 0.08);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 1rem;
    }

    .status-online { color: #10B981; font-weight: 700; text-shadow: 0 0 10px rgba(16, 185, 129, 0.2); }
    .status-offline { color: #EF4444; font-weight: 700; }
    
    /* Buttons Styling */
    .stButton>button {
        background: linear-gradient(90deg, #6366F1 0%, #4F46E5 100%);
        border: none;
        color: white;
        font-weight: 700;
        padding: 0.6rem 1.2rem;
        border-radius: 10px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        text-transform: none;
        letter-spacing: 0.5px;
        width: 100%;
    }
    
    .stButton>button:hover {
        transform: scale(1.02);
        box-shadow: 0 0 20px rgba(99, 102, 241, 0.4);
        opacity: 0.9;
    }

    /* AI Generate Button Variation */
    div[data-testid="stButton"] button[key^="gen_"] {
        background: linear-gradient(90deg, #EC4899 0%, #D946EF 100%);
    }

    /* Input Fields Styling */
    .stTextArea textarea, .stTextInput input {
        background-color: #0A0D14 !important;
        border: 1px solid #232936 !important;
        color: #F8FAFC !important;
        border-radius: 8px !important;
    }

    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: #6366F1 !important;
        box-shadow: 0 0 0 1px #6366F1 !important;
    }
    
    .highlight-text {
        background: linear-gradient(90deg, #818CF8, #C084FC);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }

    /* Terminal Style Console */
    .terminal-window {
        background-color: #05070A;
        border: 1px solid #1A1E26;
        border-radius: 12px;
        padding: 1.5rem;
        font-family: 'JetBrains Mono', 'Fira Code', monospace;
        color: #33FF33;
        font-size: 0.9rem;
        line-height: 1.4;
        height: 600px;
        overflow-y: auto;
        box-shadow: inset 0 0 20px rgba(0,0,0,0.8);
    }
    
    .terminal-header {
        background: #1A1E26;
        padding: 8px 15px;
        border-radius: 12px 12px 0 0;
        display: flex;
        align-items: center;
        gap: 8px;
        border: 1px solid #2D3442;
        margin-bottom: -1px;
    }

    .dot { width: 10px; height: 10px; border-radius: 50%; }
    .dot-red { background: #FF5F56; }
    .dot-yellow { background: #FFBD2E; }
    .dot-green { background: #27C93F; }

    .log-entry { margin-bottom: 5px; border-left: 2px solid #6366F1; padding-left: 10px; }
    .log-success { border-color: #10B981; }
    .log-error { border-color: #EF4444; color: #EF4444; }
</style>
""", unsafe_allow_html=True)

# --- Helper Functions ---
def get_pm2_status():
    try:
        result = subprocess.run(["pm2", "jlist"], capture_output=True, text=True, shell=True)
        return json.loads(result.stdout) if result.returncode == 0 else []
    except: return []

def manage_service(action, service_name="all"):
    try:
        subprocess.run(["pm2", action, service_name], check=True, shell=True)
        st.toast(f"System: {action.capitalize()} {service_name} success", icon="⚡")
        time.sleep(1)
    except Exception as e:
        st.error(f"Execution Error: {e}")

def get_stats():
    audit_log = Path("Logs/Audit_Log.md")
    stats = {"emails": 0, "replies": 0, "posts": 0, "errors": 0}
    if audit_log.exists():
        content = audit_log.read_text(encoding="utf-8")
        stats["emails"] = content.count("Saved to Inbox")
        stats["replies"] = content.count("Reply Sent")
        stats["posts"] = content.count("Post")
        stats["errors"] = content.lower().count("error")
    return stats

def run_script(script_path, args=None):
    cmd = ["python", script_path]
    if args: cmd.extend(args)
    subprocess.Popen(cmd, shell=True) # Run in background
    st.toast(f"Initiating: {os.path.basename(script_path)}", icon="🧪")

# --- Gmail API Helpers ---
def authenticate_gmail():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    creds = None
    token_path = os.path.join(os.getcwd(), 'token.json')
    if os.path.exists(token_path):
        with open(token_path, 'r') as token:
            creds = Credentials.from_authorized_user_info(json.load(token))
    if not creds or not creds.valid:
        return None
    return build('gmail', 'v1', credentials=creds)

def fetch_unread_emails(service):
    try:
        results = service.users().messages().list(userId='me', q='is:unread', maxResults=10).execute()
        messages = results.get('messages', [])
        email_data = []
        for msg in messages:
            m = service.users().messages().get(userId='me', id=msg['id']).execute()
            headers = m['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '(No Subject)')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
            
            # Simple body extraction
            body = ""
            if 'parts' in m['payload']:
                for part in m['payload']['parts']:
                    if part['mimeType'] == 'text/plain':
                        import base64
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                        break
            elif 'body' in m['payload'] and 'data' in m['payload']['body']:
                import base64
                body = base64.urlsafe_b64decode(m['payload']['body']['data']).decode('utf-8')
            
            email_data.append({
                "id": msg['id'],
                "subject": subject,
                "from": sender,
                "body": body,
                "threadId": m['threadId']
            })
        return email_data
    except: return []

def mark_as_read(service, msg_id):
    try:
        service.users().messages().modify(userId='me', id=msg_id, body={'removeLabelIds': ['UNREAD']}).execute()
        return True
    except: return False

# --- Sidebar UI ---
with st.sidebar:
    st.markdown("<h1 class='highlight-text' style='font-size: 2.2rem; margin-bottom: 0;'>CodeVerse</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #718096; font-size: 0.9rem; margin-top: -5px;'>INTELLIGENT WORKFORCE V2.0</p>", unsafe_allow_html=True)
    st.divider()
    page = st.radio("CORE SYSTEMS", ["EXECUTIVE SUMMARY", "SOCIAL ORCHESTRATOR", "GMAIL HUB", "GMAIL INTERACTIVE", "LIVE CONSOLE", "AUDIT VAULT"])
    st.divider()
    
    st.subheader("SERVICE CONTROLS")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("▶ START ALL"): manage_service("start", "ecosystem.config.js")
    with c2:
        if st.button("⏹ STOP ALL"): manage_service("stop", "all")
    
    if st.button("♻ SYSTEM RESTART"): manage_service("restart", "all")
    
    st.divider()
    if st.button("🔄 REFRESH INTERFACE"): st.rerun()

# --- Page: Executive Summary ---
if page == "EXECUTIVE SUMMARY":
    st.markdown("<h2 style='margin-bottom: 2rem;'>Executive System Summary</h2>", unsafe_allow_html=True)
    
    stats = get_stats()
    c1, c2, c3, c4 = st.columns(4)
    
    with c1:
        st.markdown(f"<div class='metric-container'><div style='color: #A0AEC0; font-size: 0.8rem;'>CLIENT INBOX</div><div style='font-size: 1.8rem; font-weight: 800;'>{stats['emails']}</div></div>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div class='metric-container'><div style='color: #A0AEC0; font-size: 0.8rem;'>AI RESPONSES</div><div style='font-size: 1.8rem; font-weight: 800; color: #6366F1;'>{stats['replies']}</div></div>", unsafe_allow_html=True)
    with c3:
        st.markdown(f"<div class='metric-container'><div style='color: #A0AEC0; font-size: 0.8rem;'>MARKETING REACH</div><div style='font-size: 1.8rem; font-weight: 800; color: #10B981;'>{stats['posts']}</div></div>", unsafe_allow_html=True)
    with c4:
        health = "OPTIMAL" if stats["errors"] == 0 else "DEGRADED"
        color = "#10B981" if health == "OPTIMAL" else "#EF4444"
        st.markdown(f"<div class='metric-container'><div style='color: #A0AEC0; font-size: 0.8rem;'>SYSTEM HEALTH</div><div style='font-size: 1.5rem; font-weight: 800; color: {color};'>{health}</div></div>", unsafe_allow_html=True)

    st.subheader("⚡ Background Services Status")
    pm2 = get_pm2_status()
    if pm2:
        for app in pm2:
            status = app['pm2_env']['status']
            status_class = "status-online" if status == "online" else "status-offline"
            with st.container():
                cols = st.columns([3, 1, 1, 1, 1])
                cols[0].markdown(f"**{app['name']}**")
                cols[1].markdown(f"<span class='{status_class}'>{status.upper()}</span>", unsafe_allow_html=True)
                cols[2].markdown(f"CPU: {app['monit']['cpu']}%")
                cols[3].markdown(f"MEM: {app['monit']['memory']//1024//1024}MB")
                if cols[4].button("RESTART", key=f"res_{app['name']}"): manage_service("restart", app['name'])
                st.divider()
    else:
        st.info("System currently idle. Click 'START ALL' in the sidebar to initiate workers.")

# --- Page: Social Orchestrator ---
elif page == "SOCIAL ORCHESTRATOR":
    st.markdown("<h2 class='highlight-text'>Social Media Master Orchestrator</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #718096; margin-top: -10px;'>Construct, Review, and Execute multi-platform campaigns.</p>", unsafe_allow_html=True)
    
    platforms = [
        {"id": "FB", "name": "Facebook", "icon": "🌐", "key": "facebook", "trigger": "trigger_facebook_post.py"},
        {"id": "LI", "name": "LinkedIn", "icon": "📑", "key": "linkedin", "trigger": "trigger_linkedin_post.py"},
        {"id": "TW", "name": "Twitter", "icon": "🦋", "key": "twitter", "trigger": "trigger_twitter_post.py"},
        {"id": "WA", "name": "WhatsApp", "icon": "💬", "key": "whatsapp", "trigger": "trigger_whatsapp_post.py"}
    ]
    
    for p in platforms:
        st.markdown(f"""
        <div class="platform-header">
            <span style="font-size: 1.8rem;">{p['icon']}</span>
            <span class="platform-name">{p['name'].upper()} MASTER COMMAND</span>
        </div>
        <div class="platform-body">
        """, unsafe_allow_html=True)
        
        c1, c2 = st.columns([1, 1])
        
        # Action 1: Generate AI Draft
        with c1:
            if st.button(f"✨ GENERATE PREMIUM AI POST", key=f"gen_{p['id']}"):
                message = f"🚀 CodeVerse AI is transforming business automation! Join the revolution. #{p['name']} #Automation #AI"
                if p['id'] == "WA":
                    message = "Hello! Check out CodeVerse AI - Transforming business automation. 🚀"
                st.session_state[f"draft_{p['id']}"] = message
                st.toast(f"AI Draft ready for {p['name']}!", icon="✨")

        # Initialize draft if not exists
        if f"draft_{p['id']}" not in st.session_state:
            st.session_state[f"draft_{p['id']}"] = ""

        # Content Editing Area
        if p['id'] == "WA":
            st.text_input(f"Target Contact/Group:", key=f"target_{p['id']}", placeholder="Enter exactly as in WhatsApp")
        
        st.text_area(f"Edit Content ({p['name']}):", key=f"draft_{p['id']}", height=150)
        img_file = st.file_uploader(f"📎 Attach Media", type=['png', 'jpg', 'jpeg'], key=f"img_{p['id']}")
        
        # Action 2: Final Execution
        with c2:
            if st.button(f"🚀 UPLOAD TO {p['name'].upper()} CLOUD", key=f"exec_{p['id']}"):
                text_val = st.session_state.get(f"draft_{p['id']}")
                if not text_val:
                    st.error("Content cannot be empty!")
                elif p['id'] == "WA" and not st.session_state.get(f"target_{p['id']}"):
                    st.error("Target Contact cannot be empty for WhatsApp!")
                else:
                    draft_data = {
                        "platform": p['key'],
                        "content": text_val,
                        "image": ""
                    }
                    if p['id'] == "WA":
                        draft_data["target"] = st.session_state[f"target_{p['id']}"]
                    
                    if img_file:
                        img_path = Path("Approved") / f"dashboard_upload_{p['id']}.png"
                        img_path.parent.mkdir(exist_ok=True)
                        with open(img_path, "wb") as f:
                            f.write(img_file.getbuffer())
                        draft_data["image"] = str(img_path.absolute())
                    
                    with open("Approved/DASHBOARD_DRAFT.json", "w") as f:
                        json.dump(draft_data, f)
                    
                    st.info(f"Syncing content to {p['name']} cloud...")
                    run_script("trigger_dashboard_post.py") 
        
        st.markdown("</div>", unsafe_allow_html=True)
        st.divider()

# --- Page: Gmail Hub ---
elif page == "GMAIL HUB":
    st.markdown("<h2 class='highlight-text'>AI Employee Gmail Hub</h2>", unsafe_allow_html=True)
    
    col_left, col_right = st.columns([1, 2])
    
    with col_left:
        st.markdown("<div class='metric-container'>", unsafe_allow_html=True)
        st.subheader("System Actions")
        if st.button("📥 FETCH NEW EMAILS"): run_script("watchers/gmail_watcher.py")
        if st.button("⚡ START INTERACTIVE FLOW"): 
            st.session_state["interactive_step"] = 0
            st.toast("Ready to process emails!")
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col_right:
        st.subheader("📥 Priority Inbox")
        inbox = list(Path("Inbox").glob("*.md"))
        if inbox:
            # Show top 10 most recent
            for f in sorted(inbox, key=os.path.getmtime, reverse=True)[:10]:
                msg_id = f.name.replace("inbox_gmail_", "").replace(".md", "")
                with st.expander(f"✉️ {f.name} - {datetime.fromtimestamp(f.stat().st_mtime).strftime('%H:%M')}"):
                    content = f.read_text(encoding='utf-8')
                    # Parse YAML for AI drafting if available
                    import re
                    subject_m = re.search(r'subject: "(.*?)"', content)
                    subj = subject_m.group(1) if subject_m else "Re: Client Inquiry"
                    from_m = re.search(r'from: "(.*?)"', content)
                    sender = from_m.group(1) if from_m else "Unknown Sender"
                    
                    st.markdown(f"**From:** {sender}")
                    st.markdown(f"**Subject:** {subj}")
                    st.divider()
                    st.markdown(content.split("---")[-1].strip())
                    st.divider()
                    
                    # AI Reply Section
                    st.markdown("### 🤖 Quick Response")
                    
                    # Generate Button
                    if st.button("✨ GENERATE AI REPLY", key=f"gen_reply_{msg_id}"):
                        # Extract body for AI context
                        body = content.split("---")[-1].strip()
                        # Simple logic from gmail_watcher.py adapted for dashboard
                        if 'price' in body.lower() or 'cost' in body.lower():
                            reply = "Thank you for reaching out! I'd be happy to provide a quote. Could you please share more details about your requirements?"
                        elif 'meeting' in body.lower() or 'schedule' in body.lower():
                            reply = "Thanks for the email! I'm available for a call later this week. Does Thursday at 2 PM work for you?"
                        else:
                            reply = f"Thanks for your message regarding '{subj}'. I've noted your inquiry and will look into it immediately. Is there a specific deadline?"
                        
                        st.session_state[f"reply_{msg_id}"] = reply

                    # Initialize reply draft if not exists
                    if f"reply_{msg_id}" not in st.session_state:
                        st.session_state[f"reply_{msg_id}"] = ""

                    # Editable Draft
                    edited_reply = st.text_area("Draft Reply:", value=st.session_state[f"reply_{msg_id}"], key=f"text_{msg_id}", height=120)

                    # Send Button
                    if st.button("🚀 SEND RESPONSE", key=f"send_{msg_id}"):
                        if not edited_reply:
                            st.error("Reply content cannot be empty!")
                        else:
                            run_script("trigger_gmail_reply.py", args=[msg_id, edited_reply])
                            st.success(f"Response queued for {msg_id}")
        else:
            st.markdown("<div style='text-align: center; padding: 3rem; color: #4A5568;'>Inbox cleared. No urgent items detected.</div>", unsafe_allow_html=True)

# --- Page: Gmail Interactive ---
elif page == "GMAIL INTERACTIVE":
    st.markdown("<h2 class='highlight-text'>Gmail Interactive Flow</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #718096; margin-top: -10px;'>Step-by-step email processing with AI assistance.</p>", unsafe_allow_html=True)
    
    service = authenticate_gmail()
    if not service:
        st.error("Gmail Authentication Required. Please run `gmail_watcher.py` in a terminal first to generate `token.json`.")
    else:
        # State management for interactive flow
        if "unread_emails" not in st.session_state or st.button("🔄 RE-SYNC INBOX"):
            with st.spinner("Fetching unread emails..."):
                st.session_state["unread_emails"] = fetch_unread_emails(service)
                st.session_state["current_email_idx"] = 0
                st.session_state["email_reply_draft"] = ""

        emails = st.session_state.get("unread_emails", [])
        idx = st.session_state.get("current_email_idx", 0)

        if not emails:
            st.success("All caught up! No unread emails found.")
            if st.button("Check Again"): st.rerun()
        elif idx >= len(emails):
            st.success("You've processed all fetched emails!")
            if st.button("Restart / Re-sync"): 
                del st.session_state["unread_emails"]
                st.rerun()
        else:
            email = emails[idx]
            
            # Progress bar
            progress = (idx) / len(emails)
            st.progress(progress, text=f"Processing {idx + 1} of {len(emails)}")

            # Email Card
            st.markdown(f"""
            <div class="platform-header">
                <span style="font-size: 1.5rem;">📧</span>
                <span class="platform-name">MESSAGE FROM: {email['from']}</span>
            </div>
            <div class="platform-body">
                <h3 style="margin-top: 0;">{email['subject']}</h3>
                <div style="background: #080A0F; padding: 1rem; border-radius: 8px; border: 1px solid #1A1E26; max-height: 250px; overflow-y: auto; margin-bottom: 1.5rem; font-size: 0.95rem;">
                    {email['body']}
                </div>
            """, unsafe_allow_html=True)

            c1, c2, c3 = st.columns([1, 1, 1])
            
            # Action 1: Generate AI Draft
            with c1:
                if st.button("✨ GENERATE AI REPLY", key="gen_interactive"):
                    body = email['body'].lower()
                    subj = email['subject']
                    if 'price' in body or 'cost' in body:
                        reply = "Thank you for reaching out! I'd be happy to provide a quote. Could you please share more details about your requirements?"
                    elif 'meeting' in body or 'schedule' in body:
                        reply = "Thanks for the email! I'm available for a call later this week. Does Thursday at 2 PM work for you?"
                    else:
                        reply = f"Thanks for your message regarding '{subj}'. I'll look into it immediately. Is there a specific deadline?"
                    st.session_state["email_reply_draft"] = reply

            # Action 2: Skip / Mark as Read
            with c2:
                if st.button("⏭️ SKIP FOR NOW", key="skip_interactive"):
                    st.session_state["current_email_idx"] += 1
                    st.session_state["email_reply_draft"] = ""
                    st.rerun()

            with c3:
                if st.button("✅ MARK AS READ", key="read_interactive"):
                    if mark_as_read(service, email['id']):
                        st.session_state["current_email_idx"] += 1
                        st.session_state["email_reply_draft"] = ""
                        st.toast("Marked as read!")
                        st.rerun()

            st.divider()
            # Edit and Send Area
            st.markdown("### 📝 Response Editor")
            draft = st.text_area("Finalize your message:", value=st.session_state["email_reply_draft"], key="interactive_draft_area", height=150)
            
            if st.button("🚀 SEND & MOVE TO NEXT", key="send_next"):
                if not draft:
                    st.error("Cannot send an empty reply!")
                else:
                    with st.spinner("Sending reply..."):
                        run_script("trigger_gmail_reply.py", args=[email['id'], draft])
                        mark_as_read(service, email['id'])
                        st.session_state["current_email_idx"] += 1
                        st.session_state["email_reply_draft"] = ""
                        st.toast("Reply sent successfully!")
                        time.sleep(1)
                        st.rerun()
            
            st.markdown("</div>", unsafe_allow_html=True)

# --- Page: Live Console ---
elif page == "LIVE CONSOLE":
    st.markdown("<h2 class='highlight-text'>System Live Console</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #718096; margin-top: -10px;'>Real-time operational feedback from background workers.</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([4, 1])
    with col2:
        auto_refresh = st.checkbox("Auto-Refresh (5s)", value=True)
        lines_to_show = st.slider("Lines", 10, 200, 50)
        if st.button("Clear View"): st.rerun()

    st.markdown("""
    <div class="terminal-header">
        <div class="dot dot-red"></div>
        <div class="dot dot-yellow"></div>
        <div class="dot dot-green"></div>
        <span style="color: #718096; font-size: 0.8rem; margin-left: 10px;">bash — node_orchestrator — 80×24</span>
    </div>
    """, unsafe_allow_html=True)
    
    log_file = Path("Logs/Audit_Log.md")
    if log_file.exists():
        with open(log_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
            last_lines = lines[-lines_to_show:]
            formatted_logs = "".join(last_lines)
            st.markdown(f'<div class="terminal-window"><pre style="color: inherit; background: transparent; border: none; padding: 0;">{formatted_logs}</pre></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="terminal-window">System initializing... Waiting for first log entry.</div>', unsafe_allow_html=True)

    if auto_refresh:
        time.sleep(5)
        st.rerun()

# --- Page: Audit Vault ---
elif page == "AUDIT VAULT":
    st.markdown("<h2 class='highlight-text'>System Audit Records</h2>", unsafe_allow_html=True)
    log_file = Path("Logs/Audit_Log.md")
    if log_file.exists():
        content = log_file.read_text(encoding='utf-8')
        # Split by entries if they follow a pattern, else just show text area
        entries = content.split("\n\n")
        for entry in reversed(entries):
            if entry.strip():
                st.markdown(f"<div class='metric-container'>{entry}</div>", unsafe_allow_html=True)
    else:
        st.warning("Audit Log not found. Initiate system activity to start logging.")

st.markdown("<div style='text-align: center; margin-top: 5rem; color: #4A5568; font-size: 0.8rem;'>CODEVERSE AI SYSTEMS © 2026 | BUILT BY ANTIGRAVITY</div>", unsafe_allow_html=True)
