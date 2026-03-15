#!/usr/bin/env python3
"""
Test script to verify image detection email alerts are working
"""
import requests
import os
from pathlib import Path

# Flask API endpoint
API_URL = "http://127.0.0.1:5000/detect-image"

# Test image path - looking for fire images in common locations
test_images = [
    "static/uploads",  # if you have uploaded images
]

print("\n" + "="*60)
print("🔧 IMAGE DETECTION EMAIL ALERT TEST")
print("="*60)

# Try to find a test image
test_image_path = None
for search_dir in test_images:
    if os.path.exists(search_dir):
        images = list(Path(search_dir).glob("*.jpg"))
        images.extend(list(Path(search_dir).glob("*.png")))
        if images:
            test_image_path = str(images[0])
            break

if test_image_path:
    print(f"\n✅ Found test image: {test_image_path}")
    
    with open(test_image_path, 'rb') as f:
        files = {'file': f}
        print("\n📤 Uploading image to /detect-image endpoint...")
        
        try:
            response = requests.post(API_URL, files=files)
            if response.status_code == 200:
                print("✅ Image processed successfully!")
                print("\n📧 EMAIL ALERT SHOULD BE SENT TO: sakibahamed23k@gmail.com")
                print("   Check your email for detection details including:")
                print("   - Fire Type (Bad Fire/Good Fire/Smoke)")
                print("   - Confidence & Danger Level")
                print("   - Detection screenshot")
            else:
                print(f"❌ Error: {response.status_code}")
                print(response.text)
        except Exception as e:
            print(f"❌ Connection error: {e}")
            print(f"   Make sure Flask server is running at {API_URL}")
else:
    print("\n⚠️ No test images found in uploads folder")
    print("\nTo test:")
    print("1. Go to http://127.0.0.1:5000")
    print("2. Upload a fire/smoke image")
    print("3. Check email for alert!")
    print("\nor use curl:")
    print('   curl -X POST -F "file=@path/to/image.jpg" http://127.0.0.1:5000/detect-image')

print("\n" + "="*60)
print("📧 ALERT FEATURES:")
print("="*60)
print("""
✅ Detection Type: Bad Fire, Good Fire, Smoke
✅ Confidence: % value from model
✅ Danger Level: 0-100 scale
✅ Model Class: Detected class name
✅ Screenshot: Image with bounding box
✅ Timestamp: When detection occurred
✅ Color-coded email: Red for dangerous, Green for safe, Orange for smoke
""")
print("="*60 + "\n")
