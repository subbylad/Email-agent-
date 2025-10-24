#!/usr/bin/env python3
"""
Simple Email Job Application Tracker
Connects to iCloud email and uses Claude to count job applications
"""

import imaplib
import email
from email.header import decode_header
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from anthropic import Anthropic

# Load environment variables
load_dotenv()

# Configuration
ICLOUD_EMAIL = os.getenv('ICLOUD_EMAIL')
ICLOUD_PASSWORD = os.getenv('ICLOUD_PASSWORD')  # App-specific password
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
IMAP_SERVER = 'imap.mail.me.com'
IMAP_PORT = 993

# How many days back to search (default: 90 days)
DAYS_BACK = int(os.getenv('DAYS_BACK', '90'))


def connect_to_icloud():
    """Connect to iCloud IMAP server"""
    print(f"Connecting to {IMAP_SERVER}...")
    print(f"Email: {ICLOUD_EMAIL}")
    print(f"Password length: {len(ICLOUD_PASSWORD) if ICLOUD_PASSWORD else 0} characters")

    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        print("✓ SSL connection established")
    except Exception as e:
        print(f"❌ Failed to establish SSL connection: {e}")
        raise

    try:
        mail.login(ICLOUD_EMAIL, ICLOUD_PASSWORD)
        print("✓ Authentication successful")
        return mail
    except imaplib.IMAP4.error as e:
        print(f"\n❌ Authentication failed: {e}")
        print("\nTroubleshooting steps:")
        print("1. Make sure you're using an APP-SPECIFIC PASSWORD (not your regular iCloud password)")
        print("   Generate one at: https://appleid.apple.com/account/manage")
        print("   It should look like: xxxx-xxxx-xxxx-xxxx")
        print("\n2. Verify your email address is correct (use @icloud.com, @me.com, or @mac.com)")
        print("\n3. Ensure Two-Factor Authentication is enabled on your Apple ID")
        print("\n4. Check that IMAP is enabled for your account")
        raise


def get_email_body(msg):
    """Extract email body text"""
    body = ""

    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition"))

            if content_type == "text/plain" and "attachment" not in content_disposition:
                try:
                    body = part.get_payload(decode=True).decode()
                    break
                except:
                    pass
            elif content_type == "text/html" and not body and "attachment" not in content_disposition:
                try:
                    body = part.get_payload(decode=True).decode()
                except:
                    pass
    else:
        try:
            body = msg.get_payload(decode=True).decode()
        except:
            body = str(msg.get_payload())

    return body[:3000]  # Limit to first 3000 chars to save API costs


def decode_email_subject(subject):
    """Decode email subject"""
    if subject is None:
        return ""
    decoded_parts = decode_header(subject)
    decoded_subject = ""
    for part, encoding in decoded_parts:
        if isinstance(part, bytes):
            decoded_subject += part.decode(encoding or 'utf-8', errors='ignore')
        else:
            decoded_subject += part
    return decoded_subject


def analyze_email_with_claude(subject, sender, body, client):
    """Use Claude to determine if email is a job application"""
    prompt = f"""Analyze this email and determine if it's related to a job application.

Subject: {subject}
From: {sender}
Body preview: {body[:1000]}

Is this a job application confirmation or job-related email?
Respond with ONLY a JSON object in this format:
{{"is_job_application": true/false, "company": "company name or null", "role": "job title or null", "type": "confirmation/rejection/interview/other/not_applicable"}}"""

    try:
        message = client.messages.create(
            model="claude-3-5-haiku-20241022",  # Fast and cheap model
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}]
        )

        response_text = message.content[0].text.strip()
        # Try to parse JSON from response
        import json
        result = json.loads(response_text)
        return result
    except Exception as e:
        print(f"  ⚠ Error analyzing email: {e}")
        return {"is_job_application": False, "company": None, "role": None, "type": "error"}


def main():
    """Main function"""
    print("=" * 60)
    print("Email Job Application Tracker")
    print("=" * 60)
    print()

    # Validate configuration
    if not ICLOUD_EMAIL or not ICLOUD_PASSWORD:
        print("❌ Error: ICLOUD_EMAIL and ICLOUD_PASSWORD must be set in .env file")
        print("   iCloud requires an app-specific password. Generate one at:")
        print("   https://appleid.apple.com/account/manage")
        return

    if not ANTHROPIC_API_KEY:
        print("❌ Error: ANTHROPIC_API_KEY must be set in .env file")
        return

    # Connect to email
    try:
        mail = connect_to_icloud()
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return

    # Initialize Claude client
    client = Anthropic(api_key=ANTHROPIC_API_KEY)

    # Select inbox
    mail.select('INBOX')

    # Calculate date range
    since_date = (datetime.now() - timedelta(days=DAYS_BACK)).strftime("%d-%b-%Y")
    print(f"\nSearching emails since {since_date} ({DAYS_BACK} days)...")

    # Search for all emails since date
    status, messages = mail.search(None, f'SINCE {since_date}')
    email_ids = messages[0].split()

    print(f"Found {len(email_ids)} emails to analyze")
    print()

    # Track results
    job_applications = []
    stats = {
        'confirmation': 0,
        'rejection': 0,
        'interview': 0,
        'other': 0
    }

    # Analyze each email
    for i, email_id in enumerate(email_ids, 1):
        status, msg_data = mail.fetch(email_id, '(RFC822)')

        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])

                subject = decode_email_subject(msg['Subject'])
                sender = msg['From']
                body = get_email_body(msg)

                print(f"[{i}/{len(email_ids)}] Analyzing: {subject[:50]}...")

                # Use Claude to analyze
                result = analyze_email_with_claude(subject, sender, body, client)

                if result.get('is_job_application', False):
                    job_applications.append({
                        'subject': subject,
                        'sender': sender,
                        'company': result.get('company'),
                        'role': result.get('role'),
                        'type': result.get('type', 'other')
                    })

                    email_type = result.get('type', 'other')
                    if email_type in stats:
                        stats[email_type] += 1

                    company = result.get('company', 'Unknown')
                    role = result.get('role', 'Unknown')
                    print(f"  ✓ Job application found! Company: {company}, Role: {role}, Type: {email_type}")

    # Close connection
    mail.close()
    mail.logout()

    # Print results
    print()
    print("=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"\n🎯 Total Job Applications Found: {len(job_applications)}")
    print()
    print("Breakdown by type:")
    print(f"  • Confirmations: {stats['confirmation']}")
    print(f"  • Rejections: {stats['rejection']}")
    print(f"  • Interview requests: {stats['interview']}")
    print(f"  • Other job-related: {stats['other']}")
    print()

    if job_applications:
        print("Applications by company:")
        companies = {}
        for app in job_applications:
            company = app['company'] or 'Unknown'
            companies[company] = companies.get(company, 0) + 1

        for company, count in sorted(companies.items(), key=lambda x: x[1], reverse=True):
            print(f"  • {company}: {count}")

    print()
    print(f"📊 Analysis complete! You've applied to {len(job_applications)} jobs in the last {DAYS_BACK} days.")
    print()


if __name__ == "__main__":
    main()
