# Auto LinkedIn Poster Skill

## Description
An automated skill that scans for sales and business lead messages in the /Needs_Action folder, drafts LinkedIn posts based on the content, and prepares them for human approval.

## Functionality
- Scans /Needs_Action for sales/business lead messages (keywords: sales, client, project)
- Drafts LinkedIn posts: "Excited to offer [service] for [benefit]! DM for more."
- Saves drafts to /Plans/linkedin_post_[date].md with YAML metadata
- Moves drafts to /Pending_Approval for human-in-the-loop (HITL) approval
- References Company_Handbook.md for polite language guidelines

## Configuration
- Keywords to search for: sales, client, project
- Post template: "Excited to offer [service] for [benefit]! DM for more."
- Output directory: /Plans/
- Approval directory: /Pending_Approval/

## Implementation

```python
import os
import re
from datetime import datetime
import yaml
import shutil

def scan_needs_action_folder():
    """Scan the Needs_Action folder for relevant messages."""
    needs_action_path = "Needs_Action"
    if not os.path.exists(needs_action_path):
        print(f"Directory {needs_action_path} does not exist.")
        return []
    
    relevant_files = []
    keywords = ['sales', 'client', 'project']
    
    for filename in os.listdir(needs_action_path):
        if filename.endswith('.md'):
            filepath = os.path.join(needs_action_path, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read().lower()
                
                # Check if any keyword exists in the content
                if any(keyword in content for keyword in keywords):
                    relevant_files.append(filepath)
    
    return relevant_files

def extract_service_and_benefit(file_content):
    """Extract service and benefit from the file content."""
    # Default values
    service = "our services"
    benefit = "business growth and success"
    
    # Try to extract more specific information
    lines = file_content.split('\n')
    for line in lines:
        line_lower = line.lower()
        
        # Look for common phrases that might indicate service
        if 'sales' in line_lower:
            if 'software' in line_lower:
                service = "software solutions"
            elif 'consulting' in line_lower:
                service = "consulting services"
            elif 'marketing' in line_lower:
                service = "marketing services"
            elif 'development' in line_lower:
                service = "development services"
        
        # Look for benefit indicators
        if 'increase' in line_lower or 'boost' in line_lower or 'grow' in line_lower:
            benefit = line.strip()
        elif 'revenue' in line_lower or 'profit' in line_lower or 'efficiency' in line_lower:
            benefit = line.strip()
    
    return service, benefit

def reference_company_handbook():
    """Reference Company_Handbook.md for polite language guidelines."""
    handbook_path = "Company_Handbook.md"
    if os.path.exists(handbook_path):
        with open(handbook_path, 'r', encoding='utf-8') as f:
            handbook_content = f.read()
        return handbook_content
    else:
        print(f"Company handbook not found at {handbook_path}")
        return ""

def draft_linkedin_post(service, benefit):
    """Draft a LinkedIn post based on service and benefit."""
    # Reference company handbook for language guidelines
    handbook_content = reference_company_handbook()
    
    # Create the post with polite language
    post = f"Excited to offer {service} for {benefit}! DM for more."
    
    # Apply any specific language guidelines from the handbook
    if handbook_content:
        # Simple example of applying handbook guidelines
        # In a real implementation, this would parse the handbook for specific rules
        if "professional" in handbook_content.lower():
            post = post.replace("!", ". Looking forward to connecting with potential clients.")
    
    return post

def save_draft_to_plans(drafted_post, source_file):
    """Save the drafted post to the Plans folder."""
    plans_path = "Plans"
    if not os.path.exists(plans_path):
        os.makedirs(plans_path)
    
    # Generate filename with current date
    date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"linkedin_post_{date_str}.md"
    filepath = os.path.join(plans_path, filename)
    
    # Create YAML metadata
    yaml_metadata = {
        'type': 'linkedin_post',
        'source_file': os.path.basename(source_file),
        'created_date': datetime.now().isoformat(),
        'status': 'draft',
        'approval_status': 'pending'
    }
    
    # Create markdown content with YAML front matter
    content = f"""---
{yaml.dump(yaml_metadata, default_flow_style=False)}
---

# LinkedIn Post Draft

{drafted_post}

"""
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filepath

def move_to_pending_approval(draft_filepath):
    """Move the draft to Pending_Approval for human review."""
    pending_path = "Pending_Approval"
    if not os.path.exists(pending_path):
        os.makedirs(pending_path)
    
    # Create new filename for pending approval
    filename = os.path.basename(draft_filepath)
    new_filepath = os.path.join(pending_path, filename)
    
    # Copy the file to pending approval (keeping original in Plans)
    shutil.copy2(draft_filepath, new_filepath)
    
    return new_filepath

def process_sales_lead():
    """Main function to process sales leads and create LinkedIn posts."""
    print("Auto LinkedIn Poster: Starting to process sales leads...")
    
    # Scan for relevant files
    relevant_files = scan_needs_action_folder()
    
    if not relevant_files:
        print("No relevant sales lead files found in Needs_Action.")
        return
    
    processed_count = 0
    
    for file_path in relevant_files:
        print(f"Processing file: {file_path}")
        
        # Read the file content
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract service and benefit
        service, benefit = extract_service_and_benefit(content)
        
        # Draft the LinkedIn post
        drafted_post = draft_linkedin_post(service, benefit)
        
        # Save to Plans folder
        draft_path = save_draft_to_plans(drafted_post, file_path)
        print(f"Draft saved to: {draft_path}")
        
        # Move to Pending Approval
        approval_path = move_to_pending_approval(draft_path)
        print(f"Moved to approval: {approval_path}")
        
        processed_count += 1
    
    print(f"Auto LinkedIn Poster: Processed {processed_count} sales lead(s).")
    return processed_count

# Example usage function
def example_usage():
    """Show example usage of the skill."""
    print("\nExample usage:")
    print("@Auto LinkedIn Poster process sales lead")
    print("# This command will scan Needs_Action for sales/client/project mentions,")
    print("# draft LinkedIn posts, save them to Plans, and move to Pending_Approval.")

if __name__ == "__main__":
    # When called directly, process sales leads
    process_sales_lead()
```

## Usage Instructions

1. **Trigger the skill**: Use the command `@Auto LinkedIn Poster process sales lead`
2. **Input**: The skill will scan the `/Needs_Action` folder for files containing the keywords: sales, client, project
3. **Processing**: It will extract relevant information and draft LinkedIn posts
4. **Output**: Drafts are saved to `/Plans/` with YAML metadata
5. **Approval**: Drafts are copied to `/Pending_Approval/` for human review

## YAML Metadata Fields
- `type`: Set to 'linkedin_post'
- `source_file`: Original file that triggered the post
- `created_date`: Timestamp of creation
- `status`: Set to 'draft'
- `approval_status`: Set to 'pending'

## Human-in-the-Loop (HITL)
All drafted posts require manual approval before publication. Review the drafts in the `/Pending_Approval/` folder and either approve for posting or make edits as needed.