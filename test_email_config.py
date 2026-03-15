#!/usr/bin/env python3
"""
Test Email Configuration
Verify that emails can be sent properly
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_email_connection():
    """Test email configuration and send test email"""
    
    print("=" * 80)
    print("🔧 EMAIL CONFIGURATION TEST")
    print("=" * 80)
    
    # Get config
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    alert_email = os.getenv("ALERT_EMAIL")
    
    print(f"\n📋 Configuration:")
    print(f"  SMTP Server: {smtp_server}")
    print(f"  SMTP Port: {smtp_port}")
    print(f"  Sender Email: {sender_email}")
    print(f"  Password Set: {'✓' if sender_password else '✗'}")
    print(f"  Alert Email: {alert_email}")
    
    # Validate configuration
    if not sender_email:
        print("\n❌ ERROR: SENDER_EMAIL not configured in .env")
        return False
    
    if not sender_password:
        print("\n❌ ERROR: SENDER_PASSWORD not configured in .env")
        return False
    
    if not alert_email:
        print("\n❌ ERROR: ALERT_EMAIL not configured in .env")
        return False
    
    print("\n✅ All configuration values present")
    
    # Test connection
    print("\n🔗 Testing SMTP Connection...")
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        print(f"  ✓ Connected to {smtp_server}:{smtp_port}")
        
        server.starttls()
        print(f"  ✓ TLS enabled")
        
        server.login(sender_email, sender_password)
        print(f"  ✓ Login successful")
        
        server.quit()
        print(f"  ✓ Disconnected")
        
    except smtplib.SMTPAuthenticationError:
        print("\n❌ ERROR: Authentication failed")
        print("   → Check SENDER_EMAIL and SENDER_PASSWORD in .env")
        print("   → For Gmail: Use App Password, not your regular password")
        return False
    except smtplib.SMTPException as e:
        print(f"\n❌ SMTP Error: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Connection Error: {e}")
        return False
    
    # Send test email
    print("\n📧 Sending Test Email...")
    try:
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = alert_email
        msg['Subject'] = '🔥 TEST: Fire Detection Email System'
        
        body = """
        <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%); 
                           color: white; padding: 20px; border-radius: 8px; text-align: center;">
                    <h2>✅ EMAIL SYSTEM WORKING!</h2>
                    <p>Date & Time: """ + __import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
                </div>
                
                <div style="padding: 20px; background: #f5f5f5; margin-top: 20px; border-radius: 8px;">
                    <h3>Test Details:</h3>
                    <p><strong>Status:</strong> ✅ Email Configuration is WORKING</p>
                    <p><strong>From:</strong> """ + sender_email + """</p>
                    <p><strong>To:</strong> """ + alert_email + """</p>
                    <p><strong>Message:</strong> This is a test email from the Fire Detection System</p>
                </div>
                
                <div style="padding: 20px; background: #e3f2fd; margin-top: 20px; border-radius: 8px;">
                    <h3>What This Means:</h3>
                    <p>✅ SMTP connection is working</p>
                    <p>✅ Email credentials are valid</p>
                    <p>✅ Emails CAN be sent from this system</p>
                    <p>✅ Ready to receive fire detection alerts</p>
                </div>
            </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        
        print(f"  ✓ Email sent to {alert_email}")
        print(f"\n✅ SUCCESS: Email system is working!")
        print(f"\n📬 Check your email at: {alert_email}")
        return True
        
    except Exception as e:
        print(f"  ✗ Failed to send email: {e}")
        return False

def main():
    success = test_email_connection()
    
    print("\n" + "=" * 80)
    if success:
        print("✅ Email Configuration: READY")
        print("\nNext Steps:")
        print("  1. Check your email inbox")
        print("  2. Try uploading a test image to the web app")
        print("  3. You should receive fire detection emails")
    else:
        print("❌ Email Configuration: ISSUES FOUND")
        print("\nTroubleshooting:")
        print("  1. Verify .env file has correct credentials")
        print("  2. For Gmail: Use App Password (not regular password)")
        print("  3. Enable 'Less secure app access' if needed")
        print("  4. Check internet connection")
        print("  5. Verify SMTP_SERVER and SMTP_PORT values")
    print("=" * 80)

if __name__ == "__main__":
    main()
