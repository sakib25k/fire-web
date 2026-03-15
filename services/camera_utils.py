import cv2
import threading
from collections import deque

class CameraStream:
    def __init__(self, detector, camera_index=0, alert_service=None, alert_logic=None):
        self.detector = detector
        self.camera = cv2.VideoCapture(camera_index)
        self.frame_buffer = deque(maxlen=2)
        self.detection_info = {}
        self.running = False
        self.thread = None
        self.alert_service = alert_service
        self.alert_logic = alert_logic
        
        # Set camera properties for better performance
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.camera.set(cv2.CAP_PROP_FPS, 30)
        
    def start(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._process_frames, daemon=True)
            self.thread.start()
    
    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
        self.camera.release()
    
    def _process_frames(self):
        while self.running and self.camera.isOpened():
            ret, frame = self.camera.read()
            if not ret:
                break
            
            try:
                # Run detection
                annotated, detections = self.detector.predict_frame(frame)
                
                # Store frame and detection info
                self.frame_buffer.append(annotated)
                self.detection_info = {
                    'count': len(detections),
                    'detections': detections
                }
                
                # Trigger alerts if configured
                if self.alert_service and detections:
                    self._check_and_trigger_alerts(frame, detections)
                    
            except Exception as e:
                print(f"Error in camera stream: {e}")
    
    def _check_and_trigger_alerts(self, frame, detections):
        """
        Check if fire is detected and trigger alerts with cooldown
        Uses the same decision logic as image upload
        """
        try:
            for detection in detections:
                model_class = detection.get('model_class', '').lower()
                confidence = detection.get('confidence', 0)
                
                # Use the same decision logic as in detect_image
                alert_decision = self.alert_logic.decide_whether_to_alert(detection)
                
                if alert_decision['should_alert']:
                    fire_type = alert_decision['alert_type']  # e.g., 'bad_fire', 'good_fire', 'smoke'
                    
                    # Check cooldown (separate for each fire type)
                    if self.alert_service.can_alert(alert_key=fire_type):
                        # Save screenshot
                        image_path = self.alert_service.save_screenshot(frame)
                        
                        if image_path:
                            if fire_type == 'bad_fire':
                                # Dangerous fire - send email AND WhatsApp
                                self.alert_service.send_email_alert(image_path, fire_type='bad_fire')
                                self.alert_service.send_whatsapp_alert(image_path, fire_type='bad_fire')
                                print(f"🔴 BAD FIRE ALERT - Email & WhatsApp sent")
                                
                            elif fire_type == 'good_fire':
                                # Safe/controlled fire - send email AND WhatsApp
                                self.alert_service.send_email_alert(image_path, fire_type='good_fire')
                                self.alert_service.send_whatsapp_alert(image_path, fire_type='good_fire')
                                print(f"🟢 GOOD FIRE NOTIFICATION - Email & WhatsApp sent")
                                
                            elif fire_type == 'smoke':
                                # Smoke detection - send email AND WhatsApp
                                self.alert_service.send_email_alert(image_path, fire_type='smoke')
                                self.alert_service.send_whatsapp_alert(image_path, fire_type='smoke')
                                print(f"🟠 SMOKE DETECTED - Email & WhatsApp sent")
        except Exception as e:
            print(f"Error triggering alerts: {e}")
    
    def get_frame(self):
        """Get the latest processed frame"""
        if self.frame_buffer:
            return self.frame_buffer[-1]
        return None
    
    def get_detections(self):
        """Get latest detection info"""
        return self.detection_info
    
    def encode_frame(self, frame):
        """Encode frame to JPEG for streaming"""
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        return buffer.tobytes()
