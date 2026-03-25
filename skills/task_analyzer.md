# Task Analyzer Skill

## Purpose
Analyze files in /Needs_Action, identify type (file drop, etc.), create simple action plan in Plan.md, check if approval needed (e.g., payments or sensitive info), write to /Pending_Approval if sensitive, use Ralph Wiggum loop if multi-step task.

## Instructions
1. Analyze files in /Needs_Action
2. Identify type (file drop, etc.)
3. Create simple action plan in Plan.md
4. Check if approval needed (e.g., payments or sensitive info)
5. Write to /Pending_Approval if sensitive
6. Use Ralph Wiggum loop if multi-step task

## Implementation Steps
```
- [ ] Scan /Needs_Action folder for files
- [ ] Identify file type (payment, document, etc.)
- [ ] Check for sensitive information or payments > $500
- [ ] If sensitive/payment > $500, move to /Pending_Approval
- [ ] If not sensitive, create action plan in /Plans/Plan.md
- [ ] For multi-step tasks, implement Ralph Wiggum loop (simple iteration)
- [ ] Log all actions taken
```

## Ralph Wiggum Loop Implementation
For multi-step tasks, iterate through each step:
1. Identify the next step
2. Execute the step
3. Check if complete
4. If not complete, repeat

## Company Rules Reference
Rules:
- Always be polite in replies.
- Flag payments > $500 for approval.

## Example Usage
@Task Analyzer analyze Needs_Action