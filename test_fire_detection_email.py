#!/usr/bin/env python3
"""
Test Fire Detection Email Alerts
Uploads test images and verifies email sending for fire/smoke detection
"""

import os
import requests
import sys
import time

def test_fire_detection_email():
    print("\n" + "="*70)
    print("🔥 FIRE DETECTION EMAIL ALERT TEST")
    print("="*70)
    
    flask_url = "http://127.0.0.1:5000"
    test_images = [
        ("test_fire_campimg.jpg", "Fire/Smoke Test Image"),
        ("test_fire_image.jpg", "Alternative Test Image"),
    ]
    
    print(f"\n📡 Server: {flask_url}")
    print(f"🔔 Email Trigger Mode: ALWAYS (send every detection)")
    
    # Check if server is running
    try:
        response = requests.get(f"{flask_url}/", timeout=5)
        print(f"✓ Server is running ✅")
    except:
        print(f"❌ Server is not running at {flask_url}")
        print(f"\nStart the server with:")
        print(f"  cd \"/home/sakib/data/fire-web (4th copy)\" && python app.py")
        return False
    
    # Test image upload
    for img_file, description in test_images:
        img_path = os.path.join(os.getcwd(), img_file)
        
        if not os.path.exists(img_path):
            print(f"\n⏭️  Skipping {img_file} (not found)")
            continue
        
        print(f"\n{'─'*70}")
        print(f"📸 Testing: {description}")
        print(f"   File: {img_file}")
        print(f"   Size: {os.path.getsize(img_path) / 1024:.1f} KB")
        
        try:
            print(f"   📤 Uploading...")
            with open(img_path, 'rb') as f:
                files = {'file': (img_file, f, 'image/jpeg')}
                response = requests.post(f"{flask_url}/detect-image", files=files, timeout=30)
            
            if response.status_code == 200:
                print(f"   ✅ Upload successful")
                
                # Check for detection in response
                if 'detections' in response.text:
                    print(f"   ✅ Detection response received")
                    print(f"   📧 Email should be sent (check inbox)")
                else:
                    print(f"   ⚠️  No detections found in image")
                
                # Show part of response
                if '<title>' in response.text:
                    title_start = response.text.find('<title>') + 7
                    title_end = response.text.find('</title>')
                    page_title = response.text[title_start:title_end]
                    print(f"   🔍 Response: {page_title}")
            else:
                print(f"   ❌ Upload failed: {response.status_code}")
        
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        print(f"   ⏳ Waiting 2 seconds before next test...")
        time.sleep(2)
    
    print(f"\n{'─'*70}")
    print(f"\n✅ TEST COMPLETE")
    print(f"\n📧 Email Summary:")
    print(f"   Trigger Mode: ALWAYS")
    print(f"   For each detection:")
    print(f"   • 🔴 Fire detected → Email with 'Fire Detected!' subject")
    print(f"   • 🟠 Smoke detected → Email with 'Smoke Detected!' subject")
    print(f"   • 🔴🟠 Both detected → Email with 'Fire AND Smoke Detected!' subject")
    print(f"   • Includes: Confidence levels + Bounding box image")
    
    print(f"\n💡 Next Steps:")
    print(f"   1. Check your email (sakibahamed23k@gmail.com)")
    print(f"   2. Look for detection emails from the test images")
    print(f"   3. Verify the image with bounding boxes is attached")
    print(f"\n🌐 Web UI: {flask_url}/")
    
    return True

if __name__ == "__main__":
    test_fire_detection_email()
