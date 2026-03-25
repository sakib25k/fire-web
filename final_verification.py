#!/usr/bin/env python3
"""
Final verification test for the detection results fix
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.detector import FireDetector

print("=" * 70)
print("FINAL VERIFICATION: Detection Results Fix")
print("=" * 70)

# Mock YOLO detection box
class MockBox:
    def __init__(self, cls_id, conf, bbox):
        self.cls = [cls_id]
        self.conf = [conf]
        self.xyxy = np.array([bbox])

class MockResult:
    def __init__(self, boxes_list):
        self.boxes = boxes_list if boxes_list else None
        self.names = {0: 'smoke', 1: 'fire'}

detector = FireDetector(
    model_path='models/fire_smoke_train_t423_best.pt',
    conf=0.35
)

# Simulate the exact scenario from the screenshot
mock_boxes = [
    MockBox(1, 0.84, [688, 143, 844, 293]),  # fire at 0.84 confidence
]
mock_result = MockResult(mock_boxes)
frame_shape = (960, 1280, 3)

print("\n📸 Test Case: Fire detection at 0.84 confidence (from screenshot)")
print("-" * 70)

detections = detector._extract_detections(mock_result, frame_shape)

print(f"\n✅ RESULT: {len(detections)} detection(s) extracted")

if len(detections) == 1:
    det = detections[0]
    print(f"\n   Detection Details:")
    print(f"   ├─ Class: {det['class']}")
    print(f"   ├─ Model Class: {det['model_class']}")
    print(f"   ├─ Confidence: {det['confidence']:.4f}")
    print(f"   ├─ BBox: {det['bbox']}")
    print(f"   ├─ Area Ratio: {det['bbox_area_ratio']:.6f}")
    print(f"   └─ Center: ({det['center_x']:.4f}, {det['center_y']:.4f})")
    
    print("\n✅ FIX VERIFIED: Detection is properly extracted!")
    print("   The annotated image with 'fire 0.84' will now display correctly")
    print("   in the Detection Results section instead of 'No detections found'")
    exit_code = 0
else:
    print("\n❌ VERIFICATION FAILED: Expected 1 detection, got", len(detections))
    exit_code = 1

print("\n" + "=" * 70)
sys.exit(exit_code)
