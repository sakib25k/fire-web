#!/usr/bin/env python3
"""Verify the fix works"""

from services.detector import FireDetector
import cv2

# Initialize detector with the NEW model path
detector = FireDetector(
    model_path='models_backup/fire_and_smoke_model.pt',
    conf=0.25,
    iou=0.40
)

img_path = "static/uploads/0705e4c0f3c74fe38b6a9bce5b178a3e.jpg"

print(f"Testing detection with fixed model...")
print(f"Image: {img_path}")
print("=" * 70)

try:
    out_path, detections = detector.predict_image(img_path, save_dir='static/results')
    
    print(f"✅ Detection successful!")
    print(f"Output image: {out_path}")
    print(f"Detections found: {len(detections)}")
    print()
    
    if detections:
        print("Detection Details:")
        for i, det in enumerate(detections, 1):
            print(f"  {i}. {det.get('class')} - Confidence: {det.get('confidence'):.4f}")
            print(f"     BBox Area Ratio: {det.get('bbox_area_ratio'):.4f}")
    else:
        print("⚠️  No detections returned")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
