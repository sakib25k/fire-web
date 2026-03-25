#!/usr/bin/env python3
"""Test with alternative model file"""

import cv2
from ultralytics import YOLO

# Try different model files
models_to_test = [
    "models_backup/fire_and_smoke_model.pt",
    "models_backup/best.pt",
    "models/fire_smoke_train_t423_best.pt"
]

img_path = "static/uploads/0705e4c0f3c74fe38b6a9bce5b178a3e.jpg"
img = cv2.imread(img_path)

print(f"Testing with image: {img_path}")
print("=" * 70)

for model_path in models_to_test:
    print(f"\nTesting model: {model_path}")
    try:
        model = YOLO(model_path)
        
        # Test with conf=0.25
        results = model.predict(
            source=img,
            conf=0.25,
            iou=0.40,
            verbose=False
        )
        
        num_detections = len(results[0].boxes) if results[0].boxes is not None else 0
        print(f"  Detections at conf=0.25: {num_detections}")
        
        if results[0].boxes is not None and len(results[0].boxes) > 0:
            for box in results[0].boxes:
                cls_id = int(box.cls[0])
                conf_val = float(box.conf[0])
                class_name = model.names.get(cls_id, str(cls_id))
                print(f"    - {class_name}: {conf_val:.4f}")
    except Exception as e:
        print(f"  Error: {e}")
