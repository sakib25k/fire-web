# detector.py
import os
import cv2
import uuid
from ultralytics import YOLO

class FireDetector:
    """
    YOLO-based Fire & Smoke Detector
    Optimized for:
    - Tracking
    - Feature extraction
    - Decision engine
    """

    def __init__(self, model_path=None, conf=0.3, iou=0.4, opacity=0.99):
        if model_path is None:
            model_path = os.getenv("MODEL_PATH", "models/fire_smoke_train_t423_best.pt")

        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at: {model_path}")

        self.model = YOLO(model_path)
        self.conf = conf
        self.iou = iou
        self.opacity = opacity
        self.names = self.model.names

    # =========================
    # IMAGE DETECTION
    # =========================
    def predict_image(self, img_path, save_dir="static/results"):
        os.makedirs(save_dir, exist_ok=True)

        img = cv2.imread(img_path)
        if img is None:
            raise FileNotFoundError(f"Image not found: {img_path}")

        results = self.model.predict(
            source=img,
            conf=self.conf,
            iou=self.iou,
            verbose=False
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

        results = self.model.predict(
            source=frame_bgr,
            conf=self.conf,
            iou=self.iou,
            verbose=False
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
        """
        detections = []

        frame_h, frame_w = frame_shape[:2]
        frame_area = frame_h * frame_w

        # Handle case where result.boxes is None or doesn't exist
        if not hasattr(result, 'boxes') or result.boxes is None:
            return detections

        # Debug: Check number of boxes
        try:
            num_boxes = len(result.boxes)
        except Exception as e:
            print(f"[ERROR] Error getting boxes length: {e}")
            return detections

        # Try to iterate through boxes
        try:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                class_name = self.names.get(cls_id, str(cls_id)).lower()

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
        except Exception as e:
            print(f"[ERROR] Error in detection loop: {e}")
            import traceback
            traceback.print_exc()

        return detections
