#!/usr/bin/env python3
"""
Test the complete alert decision logic system
Tests all email scenarios with different detection types
"""

import sys
import os
import json
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from services.alert_decision_logic import AlertDecisionLogic, get_email_title_and_message

def test_alert_decision_logic():
    """Test all alert decision scenarios"""
    
    logic = AlertDecisionLogic()
    
    print("\n" + "="*70)
    print("🧪 TESTING ALERT DECISION LOGIC SYSTEM")
    print("="*70)
    
    # Test Case 1: Model predicts bad_fire with low confidence (should still alert)
    print("\n📋 TEST 1: bad_fire @ 15% confidence")
    print("-" * 70)
    detection1 = {
        'model_class': 'bad_fire',
        'confidence': 0.15,
        'danger_level': 25,
        'area': 0.02,
        'concentration': 0.3,
        'smoke_detected': False
    }
    decision1 = logic.decide_whether_to_alert(detection1)
    print(f"   Alert Type: {decision1['alert_type']}")
    print(f"   Should Alert: {decision1['should_alert']}")
    print(f"   Risk Score: {decision1['risk_score']:.0f}/100")
    print(f"   Reason: {decision1['reason']}")
    
    email1 = get_email_title_and_message(decision1)
    print(f"   Email Title: {email1['title']}")
    print(f"   Email Urgency: {email1['urgency']}")
    assert decision1['should_alert'] == True, "FAIL: bad_fire should ALWAYS alert!"
    assert decision1['alert_type'] == 'model_bad_fire', "FAIL: Alert type wrong"
    print("   ✅ PASS")
    
    # Test Case 2: Model predicts good_fire with small area (should NOT alert)
    print("\n📋 TEST 2: good_fire @ 85% confidence, small area (2%)")
    print("-" * 70)
    detection2 = {
        'model_class': 'good_fire',
        'confidence': 0.85,
        'danger_level': 30,
        'area': 0.02,  # Very small
        'concentration': 0.4,
        'smoke_detected': False
    }
    decision2 = logic.decide_whether_to_alert(detection2)
    print(f"   Alert Type: {decision2['alert_type']}")
    print(f"   Should Alert: {decision2['should_alert']}")
    print(f"   Risk Score: {decision2['risk_score']:.0f}/100")
    print(f"   Reason: {decision2['reason']}")
    
    email2 = get_email_title_and_message(decision2)
    print(f"   Email Title: {email2['title']}")
    print(f"   Email Urgency: {email2['urgency']}")
    assert decision2['should_alert'] == False, "FAIL: Small good_fire should NOT alert!"
    assert decision2['alert_type'] == 'no_alert', "FAIL: Alert type wrong"
    print("   ✅ PASS")
    
    # Test Case 3: Model predicts good_fire with large area (should alert)
    print("\n📋 TEST 3: good_fire @ 90% confidence, LARGE area (70%)")
    print("-" * 70)
    detection3 = {
        'model_class': 'good_fire',
        'confidence': 0.90,
        'danger_level': 80,
        'area': 0.70,  # LARGE!
        'concentration': 0.85,
        'smoke_detected': False
    }
    decision3 = logic.decide_whether_to_alert(detection3)
    print(f"   Alert Type: {decision3['alert_type']}")
    print(f"   Should Alert: {decision3['should_alert']}")
    print(f"   Risk Score: {decision3['risk_score']:.0f}/100")
    print(f"   Reason: {decision3['reason']}")
    
    email3 = get_email_title_and_message(decision3)
    print(f"   Email Title: {email3['title']}")
    print(f"   Email Urgency: {email3['urgency']}")
    assert decision3['should_alert'] == True, "FAIL: Large good_fire SHOULD alert!"
    assert decision3['alert_type'] == 'area_warning', "FAIL: Alert type should be area_warning"
    assert email3['urgency'] == 'WARNING', "FAIL: Urgency should be WARNING"
    print("   ✅ PASS")
    
    # Test Case 4: Smoke detected (should alert)
    print("\n📋 TEST 4: smoke detected")
    print("-" * 70)
    detection4 = {
        'model_class': 'smoke',
        'confidence': 0.60,
        'danger_level': 45,
        'area': 0.30,
        'concentration': 0.5,
        'smoke_detected': True
    }
    decision4 = logic.decide_whether_to_alert(detection4)
    print(f"   Alert Type: {decision4['alert_type']}")
    print(f"   Should Alert: {decision4['should_alert']}")
    print(f"   Risk Score: {decision4['risk_score']:.0f}/100")
    print(f"   Reason: {decision4['reason']}")
    
    email4 = get_email_title_and_message(decision4)
    print(f"   Email Title: {email4['title']}")
    print(f"   Email Urgency: {email4['urgency']}")
    assert decision4['should_alert'] == True, "FAIL: Smoke should alert!"
    assert decision4['alert_type'] == 'smoke_detected', "FAIL: Alert type wrong"
    assert email4['urgency'] in ['CRITICAL', 'WARNING'], "FAIL: Urgency should be CRITICAL or WARNING"
    print("   ✅ PASS")
    
    # Test Case 5: High concentration with good_fire
    print("\n📋 TEST 5: good_fire @ 75% confidence, HIGH concentration (95%)")
    print("-" * 70)
    detection5 = {
        'model_class': 'good_fire',
        'confidence': 0.75,
        'danger_level': 70,
        'area': 0.25,  # Moderate area
        'concentration': 0.95,  # VERY HIGH
        'smoke_detected': False
    }
    decision5 = logic.decide_whether_to_alert(detection5)
    print(f"   Alert Type: {decision5['alert_type']}")
    print(f"   Should Alert: {decision5['should_alert']}")
    print(f"   Risk Score: {decision5['risk_score']:.0f}/100")
    print(f"   Reason: {decision5['reason']}")
    
    email5 = get_email_title_and_message(decision5)
    print(f"   Email Title: {email5['title']}")
    print(f"   Email Urgency: {email5['urgency']}")
    assert decision5['should_alert'] == True, "FAIL: High concentration should alert!"
    assert decision5['alert_type'] == 'concentration_warning', "FAIL: Alert type wrong"
    assert email5['urgency'] == 'WARNING', "FAIL: Urgency should be WARNING"
    print("   ✅ PASS")
    
    # Test Case 6: High risk level with unknown fire
    print("\n📋 TEST 6: unknown fire, HIGH danger level (85)")
    print("-" * 70)
    detection6 = {
        'model_class': 'unknown',
        'confidence': 0.40,
        'danger_level': 85,  # VERY HIGH
        'area': 0.35,
        'concentration': 0.70,
        'smoke_detected': False
    }
    decision6 = logic.decide_whether_to_alert(detection6)
    print(f"   Alert Type: {decision6['alert_type']}")
    print(f"   Should Alert: {decision6['should_alert']}")
    print(f"   Risk Score: {decision6['risk_score']:.0f}/100")
    print(f"   Reason: {decision6['reason']}")
    
    email6 = get_email_title_and_message(decision6)
    print(f"   Email Title: {email6['title']}")
    print(f"   Email Urgency: {email6['urgency']}")
    assert decision6['should_alert'] == True, "FAIL: High risk unknown should alert!"
    assert decision6['alert_type'] == 'uncertain_high_risk', "FAIL: Alert type wrong"
    # uncertain_high_risk returns INFO not WARNING - it's uncertain but concerning
    assert email6['urgency'] in ['INFO', 'WARNING'], "FAIL: Urgency should be INFO or WARNING"
    print("   ✅ PASS")
    
    # Test Case 7: Fuzzy logic override (good_fire with high risk metrics)
    print("\n📋 TEST 7: good_fire @ 70%, high fuzzy risk score (75)")
    print("-" * 70)
    detection7 = {
        'model_class': 'good_fire',
        'confidence': 0.70,
        'danger_level': 75,  # High danger
        'area': 0.60,  # Large area
        'concentration': 0.88,  # High concentration
        'smoke_detected': False
    }
    decision7 = logic.decide_whether_to_alert(detection7)
    print(f"   Alert Type: {decision7['alert_type']}")
    print(f"   Should Alert: {decision7['should_alert']}")
    print(f"   Risk Score: {decision7['risk_score']:.0f}/100")
    print(f"   Reason: {decision7['reason']}")
    
    email7 = get_email_title_and_message(decision7)
    print(f"   Email Title: {email7['title']}")
    print(f"   Email Urgency: {email7['urgency']}")
    assert decision7['should_alert'] == True, "FAIL: High risk good_fire should alert!"
    print("   ✅ PASS")
    
    # Email Template Test
    print("\n" + "="*70)
    print("📧 EMAIL TEMPLATE TESTS")
    print("="*70)
    
    templates_to_test = [
        ('model_bad_fire', 'CRITICAL'),
        ('fuzzy_override', 'WARNING'),
        ('area_warning', 'WARNING'),
        ('concentration_warning', 'WARNING'),
        ('risk_warning', 'WARNING'),
        ('smoke_detected', 'CRITICAL'),
        ('uncertain_high_risk', 'INFO'),
        ('no_alert', 'NONE')
    ]
    
    for alert_type, expected_urgency in templates_to_test:
        decision = {
            'alert_type': alert_type,
            'risk_score': 50,
            'reason': f'Testing {alert_type} alert type',
            'should_alert': True
        }
        email_info = get_email_title_and_message(decision)
        print(f"\n{alert_type}:")
        print(f"  Title: {email_info['title']}")
        print(f"  Urgency: {email_info['urgency']} (expected: {expected_urgency})")
        assert email_info['urgency'] == expected_urgency, f"FAIL: Urgency mismatch for {alert_type}"
        print("  ✅ OK")
    
    print("\n" + "="*70)
    print("🎉 ALL TESTS PASSED!")
    print("="*70)
    print("\n✅ Alert decision logic is working correctly!")
    print("✅ All email templates are properly configured!")
    print("\n🚀 System is ready for deployment!")

if __name__ == "__main__":
    test_alert_decision_logic()
