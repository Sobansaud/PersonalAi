import os
import sys
import time
from pathlib import Path

# Add project root to sys.path to handle imports correctly
root_path = Path(__file__).parent.parent.absolute()
if str(root_path) not in sys.path:
    sys.path.append(str(root_path))

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import yaml
from datetime import datetime
import json

from skills.audit_logger import AuditLogger

# Scopes required for Gmail API
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

def authenticate_gmail():
    """Authenticate and return Gmail service object."""
    creds = None
    credentials_path = os.path.join(os.getcwd(), 'client_secret_940024157197-1k87585k4mrha97msu0invg0u4t59gfb.apps.googleusercontent.com.json')
    token_path = os.path.join(os.getcwd(), 'token.json')
    
    if os.path.exists(token_path):
        with open(token_path, 'r') as token:
            creds = Credentials.from_authorized_user_info(json.load(token))
    
    if not creds or not creds.valid or not all(scope in creds.scopes for scope in SCOPES):
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception:
                creds = None
        
        if not creds or not creds.valid:
            if os.path.exists(credentials_path):
                flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
                creds = flow.run_local_server(port=8080)
                with open(token_path, 'w') as token:
                    token.write(creds.to_json())
            else:
                print(f"[REJECT] Credentials file not found at {credentials_path}")
                return None
    
    return build('gmail', 'v1', credentials=creds)

def suggest_reply_ai(subject, body, keywords):
    """Simple proactive AI logic to suggest a reply based on keywords."""
    body_lower = body.lower()
    subject_lower = subject.lower()
    
    if 'sales' in body_lower or 'price' in body_lower or 'cost' in body_lower:
        return "Thank you for reaching out regarding our services! I'd be happy to provide you with a quote. Could you please share more details about your specific requirements?"
    elif 'meeting' in body_lower or 'schedule' in body_lower or 'call' in body_lower:
        return "Thanks for the email! I'm available for a call later this week. Does Thursday at 2 PM work for you? Or feel free to suggest a time that suits you best."
    elif 'invoice' in body_lower or 'payment' in body_lower:
        return "I've received your inquiry regarding the invoice. Let me check the status of this with our finance team and I'll get back to you shortly."
    else:
        return f"Thanks for your message regarding '{subject}'. I've noted down your inquiry and will look into it immediately. Is there any specific deadline I should be aware of?"

def send_reply(service, original_msg_id, reply_text, logger=None):
    """Send a reply to an email."""
    try:
        original_msg = service.users().messages().get(userId='me', id=original_msg_id).execute()
        headers = original_msg['payload']['headers']
        
        to_email = next((h['value'] for h in headers if h['name'] == 'From'), '')
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '')
        msg_id = next((h['value'] for h in headers if h['name'] == 'Message-ID'), '')
        references = next((h['value'] for h in headers if h['name'] == 'References'), '')
        
        if not subject.startswith('Re: '):
            subject = 'Re: ' + subject
            
        import base64
        from email.mime.text import MIMEText
        
        message = MIMEText(reply_text)
        message['to'] = to_email
        message['subject'] = subject
        message['In-Reply-To'] = msg_id
        message['References'] = (references + ' ' + msg_id).strip()
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        service.users().messages().send(
            userId='me',
            body={'raw': raw_message, 'threadId': original_msg['threadId']}
        ).execute()
        
        if logger:
            logger.log("Gmail Reply Sent", "gmail_watcher.py", "success", f"To: {to_email} | Subject: {subject}")
        
        print(f"\n[GOLD TIER AI] Reply successfully sent to {to_email}!")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to send reply: {e}")
        return False

def get_email_body(payload):
    """Recursively extract email body from payload."""
    if 'parts' in payload:
        for part in payload['parts']:
            body = get_email_body(part)
            if body: return body
    if payload.get('mimeType') == 'text/plain' and 'data' in payload.get('body', {}):
        import base64
        return base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')
    return ""

def process_emails(service, interactive=False, logger=None):
    """Check for emails and optionally interact via terminal."""
    query = 'is:unread'
    results = service.users().messages().list(userId='me', q=query, maxResults=5).execute()
    messages = results.get('messages', [])
    
    if not messages:
        if interactive: print("\n[INFO] Inbox is clean. No new unread items.")
        return
    
    keywords = ['urgent', 'invoice', 'payment', 'sales', 'client', 'project', 'help', 'meeting']
    
    for i, msg in enumerate(messages):
        msg_detail = service.users().messages().get(userId='me', id=msg['id']).execute()
        headers = msg_detail['payload']['headers']
        
        email_from = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '(No Subject)')
        email_body = get_email_body(msg_detail['payload'])
        
        content = f"{subject} {email_body}".lower()
        found_keywords = [kw for kw in keywords if kw in content]
        
        if interactive:
            print("-" * 50)
            print(f"📧 NEW EMAIL [{i+1}/{len(messages)}]")
            print(f"   From: {email_from}")
            print(f"   Subj: {subject}")
            print(f"   Tags: {', '.join([f'#{kw}' for kw in found_keywords]) if found_keywords else 'None'}")
            print("-" * 50)
            
            # Proactive AI Drafting
            suggestion = suggest_reply_ai(subject, email_body, found_keywords)
            print(f"\n🤖 [AI SUGGESTION]:\n\"{suggestion}\"")
            
            action = input("\nUse this draft (y), write manual (m), skip (s), or quit (q)? ").lower()
            
            reply_to_send = ""
            if action == 'y':
                reply_to_send = suggestion
            elif action == 'm':
                reply_to_send = input("\nType your custom reply: ")
            elif action == 'q':
                return
            
            if reply_to_send:
                send_reply(service, msg['id'], reply_to_send, logger)
                # Mark as read
                service.users().messages().modify(userId='me', id=msg['id'], body={'removeLabelIds': ['UNREAD']}).execute()
                print("✓ Email processed and archived.")
            else:
                print("Skipping...")
        else:
            # Watcher mode - Save to Inbox
            if found_keywords or any(kw in content for kw in ['client', 'sales']):
                filename = f"inbox_gmail_{msg['id']}.md"
                filepath = os.path.join('Inbox', filename)
                
                md_content = f"""---
type: gmail_incoming
from: "{email_from}"
subject: "{subject}"
keywords: {found_keywords}
status: unread
---

# 📥 Incoming Client Message
**From:** {email_from}
**Subject:** {subject}

{email_body}
"""
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(md_content)
                
                if logger:
                    logger.log("Gmail Saved to Inbox", "gmail_watcher.py", "success", f"ID: {msg['id']} | Subj: {subject}")
                
                print(f"[AI EMPLOYEE] Noted new important email in /Inbox: {subject}")
                
                # Mark as read so we don't spam the Inbox folder every loop
                service.users().messages().modify(userId='me', id=msg['id'], body={'removeLabelIds': ['UNREAD']}).execute()

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--interactive', action='store_true', help='Run in interactive AI Employee mode')
    args = parser.parse_args()
    
    print("\n" + "="*40)
    print(" 💼 PERSONAL AI EMPLOYEE - GMAIL HUB")
    print("="*40)
    
    service = authenticate_gmail()
    if not service: return
    
    logger = AuditLogger('.')

    # Ensure Inbox directory exists
    if not os.path.exists('Inbox'): os.makedirs('Inbox')

    if args.interactive:
        process_emails(service, interactive=True, logger=logger)
    else:
        print("[STATUS] Running in background mode. Watching for Sales/Client emails...")
        while True:
            try:
                process_emails(service, interactive=False, logger=logger)
                time.sleep(60)
            except Exception as e:
                print(f"[RECOVERY] Gmail interaction error: {e}")
                time.sleep(60)

if __name__ == "__main__":
    main()