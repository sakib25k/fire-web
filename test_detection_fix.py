#!/usr/bin/env python3
"""
Test script to verify the detection results fix
"""
import os
import sys

# Add the current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.detector import FireDetector

print("=" * 70)
print("Testing Detection Results Fix")
print("=" * 70)

# Initialize detector with the same config as in app.py
detector = FireDetector(
    model_path='models/fire_smoke_train_t423_best.pt',
    conf=0.35,
    iou=0.40
)

print("\n✅ Detector loaded successfully")
print(f"   Model classes: {detector.names}")

# Try to test with an image if any exist
test_images = []
if os.path.exists('static/uploads'):
    test_images = [f for f in os.listdir('static/uploads') if f.lower().endswith(('.jpg', '.png', '.jpeg'))]

if test_images:
    print(f"\n📸 Found {len(test_images)} test image(s)")
    test_image = os.path.join('static/uploads', test_images[0])
    print(f"   Testing with: {test_image}")
    
    try:
        out_path, detections = detector.predict_image(test_image, save_dir='static/results')
        
        print(f"\n✅ Detection completed successfully!")
        print(f"   Output image: {out_path}")
        print(f"   Detections found: {len(detections)}")
        
        if detections:
            print(f"\n📊 Detection Details:")
            for i, det in enumerate(detections, 1):
                print(f"   Detection #{i}:")
                print(f"   ├─ Class: {det.get('class', 'Unknown')}")
                print(f"   ├─ Confidence: {det.get('confidence', 0):.4f}")
                print(f"   ├─ BBox: {det.get('bbox', 'Unknown')}")
                print(f"   └─ Area %: {det.get('bbox_area_ratio', 0):.4f}")
        else:
            print("\n⚠️  No detections found (this is expected if image doesn't contain fire/smoke)")
            
    except Exception as e:
        print(f"❌ Error during detection: {e}")
        import traceback
        traceback.print_exc()
else:
    print("\n⚠️  No test images found in static/uploads/")
    print("   Please upload an image through the web interface first")

print("\n" + "=" * 70)
print("Test completed!")
print("=" * 70)
