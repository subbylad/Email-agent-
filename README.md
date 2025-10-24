# Email Job Application Tracker

A simple Python tool that connects to your iCloud email and uses Claude AI to count and analyze job application emails.

## Features

- Connects to iCloud email via IMAP
- Uses Claude AI to intelligently identify job application emails
- Categorizes applications by type (confirmation, rejection, interview, etc.)
- Shows breakdown by company
- Simple command-line interface

## Prerequisites

- Python 3.7 or higher
- iCloud email account
- Anthropic API key (for Claude AI)

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate iCloud App-Specific Password

iCloud requires an app-specific password for third-party applications:

1. Go to https://appleid.apple.com/account/manage
2. Sign in with your Apple ID
3. In the "Security" section, click "Generate Password" under "App-Specific Passwords"
4. Enter a label like "Job Tracker"
5. Copy the generated password (you'll need this for the .env file)

### 3. Get Anthropic API Key

1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Navigate to API Keys
4. Create a new API key
5. Copy the key (you'll need this for the .env file)

### 4. Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your credentials:
   ```
   ICLOUD_EMAIL=your.email@icloud.com
   ICLOUD_PASSWORD=xxxx-xxxx-xxxx-xxxx  # App-specific password
   ANTHROPIC_API_KEY=sk-ant-...
   DAYS_BACK=90  # Optional: how many days to search (default: 90)
   ```

## Usage

Run the tracker:

```bash
python job_tracker.py
```

The script will:
1. Connect to your iCloud email
2. Fetch emails from the last 90 days (or configured period)
3. Analyze each email with Claude AI
4. Show you a summary of job applications found

### Example Output

```
==============================================================
Email Job Application Tracker
==============================================================

Connecting to imap.mail.me.com...
✓ Connected successfully

Searching emails since 24-Jul-2025 (90 days)...
Found 247 emails to analyze

[1/247] Analyzing: Thank you for your application...
  ✓ Job application found! Company: TechCorp, Role: Software Engineer, Type: confirmation
[2/247] Analyzing: Your weekly newsletter...
...

==============================================================
RESULTS
==============================================================

🎯 Total Job Applications Found: 23

Breakdown by type:
  • Confirmations: 18
  • Rejections: 3
  • Interview requests: 2
  • Other job-related: 0

Applications by company:
  • TechCorp: 3
  • StartupXYZ: 2
  • BigCompany: 2
  • ...

📊 Analysis complete! You've applied to 23 jobs in the last 90 days.
```

## Configuration Options

- `DAYS_BACK`: Number of days to search back (default: 90)
- You can modify the script to search specific folders or use different search criteria

## Cost Considerations

The script uses Claude 3.5 Haiku (the fastest and cheapest model). Approximate costs:
- ~$0.001 per email analyzed
- For 500 emails: ~$0.50
- For 1000 emails: ~$1.00

## Troubleshooting

### "Authentication failed"
- Make sure you're using an app-specific password, not your regular iCloud password
- Verify your email address is correct

### "Connection refused"
- Check your internet connection
- iCloud IMAP server: `imap.mail.me.com` on port 993

### "Invalid API key"
- Verify your Anthropic API key is correct
- Make sure it starts with `sk-ant-`

## Privacy & Security

- Your email credentials and API keys are stored locally in `.env` (not committed to git)
- Emails are sent to Claude API for analysis (only subject, sender, and first 3000 chars of body)
- No data is stored permanently; results are only shown in the terminal

## License

MIT
