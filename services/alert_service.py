import smtplib
import os
import cv2
import time
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from datetime import datetime

class AlertService:
    def __init__(self):
        # Email Configuration
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.sender_email = os.getenv("SENDER_EMAIL")
        self.sender_password = os.getenv("SENDER_PASSWORD")
        self.alert_email = os.getenv("ALERT_EMAIL")
        
        # WhatsApp Configuration (Twilio)
        self.twilio_account = os.getenv("TWILIO_ACCOUNT_SID", "")
        self.twilio_token = os.getenv("TWILIO_AUTH_TOKEN", "")
        self.twilio_whatsapp_number = os.getenv("TWILIO_WHATSAPP_NUMBER", "")
        self.receiver_whatsapp_number = os.getenv("RECEIVER_WHATSAPP_NUMBER", "")
        
        # Alert directory
        self.alert_dir = "static/alerts"
        os.makedirs(self.alert_dir, exist_ok=True)
        
        # Email Trigger Modes
        # 'ALWAYS' - Send every alert
        # 'COOLDOWN_60' - Max 1 email per 60 seconds
        # 'COOLDOWN_300' - Max 1 email per 5 minutes
        # 'COOLDOWN_3600' - Max 1 email per hour
        # 'MANUAL' - Don't send automatically
        self.email_trigger_mode = os.getenv("EMAIL_TRIGGER_MODE", "COOLDOWN_60").upper()
        
        # Cooldown mapping (in seconds)
        self.cooldown_map = {
            'ALWAYS': 0,
            'COOLDOWN_60': 60,
            'COOLDOWN_300': 300,    # 5 minutes
            'COOLDOWN_3600': 3600,  # 1 hour
            'MANUAL': float('inf')   # Never auto-send
        }
        
        self.cooldown_duration = self.cooldown_map.get(self.email_trigger_mode, 60)
        self.last_email_sent_time = 0  # Track last email time (timestamp)
        self.last_alert_time = {}  # Track last alert time per type (timestamp)
        
        # Try to import Twilio if credentials provided
        self.twilio_client = None
        if self.twilio_account and self.twilio_token:
            try:
                from twilio.rest import Client
                self.twilio_client = Client(self.twilio_account, self.twilio_token)
            except ImportError:
                print("⚠️ Twilio not available. Install with: pip install twilio")
                self.twilio_client = None
    
    def save_screenshot(self, frame):
        """
        Save frame as image in alerts folder with timestamp
        Returns: image_path or None if failed
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"fire_{timestamp}.jpg"
            filepath = os.path.join(self.alert_dir, filename)
            
            success = cv2.imwrite(filepath, frame)
            if success:
                print(f"📸 Screenshot saved: {filepath}")
                return filepath
            else:
                print(f"❌ Failed to save screenshot: {filepath}")
                return None
        except Exception as e:
            print(f"❌ Error saving screenshot: {e}")
            return None
    
    def should_send_email(self):
        """
        Check if email should be sent based on trigger mode and cooldown
        Returns: (True/False, reason_string)
        """
        current_time = time.time()
        time_since_last = current_time - self.last_email_sent_time
        
        if self.email_trigger_mode == 'ALWAYS':
            return True, "ALWAYS mode - Send every alert"
        
        elif self.email_trigger_mode == 'MANUAL':
            return False, "MANUAL mode - Auto-send disabled"
        
        else:  # Cooldown modes
            if time_since_last >= self.cooldown_duration:
                return True, f"Cooldown {self.cooldown_duration}s passed"
            else:
                remaining = self.cooldown_duration - time_since_last
                return False, f"Cooldown active: {remaining:.0f}s remaining"
    
    def update_email_send_time(self):
        """Update the last email sent timestamp"""
        self.last_email_sent_time = time.time()
    
    def get_trigger_status(self):
        """Get current trigger mode and cooldown status"""
        current_time = time.time()
        time_since_last = current_time - self.last_email_sent_time
        remaining = max(0, self.cooldown_duration - time_since_last)
        
        return {
            'mode': self.email_trigger_mode,
            'cooldown_seconds': self.cooldown_duration,
            'time_since_last_email': time_since_last,
            'remaining_cooldown': remaining,
            'can_send': self.should_send_email()[0]
        }
    
    def send_email_alert(self, image_path, fire_type='bad_fire', detection_details=None, force=False):
        """
        Send email alert with fire detection image and detailed info
        image_path: path to the saved fire screenshot
        fire_type: 'bad_fire', 'good_fire', or 'smoke'
        detection_details: dict with 'danger_level', 'confidence', 'model_class', 'fuzzy_inputs'
        force: If True, bypass cooldown and send immediately
        """
        if not self.sender_email or not self.sender_password or not self.alert_email:
            print("⚠️ Email not configured. Missing: SENDER_EMAIL, SENDER_PASSWORD, or ALERT_EMAIL")
            return False
        
        # Check if email should be sent (unless forced)
        if not force:
            should_send, reason = self.should_send_email()
            if not should_send:
                print(f"📧 Email skipped: {reason}")
                return False
        
        print(f"📧 Trigger mode: {self.email_trigger_mode} - Sending email now")
        
        if detection_details is None:
            detection_details = {}
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = self.alert_email
            
            # Customize email based on fire type
            if fire_type == 'bad_fire':
                msg['Subject'] = '🔴 ALERT: Dangerous Fire Detected!'
                header_gradient = 'linear-gradient(135deg, #ff4444 0%, #cc0000 100%)'
                alert_title = '🔴 DANGEROUS FIRE ALERT!'
                alert_msg = '⚠️ A dangerous/uncontrolled fire has been detected!'
                alert_color = '#ff5252'
            elif fire_type == 'good_fire':
                msg['Subject'] = '🟢 INFO: Controlled Fire Detected'
                header_gradient = 'linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%)'
                alert_title = '🟢 CONTROLLED FIRE DETECTED'
                alert_msg = 'A safe/controlled fire has been detected for information.'
                alert_color = '#4CAF50'
            else:  # smoke
                msg['Subject'] = '🟠 INFO: Smoke Detected'
                header_gradient = 'linear-gradient(135deg, #FF9800 0%, #F57C00 100%)'
                alert_title = '🟠 SMOKE DETECTED'
                alert_msg = 'Smoke has been detected by the monitoring system.'
                alert_color = '#FF9800'
            
            # Create HTML email body
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            html = f"""
            <html>
                <head>
                    <style>
                        body {{ font-family: Arial, sans-serif; background: #f5f5f5; }}
                        .container {{ max-width: 600px; margin: 0 auto; background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
                        .alert-header {{ background: {header_gradient}; color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; text-align: center; }}
                        .alert-header h2 {{ margin: 0; font-size: 28px; }}
                        .content {{ padding: 20px 0; }}
                        .info-box {{ background: #fff3cd; border-left: 4px solid {alert_color}; padding: 15px; margin: 15px 0; border-radius: 5px; }}
                        .timestamp {{ color: #666; font-size: 14px; margin-top: 10px; }}
                        .fire-type {{ color: {alert_color}; font-weight: bold; font-size: 16px; }}
                        img {{ max-width: 100%; height: auto; border: 2px solid #ddd; border-radius: 8px; margin: 20px 0; }}
                        .footer {{ background: #f9f9f9; padding: 15px; border-radius: 5px; font-size: 12px; color: #666; text-align: center; margin-top: 20px; }}
                    </style>
                </head>
                <body>
                    <div class="container">
                        <div class="alert-header">
                            <h2>{alert_title}</h2>
                            <p>Fire Detection System Alert</p>
                        </div>
                        
                        <div class="content">
                            <div class="info-box">
                                <strong>{alert_msg}</strong><br>
                                <span class="fire-type">Type: {fire_type.replace('_', ' ').title()}</span>
                            </div>
                            
                            <h3>📊 Detection Details:</h3>
                            <table style="width: 100%; border-collapse: collapse;">
                                <tr style="background: #f5f5f5;">
                                    <td style="padding: 10px; border-bottom: 1px solid #ddd;"><strong>Fire Type:</strong></td>
                                    <td style="padding: 10px; border-bottom: 1px solid #ddd; color: {alert_color}; font-weight: bold;">{fire_type.replace('_', ' ').title()}</td>
                                </tr>
                                <tr>
                                    <td style="padding: 10px; border-bottom: 1px solid #ddd;"><strong>Model Class:</strong></td>
                                    <td style="padding: 10px; border-bottom: 1px solid #ddd;">{detection_details.get('model_class', 'N/A')}</td>
                                </tr>
                                <tr style="background: #f5f5f5;">
                                    <td style="padding: 10px; border-bottom: 1px solid #ddd;"><strong>Confidence:</strong></td>
                                    <td style="padding: 10px; border-bottom: 1px solid #ddd;">{detection_details.get('confidence', 'N/A')} ({detection_details.get('confidence', 0) * 100:.1f}%)</td>
                                </tr>
                                <tr>
                                    <td style="padding: 10px; border-bottom: 1px solid #ddd;"><strong>Danger Level:</strong></td>
                                    <td style="padding: 10px; border-bottom: 1px solid #ddd; font-weight: bold; color: {alert_color};">{detection_details.get('danger_level', 'N/A')}/100</td>
                                </tr>
                            </table>
                            
                            <p><strong>🕐 Timestamp:</strong> {timestamp}</p>
                            
                            <h3>Detection Screenshot:</h3>
                            <img src="cid:fire_image" alt="Fire Detection">
                            
                            <div class="footer">
                                <p>This is an automated alert from Fire Detection AI System</p>
                                <p>Please take appropriate action if necessary</p>
                            </div>
                        </div>
                    </div>
                </body>
            </html>
            """
            
            msg.attach(MIMEText(html, 'html'))
            
            # Attach image
            if image_path and os.path.exists(image_path):
                try:
                    with open(image_path, 'rb') as attachment:
                        part = MIMEImage(attachment.read())
                        part.add_header('Content-ID', '<fire_image>')
                        part.add_header('Content-Disposition', 'inline', filename=os.path.basename(image_path))
                        msg.attach(part)
                except Exception as e:
                    print(f"⚠️ Could not attach image: {e}")
            
            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            server.quit()
            
            print(f"✅ Email alert sent ({fire_type}) to {self.alert_email}")
            self.update_email_send_time()  # Update last sent time for cooldown tracking
            return True
        except Exception as e:
            print(f"❌ Error sending email: {e}")
            return False
    
    def send_decision_alert(self, image_path, decision, detection_details=None):
        """
        Send email alert based on decision engine output
        Handles both consensus and mismatch alerts with appropriate messaging
        
        image_path: path to the saved fire screenshot
        decision: dict from DecisionEngine.decide() with:
            - should_alert: bool
            - alert_type: 'direct_alert' | 'mismatch_alert' | 'info_only'
            - fire_category: str
            - risk_score: float (0-100)
            - email_title: str (subject)
            - email_message: str (body message)
            - explanation: str (human-friendly explanation)
            - mismatch_detected: bool
            - model_decision: str
            - fuzzy_decision: str
        detection_details: dict with additional info like 'confidence', 'model_class'
        """
        if not decision.get('should_alert', False):
            return False
        
        if not self.sender_email or not self.sender_password or not self.alert_email:
            print("⚠️ Email not configured. Missing: SENDER_EMAIL, SENDER_PASSWORD, or ALERT_EMAIL")
            return False
        
        if detection_details is None:
            detection_details = {}
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = self.alert_email
            msg['Subject'] = decision.get('email_title', 'Fire Alert')
            
            # Determine styling based on alert type
            if decision['alert_type'] == 'direct_alert':
                header_gradient = 'linear-gradient(135deg, #ff4444 0%, #cc0000 100%)'
                alert_color = '#ff5252'
                urgency_text = '🔴 URGENT - CONSENSUS ALERT'
            elif decision['alert_type'] == 'mismatch_alert':
                header_gradient = 'linear-gradient(135deg, #FFA726 0%, #F57C00 100%)'
                alert_color = '#FF9800'
                urgency_text = '🟠 MISMATCH ALERT - Conservative Approach'
            else:  # info_only
                header_gradient = 'linear-gradient(135deg, #29B6F6 0%, #0288D1 100%)'
                alert_color = '#1976D2'
                urgency_text = '🔵 INFO - Manual Verification Recommended'
            
            # Create detailed mismatch explanation
            mismatch_html = ""
            
            # Create HTML email body
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            html = f"""
            <html>
                <head>
                    <style>
                        body {{ font-family: Arial, sans-serif; background: #f5f5f5; }}
                        .container {{ max-width: 700px; margin: 0 auto; background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
                        .alert-header {{ background: {header_gradient}; color: white; padding: 25px; border-radius: 8px; margin-bottom: 20px; text-align: center; }}
                        .alert-header h2 {{ margin: 0; font-size: 28px; }}
                        .urgency {{ font-size: 16px; margin-top: 10px; opacity: 0.95; }}
                        .content {{ padding: 20px 0; }}
                        .info-box {{ background: #f0f7ff; border-left: 4px solid {alert_color}; padding: 15px; margin: 15px 0; border-radius: 5px; }}
                        .timestamp {{ color: #666; font-size: 14px; margin-top: 10px; }}
                        .risk-badge {{ 
                            display: inline-block; 
                            background: {alert_color}; 
                            color: white; 
                            padding: 8px 12px; 
                            border-radius: 5px; 
                            font-weight: bold; 
                            margin: 10px 0;
                        }}
                        table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
                        table tr {{ border-bottom: 1px solid #ddd; }}
                        table td {{ padding: 12px; }}
                        table tr:nth-child(even) {{ background: #f9f9f9; }}
                        img {{ max-width: 100%; height: auto; border: 2px solid #ddd; border-radius: 8px; margin: 20px 0; }}
                        .footer {{ background: #f9f9f9; padding: 15px; border-radius: 5px; font-size: 12px; color: #666; text-align: center; margin-top: 20px; border-top: 1px solid #ddd; }}
                    </style>
                </head>
                <body>
                    <div class="container">
                        <div class="alert-header">
                            <h2>{decision.get('email_title', 'Fire Alert').replace('ALERT:', 'ALERT')}</h2>
                            <p class="urgency">{urgency_text}</p>
                        </div>
                        
                        <div class="content">
                            <div class="info-box">
                                <strong>{decision.get('email_message', '')}</strong>
                                <div class="risk-badge">Risk Score: {decision.get('risk_score', 0):.0f}/100</div>
                            </div>
                            
                            {mismatch_html}
                            
                            <h3>📊 Detection Analysis:</h3>
                            <table>
                                <tr style="background: #f5f5f5;">
                                    <td><strong>Alert Type:</strong></td>
                                    <td>{decision.get('alert_type', 'N/A').replace('_', ' ').title()}</td>
                                </tr>
                                <tr>
                                    <td><strong>Fire Category:</strong></td>
                                    <td style="color: {alert_color}; font-weight: bold;">{decision.get('fire_category', 'N/A').replace('_', ' ').title()}</td>
                                </tr>
                                <tr style="background: #f5f5f5;">
                                    <td><strong>Model Confidence:</strong></td>
                                    <td>{detection_details.get('confidence', 'N/A')} ({detection_details.get('confidence', 0) * 100:.1f}%)</td>
                                </tr>
                                <tr>
                                    <td><strong>Model Class:</strong></td>
                                    <td>{detection_details.get('model_class', 'N/A')}</td>
                                </tr>
                                <tr>
                                    <td><strong>Final Risk Score:</strong></td>
                                    <td style="color: {alert_color}; font-weight: bold; font-size: 16px;">{decision.get('risk_score', 0):.0f}/100</td>
                                </tr>
                            </table>
                            
                            <h3>💡 Explanation:</h3>
                            <p>{decision.get('explanation', '')}</p>
                            
                            <h3>📸 Detection Screenshot:</h3>
                            <img src="cid:fire_image" alt="Fire Detection">
                            
                            <p><strong>🕐 Timestamp:</strong> {timestamp}</p>
                            
                            <div class="footer">
                                <p style="margin: 8px 0;">This is an automated alert from Fire Detection AI System</p>
                                <p style="margin: 8px 0;">System: AI Model Decision Engine</p>
                                <p style="margin: 8px 0;">Please take appropriate action if necessary</p>
                            </div>
                        </div>
                    </div>
                </body>
            </html>
            """
            
            msg.attach(MIMEText(html, 'html'))
            
            # Attach image
            if image_path and os.path.exists(image_path):
                try:
                    with open(image_path, 'rb') as attachment:
                        part = MIMEImage(attachment.read())
                        part.add_header('Content-ID', '<fire_image>')
                        part.add_header('Content-Disposition', 'inline', filename=os.path.basename(image_path))
                        msg.attach(part)
                except Exception as e:
                    print(f"⚠️ Could not attach image: {e}")
            
            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            server.quit()
            
            alert_priority = 'CRITICAL' if decision['alert_type'] == 'direct_alert' else 'WARNING'
            print(f"✅ [{alert_priority}] Decision-based email alert sent to {self.alert_email}")
            return True
        except Exception as e:
            print(f"❌ Error sending decision alert email: {e}")
            return False
    
    def send_whatsapp_alert(self, image_path, fire_type='bad_fire'):
        """
        Send WhatsApp alert with fire detection image using Twilio
        image_path: path to the saved fire screenshot
        fire_type: 'bad_fire', 'good_fire', or 'smoke'
        """
        if not self.twilio_client:
            print("⚠️ WhatsApp not configured. Missing Twilio credentials.")
            return False
        
        if not self.twilio_whatsapp_number or not self.receiver_whatsapp_number:
            print("⚠️ WhatsApp numbers not configured. Set TWILIO_WHATSAPP_NUMBER and RECEIVER_WHATSAPP_NUMBER")
            return False
        
        try:
            # Customize message based on fire type
            if fire_type == 'bad_fire':
                message_text = "🔴 ALERT! Dangerous fire detected! Immediate action required."
            elif fire_type == 'good_fire':
                message_text = "🟢 INFO: Safe/controlled fire detected."
            else:  # smoke
                message_text = "🟠 INFO: Smoke detected by the monitoring system."
            
            if image_path and os.path.exists(image_path):
                # Send message with image
                with open(image_path, 'rb') as media:
                    message = self.twilio_client.messages.create(
                        body=message_text,
                        from_=f"whatsapp:{self.twilio_whatsapp_number}",
                        to=f"whatsapp:{self.receiver_whatsapp_number}",
                        media_url=f"file://{os.path.abspath(image_path)}"
                    )
            else:
                # Send text-only message
                message = self.twilio_client.messages.create(
                    body=message_text,
                    from_=f"whatsapp:{self.twilio_whatsapp_number}",
                    to=f"whatsapp:{self.receiver_whatsapp_number}"
                )
            
            print(f"✅ WhatsApp alert sent ({fire_type}) to {self.receiver_whatsapp_number}")
            return True
        except Exception as e:
            print(f"❌ Error sending WhatsApp alert: {e}")
            return False
    
    def can_alert(self, alert_key="fire"):
        """
        Check if alert is allowed based on cooldown
        Returns: True if enough time has passed, False if still in cooldown
        """
        current_time = time.time()
        
        if alert_key not in self.last_alert_time:
            self.last_alert_time[alert_key] = current_time
            return True
        
        time_since_last_alert = current_time - self.last_alert_time[alert_key]
        
        if time_since_last_alert >= self.cooldown_duration:
            self.last_alert_time[alert_key] = current_time
            return True
        
        return False
    
    def should_alert(self, detections):
        """
        Determine if alert should be sent based on detections
        Returns: (should_send, fire_type)
        fire_type: 'smoke', 'bad_fire', 'good_fire', or None
        """
        if not detections:
            return False, None
        
        # Check detection classes for fire type
        has_smoke = False
        has_bad_fire = False
        has_good_fire = False
        
        for det in detections:
            fire_class = det['class'].lower()
            
            # Smoke detection (highest priority for info)
            if 'smoke' in fire_class:
                has_smoke = True
            # Dangerous fires
            elif any(x in fire_class for x in ['fire', 'flame', 'danger', 'bad']):
                has_bad_fire = True
            # Safe fires
            elif any(x in fire_class for x in ['campfire', 'safe', 'controlled', 'good']):
                has_good_fire = True
        
        # Priority: bad_fire > smoke > good_fire
        if has_bad_fire:
            return True, 'bad_fire'
        elif has_smoke:
            return True, 'smoke'
        elif has_good_fire:
            return True, 'good_fire'
        
        return False, None
