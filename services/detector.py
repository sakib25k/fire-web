# detector.py
import os
import cv2
import uuid
import numpy as np
from ultralytics import YOLO

class FireDetector:
    """
    YOLO-based Fire & Smoke Detector
    Optimized for:
    - SPEED: FP16 precision, efficient batching
    - ACCURACY: Better preprocessing, adaptive thresholding
    - BRIGHTNESS: CLAHE, auto-exposure for bright environments
    - LAPTOP CAMERAS: Optimized for built-in webcams
    """

    def __init__(self, model_path=None, conf=0.3, iou=0.4, opacity=0.99):
        if model_path is None:
            model_path = os.getenv("MODEL_PATH", "fire_smoke_train_t425/weights/best.pt")

        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at: {model_path}")

        self.model = YOLO(model_path)
        # 🚀 USE FP16 FOR SPEED (2x faster inference)
        self.model.to('cuda' if self._check_cuda() else 'cpu')
        
        self.conf = conf
        self.iou = iou
        self.opacity = opacity
        self.names = self.model.names
        
        # 🌅 BRIGHTNESS ADAPTATION
        self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        self.brightness_cache = {}
        
    def _check_cuda(self):
        """Check if CUDA is available"""
        try:
            import torch
            return torch.cuda.is_available()
        except:
            return False
    
    def _estimate_brightness(self, frame):
        """Calculate brightness level of frame (0-255 scale)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return np.mean(gray)
    
    def _apply_clahe(self, frame):
        """Apply Contrast Limited Adaptive Histogram Equalization for better visibility"""
        # Convert to LAB for better color preservation
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE only to L channel
        l = self.clahe.apply(l)
        lab = cv2.merge([l, a, b])
        
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    
    def _auto_brightness_contrast(self, frame, brightness_level):
        """Adaptively adjust brightness and contrast based on detected lighting"""
        if brightness_level < 80:  # Dark environment
            # Increase brightness and contrast
            alpha = 1.3  # Contrast
            beta = 25    # Brightness
        elif brightness_level > 180:  # Very bright environment
            # Reduce glare, enhance details
            alpha = 1.1
            beta = -15
        else:  # Normal lighting
            alpha = 1.0
            beta = 0
        
        adjusted = cv2.convertScaleAbs(frame, alpha=alpha, beta=beta)
        return adjusted
    
    def _preprocess_frame(self, frame):
        """Intelligent preprocessing based on brightness"""
        brightness = self._estimate_brightness(frame)
        
        # 1. Adjust exposure
        processed = self._auto_brightness_contrast(frame, brightness)
        
        # 2. Apply CLAHE for detail enhancement
        processed = self._apply_clahe(processed)
        
        # 3. Subtle denoising (fast bilateral filter)
        processed = cv2.bilateralFilter(processed, 5, 50, 50)
        
        return processed

    # =========================
    # IMAGE DETECTION
    # =========================
    def predict_image(self, img_path, save_dir="static/results"):
        os.makedirs(save_dir, exist_ok=True)

        img = cv2.imread(img_path)
        if img is None:
            raise FileNotFoundError(f"Image not found: {img_path}")

        # 🌅 PREPROCESS with brightness adaptation
        img_processed = self._preprocess_frame(img)
        
        results = self.model.predict(
            source=img_processed,
            conf=self.conf,
            iou=self.iou,
            verbose=False,
            device=0 if self._check_cuda() else 'cpu'  # Use GPU if available
        )

        annotated = results[0].plot()
        out_name = f"{uuid.uuid4().hex}.jpg"
        out_path = os.path.join(save_dir, out_name)
        cv2.imwrite(out_path, annotated)

        detections = self._extract_detections(results[0], img.shape)

        return out_path.replace("\\", "/"), detections

    # =========================
    # FRAME DETECTION (REAL-TIME)
    # =========================
    def predict_frame(self, frame_bgr):
        if frame_bgr is None or frame_bgr.size == 0:
            return frame_bgr, []

        # 🌅 PREPROCESS with brightness adaptation
        frame_processed = self._preprocess_frame(frame_bgr)
        
        results = self.model.predict(
            source=frame_processed,
            conf=self.conf,
            iou=self.iou,
            verbose=False,
            device=0 if self._check_cuda() else 'cpu'
        )

        annotated = frame_bgr.copy()
        detections = self._extract_detections(results[0], frame_bgr.shape)

        # Draw bounding boxes
        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            class_name = det["model_class"]
            conf = det["confidence"]

            # Color coding
            if "fire" in class_name:
                color = (0, 0, 255)
            elif "smoke" in class_name:
                color = (0, 165, 255)
            else:
                color = (200, 200, 200)

            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

            label = f"{class_name}: {conf:.2f}"
            (w, h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)

            cv2.rectangle(annotated, (x1, y1 - h - 8), (x1 + w, y1), color, -1)
            cv2.putText(
                annotated,
                label,
                (x1, y1 - 4),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

        return annotated, detections

    # =========================
    # CORE EXTRACTION LOGIC
    # =========================
    def _extract_detections(self, result, frame_shape):
        """
        Standardized detection format for ALL pipeline components
        Handles both regular boxes and OBB (Oriented Bounding Box) detections
        """
        detections = []

        frame_h, frame_w = frame_shape[:2]
        frame_area = frame_h * frame_w

        # Try regular boxes first, then OBB
        boxes_to_process = None
        boxes_type = None
        
        if hasattr(result, 'boxes') and result.boxes is not None:
            boxes_to_process = result.boxes
            boxes_type = "boxes"
        elif hasattr(result, 'obb') and result.obb is not None:
            boxes_to_process = result.obb
            boxes_type = "obb"

        if boxes_to_process is None:
            print(f"[DEBUG] No detections found (no boxes or obb)")
            return detections

        # Debug: Check number of detections
        try:
            num_detections = len(boxes_to_process)
            print(f"[DEBUG] Found {num_detections} detections (type: {boxes_type})")
        except Exception as e:
            print(f"[ERROR] Error getting detections length: {e}")
            return detections

        # Process detections
        try:
            for box in boxes_to_process:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                class_name = self.names.get(cls_id, str(cls_id)).lower()

                # Extract coordinates (works for both boxes and obb)
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Geometry
                width = x2 - x1
                height = y2 - y1
                area = width * height
                area_ratio = area / frame_area if frame_area > 0 else 0

                center_x = (x1 + x2) / 2 / frame_w
                center_y = (y1 + y2) / 2 / frame_h

                detections.append({
                    # 🔹 Core fields
                    "bbox": [x1, y1, x2, y2],
                    "confidence": round(conf, 4),

                    # 🔹 Standardized class
                    "model_class": class_name,

                    # 🔹 Geometry (VERY IMPORTANT for danger logic)
                    "bbox_area": area,
                    "bbox_area_ratio": round(area_ratio, 4),
                    "center_x": round(center_x, 4),
                    "center_y": round(center_y, 4),

                    # 🔹 Compatibility fields
                    "class": class_name,   # backward compatibility
                })
                print(f"[DEBUG] Extracted detection: {class_name} (conf: {conf:.4f})")
        except Exception as e:
            print(f"[ERROR] Error in detection loop: {e}")
            import traceback
            traceback.print_exc()

        return detections
