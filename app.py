import os
import uuid
import cv2
import smtplib
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from flask import Flask, render_template, request, Response, jsonify
from dotenv import load_dotenv

from services.detector import FireDetector
from services.video_utils import process_video
from services.camera_utils import CameraStream
from services.alert_service import AlertService
from services.alert_decision_logic import AlertDecisionLogic, get_email_title_and_message

# Load environment variables
load_dotenv()

app = Flask(__name__)

UPLOAD_DIR = "static/uploads"
RESULT_DIR = "static/results"

# folders create
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)

# Initialize Local YOLOv8m Fire Detector
# ✅ SEPARATE DETECTORS FOR IMAGE, VIDEO, AND LIVE
detector = FireDetector(
    model_path=os.getenv('MODEL_PATH', 'models/infernoguard_best.pt'),
    conf=0.35,  # Image detection - Official recommendation
    iou=0.40,
    opacity=0.99
)

# Video detector - Lower confidence for better detection
detector_video = FireDetector(
    model_path=os.getenv('MODEL_PATH', 'models/infernoguard_best.pt'),
    conf=0.20,  # Video detection - Lower threshold for frame-by-frame
    iou=0.40,
    opacity=0.99
)

# Live camera detector - Optimized for real-time
detector_live = FireDetector(
    model_path=os.getenv('MODEL_PATH', 'models/infernoguard_best.pt'),
    conf=0.25,  # Live detection - Balanced
    iou=0.40,
    opacity=0.99
)
# Initialize alert service and decision logic
alert_service = AlertService()
alert_logic = AlertDecisionLogic()

def send_custom_alert_email(image_path, title, message, urgency, alert_details):
    """Send custom alert email"""
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.image import MIMEImage
    from email.mime.multipart import MIMEMultipart
    from datetime import datetime
    
    # Get config
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    receiver_email = os.getenv("ALERT_EMAIL")
    
    if not all([sender_email, sender_password, receiver_email]):
        print("⚠️ Email not configured")
        return False
    
    try:
        # Color based on urgency
        color_map = {
            'CRITICAL': '#ff4444',
            'WARNING': '#FFA726',
            'INFO': '#29B6F6',
            'NONE': '#4CAF50'
        }
        color = color_map.get(urgency, '#FF6F00')
        
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = receiver_email
        msg['Subject'] = title
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="background: linear-gradient(135deg, {color} 0%, {color}dd 100%); 
                           color: white; padding: 20px; border-radius: 8px; text-align: center;">
                    <h2>{title}</h2>
                    <p>Status: {urgency}</p>
                </div>
                
                <div style="padding: 20px; background: #f5f5f5; margin-top: 20px; border-radius: 8px;">
                    <h3>🔍 Detection Analysis:</h3>
                    <p><strong>Message:</strong> {message}</p>
                    <p><strong>Risk Score:</strong> {alert_details.get('danger_level', 0):.0f}/100</p>
                    <p><strong>Model Class:</strong> {alert_details.get('model_class', 'N/A')}</p>
                    <p><strong>Confidence:</strong> {alert_details.get('confidence', 0):.1%}</p>
                    <p><strong>Reason:</strong> {alert_details.get('reason', 'N/A')}</p>
                    <p><strong>Timestamp:</strong> {timestamp}</p>
                </div>
                
                <div style="padding: 20px; margin-top: 20px;">
                    <h3>📸 Detection Screenshot:</h3>
                    <img src="cid:fire_image" alt="Fire Detection" style="max-width: 100%; border-radius: 8px;">
                </div>
                
                <div style="padding: 15px; background: #e3f2fd; margin-top: 20px; border-radius: 8px; font-size: 12px;">
                    <p>Fire Detection System Alert</p>
                    <p>This is an automated alert from your fire detection AI system.</p>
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
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        
        print(f"✅ Email sent to {receiver_email}")
        return True
        
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        return False

# Global camera stream instance
camera_stream = None

def save_uploaded_file(file_storage, folder):
    ext = os.path.splitext(file_storage.filename)[1].lower()
    fname = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(folder, fname)
    file_storage.save(path)
    return path.replace("\\", "/")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/detect-image", methods=["POST"])
def detect_image():
    if "file" not in request.files:
        return "No file found", 400
    f = request.files["file"]
    if f.filename == "":
        return "Empty filename", 400

    img_path = save_uploaded_file(f, UPLOAD_DIR)
    out_path, detections = detector.predict_image(img_path, save_dir=RESULT_DIR)

    # ✅ NEW LOGIC: Keep only the detection with HIGHEST confidence
    if detections:
        # Find detection with maximum confidence
        max_detection = max(detections, key=lambda d: d.get('confidence', 0))
        
        # Keep only the highest confidence detection
        detections = [max_detection]
        
        # Remove fire_type and fire_category fields (not needed)
        for det in detections:
            det.pop('fire_type', None)
            det.pop('fire_category', None)
        
        # Extract info for email
        model_class = max_detection.get('model_class', '').lower()
        confidence = max_detection.get('confidence', 0)
        
        # Build email subject based on detected class
        if 'fire' in model_class:
            email_subject = '🔴 ALERT: Fire Detected!'
            email_message = f'FIRE has been detected with {confidence:.1%} confidence.'
        elif 'smoke' in model_class:
            email_subject = '🟠 ALERT: Smoke Detected!'
            email_message = f'SMOKE has been detected with {confidence:.1%} confidence.'
        else:
            email_subject = '⚠️ Detection Alert'
            email_message = f'{model_class.title()} detected with {confidence:.1%} confidence.'
        
        full_message = f"""{email_message}

📊 Detection Details:
• Type: {max_detection.get('model_class', 'Unknown').title()}
• Confidence: {confidence:.1%}
• Decision: {max_detection.get('decision', {}).get('alert_type', 'N/A')}

🖼️ Please see the attached image with bounding box for visual confirmation.

---
This is an automated alert from Fire Detection AI System
"""
        
        # Send email with bounding box image
        try:
            msg = MIMEMultipart()
            msg['From'] = os.getenv("SENDER_EMAIL")
            msg['To'] = os.getenv("ALERT_EMAIL")
            msg['Subject'] = email_subject
            
            # Email body
            msg.attach(MIMEText(full_message, 'plain'))
            
            # Attach the annotated image with bounding boxes
            if os.path.exists(out_path):
                with open(out_path, 'rb') as attachment:
                    img_data = attachment.read()
                    img_part = MIMEImage(img_data, _subtype='jpg')
                    img_part.add_header('Content-Disposition', 'attachment', filename=os.path.basename(out_path))
                    msg.attach(img_part)
            
            # Send email
            smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
            smtp_port = int(os.getenv("SMTP_PORT", "587"))
            sender_email = os.getenv("SENDER_EMAIL")
            sender_password = os.getenv("SENDER_PASSWORD")
            
            if sender_email and sender_password:
                with smtplib.SMTP(smtp_server, smtp_port) as server:
                    server.starttls()
                    server.login(sender_email, sender_password)
                    server.send_message(msg)
                    print(f"✅ Email sent: {email_subject}")
            else:
                print("⚠️ Email not configured (missing credentials)")
        except Exception as e:
            print(f"❌ Email failed: {e}")

    return render_template(
        "result.html",
        kind="image",
        output_path=out_path,
        detections=detections
    )

@app.route("/detect-frame", methods=["POST"])
def detect_frame():
    if "frame" not in request.files:
        return jsonify({"error": "No frame found"}), 400
    f = request.files["frame"]
    if f.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    # Save temporarily
    import tempfile
    import os
    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        f.save(tmp.name)
        tmp_path = tmp.name

    try:
        # Detect
        out_path, detections = detector.predict_image(tmp_path, save_dir=None)  # No save for live

        # Process detections like in detect_image
        if detections:
            for detection in detections:
                model_class = detection.get('model_class', '').lower()
                confidence = detection.get('confidence', 0)
                
                alert_decision = alert_logic.decide_whether_to_alert(detection)
                
                if alert_decision['should_alert']:
                    # For live, perhaps send email or log
                    print(f"Alert: {alert_decision['alert_type']} - {model_class} @ {confidence:.1%}")

        # Return JSON
        return jsonify({
            "detections": detections,
            "count": len(detections) if detections else 0
        })
    finally:
        os.unlink(tmp_path)

@app.route("/detect-video", methods=["POST"])
def detect_video():
    if "file" not in request.files:
        return "No file found", 400
    f = request.files["file"]
    if f.filename == "":
        return "Empty filename", 400

    video_path = save_uploaded_file(f, UPLOAD_DIR)
    out_path, summary = process_video(video_path, detector_video, save_dir=RESULT_DIR)

    # ✅ Send email alert for video detections
    if summary.get('total_detections', 0) > 0:
        class_detections = summary.get('class_detections', {})
        
        # Check what was detected in video
        fire_detected = 'fire' in class_detections
        smoke_detected = 'smoke' in class_detections
        
        # Build email subject
        if fire_detected and smoke_detected:
            email_subject = '🔴 VIDEO ALERT: Fire AND Smoke Detected!'
            email_message = f'Both FIRE and SMOKE detected in video\n\nFire detections: {class_detections.get("fire", 0)}\nSmoke detections: {class_detections.get("smoke", 0)}'
        elif fire_detected:
            email_subject = '🔴 VIDEO ALERT: Fire Detected!'
            email_message = f'FIRE detected in video\n\nTotal fire detections: {class_detections.get("fire", 0)}'
        elif smoke_detected:
            email_subject = '🟠 VIDEO ALERT: Smoke Detected!'
            email_message = f'SMOKE detected in video\n\nTotal smoke detections: {class_detections.get("smoke", 0)}'
        else:
            email_subject = '⚠️ VIDEO: Objects Detected'
            email_message = f'Objects detected in video\n\nDetections: {class_detections}'
        
        # Build full message with summary
        full_message = f"""{email_message}

📊 Video Processing Summary:
• Total Frames Processed: {summary.get('frames_processed', 0)}
• Total Detections: {summary.get('total_detections', 0)}
• Detection Breakdown:
{chr(10).join([f"  - {cls}: {count}" for cls, count in class_detections.items()])}

🎬 Processed video with bounding boxes is available.

---
This is an automated alert from Fire Detection AI System
"""
        
        # Send email with video as attachment
        try:
            msg = MIMEMultipart()
            msg['From'] = os.getenv("SENDER_EMAIL")
            msg['To'] = os.getenv("ALERT_EMAIL")
            msg['Subject'] = email_subject
            
            # Email body
            msg.attach(MIMEText(full_message, 'plain'))
            
            # Attach the processed video with bounding boxes
            if os.path.exists(out_path):
                try:
                    with open(out_path, 'rb') as attachment:
                        video_data = attachment.read()
                        video_part = MIMEImage(video_data, _subtype='mp4')
                        video_part.add_header('Content-Disposition', 'attachment', filename=os.path.basename(out_path))
                        msg.attach(video_part)
                except:
                    # If video attachment fails, just send message
                    pass
            
            # Send email
            smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
            smtp_port = int(os.getenv("SMTP_PORT", "587"))
            sender_email = os.getenv("SENDER_EMAIL")
            sender_password = os.getenv("SENDER_PASSWORD")
            
            if sender_email and sender_password:
                with smtplib.SMTP(smtp_server, smtp_port) as server:
                    server.starttls()
                    server.login(sender_email, sender_password)
                    server.send_message(msg)
                    print(f"✅ Video alert email sent: {email_subject}")
            else:
                print("⚠️ Email not configured")
        except Exception as e:
            print(f"❌ Video email failed: {e}")

    return render_template(
        "result.html",
        kind="video",
        output_path=out_path,
        summary=summary
    )

@app.route("/live-camera")
def live_camera():
    return render_template("live_camera.html")

@app.route("/start-camera", methods=["POST"])
def start_camera():
    global camera_stream
    try:
        if camera_stream is None:
            camera_stream = CameraStream(detector_live, camera_index=1, alert_service=alert_service, alert_logic=alert_logic)
        camera_stream.start()
        return jsonify({"status": "success", "message": "Camera started"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/stop-camera", methods=["POST"])
def stop_camera():
    global camera_stream
    try:
        if camera_stream:
            camera_stream.stop()
            camera_stream = None
        return jsonify({"status": "success", "message": "Camera stopped"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

def generate_frames():
    global camera_stream
    while camera_stream and camera_stream.running:
        frame = camera_stream.get_frame()
        if frame is not None:
            buffer = camera_stream.encode_frame(frame)
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer + b'\r\n')

@app.route("/video-feed")
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route("/get-detections")
def get_detections():
    global camera_stream
    if camera_stream:
        return jsonify(camera_stream.get_detections()), 200
    return jsonify({"count": 0, "detections": []}), 200

# ===========================
# EMAIL TRIGGER API ENDPOINTS
# ===========================

@app.route("/api/email-trigger-status", methods=["GET"])
def get_email_trigger_status():
    """Get current email trigger mode and cooldown status"""
    try:
        status = alert_service.get_trigger_status()
        return jsonify({
            'success': True,
            'trigger_mode': status['mode'],
            'cooldown_seconds': status['cooldown_seconds'],
            'time_since_last_email': status['time_since_last_email'],
            'remaining_cooldown': status['remaining_cooldown'],
            'can_send_now': status['can_send']
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route("/api/email-trigger-modes", methods=["GET"])
def get_email_trigger_modes():
    """Get available email trigger modes"""
    modes = {
        'ALWAYS': 'Send every alert (no cooldown)',
        'COOLDOWN_60': 'Max 1 email per 60 seconds',
        'COOLDOWN_300': 'Max 1 email per 5 minutes',
        'COOLDOWN_3600': 'Max 1 email per hour',
        'MANUAL': 'Disable auto-sending (manual only)'
    }
    return jsonify({
        'success': True,
        'current_mode': alert_service.email_trigger_mode,
        'available_modes': modes
    }), 200

@app.route("/api/email-trigger-set", methods=["POST"])
def set_email_trigger_mode():
    """Set email trigger mode (requires restart to persist)"""
    try:
        data = request.json
        mode = data.get('mode', '').upper()
        
        valid_modes = ['ALWAYS', 'COOLDOWN_60', 'COOLDOWN_300', 'COOLDOWN_3600', 'MANUAL']
        if mode not in valid_modes:
            return jsonify({
                'success': False,
                'error': f'Invalid mode. Choose from: {valid_modes}'
            }), 400
        
        # Update in-memory mode
        alert_service.email_trigger_mode = mode
        alert_service.cooldown_duration = alert_service.cooldown_map.get(mode, 60)
        
        return jsonify({
            'success': True,
            'message': f'Email trigger mode changed to {mode}',
            'new_mode': mode,
            'cooldown_seconds': alert_service.cooldown_duration,
            'note': 'Changes revert on app restart. Set EMAIL_TRIGGER_MODE env var to persist.'
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route("/api/send-alert-now", methods=["POST"])
def send_alert_manually():
    """Send alert email immediately (bypass cooldown) - ADMIN ONLY"""
    try:
        data = request.json
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        image_path = data.get('image_path')
        title = data.get('title', '🔔 Manual Fire Alert')
        message = data.get('message', 'Manual alert sent')
        urgency = data.get('urgency', 'WARNING')
        alert_details = data.get('alert_details', {})
        
        # Send with force=True to bypass cooldown
        success = alert_service.send_email_alert(
            image_path=image_path,
            fire_type='manual_alert',
            detection_details=alert_details,
            force=True
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Alert email sent immediately (forced)'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to send email'
            }), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == "__main__":
    # লোকাল রান
    app.run(debug=True, host="127.0.0.1", port=5000)
