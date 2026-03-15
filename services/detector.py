import os
import uuid
import cv2
from ultralytics import YOLO
from services.decision_engine import DecisionEngine

class FireDetector:
    def __init__(self, model_path=None, conf=0.03, iou=0.40, opacity=0.99, labels=True):
        # Default model (can be overridden via MODEL_PATH env var)
        if model_path is None:
            model_path = os.getenv("MODEL_PATH", "models/infernoguard_best.pt")
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at: {model_path}")
        self.model = YOLO(model_path)
        self.conf = conf  # Confidence threshold (3%)
        self.iou = iou    # Overlap/IOU threshold (40%)
        self.opacity = opacity  # Opacity for annotations (99%)
        self.labels = labels  # Display labels
        self.names = self.model.names  # class names
        
        # Initialize decision engine
        self.decision_engine = DecisionEngine()
        
        # Fire classification keywords (backup)
        self.bad_fire_keywords = ['fire', 'smoke', 'flame', 'blaze', 'danger', 'dangerous', 'bad']
        self.good_fire_keywords = ['campfire', 'safe', 'controlled', 'good', 'normal']

    def make_decision(self, model_class, model_confidence):
        """
        Make alert decision using the decision engine
        
        Returns: decision dict with should_alert, alert_type, risk_score, etc.
        """
        return self.decision_engine.decide(model_class, model_confidence)
    
    def get_alert_priority(self, decision):
        """
        Get alert priority from decision
        """
        return self.decision_engine.get_alert_priority(decision)

    def classify_fire(self, class_name):
        """
        Classify detected fire as good or bad (legacy keyword-based)
        Returns: 'bad_fire', 'good_fire', or 'unknown'
        """
        class_lower = class_name.lower()
        
        for keyword in self.bad_fire_keywords:
            if keyword in class_lower:
                return 'bad_fire'
        
        for keyword in self.good_fire_keywords:
            if keyword in class_lower:
                return 'good_fire'
        
        # Default to bad fire if uncertain
        return 'bad_fire'

    def predict_image(self, img_path, save_dir="static/results"):
        os.makedirs(save_dir, exist_ok=True)

        results = self.model.predict(
            source=img_path, 
            conf=self.conf, 
            iou=self.iou,
            verbose=False
        )
        
        # Get image dimensions for fuzzy calculations
        img = cv2.imread(img_path)
        frame_height, frame_width = img.shape[:2]
        
        # Plot with labels
        annotated = results[0].plot()  # BGR numpy image

        out_name = f"{uuid.uuid4().hex}.jpg"
        out_path = os.path.join(save_dir, out_name)
        cv2.imwrite(out_path, annotated)

        detections = []
        for box in results[0].boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            class_name = self.names.get(cls_id, str(cls_id))
            
            # Get bounding box coordinates
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            
            # Get decision from decision engine (model-based only)
            decision = self.make_decision(class_name, conf)
            fire_type = decision['fire_category']
            
            detection_info = {
                "class": class_name,
                "model_class": class_name,
                "fire_type": fire_type,
                "confidence": round(conf, 4),
                "decision": decision  # Add decision info
            }
            
            detections.append(detection_info)

        return out_path.replace("\\", "/"), detections

    def predict_frame(self, frame_bgr):
        """
        frame_bgr: OpenCV frame (BGR)
        returns: annotated_frame_bgr, detections(list)
        """
        try:
            # Convert BGR to RGB for YOLO
            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            
            results = self.model.predict(
                source=frame_rgb, 
                conf=self.conf, 
                iou=self.iou,
                verbose=False
            )
            
            # Get frame dimensions
            frame_height, frame_width = frame_bgr.shape[:2]
            
            # Create annotated frame with bounding boxes
            annotated = frame_bgr.copy()
            
            detections = []
            for box in results[0].boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                class_name = self.names.get(cls_id, str(cls_id))
                
                # Get bounding box coordinates
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                
                # Use fuzzy classification if enabled
                if self.use_fuzzy:
                    fuzzy_result = self.classify_fire_fuzzy(conf, x1, y1, x2, y2, frame_width, frame_height, class_name)
                    fire_type = fuzzy_result['fire_type']
                    danger_level = fuzzy_result['danger_level']
                    
                    # Get decision from decision engine
                    decision = self.make_decision(class_name, conf, fuzzy_result)
                    
                    detection_info = {
                        "class": class_name,
                        "model_class": class_name,
                        "fire_type": fire_type,
                        "confidence": round(conf, 4),
                        "danger_level": danger_level,
                        "fuzzy_inputs": fuzzy_result['inputs'],
                        "decision": decision  # Add decision info
                    }
                else:
                    fire_type = self.classify_fire(class_name)
                    detection_info = {
                        "class": class_name,
                        "model_class": class_name,
                        "fire_type": fire_type,
                        "confidence": round(conf, 4)
                    }
                
                # Draw bounding box color based on class and fire type
                if 'smoke' in class_name.lower():
                    box_color = (255, 0, 0)  # Blue for smoke
                elif 'fire' in class_name.lower():
                    if fire_type == 'bad_fire':
                        box_color = (0, 0, 255)  # Red for bad fire
                    else:
                        box_color = (0, 255, 0)  # Green for good fire
                else:
                    box_color = (0, 255, 255)  # Yellow for others
                
                cv2.rectangle(annotated, (x1, y1), (x2, y2), box_color, 3)
                
                # Add label with confidence and danger level
                if self.use_fuzzy:
                    label = f"{fire_type}: {conf:.2f} (D:{danger_level:.0f})"
                else:
                    label = f"{class_name}: {conf:.2f}"
                
                label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                cv2.rectangle(annotated, (x1, y1 - label_size[1] - 10), 
                            (x1 + label_size[0], y1), box_color, -1)
                cv2.putText(annotated, label, (x1, y1 - 5), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                detections.append(detection_info)

            return annotated, detections
        except Exception as e:
            print(f"Error in predict_frame: {e}")
            return frame_bgr, []
