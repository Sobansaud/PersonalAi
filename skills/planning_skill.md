# Planning Skill

## Description
This skill ensures that the AI Employee breaks down complex requests into actionable, multi-step plans. It is a core requirement for the Silver Tier "Functional Assistant".

## Instructions for Claude
1. **Detect Complexity**: If a request requires more than one action or external system interaction, start by creating a `Plan.md`.
2. **Create Plan**: Write a file to `/Plans/PLAN_[description]_[date].md`.
3. **Plan Format**:
    - **Objective**: Clear goal description.
    - **Status**: Current status of the plan (e.g., In Progress, Pending Approval).
    - **Steps**: Use checkboxes `[ ]`. Mark done with `[x]` as you proceed.
    - **Dependencies**: List any required approvals or external data.
4. **Update Plan**: Re-read and update the `Plan.md` after every major step or when waiting for human approval.
5. **Finalize**: When all steps are `[x]`, move the plan to `/Done`.

## Real-World Example
User: "Audit my bank and send an invoice to Client A."
AI: Creates `/Plans/PLAN_audit_and_invoice_20260221.md` with steps:
- [x] Run Finance Watcher audit.
- [ ] Draft invoice for Client A.
- [ ] Request approval for email send.
- [ ] Send invoice after approval.
