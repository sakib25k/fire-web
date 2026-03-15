#!/usr/bin/env python3
"""
Email Trigger Control Test
Demonstrates how to use the email trigger API
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000"

def test_email_trigger_api():
    """Test email trigger API endpoints"""
    
    print("\n" + "="*80)
    print("🧪 EMAIL TRIGGER API TEST")
    print("="*80)
    
    # Test 1: Get trigger status
    print("\n1️⃣  Getting current email trigger status...")
    try:
        response = requests.get(f"{BASE_URL}/api/email-trigger-status")
        data = response.json()
        print(f"   ✅ Status: {data['trigger_mode']}")
        print(f"   ⏱️  Cooldown: {data['cooldown_seconds']}s")
        print(f"   ⏳ Time since last email: {data['time_since_last_email']:.1f}s")
        print(f"   ⏳ Remaining cooldown: {data['remaining_cooldown']:.1f}s")
        print(f"   📧 Can send now: {data['can_send_now']}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 2: Get available modes
    print("\n2️⃣  Getting available trigger modes...")
    try:
        response = requests.get(f"{BASE_URL}/api/email-trigger-modes")
        data = response.json()
        print(f"   Current mode: {data['current_mode']}")
        print("   Available modes:")
        for mode, description in data['available_modes'].items():
            print(f"      - {mode}: {description}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: Change trigger mode
    print("\n3️⃣  Changing email trigger mode to COOLDOWN_300...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/email-trigger-set",
            json={'mode': 'COOLDOWN_300'}
        )
        data = response.json()
        if data['success']:
            print(f"   ✅ Mode changed to: {data['new_mode']}")
            print(f"   ⏱️  New cooldown: {data['cooldown_seconds']}s")
            print(f"   ℹ️  Note: {data['note']}")
        else:
            print(f"   ❌ Error: {data['error']}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 4: Change back to COOLDOWN_60
    print("\n4️⃣  Changing email trigger mode back to COOLDOWN_60...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/email-trigger-set",
            json={'mode': 'COOLDOWN_60'}
        )
        data = response.json()
        if data['success']:
            print(f"   ✅ Mode changed to: {data['new_mode']}")
            print(f"   ⏱️  New cooldown: {data['cooldown_seconds']}s")
        else:
            print(f"   ❌ Error: {data['error']}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 5: Check final status
    print("\n5️⃣  Final status check...")
    try:
        response = requests.get(f"{BASE_URL}/api/email-trigger-status")
        data = response.json()
        print(f"   ✅ Current mode: {data['trigger_mode']}")
        print(f"   ⏱️  Cooldown: {data['cooldown_seconds']}s")
        print(f"    📧 Can send now: {data['can_send_now']}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "="*80)
    print("✅ EMAIL TRIGGER API TEST COMPLETE")
    print("="*80 + "\n")

if __name__ == "__main__":
    print("\n⚠️  Make sure the Flask app is running:")
    print("   python3 app.py")
    print("\nStarting tests in 3 seconds...")
    time.sleep(3)
    
    test_email_trigger_api()
