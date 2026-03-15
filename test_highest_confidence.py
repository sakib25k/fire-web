#!/usr/bin/env python3
"""
Test: Verify only HIGHEST CONFIDENCE detection is kept
"""

import os
import sys
import json
import requests
import time

def test_highest_confidence_only():
    print("\n" + "="*70)
    print("🔬 TEST: HIGHEST CONFIDENCE DETECTION ONLY")
    print("="*70)
    
    flask_url = "http://127.0.0.1:5000"
    test_images = [
        "test_fire_campimg.jpg",
        "test_fire_image.jpg",
    ]
    
    # Check server
    try:
        response = requests.get(f"{flask_url}/", timeout=5)
        print(f"✓ Server running ✅")
    except:
        print(f"❌ Server not running at {flask_url}")
        return False
    
    print(f"\n📋 Behavior After Update:")
    print(f"   If 5 detections found → Keep only 1 (highest confidence)")
    print(f"   Remove: fire_type, fire_category")
    print(f"   Email: Based on strongest detection only\n")
    
    # Test with images
    for img_file in test_images:
        img_path = os.path.join(os.getcwd(), img_file)
        
        if not os.path.exists(img_path):
            continue
        
        print(f"{'─'*70}")
        print(f"📸 Testing: {img_file}")
        
        try:
            with open(img_path, 'rb') as f:
                files = {'file': (img_file, f, 'image/jpeg')}
                response = requests.post(
                    f"{flask_url}/detect-image", 
                    files=files, 
                    timeout=30
                )
            
            if response.status_code == 200:
                print(f"✓ Upload successful")
                
                # Try to extract detection JSON from HTML response
                if 'detection' in response.text.lower():
                    # Parse the HTML to find JSON data
                    start = response.text.find('[{')
                    end = response.text.find('}]')
                    
                    if start != -1 and end != -1:
                        json_str = response.text[start:end+2]
                        try:
                            detections = json.loads(json_str)
                            
                            print(f"\n✅ Detections Received:")
                            print(f"   Count: {len(detections)}")
                            
                            if len(detections) <= 1:
                                print(f"   ✓ Only 1 detection (highest confidence) ✅")
                            else:
                                print(f"   ⚠️  Multiple detections found: {len(detections)}")
                            
                            for i, det in enumerate(detections, 1):
                                print(f"\n   Detection #{i}:")
                                print(f"     Class: {det.get('class', 'N/A')}")
                                print(f"     Confidence: {det.get('confidence', 0):.4f} ({det.get('confidence', 0)*100:.1f}%)")
                                
                                # Check for removed fields
                                if 'fire_type' in det:
                                    print(f"     ⚠️  fire_type still present (should be removed)")
                                else:
                                    print(f"     ✓ fire_type removed")
                                
                                if 'fire_category' in det:
                                    print(f"     ⚠️  fire_category still present (should be removed)")
                                else:
                                    print(f"     ✓ fire_category removed")
                                
                                print(f"     Decision: {det.get('decision', {}).get('alert_type', 'N/A')}")
                        
                        except json.JSONDecodeError:
                            print(f"   Could not parse detection JSON")
                    else:
                        print(f"   No detection JSON found in response")
                
        except Exception as e:
            print(f"❌ Error: {e}")
        
        time.sleep(1)
    
    print(f"\n{'─'*70}")
    print(f"✅ TEST COMPLETE\n")
    print(f"📊 Expected Behavior:")
    print(f"   ✓ Only highest confidence detection shown")
    print(f"   ✓ fire_type field removed")
    print(f"   ✓ fire_category field removed")
    print(f"   ✓ Email sent based on strongest detection")
    print(f"   ✓ Decision field still present")

if __name__ == "__main__":
    test_highest_confidence_only()
