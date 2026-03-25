2. Running the Watchers

    A. File System Watcher

     1 # Run the file system watcher
     2 python watchers/filesystem_watcher.py

    B. Gmail Watcher

     1 # First, ensure you have the credentials file in root directory
     2 # Then run:
     3 python watchers/gmail_watcher.py
     4 # The script will check for Gmail credentials and monitor for keywords

     <!-- skills aur watchers folders mein __init__.py create kar di hai.
<!-- 
Ab aap dobara run karke check karein: python watchers/gmail_watcher.py

Ya interactive mode ke liye: python watchers/gmail_watcher.py --interactive --->

    C. WhatsApp Watcher

     1 # Install required packages first
     2 pip install playwright
     3 playwright install chromium
     4 
     5 # Then run:
     6 python watchers/whatsapp_watcher.py
     7 # You'll need to scan QR code on first run to log in to WhatsApp Web

    D. LinkedIn Watcher

     1 # Install required packages first
     2 pip install playwright
     3 playwright install chromium
     4 
     5 # Then run:
     6 python watchers/linkedin_watcher.py
     7 # You'll need to log in to LinkedIn manually on first run

    3. Using the Auto LinkedIn Poster Skill

    A. Manual Trigger

     1 # Place a file with sales/client/project keywords in Needs_Action folder
     2 # Then run the skill manually by executing the code in auto_linkedin_poster.md

    4. Running the Reasoning Loop

    A. Execute the Ralph Wiggum Loop

     1 # Run the daily loop
     2 python tools/ralph_loop_runner.py --max-iterations 10
     3 # Or use the batch file:
     4 ralph-loop.bat --max-iterations 10

    5. Starting the Email MCP Server

    A. Run the Email Server

     1 # Navigate to the email-mcp directory
     2 cd mcp_servers/email-mcp
     3 npm install  # Install dependencies
     4 node index.js  # Start the server

    6. Real-Time Usage of Watchers

    A. Setting Up Real-Time Monitoring
     1. Place files in Needs_Action: Put any files with keywords like "sales", "urgent", "payment", "client", "project" in the 
        Needs_Action folder
     2. Run watchers in background: Use task managers like PM2 or run in separate terminals

    B. Example Workflow:
     1. Watcher detects a file with "sales" keyword in Needs_Action
     2. Task Analyzer processes the file
     3. Plan.md gets created in Plans folder with steps and checkboxes
     4. If sensitive, HITL approval is requested (file goes to Pending_Approval)
     5. Approve manually by moving file to Approved folder
     6. MCP executes the action (sends email, posts to LinkedIn)
     7. File moves to Done folder

    7. Testing Individual Components

    A. Test Watchers Individually:
     1. Create a test file in Needs_Action with keywords
     2. Run the corresponding watcher
     3. Check if it creates appropriate files in Plans or Needs_Action

    B. Test the Loop:
     1. Place a file with keywords in Needs_Action
     2. Run python tools/ralph_loop_runner.py
     3. Check Plans folder for generated Plan.md

    C. Test HITL Workflow:
     1. Create a file requiring approval
     2. Move it to Pending_Approval
     3. Move to Approved to trigger execution
     4. Check if action is performed and file moves to Done

    8. Setting Up Automation

    A. For Windows Task Scheduler:
     1. Open Task Scheduler
     2. Create Basic Task
     3. Set daily trigger at 8AM
     4. Point to: powershell.exe -ExecutionPolicy Bypass -File "path\to\schedulers\daily_scheduler.ps1"

    B. For Linux Cron:
     1. Edit crontab: crontab -e
     2. Add: 0 8 * * * /full/path/to/schedulers/daily_scheduler.sh

    9. Monitoring and Logs

    A. Check Logs:
     - Daily briefings: Logs/daily_briefing_[date].md
     - HITL logs: Logs/hitl_[date].md
     - Validation log: Logs/Silver_Complete.md

    B. Monitor Folders:
     - Needs_Action: Files needing processing
     - Plans: Generated plans and drafts
     - Pending_Approval: Files awaiting approval
     - Approved: Approved files ready for execution
     - Done: Completed tasks
     - Rejected: Rejected files

    10. Troubleshooting Common Issues

    A. Missing Dependencies:

     1 pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
     2 pip install playwright
     3 pip install pyyaml

    B. Permission Issues:
     - Make sure scripts have execute permissions (chmod +x on Linux/Mac)
     - Run PowerShell scripts with appropriate execution policy

    C. Credential Issues:
     - Ensure client_secret_*.json file is in root directory
     - Follow Google API setup instructions for Gmail access

    This comprehensive guide should help you check, run, and use all the Silver Tier components in real-time!
