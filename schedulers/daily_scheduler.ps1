# Daily Scheduler Script for Silver Tier (PowerShell Version)
# Generates daily summary from /Done files and writes to /Logs/daily_briefing_[date].md

# Change to the project directory
Set-Location -Path (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location ..

# Create Logs directory if it doesn't exist
if (!(Test-Path "Logs")) {
    New-Item -ItemType Directory -Path "Logs" | Out-Null
}

# Get today's date in YYYY-MM-DD format
$DATE = Get-Date -Format "yyyy-MM-dd"

# Define the output file
$OUTPUT_FILE = "Logs\daily_briefing_$DATE.md"

# Create YAML frontmatter
@"
---
date: $DATE
type: daily_summary
generated_by: daily_scheduler
---
"@ | Out-File -FilePath $OUTPUT_FILE -Encoding UTF8

# Add header
@"
# Daily Briefing - $DATE

## Summary of Completed Tasks

"@ | Out-File -FilePath $OUTPUT_FILE -Append -Encoding UTF8

# Count total files in Done directory
$DoneFiles = Get-ChildItem -Path "Done" -File -ErrorAction SilentlyContinue
$DONE_COUNT = 0
if ($DoneFiles) {
    $DONE_COUNT = $DoneFiles.Count
}

if ($DONE_COUNT -gt 0) {
    "Today's completed tasks ($DONE_COUNT):`n" | Out-File -FilePath $OUTPUT_FILE -Append -Encoding UTF8
    
    # List all files in Done directory with their content previews
    foreach ($file in $DoneFiles) {
        $filename = $file.Name
        "- **$filename**" | Out-File -FilePath $OUTPUT_FILE -Append -Encoding UTF8
        
        # Preview first 10 lines of content
        $contentLines = Get-Content $file.FullName -TotalCount 10
        foreach ($line in $contentLines) {
            "  $line" | Out-File -FilePath $OUTPUT_FILE -Append -Encoding UTF8
        }
        "" | Out-File -FilePath $OUTPUT_FILE -Append -Encoding UTF8
    }
} else {
    "No completed tasks for today.`n" | Out-File -FilePath $OUTPUT_FILE -Append -Encoding UTF8
}

# Add pending tasks summary
$PendingActionFiles = Get-ChildItem -Path "Needs_Action" -File -ErrorAction SilentlyContinue
$PendingApprovalFiles = Get-ChildItem -Path "Pending_Approval" -File -ErrorAction SilentlyContinue

$PENDING_ACTION_COUNT = 0
$PENDING_APPROVAL_COUNT = 0

if ($PendingActionFiles) { $PENDING_ACTION_COUNT = $PendingActionFiles.Count }
if ($PendingApprovalFiles) { $PENDING_APPROVAL_COUNT = $PendingApprovalFiles.Count }

@"
## Pending Items

- Needs Action: $PENDING_ACTION_COUNT items
- Pending Approval: $PENDING_APPROVAL_COUNT items

---

Generated on: $(Get-Date)
"@ | Out-File -FilePath $OUTPUT_FILE -Append -Encoding UTF8

Write-Host "Daily briefing generated: $OUTPUT_FILE"