module.exports = {
  apps: [
    {
      name: "AI-Orchestrator",
      script: "master_orchestrator.py",
      args: "--no-watchers",
      interpreter: "python",
      env: {
        DOMAIN: "local",
        PYTHONUNBUFFERED: "1"
      },
      restart_delay: 5000
    },
    {
      name: "Gmail-Watcher",
      script: "watchers/gmail_watcher.py",
      interpreter: "python",
      autorestart: true,
      env: {
        PYTHONUNBUFFERED: "1"
      }
    },
    {
      name: "WhatsApp-Watcher",
      script: "watchers/whatsapp_watcher.py",
      interpreter: "python",
      autorestart: true,
      env: {
        PYTHONUNBUFFERED: "1"
      }
    },
    {
      name: "LinkedIn-Watcher",
      script: "watchers/linkedin_watcher.py",
      interpreter: "python",
      autorestart: true,
      env: {
        PYTHONUNBUFFERED: "1"
      }
    },
    {
      name: "Finance-Watcher",
      script: "watchers/finance_watcher.py",
      interpreter: "python",
      autorestart: true,
      env: {
        PYTHONUNBUFFERED: "1"
      }
    },
    {
      name: "Filesystem-Watcher",
      script: "watchers/filesystem_watcher.py",
      interpreter: "python",
      autorestart: true,
      env: {
        PYTHONUNBUFFERED: "1"
      }
    }
  ]
};
