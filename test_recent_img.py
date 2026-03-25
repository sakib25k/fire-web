#!/usr/bin/env python3
"""Test with the most recent image"""

import cv2
from ultralytics import YOLO

model = YOLO('models/fire_smoke_train_t423_best.pt')

# Test with the most recently uploaded image
img_path = "static/uploads/0705e4c0f3c74fe38b6a9bce5b178a3e.jpg"
img = cv2.imread(img_path)

print(f"Testing: {img_path}")
print(f"Image loaded: {img is not None}")
if img is not None:
    print(f"Image shape: {img.shape}")

# Test different confidence thresholds
print("\n" + "=" * 70)
for conf in [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50]:
    results = model.predict(
        source=img,
        conf=conf,
        iou=0.40,
        verbose=False
    )
    
    num_detections = len(results[0].boxes) if results[0].boxes is not None else 0
    print(f"conf={conf:.2f}: {num_detections} detections", end="")
    
    if results[0].boxes is not None and len(results[0].boxes) > 0:
        for box in results[0].boxes:
            cls_id = int(box.cls[0])
            conf_val = float(box.conf[0])
            class_name = model.names.get(cls_id, str(cls_id))
            print(f" [{class_name}: {conf_val:.4f}]", end="")
    print()
