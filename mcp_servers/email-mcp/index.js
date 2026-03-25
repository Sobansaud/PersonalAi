const express = require('express');
const fs = require('fs').promises;
const path = require('path');
const { google } = require('googleapis');
const { DateTime } = require('luxon');

// Initialize Express app
const app = express();
app.use(express.json());

// Gmail API setup
let oauth2Client;

// Load credentials
async function initializeAuth() {
  try {
    // Load credentials from root directory
    const credentialsPath = path.join(__dirname, '..', '..', 'client_secret_940024157197-l35vvk4ibei25t5dolopjm0gmnc03t1m.apps.googleusercontent.com.json');
    const credentialsData = await fs.readFile(credentialsPath, 'utf8');
    const credentials = JSON.parse(credentialsData);

    // Create OAuth2 client
    oauth2Client = new google.auth.OAuth2(
      credentials.client_id,
      credentials.client_secret,
      credentials.redirect_uris ? credentials.redirect_uris[0] : null
    );

    // Check if token exists and set credentials
    const tokenPath = path.join(__dirname, 'token.json');
    try {
      const tokenData = await fs.readFile(tokenPath, 'utf8');
      oauth2Client.setCredentials(JSON.parse(tokenData));
    } catch (error) {
      console.log('Token file not found, authentication required.');
      // In a real implementation, you would need to handle the auth flow
    }
  } catch (error) {
    console.error('Error initializing authentication:', error);
  }
}

// Function to draft an email
async function draftEmail(to, subject, body) {
  try {
    // Create email content
    const emailContent = `To: ${to}
Subject: ${subject}

${body}`;

    // Encode email for Gmail API
    const encodedEmail = Buffer.from(emailContent).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, '');

    // Create draft using Gmail API
    const gmail = google.gmail({ version: 'v1', auth: oauth2Client });
    const draft = await gmail.users.drafts.create({
      userId: 'me',
      requestBody: {
        message: {
          raw: encodedEmail
        }
      }
    });

    console.log(`Draft created with ID: ${draft.data.id}`);
    return draft.data.id;
  } catch (error) {
    console.error('Error creating draft:', error);
    throw error;
  }
}

// Function to send an email
async function sendEmail(to, subject, body) {
  try {
    // Create email content
    const emailContent = `To: ${to}
Subject: ${subject}

${body}`;

    // Encode email for Gmail API
    const encodedEmail = Buffer.from(emailContent).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, '');

    // Send email using Gmail API
    const gmail = google.gmail({ version: 'v1', auth: oauth2Client });
    const sent = await gmail.users.messages.send({
      userId: 'me',
      requestBody: {
        raw: encodedEmail
      }
    });

    console.log(`Email sent with ID: ${sent.data.id}`);
    return sent.data.id;
  } catch (error) {
    console.error('Error sending email:', error);
    throw error;
  }
}

// Endpoint to draft an email
app.post('/draft', async (req, res) => {
  try {
    const { to, subject, body } = req.body;

    // Validate inputs
    if (!to || !subject || !body) {
      return res.status(400).json({ error: 'Missing required fields: to, subject, body' });
    }

    // Create draft in Gmail
    const draftId = await draftEmail(to, subject, body);

    // Save draft as .md file in /Plans
    const dateStr = DateTime.now().toFormat('yyyyMMdd_HHmmss');
    const draftFilename = `email_draft_${dateStr}.md`;
    const draftPath = path.join(__dirname, '..', '..', 'Plans', draftFilename);

    // Create YAML frontmatter
    const yamlFrontmatter = `---
type: email_draft
status: pending_approval
draft_id: ${draftId}
to: "${to}"
subject: "${subject}"
created_at: "${DateTime.now().toISO()}"
---`;

    const mdContent = `${yamlFrontmatter}

# Email Draft

**To:** ${to}

**Subject:** ${subject}

**Body:**

${body}

---

*Draft ID: ${draftId}*
*Created: ${DateTime.now().toISO()}*
`;

    // Ensure Plans directory exists
    await fs.mkdir(path.join(__dirname, '..', '..', 'Plans'), { recursive: true });

    // Write the draft file
    await fs.writeFile(draftPath, mdContent);

    res.json({
      success: true,
      message: 'Email draft created successfully',
      draftId: draftId,
      filePath: draftPath
    });
  } catch (error) {
    console.error('Error in /draft endpoint:', error);
    res.status(500).json({ error: error.message });
  }
});

// Endpoint to send an email (requires approval)
app.post('/send', async (req, res) => {
  try {
    const { to, subject, body, approved } = req.body;

    // Validate inputs
    if (!to || !subject || !body) {
      return res.status(400).json({ error: 'Missing required fields: to, subject, body' });
    }

    // Check if the email has been approved (HITL requirement)
    if (!approved) {
      return res.status(400).json({ error: 'Email must be approved before sending' });
    }

    // Send the email
    const messageId = await sendEmail(to, subject, body);

    res.json({
      success: true,
      message: 'Email sent successfully',
      messageId: messageId
    });
  } catch (error) {
    console.error('Error in /send endpoint:', error);
    res.status(500).json({ error: error.message });
  }
});

// Endpoint to get server info
app.get('/', (req, res) => {
  res.json({
    name: 'Email MCP Server',
    version: '1.0.0',
    capabilities: [
      'draft emails via Gmail API',
      'send emails via Gmail API (with approval)',
      'save drafts as .md files in /Plans'
    ],
    status: 'running'
  });
});

// Initialize auth and start server
async function startServer() {
  try {
    await initializeAuth();
    
    const PORT = process.env.PORT || 3001;
    app.listen(PORT, () => {
      console.log(`Email MCP Server running on port ${PORT}`);
      console.log('Endpoints:');
      console.log('  POST /draft - Draft an email');
      console.log('  POST /send  - Send an email (requires approval)');
      console.log('  GET  /     - Get server info');
    });
  } catch (error) {
    console.error('Failed to start server:', error);
  }
}

startServer();

module.exports = app;