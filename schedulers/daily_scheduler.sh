#!/bin/bash
# Daily Scheduler Script for Silver Tier
# Generates daily summary from /Done files and writes to /Logs/daily_briefing_[date].md

# Change to the project directory
cd "$(dirname "$0")/.." || exit 1

# Create Logs directory if it doesn't exist
mkdir -p Logs

# Get today's date in YYYY-MM-DD format
DATE=$(date +%Y-%m-%d)

# Define the output file
OUTPUT_FILE="Logs/daily_briefing_$DATE.md"

# Create YAML frontmatter
cat > "$OUTPUT_FILE" << EOF
---
date: $DATE
type: daily_summary
generated_by: daily_scheduler
---
EOF

# Add header
echo "# Daily Briefing - $DATE" >> "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"
echo "## Summary of Completed Tasks" >> "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"

# Count total files in Done directory
DONE_COUNT=$(find Done -type f 2>/dev/null | wc -l)

if [ "$DONE_COUNT" -gt 0 ]; then
    echo "Today's completed tasks ($DONE_COUNT):" >> "$OUTPUT_FILE"
    echo "" >> "$OUTPUT_FILE"
    
    # List all files in Done directory with their content previews
    for file in Done/*; do
        if [ -f "$file" ]; then
            filename=$(basename "$file")
            echo "- **$filename**" >> "$OUTPUT_FILE"
            
            # Preview first 10 lines of content
            head -n 10 "$file" | sed 's/^/  /' >> "$OUTPUT_FILE"
            echo "" >> "$OUTPUT_FILE"
        fi
    done
else
    echo "No completed tasks for today." >> "$OUTPUT_FILE"
fi

# Add pending tasks summary
PENDING_ACTION_COUNT=$(find Needs_Action -type f 2>/dev/null | wc -l)
PENDING_APPROVAL_COUNT=$(find Pending_Approval -type f 2>/dev/null | wc -l)

echo "## Pending Items" >> "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"
echo "- Needs Action: $PENDING_ACTION_COUNT items" >> "$OUTPUT_FILE"
echo "- Pending Approval: $PENDING_APPROVAL_COUNT items" >> "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"

# Add footer
echo "---" >> "$OUTPUT_FILE"
echo "Generated on: $(date)" >> "$OUTPUT_FILE"

echo "Daily briefing generated: $OUTPUT_FILE"