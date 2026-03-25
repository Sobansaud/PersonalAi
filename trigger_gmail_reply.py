import sys
import os
import json
import base64
from pathlib import Path
from email.mime.text import MIMEText

# Add project root to sys.path
root_path = Path(__file__).parent.absolute()
if str(root_path) not in sys.path:
    sys.path.append(str(root_path))

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from skills.audit_logger import AuditLogger

# Scopes required for Gmail API
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

def authenticate_gmail():
    creds = None
    token_path = os.path.join(os.getcwd(), 'token.json')
    
    if os.path.exists(token_path):
        with open(token_path, 'r') as token:
            creds = Credentials.from_authorized_user_info(json.load(token))
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            print("[ERROR] Gmail token expired or invalid. Please re-authenticate via gmail_watcher.py.")
            return None
            
    return build('gmail', 'v1', credentials=creds)

def send_reply(service, msg_id, reply_text):
    try:
        # Get original message for headers
        original_msg = service.users().messages().get(userId='me', id=msg_id).execute()
        headers = original_msg['payload']['headers']
        
        to_email = next((h['value'] for h in headers if h['name'] == 'From'), '')
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '')
        orig_msg_id = next((h['value'] for h in headers if h['name'] == 'Message-ID'), '')
        references = next((h['value'] for h in headers if h['name'] == 'References'), '')
        
        if not subject.lower().startswith('re: '):
            subject = 'Re: ' + subject
            
        message = MIMEText(reply_text)
        message['to'] = to_email
        message['subject'] = subject
        message['In-Reply-To'] = orig_msg_id
        message['References'] = (references + ' ' + orig_msg_id).strip()
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        service.users().messages().send(
            userId='me',
            body={'raw': raw_message, 'threadId': original_msg['threadId']}
        ).execute()
        
        return True, to_email, subject
    except Exception as e:
        return False, str(e), ""

def main():
    if len(sys.argv) < 3:
        print("Usage: python trigger_gmail_reply.py <msg_id> <reply_text>")
        return

    msg_id = sys.argv[1]
    reply_text = sys.argv[2]
    
    service = authenticate_gmail()
    if not service:
        return

    logger = AuditLogger('.')
    success, result, subject = send_reply(service, msg_id, reply_text)
    
    if success:
        logger.log("Gmail Dashboard Reply", "trigger_gmail_reply.py", "success", f"To: {result} | Subj: {subject}")
        print(f"[SUCCESS] Reply sent to {result}")
    else:
        logger.log("Gmail Dashboard Reply", "trigger_gmail_reply.py", "failed", result)
        print(f"[ERROR] Failed to send reply: {result}")

if __name__ == "__main__":
    main()
