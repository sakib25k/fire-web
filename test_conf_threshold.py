#!/usr/bin/env python3
"""Test with different confidence thresholds"""

import cv2
import os
from ultralytics import YOLO

model = YOLO('models/fire_smoke_train_t423_best.pt')

uploads_dir = "static/uploads"
images = [f for f in os.listdir(uploads_dir) if f.lower().endswith(('.jpg', '.png', '.jpeg'))]

if images:
    img_path = os.path.join(uploads_dir, images[0])
    img = cv2.imread(img_path)
    
    print(f"Testing: {img_path}")
    print("=" * 70)
    
    # Test different confidence thresholds
    for conf in [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50]:
        results = model.predict(
            source=img,
            conf=conf,
            iou=0.40,
            verbose=False
        )
        
        num_detections = len(results[0].boxes) if results[0].boxes is not None else 0
        print(f"conf={conf:.2f}: {num_detections} detections")
        
        if results[0].boxes is not None:
            for box in results[0].boxes:
                cls_id = int(box.cls[0])
                conf_val = float(box.conf[0])
                class_name = model.names.get(cls_id, str(cls_id))
                print(f"           - {class_name}: {conf_val:.4f}")
