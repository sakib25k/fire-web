#!/usr/bin/env python3
"""
Debug script to understand YOLO result structure
"""
import os
import sys
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ultralytics import YOLO

print("=" * 70)
print("Debugging YOLO Result Structure")
print("=" * 70)

# Load model
model = YOLO('models/fire_smoke_train_t423_best.pt')
print(f"✅ Model loaded")
print(f"   Classes: {model.names}")

# Get a test image
test_image = 'static/uploads/460d1440232d413498f808c8e68105a1.jpg'
if os.path.exists(test_image):
    print(f"\n📸 Using image: {test_image}")
    
    # Run prediction
    results = model.predict(source=test_image, conf=0.35, iou=0.40, verbose=False)
    
    result = results[0]
    print(f"\n🔍 Result object analysis:")
    print(f"   Type: {type(result)}")
    print(f"   Dir: {[attr for attr in dir(result) if not attr.startswith('_')]}")
    
    # Check various attributes
    print(f"\n📊 Checking attributes:")
    print(f"   result.boxes: {type(result.boxes)} = {result.boxes}")
    
    if hasattr(result, 'boxes') and result.boxes is not None:
        print(f"   result.boxes length: {len(result.boxes)}")
        if len(result.boxes) > 0:
            print(f"   First box: {result.boxes[0]}")
    
    # Check for predictions attribute
    if hasattr(result, 'predictions'):
        print(f"   result.predictions: {type(result.predictions)}")
    
    # Check for probs
    if hasattr(result, 'probs'):
        print(f"   result.probs: {type(result.probs)}")
    
    # Check raw predictions
    if hasattr(result, 'pred'):
        print(f"   result.pred: {type(result.pred)}")
    
    # Try to access boxes data directly
    if hasattr(result, 'boxes'):
        if result.boxes is not None:
            if hasattr(result.boxes, 'data'):
                print(f"   result.boxes.data: {result.boxes.data}")
            if hasattr(result.boxes, 'cls'):
                print(f"   result.boxes.cls: {result.boxes.cls}")
    
    # Plot and analyze
    print(f"\n📐 Checking plot output:")
    annotated = result.plot()
    print(f"   Annotated shape: {annotated.shape if annotated is not None else 'None'}")
    
else:
    print(f"❌ Image not found: {test_image}")

print("\n" + "=" * 70)
