# Basic File Handler Skill

## Purpose
Read any .md file from /Needs_Action and summarize its content, write Plan.md in /Plans with simple checkboxes for next steps, move completed files to /Done folder, always reference Company_Handbook.md rules before any action.

## Instructions
1. Read any .md file from /Needs_Action folder
2. Summarize its content
3. Write Plan.md in /Plans with simple checkboxes for next steps
4. Move completed files to /Done folder
5. Always reference Company_Handbook.md rules before any action
6. Output success message with full file paths

## Implementation Steps
```
- [ ] Read Company_Handbook.md to understand company rules
- [ ] Scan /Needs_Action folder for .md files
- [ ] Read content of each file
- [ ] Summarize the content
- [ ] Create action plan in /Plans/Plan.md with checkboxes
- [ ] Move processed files to /Done folder
- [ ] Output success message with full file paths
```

## Company Rules Reference
Rules:
- Always be polite in replies.
- Flag payments > $500 for approval.

## Example Usage
@Basic File Handler process Needs_Action