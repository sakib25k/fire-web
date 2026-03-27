# camera_utils.py
"""
CameraStream (FINAL VERSION - Fully Integrated)

This is the real-time heart of your fire safety project.

Pipeline now working perfectly:
    Detector → FeatureExtractor → RiskCalculator → AlertDecisionLogic → AlertService

Features:
- Good fire (candle-style) vs Bad fire (room-burning) decision
- Safe fire alerts are sent as INFO only (configurable)
- Smart cooldown per alert type
- Short clips + screenshots on every meaningful alert
"""

import cv2
import threading
import time
from collections import deque

from services.video_utils import record_short_clip
from services.tracker import CentroidTracker
from services.risk_utils import RiskCalculator
from services.feature_extractor import FeatureExtractor          # ← NEW
from services.alert_decision_logic import AlertDecisionLogic     # ← NEW (your final logic)


class CameraStream:
    def __init__(
        self,
        detector,
        camera_index=0,
        alert_service=None,
        cooldown_seconds=300,
        clip_seconds=5,
        clip_fps=15,
        frame_skip=2,  # ⚡ REDUCED from 3 to 2 (processes more frames)
        alert_check_interval=10,
        alert_on_safe_fire=True,
        use_flipped_camera=False  # 📷 NEW: for laptop cameras
    ):
        self.detector = detector
        self.camera = cv2.VideoCapture(camera_index)
        
        # 📷 Flip correction for laptop cameras
        self.use_flipped_camera = use_flipped_camera

        # 🔥 CORE COMPONENTS (all updated)
        self.tracker = CentroidTracker(max_disappeared=15, distance_threshold=60)
        self.risk_calculator = RiskCalculator()
        self.feature_extractor = FeatureExtractor()          # ← NEW
        self.alert_logic = AlertDecisionLogic()              # ← NEW (replaces old DecisionEngine)

        # Performance & buffer
        self.frame_skip = frame_skip
        self.alert_check_interval = alert_check_interval
        self.frame_count = 0
        self.frame_buffer = deque(maxlen=int(clip_seconds * clip_fps))
        
        # 🌅 Brightness monitoring for dynamic adjustments
        self.brightness_history = deque(maxlen=10)

        # Alert system
        self.alert_service = alert_service
        self.cooldown_seconds = cooldown_seconds
        self.last_alert_time = {}
        self.alert_on_safe_fire = alert_on_safe_fire

        # Clip settings
        self.clip_seconds = clip_seconds
        self.clip_fps = clip_fps

        # State
        self.running = False
        self.thread = None
        self.detection_info = {}
        
        # 🎬 Streaming optimization
        self.jpeg_quality = 75  # Adaptive quality
        self.frame_encode_cache = None

        # Camera settings (optimized for laptop cameras)
        # ⚡ Reduced resolution for speed, higher FPS
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.camera.set(cv2.CAP_PROP_FPS, 30)  # 📈 Increased from 15
        self.camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # 🚀 Reduce frame lag

    # =========================
    def start(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._process_frames, daemon=True)
            self.thread.start()
            print("✅ CameraStream started (good/bad fire logic active)")

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
        self.camera.release()
        print("🛑 CameraStream stopped")

    # =========================
    def _process_frames(self):
        while self.running and self.camera.isOpened():
            ret, frame = self.camera.read()
            if not ret:
                break
            
            # 📷 Apply flip correction if needed (for laptop cameras)
            if self.use_flipped_camera:
                frame = cv2.flip(frame, 1)

            self.frame_count += 1

            # Frame skip for speed
            if self.frame_count % self.frame_skip != 0:
                self.frame_buffer.append(frame.copy())
                continue

            try:
                # 1. 🚀 OPTIMIZED: Use full resolution for detection (removed downscaling)
                # Modern laptops handle 640x480 efficiently
                annotated, raw_detections = self.detector.predict_frame(frame)
                
                # 2. Filter low-confidence detections more aggressively
                raw_detections = [d for d in raw_detections if d.get("confidence", 0) > 0.45]

                # 3. Track objects
                tracked_objects = self.tracker.update(raw_detections)

                # 4. Draw track IDs
                for obj_id, obj in tracked_objects.items():
                    x1, y1, x2, y2 = obj["bbox"]
                    cx, cy = obj["centroid"]
                    cv2.putText(annotated, f"ID {obj_id}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    cv2.circle(annotated, (cx, cy), 4, (0, 255, 0), -1)

                # Store frame for clips
                self.frame_buffer.append(annotated)

                # Store detection info for UI
                self.detection_info = {
                    "count": len(tracked_objects),
                    "tracked_objects": tracked_objects
                }

                # 5. Alert check (every N frames) - Pass ANNOTATED frame with bounding boxes
                if (self.alert_service and tracked_objects and
                        self.frame_count % self.alert_check_interval == 0):
                    self._handle_alerts(tracked_objects, annotated)

            except Exception as e:
                print(f"[CameraStream] Error: {e}")

    # =========================
    # 🔥 RISK + GOOD/BAD FIRE ALERT HANDLING (FINAL PIPELINE)
    # =========================
    def _handle_alerts(self, tracked_objects, frame):
        now = time.time()

        best_obj = None
        best_risk_info = None
        best_risk = -1

        # Find the MOST DANGEROUS object in the frame
        for obj_id, obj in tracked_objects.items():
            if obj.get("alert_sent", False):
                continue

            detection = obj["detection"]

            # 1. Extract rich features (area %, concentration, danger_level, fire_type)
            features_list = self.feature_extractor.extract_features(
                [detection], frame_shape=frame.shape
            )
            enriched_det = features_list[0] if features_list else detection

            # 2. Compute risk (adds persistence + growth)
            risk_info = self.risk_calculator.compute_risk(
                enriched_det,
                tracking_info=obj,
                frame_shape=frame.shape
            )

            if risk_info["risk_score"] > best_risk:
                best_risk = risk_info["risk_score"]
                best_obj = (obj_id, obj)
                best_risk_info = risk_info

        if best_obj is None:
            return

        obj_id, obj = best_obj

        # 3. FINAL DECISION using your AlertDecisionLogic (good_fire vs bad_fire)
        decision = self.alert_logic.decide_whether_to_alert({
            **best_risk_info,           # risk_score, risk_level, components
            **obj["detection"],         # class, confidence, bbox
            **enriched_det              # area, concentration, danger_level, fire_type
        })

        if not decision["should_alert"]:
            return

        alert_type = decision.get("alert_type", "unknown")

        # ── Special handling for safe_fire ──
        if alert_type == "safe_fire" and not self.alert_on_safe_fire:
            print(f"🟢 Safe fire ignored (alert_on_safe_fire=False)")
            return

        # Cooldown check
        last_time = self.last_alert_time.get(alert_type, 0)
        if now - last_time < self.cooldown_seconds:
            return

        # Update state
        self.last_alert_time[alert_type] = now
        obj["alert_sent"] = True

        # Save screenshot
        image_path = self.alert_service.save_screenshot(frame)

        # Send alert with FULL decision (so email shows correct title/message)
        if image_path and self.alert_service:
            # Use the fire_type from enriched detection; keep fallback for smoke/bad_fire
            last_fire_type = enriched_det.get('fire_type', 'unknown')
            if last_fire_type not in ['bad_fire', 'good_fire', 'smoke']:
                if 'smoke' in obj['detection'].get('model_class', '').lower():
                    last_fire_type = 'smoke'
                elif 'fire' in obj['detection'].get('model_class', '').lower():
                    last_fire_type = 'bad_fire'
                else:
                    last_fire_type = 'unknown'

            self.alert_service.send_email_alert(
                image_path=image_path,
                fire_type=last_fire_type,
                detection_details={
                    'risk_score': decision.get('risk_score', 0),
                    'reason': decision.get('reason', ''),
                    'alert_type': alert_type,
                    'model_class': obj['detection'].get('model_class', 'unknown'),
                    'confidence': obj['detection'].get('confidence', 0),
                    'danger_level': enriched_det.get('danger_level', 0),
                    'fire_type': last_fire_type
                }
            )
            print(f"🚨 ALERT SENT → ID {obj_id} | Type: {alert_type} | Fire type: {last_fire_type} | Risk: {best_risk:.1f}")

        # Save & send short clip
        if len(self.frame_buffer) > 5:
            record_short_clip(
                frames=list(self.frame_buffer),
                alert_service=self.alert_service,
                fps=self.clip_fps
            )

    # =========================
    def get_frame(self):
        if self.frame_buffer:
            return self.frame_buffer[-1]
        return None

    def get_detections(self):
        return self.detection_info

    def encode_frame(self, frame):
        """Encode frame with adaptive JPEG quality for bandwidth optimization"""
        # 🚀 Adaptive quality: if objects detected, use higher quality
        quality = 80 if self.detection_info.get("count", 0) > 0 else 65
        
        _, buffer = cv2.imencode(
            ".jpg", 
            frame, 
            [cv2.IMWRITE_JPEG_QUALITY, quality]
        )
        return buffer.tobytes()
