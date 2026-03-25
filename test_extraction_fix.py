#!/usr/bin/env python3
"""
Test to verify the indentation fix works with a controlled scenario
"""
import os
import sys
import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.detector import FireDetector

print("=" * 70)
print("Testing Detection Extraction Fix with Synthetic Detections")
print("=" * 70)

# Test 1: Direct test of _extract_detections
print("\n✅ Test 1: Unit test of _extract_detections()")
print("-" * 70)

class MockBox:
    def __init__(self, cls_id, conf, bbox):
        self.cls = [cls_id]
        self.conf = [conf]
        self.xyxy = np.array([bbox])

class MockResult:
    def __init__(self, boxes_list):
        self.boxes = boxes_list if boxes_list else None
        self.names = {0: 'smoke', 1: 'fire'}

# Create detector
detector = FireDetector(
    model_path='models/fire_smoke_train_t423_best.pt',
    conf=0.35
)

# Test with mock detections
mock_boxes = [
    MockBox(1, 0.84, [100, 100, 200, 200]),  # fire at 0.84 confidence
    MockBox(0, 0.72, [300, 300, 400, 400]),  # smoke at 0.72 confidence
]
mock_result = MockResult(mock_boxes)
frame_shape = (480, 640, 3)

print(f"Testing with {len(mock_boxes)} mock detections...")
detections = detector._extract_detections(mock_result, frame_shape)

print(f"\n✅ Result: {len(detections)} detections extracted")
if detections:
    for i, det in enumerate(detections, 1):
        print(f"\n   Detection {i}:")
        print(f"   ├─ Class: {det.get('class', 'Unknown')}")
        print(f"   ├─ Model Class: {det.get('model_class', 'Unknown')}")
        print(f"   ├─ Confidence: {det.get('confidence', 0):.4f}")
        print(f"   ├─ BBox: {det.get('bbox', 'Unknown')}")
        print(f"   └─ Area Ratio: {det.get('bbox_area_ratio', 0):.6f}")
else:
    print("   ❌ No detections were extracted! (This indicates the fix didn't work)")

# Test with empty boxes
print("\n" + "=" * 70)
print("✅ Test 2: Testing with empty/None boxes")
print("-" * 70)

empty_result = MockResult([])
detections_empty = detector._extract_detections(empty_result, frame_shape)
print(f"Empty boxes -> {len(detections_empty)} detections extracted (expected 0)")

none_result = MockResult(None)
detections_none = detector._extract_detections(none_result, frame_shape)
print(f"None boxes -> {len(detections_none)} detections extracted (expected 0)")

print("\n" + "=" * 70)
if len(detections) == 2 and len(detections_empty) == 0 and len(detections_none) == 0:
    print("✅ ALL TESTS PASSED - The fix is working correctly!")
    print("   The detection extraction is now properly handling all boxes.")
else:
    print("❌ TESTS FAILED - There may still be an issue")
print("=" * 70)
