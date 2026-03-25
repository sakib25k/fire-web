#!/usr/bin/env python3
"""Debug script to test detector behavior"""

import cv2
import os
from services.detector import FireDetector

# Initialize detector
detector = FireDetector(
    model_path='models/fire_smoke_train_t423_best.pt',
    conf=0.35,
    iou=0.40
)

# Get first image from uploads
uploads_dir = "static/uploads"
images = [f for f in os.listdir(uploads_dir) if f.lower().endswith(('.jpg', '.png', '.jpeg'))]

if images:
    img_path = os.path.join(uploads_dir, images[0])
    print(f"Testing with: {img_path}")
    
    # Load image
    img = cv2.imread(img_path)
    print(f"Image shape: {img.shape}")
    print(f"Image loaded: {img is not None}")
    
    # Run prediction
    print("\nRunning YOLO prediction...")
    results = detector.model.predict(
        source=img,
        conf=detector.conf,
        iou=detector.iou,
        verbose=False
    )
    
    result = results[0]
    
    print(f"\nResult object type: {type(result)}")
    print(f"Has 'boxes' attribute: {hasattr(result, 'boxes')}")
    print(f"result.boxes type: {type(result.boxes)}")
    print(f"result.boxes is None: {result.boxes is None}")
    
    if result.boxes is not None:
        try:
            num_boxes = len(result.boxes)
            print(f"Number of boxes: {num_boxes}")
            
            if num_boxes > 0:
                for i, box in enumerate(result.boxes):
                    print(f"\n  Box {i}:")
                    print(f"    cls: {box.cls}")
                    print(f"    conf: {box.conf}")
                    print(f"    xyxy: {box.xyxy}")
        except Exception as e:
            print(f"Error accessing boxes: {e}")
    
    # Now test _extract_detections
    print("\n" + "="*70)
    print("Testing _extract_detections()...")
    detections = detector._extract_detections(result, img.shape)
    
    print(f"Detections returned: {len(detections)}")
    for i, det in enumerate(detections):
        print(f"  Detection {i}: {det.get('class')} @ {det.get('confidence')}")
    
    # Also test predict_image
    print("\n" + "="*70)
    print("Testing predict_image()...")
    out_path, detections = detector.predict_image(img_path, save_dir='static/results')
    print(f"Output path: {out_path}")
    print(f"Detections from predict_image: {len(detections)}")
    for det in detections:
        print(f"  {det.get('class')} @ {det.get('confidence')}")
else:
    print("No images found in uploads directory")
