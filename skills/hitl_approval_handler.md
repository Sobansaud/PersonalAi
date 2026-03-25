# HITL Approval Handler Skill

## Description
A Human-in-the-Loop (HITL) approval handler that manages sensitive actions requiring human approval before execution. This skill monitors pending approvals, executes approved actions via MCP, and handles rejections appropriately.

## Functionality
- For sensitive actions (emails, posts, payments), writes request to /Pending_Approval/[action_type]_[date].md with YAML metadata
- Monitors /Approved folder for moved files
- On approval, executes via MCP (e.g., send email from draft, publish LinkedIn post)
- If rejected, moves to /Rejected and logs the rejection
- Integrates with other skills (LinkedIn Poster, Email MCP)
- Logs all activities to /Logs/hitl_[date].md

## Configuration
- Monitored folders: /Pending_Approval, /Approved, /Rejected
- Log directory: /Logs
- Supported action types: email, linkedin_post, payment, custom

## Implementation

```python
import os
import time
import shutil
from datetime import datetime
import yaml
import json
import re
import subprocess
import sys
from pathlib import Path

def write_approval_request(action_type, details):
    """Write a request to /Pending_Approval with YAML metadata."""
    pending_path = Path("Pending_Approval")
    pending_path.mkdir(exist_ok=True)
    
    # Generate filename with action type and date
    date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{action_type}_{date_str}.md"
    filepath = pending_path / filename
    
    # Create YAML metadata
    yaml_metadata = {
        'type': action_type,
        'details': details,
        'status': 'pending',
        'requested_at': datetime.now().isoformat(),
        'approval_required': True
    }
    
    # Create markdown content with YAML front matter
    content = f"""---
{yaml.dump(yaml_metadata, default_flow_style=False)}
---

# Approval Request: {action_type.title()}

## Details

{details}

## Status
- Status: Pending
- Requested at: {datetime.now().isoformat()}

## Action Required
Please review this request and move to either /Approved or /Rejected folder.

"""
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    log_activity(f"Created approval request: {filepath}")
    return str(filepath)

def monitor_approved_folder():
    """Monitor /Approved folder for files that need execution."""
    approved_path = Path("Approved")
    if not approved_path.exists():
        return []
    
    approved_files = []
    for file_path in approved_path.iterdir():
        if file_path.is_file() and file_path.suffix == '.md':
            approved_files.append(file_path)
    
    return approved_files

def monitor_rejected_folder():
    """Monitor /Rejected folder for files that were denied."""
    rejected_path = Path("Rejected")
    if not rejected_path.exists():
        return []
    
    rejected_files = []
    for file_path in rejected_path.iterdir():
        if file_path.is_file() and file_path.suffix == '.md':
            rejected_files.append(file_path)
    
    return rejected_files

def execute_approved_action(file_path):
    """Execute an approved action via appropriate MCP."""
    try:
        # Read the file content
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract YAML frontmatter
        yaml_match = re.match(r'^---\n(.*?)\n---\n(.*)', content, re.DOTALL)
        if yaml_match:
            yaml_content = yaml_match.group(1)
            body_content = yaml_match.group(2)
            metadata = yaml.safe_load(yaml_content)
        else:
            # If no YAML frontmatter, try to parse as plain content
            metadata = {'type': 'unknown', 'details': content[:200]}
            body_content = content
        
        action_type = metadata.get('type', 'unknown')
        
        # Execute action based on type
        if action_type == 'email':
            execute_email_action(metadata)
        elif action_type == 'linkedin_post':
            execute_linkedin_post_action(metadata)
        elif action_type == 'payment':
            execute_payment_action(metadata)
        else:
            execute_custom_action(metadata)
        
        # Update status in the file
        update_file_status(file_path, 'executed')
        
        log_activity(f"Executed approved action: {action_type} from {file_path}")
        
        # Move to Done after execution
        done_path = Path("Done")
        done_path.mkdir(exist_ok=True)
        new_file_path = done_path / file_path.name
        shutil.move(str(file_path), str(new_file_path))
        
        return True
        
    except Exception as e:
        log_activity(f"Error executing action from {file_path}: {str(e)}")
        return False

def execute_email_action(metadata):
    """Execute an approved email action via Email MCP."""
    try:
        # For this hackathon, we call the provided email-mcp script
        print(f"Executing email action: {metadata}")
        subprocess.run([sys.executable, "mcp_servers/email-mcp/index.js", json.dumps(metadata)])
    except Exception as e:
        log_activity(f"Error executing email action: {str(e)}")

def execute_linkedin_post_action(metadata):
    """Execute an approved LinkedIn post action."""
    try:
        print(f"Executing social post action: {metadata}")
        subprocess.run([sys.executable, "skills/social_media_executor_v2.py", metadata['file_path']])
    except Exception as e:
        log_activity(f"Error executing LinkedIn post action: {str(e)}")

def execute_payment_action(metadata):
    """Execute an approved payment action."""
    try:
        # Browser-based payment automation placeholder
        print(f"Executing payment action: {metadata}")
        # subprocess.run([sys.executable, "skills/payment_executor.py", metadata['file_path']])
    except Exception as e:
        log_activity(f"Error executing payment action: {str(e)}")

def execute_custom_action(metadata):
    """Execute a custom action."""
    try:
        # Handle any other custom action types
        print(f"Executing custom action: {metadata}")
    except Exception as e:
        log_activity(f"Error executing custom action: {str(e)}")

def handle_rejected_action(file_path):
    """Handle a rejected action by logging and moving to Done."""
    try:
        # Read the file content
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract YAML frontmatter if available
        yaml_match = re.match(r'^---\n(.*?)\n---\n(.*)', content, re.DOTALL)
        if yaml_match:
            yaml_content = yaml_match.group(1)
            metadata = yaml.safe_load(yaml_content)
            action_type = metadata.get('type', 'unknown')
        else:
            action_type = 'unknown'
        
        log_activity(f"Action rejected: {action_type} from {file_path}")
        
        # Update status in the file
        update_file_status(file_path, 'rejected')
        
        # Move to Done after rejection
        done_path = Path("Done")
        done_path.mkdir(exist_ok=True)
        new_file_path = done_path / file_path.name
        shutil.move(str(file_path), str(new_file_path))
        
        return True
        
    except Exception as e:
        log_activity(f"Error handling rejected action from {file_path}: {str(e)}")
        return False

def update_file_status(file_path, status):
    """Update the status in the file's YAML frontmatter."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract YAML frontmatter and body
        yaml_match = re.match(r'^---\n(.*?)\n---\n(.*)', content, re.DOTALL)
        if yaml_match:
            yaml_content = yaml_match.group(1)
            body_content = yaml_match.group(2)
            metadata = yaml.safe_load(yaml_content)
            
            # Update status
            metadata['status'] = status
            metadata['processed_at'] = datetime.now().isoformat()
            
            # Reconstruct the file
            updated_content = f"""---
{yaml.dump(metadata, default_flow_style=False)}
---

{body_content}
"""
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
    except Exception as e:
        log_activity(f"Error updating file status for {file_path}: {str(e)}")

def log_activity(message):
    """Log activity to /Logs/hitl_[date].md."""
    logs_path = Path("Logs")
    logs_path.mkdir(exist_ok=True)
    
    date_str = datetime.now().strftime("%Y%m%d")
    log_filename = f"hitl_{date_str}.md"
    log_filepath = logs_path / log_filename
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] {message}\n"
    
    with open(log_filepath, 'a', encoding='utf-8') as f:
        f.write(log_entry)

def process_pending_approvals():
    """Process all pending approvals."""
    pending_path = Path("Pending_Approval")
    if not pending_path.exists():
        return 0
    
    processed_count = 0
    for file_path in pending_path.iterdir():
        if file_path.is_file() and file_path.suffix == '.md':
            # Check if the file has been moved to Approved or Rejected
            # For this implementation, we'll check if a similarly named file exists in Approved/Rejected
            approved_file = Path("Approved") / file_path.name
            rejected_file = Path("Rejected") / file_path.name
            
            if approved_file.exists():
                # File was approved, execute the action
                execute_approved_action(approved_file)
                processed_count += 1
            elif rejected_file.exists():
                # File was rejected, handle accordingly
                handle_rejected_action(rejected_file)
                processed_count += 1
    
    return processed_count

def check_pending_approval():
    """Main function to check and process pending approvals."""
    print("HITL Approval Handler: Checking for pending approvals...")
    
    # Process any newly approved or rejected files
    processed_count = process_pending_approvals()
    
    # Monitor Approved folder for new approvals
    approved_files = monitor_approved_folder()
    for file_path in approved_files:
        execute_approved_action(file_path)
        processed_count += 1
    
    # Monitor Rejected folder for new rejections
    rejected_files = monitor_rejected_folder()
    for file_path in rejected_files:
        handle_rejected_action(file_path)
        processed_count += 1
    
    print(f"HITL Approval Handler: Processed {processed_count} files.")
    return processed_count

def request_approval(action_type, details):
    """Request approval for a sensitive action."""
    file_path = write_approval_request(action_type, details)
    print(f"Approval requested for {action_type}: {file_path}")
    return file_path

# Example usage function
def example_usage():
    """Show example usage of the skill."""
    print("\nExample usage:")
    print("@HITL Approval Handler check Pending_Approval")
    print("# This command will check for any approved/rejected files")
    print("# and execute appropriate actions via MCP.")

if __name__ == "__main__":
    # When called directly, check for pending approvals
    check_pending_approval()
```

## Integration with Other Skills

### LinkedIn Poster Integration
When the Auto LinkedIn Poster creates a draft, it can request approval:
```python
# In Auto LinkedIn Poster skill
from hitl_approval_handler import request_approval

# After creating a LinkedIn post draft
request_approval('linkedin_post', 'Post about new business opportunity')
```

### Email MCP Integration
When the Email MCP creates a draft, it can request approval:
```python
# In Email MCP
from hitl_approval_handler import request_approval

# After creating an email draft
request_approval('email', 'Email to client about project proposal')
```

## Usage Instructions

1. **Request Approval**: Use the `request_approval()` function from other skills to create approval requests
2. **Manual Check**: Use the command `@HITL Approval Handler check Pending_Approval` to process any approved/rejected files
3. **Automatic Monitoring**: The skill can be run periodically to monitor for changes

## YAML Metadata Fields
- `type`: The type of action (email, linkedin_post, payment, etc.)
- `details`: Details about the action to be approved
- `status`: Current status (pending, approved, rejected, executed)
- `requested_at`: Timestamp when request was made
- `processed_at`: Timestamp when request was processed
- `approval_required`: Boolean indicating if approval is required