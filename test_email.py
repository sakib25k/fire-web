#!/usr/bin/env python3
"""
Email Configuration Tester
Run this to verify your Gmail setup before running the main app
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_email_config():
    print("\n" + "="*60)
    print("🧪 EMAIL CONFIGURATION TESTER")
    print("="*60 + "\n")
    
    # Get configuration
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    sender_email = os.getenv("SENDER_EMAIL", "")
    sender_password = os.getenv("SENDER_PASSWORD", "")
    alert_email = os.getenv("ALERT_EMAIL", "")
    
    print("📋 Configuration Details:")
    print(f"   SMTP Server: {smtp_server}")
    print(f"   SMTP Port: {smtp_port}")
    print(f"   Sender Email: {sender_email if sender_email else '❌ NOT SET'}")
    print(f"   Alert Email: {alert_email if alert_email else '❌ NOT SET'}")
    print(f"   Password: {'✅ SET' if sender_password and 'your-' not in sender_password else '❌ NOT SET'}\n")
    
    # Validation
    if not sender_email or 'your-email' in sender_email.lower():
        print("❌ ERROR: SENDER_EMAIL not configured!")
        print("   📝 Edit .env file and set SENDER_EMAIL to your Gmail address\n")
        return False
    
    if not sender_password or 'your-app' in sender_password.lower():
        print("❌ ERROR: SENDER_PASSWORD not set correctly!")
        print("   📝 You need to use Gmail App Password, not your regular password")
        print("   📝 Get it from: https://myaccount.google.com/apppasswords\n")
        return False
    
    if not alert_email or 'example' in alert_email.lower():
        print("❌ ERROR: ALERT_EMAIL not configured!")
        print("   📝 Edit .env file and set ALERT_EMAIL to receive test email\n")
        return False
    
    # Try to connect
    print("🔗 Testing SMTP Connection...\n")
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        print("✅ Connected to SMTP server\n")
        
        # Try to login
        print("🔐 Testing Login...\n")
        server.login(sender_email, sender_password)
        print("✅ Login Successful!\n")
        
        # Send test email
        print("📧 Sending Test Email...\n")
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = alert_email
        msg['Subject'] = '🧪 Fire Detection System - Test Email'
        
        html = f"""
        <html>
            <body style="font-family: Arial; background: #f0f0f0; padding: 20px;">
                <div style="background: white; padding: 20px; border-radius: 10px;">
                    <h2 style="color: #667eea;">✅ Email Configuration Test</h2>
                    <p><strong>Status:</strong> <span style="color: green;">SUCCESS</span></p>
                    <p>Your email system is working correctly!</p>
                    <p>
                        <strong>Details:</strong><br>
                        From: {sender_email}<br>
                        To: {alert_email}<br>
                        Time: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                    </p>
                    <p>You can now:</p>
                    <ul>
                        <li>Run the Fire Detection app</li>
                        <li>Upload images with fire</li>
                        <li>Receive email alerts automatically</li>
                    </ul>
                </div>
            </body>
        </html>
        """
        
        msg.attach(MIMEText(html, 'html'))
        server.send_message(msg)
        server.quit()
        
        print(f"✅ Test email sent to {alert_email}\n")
        print("="*60)
        print("🎉 EMAIL CONFIGURATION IS WORKING!")
        print("="*60)
        print("\nYou can now run the Fire Detection app with alerts!\n")
        return True
        
    except smtplib.SMTPAuthenticationError:
        print("❌ ERROR: Login Failed!")
        print("   Possible causes:")
        print("   1. Wrong Gmail address")
        print("   2. Wrong app password (not your Gmail password)")
        print("   3. 2FA not enabled")
        print("\n   Solution:")
        print("   - Generate app password: https://myaccount.google.com/apppasswords")
        print("   - Make sure 2FA is enabled first\n")
        return False
    except smtplib.SMTPException as e:
        print(f"❌ ERROR: SMTP Error - {e}\n")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}\n")
        return False

if __name__ == "__main__":
    success = test_email_config()
    exit(0 if success else 1)
