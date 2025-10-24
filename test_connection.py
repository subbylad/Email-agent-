#!/usr/bin/env python3
"""
Test script to verify iCloud IMAP connection
"""

import imaplib
import os
from dotenv import load_dotenv

load_dotenv()

ICLOUD_EMAIL = os.getenv('ICLOUD_EMAIL')
ICLOUD_PASSWORD = os.getenv('ICLOUD_PASSWORD')
IMAP_SERVER = 'imap.mail.me.com'
IMAP_PORT = 993

print("=" * 60)
print("iCloud IMAP Connection Test")
print("=" * 60)
print()

# Check environment variables
print("Configuration Check:")
print(f"  Email: {ICLOUD_EMAIL or '❌ NOT SET'}")
print(f"  Password: {'✓ Set (' + str(len(ICLOUD_PASSWORD)) + ' chars)' if ICLOUD_PASSWORD else '❌ NOT SET'}")
print()

if not ICLOUD_EMAIL or not ICLOUD_PASSWORD:
    print("❌ Missing credentials in .env file")
    print("\nMake sure your .env file contains:")
    print("ICLOUD_EMAIL=your.email@icloud.com")
    print("ICLOUD_PASSWORD=xxxx-xxxx-xxxx-xxxx")
    exit(1)

# Test connection
print(f"Attempting connection to {IMAP_SERVER}:{IMAP_PORT}...")
print()

try:
    # Step 1: SSL connection
    print("[1/3] Establishing SSL connection...")
    mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
    print("      ✓ SSL connection successful")
    print()

    # Step 2: Login
    print("[2/3] Authenticating...")
    print(f"      Using email: {ICLOUD_EMAIL}")
    print(f"      Using password: {ICLOUD_PASSWORD[:4]}...{ICLOUD_PASSWORD[-4:]} ({len(ICLOUD_PASSWORD)} chars)")

    result = mail.login(ICLOUD_EMAIL, ICLOUD_PASSWORD)
    print(f"      ✓ Authentication successful!")
    print(f"      Server response: {result}")
    print()

    # Step 3: List folders
    print("[3/3] Listing mailbox folders...")
    result, folders = mail.list()
    print(f"      ✓ Found {len(folders)} folders")
    print()

    # Show first few folders
    print("Available folders:")
    for folder in folders[:10]:
        print(f"  • {folder.decode()}")
    if len(folders) > 10:
        print(f"  ... and {len(folders) - 10} more")
    print()

    # Cleanup
    mail.logout()

    print("=" * 60)
    print("✓ SUCCESS! Your iCloud IMAP connection is working.")
    print("You can now run job_tracker.py")
    print("=" * 60)

except imaplib.IMAP4.error as e:
    print(f"      ❌ Authentication failed: {e}")
    print()
    print("=" * 60)
    print("TROUBLESHOOTING")
    print("=" * 60)
    print()
    print("Common issues:")
    print()
    print("1. NOT USING APP-SPECIFIC PASSWORD")
    print("   • You CANNOT use your regular iCloud password")
    print("   • Generate an app-specific password:")
    print("     a) Go to: https://appleid.apple.com/account/manage")
    print("     b) Sign in")
    print("     c) Find 'App-Specific Passwords' in Security section")
    print("     d) Click 'Generate Password'")
    print("     e) Copy the password (format: xxxx-xxxx-xxxx-xxxx)")
    print("     f) Paste it in your .env file")
    print()
    print("2. WRONG EMAIL FORMAT")
    print("   • Use your full iCloud email:")
    print("     ✓ username@icloud.com")
    print("     ✓ username@me.com")
    print("     ✓ username@mac.com")
    print("     ✗ just 'username'")
    print()
    print("3. TWO-FACTOR AUTHENTICATION")
    print("   • Must be enabled on your Apple ID")
    print("   • Check at: https://appleid.apple.com/")
    print()
    print("4. TYPOS")
    print("   • Check your .env file for spaces or quotes")
    print("   • Should be: ICLOUD_PASSWORD=xxxx-xxxx-xxxx-xxxx")
    print("   • NOT: ICLOUD_PASSWORD=\"xxxx-xxxx-xxxx-xxxx\"")
    print()

except Exception as e:
    print(f"      ❌ Connection failed: {e}")
    print()
    print("This might be a network issue or iCloud service problem.")
    print("Try again in a few minutes.")
