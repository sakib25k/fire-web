#!/usr/bin/env python3
"""
Test Email Setup - Verify Gmail credentials and send test email
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_email_setup():
    print("\n" + "="*70)
    print("🔧 EMAIL SETUP TEST")
    print("="*70)
    
    # Get credentials
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    alert_email = os.getenv("ALERT_EMAIL")
    
    print(f"\n📧 Email Configuration:")
    print(f"  SMTP Server: {smtp_server}")
    print(f"  SMTP Port: {smtp_port}")
    print(f"  Sender Email: {sender_email}")
    print(f"  Alert Email: {alert_email}")
    print(f"  Trigger Mode: {os.getenv('EMAIL_TRIGGER_MODE', 'Not Set')}")
    
    # Validate
    print(f"\n✓ Checking credentials...")
    if not sender_email:
        print("  ❌ SENDER_EMAIL not set in .env")
        return False
    if not sender_password:
        print("  ❌ SENDER_PASSWORD not set in .env")
        return False
    if not alert_email:
        print("  ❌ ALERT_EMAIL not set in .env")
        return False
    
    print("  ✅ All credentials present")
    
    # Try to connect and send test email
    print(f"\n🔌 Connecting to {smtp_server}:{smtp_port}...")
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = alert_email
        msg['Subject'] = '✅ Test Email - Fire Detection System'
        
        body = """
Hello! 👋

This is a TEST EMAIL from your Fire Detection System.

🎯 If you received this email, it means:
✓ Gmail credentials are correct
✓ SMTP connection is working
✓ Email sending is functional

🔥 When you upload images with fire/smoke detection, you will receive emails like:
• Fire Detected! 🔴
• Smoke Detected! 🟠
• Fire AND Smoke Detected! 🔴🟠

📋 Email will include:
• Detection type (Fire / Smoke / Both)
• Confidence levels
• Annotated image with bounding boxes

---
This is an automated message from Fire Detection AI System
"""
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Send email
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            print(f"  ✓ Connected to SMTP server")
            
            server.starttls()
            print(f"  ✓ TLS encryption enabled")
            
            server.login(sender_email, sender_password)
            print(f"  ✓ Login successful")
            
            server.send_message(msg)
            print(f"  ✓ Email sent successfully")
        
        print(f"\n✅ TEST PASSED!")
        print(f"\n📧 Email sent to: {alert_email}")
        print(f"   Check your inbox for the test email")
        
        return True
    
    except smtplib.SMTPAuthenticationError as e:
        print(f"\n❌ Authentication failed!")
        print(f"   Reason: {e}")
        print(f"\n⚠️  CHECK:")
        print(f"   1. SENDER_EMAIL is correct")
        print(f"   2. SENDER_PASSWORD is app-specific (not Gmail password)")
        print(f"   3. 2FA is enabled on Gmail account")
        return False
    
    except smtplib.SMTPException as e:
        print(f"\n❌ SMTP Error: {e}")
        return False
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_email_setup()
    exit(0 if success else 1)
