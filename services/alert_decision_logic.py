"""
Revised Alert Logic System
Trust model's bad fire detection, verify good fire with rules

Strategy:
1. Model says bad_fire (any %) → EMAIL SENT (trust model)
2. Model says good_fire → Use Fuzzy+Rules+Area to decide
"""

class AlertDecisionLogic:
    """
    New decision logic based on model classification
    """
    
    def decide_whether_to_alert(self, detection):
        """
        Decide if alert should be sent based on:
        1. Model classification
        2. Fuzzy analysis (if good_fire)
        3. Area calculation (if good_fire)
        4. Other risk factors (if good_fire)
        
        Args:
            detection: dict with model output and fuzzy analysis
            
        Returns:
            {
                'should_alert': bool,
                'reason': str,
                'alert_type': str,
                'risk_score': float (0-100)
            }
        """
        
        model_class = detection.get('model_class', '').lower()
        model_confidence = detection.get('confidence', 0)
        fire_type = detection.get('fire_type', 'unknown')
        danger_level = detection.get('danger_level', 0)
        fuzzy_inputs = detection.get('fuzzy_inputs', {})
        
        # =========================================
        # RULE 1: Bad fire / smoke based on semantic fire_type + model_class
        # =========================================
        bad_keywords = ['bad_fire', 'danger', 'dangerous', 'blaze']

        # Explicit smoke handling: prefer dedicated smoke_detected alert
        if fire_type == 'smoke' or 'smoke' in model_class:
            return {
                'should_alert': True,
                'reason': f'Smoke detected by model (confidence: {model_confidence:.1%}, danger: {danger_level:.0f})',
                'alert_type': 'smoke_detected',
                'risk_score': max(70, danger_level * 1.5, model_confidence * 100)
            }

        # Bad fire handling
        if fire_type == 'bad_fire' or any(keyword in model_class for keyword in bad_keywords):
            return {
                'should_alert': True,
                'reason': f'Model detected: {model_class} (confidence: {model_confidence:.1%}) | fire_type: {fire_type}',
                'alert_type': 'model_bad_fire',
                'risk_score': max(60, danger_level, model_confidence * 100)
            }

        # =========================================
        # RULE 2: Model says GOOD_FIRE or soft fire -> VERIFY
        # =========================================
        good_keywords = ['good_fire', 'campfire', 'safe', 'controlled']
        if fire_type == 'good_fire' or any(keyword in model_class for keyword in good_keywords):
            # Verify with fuzzy logic, area, and other factors
            
            # Sub-check 2a: Fuzzy Logic says bad? → Alert
            if fire_type == 'bad_fire':
                return {
                    'should_alert': True,
                    'reason': f'Model: {model_class}, Fuzzy Logic: bad_fire (Risk: {danger_level:.0f})',
                    'alert_type': 'fuzzy_override',
                    'risk_score': max(60, danger_level)
                }
            
            # Sub-check 2b: Area too large? → Alert
            # Check multiple field names for compatibility
            bbox_area = 0
            if fuzzy_inputs:
                bbox_area = fuzzy_inputs.get('bbox_area', fuzzy_inputs.get('area', 0))
            else:
                bbox_area = detection.get('area', 0)
            
            # Convert decimal to percentage if needed
            if bbox_area < 1:
                bbox_area = bbox_area * 100
            
            if bbox_area > 50:  # More than 50% of frame
                return {
                    'should_alert': True,
                    'reason': f'Good fire but area too large ({bbox_area:.1f}% of frame)',
                    'alert_type': 'area_warning',
                    'risk_score': 70
                }
            
            # Sub-check 2c: Fire concentration too high? → Alert
            # Check multiple field names for compatibility
            fire_concentration = 0
            if fuzzy_inputs:
                fire_concentration = fuzzy_inputs.get('fire_concentration', fuzzy_inputs.get('concentration', 0))
            else:
                fire_concentration = detection.get('concentration', 0)
            
            # Convert decimal to 0-100 scale if needed
            if fire_concentration < 1:
                fire_concentration = fire_concentration * 100
            
            if fire_concentration > 80:
                return {
                    'should_alert': True,
                    'reason': f'Good fire but concentration too high ({fire_concentration:.0f}/100)',
                    'alert_type': 'concentration_warning',
                    'risk_score': 75
                }
            
            # Sub-check 2d: Danger level from fuzzy is high? → Alert
            if danger_level > 65:
                return {
                    'should_alert': True,
                    'reason': f'Good fire but fuzzy risk high ({danger_level:.0f}/100)',
                    'alert_type': 'risk_warning',
                    'risk_score': danger_level
                }
            
            # All checks passed - it's actually safe
            return {
                'should_alert': False,
                'reason': f'Safe fire confirmed: {model_class} (Fuzzy: {fire_type})',
                'alert_type': 'no_alert',
                'risk_score': danger_level
            }
        
        # =========================================
        # RULE 3: Smoke Detected → Verify Danger First
        # =========================================
        if 'smoke' in model_class:
            # Only alert if smoke is dangerous
            # Dangerous smoke: high confidence OR high danger level
            is_dangerous_smoke = (model_confidence > 0.6) or (danger_level > 50)
            
            if is_dangerous_smoke:
                return {
                    'should_alert': True,
                    'reason': f'Dangerous smoke detected (confidence: {model_confidence:.1%}, danger: {danger_level:.0f})',
                    'alert_type': 'smoke_detected',
                    'risk_score': max(70, danger_level * 1.5)  # Always 70+ for dangerous smoke
                }
            else:
                # Low confidence, low danger smoke - ignore
                return {
                    'should_alert': False,
                    'reason': f'Minor smoke detected (not dangerous)',
                    'alert_type': 'no_alert',
                    'risk_score': danger_level
                }
        
        # =========================================
        # RULE 4: Unknown or Low Confidence
        # =========================================
        if danger_level > 50:
            return {
                'should_alert': True,
                'reason': f'Uncertain detection but high risk score ({danger_level:.0f})',
                'alert_type': 'uncertain_high_risk',
                'risk_score': danger_level
            }
        
        # No alert needed
        return {
            'should_alert': False,
            'reason': f'No fire detected or risk too low',
            'alert_type': 'no_alert',
            'risk_score': 0
        }


def get_email_title_and_message(alert_decision):
    """
    Generate email title and message based on alert decision
    """
    alert_type = alert_decision['alert_type']
    risk_score = alert_decision['risk_score']
    reason = alert_decision['reason']
    
    # Map alert types to email templates
    templates = {
        'model_bad_fire': {
            'title': '🔴 ALERT: Model Detected Dangerous Fire!',
            'message': f'Model Classification: BAD FIRE\nRisk Score: {risk_score:.0f}/100\nDetails: {reason}',
            'urgency': 'CRITICAL'
        },
        'fuzzy_override': {
            'title': '🟡 WARNING: Fuzzy Logic Detected Danger!',
            'message': f'Despite good fire classification from model, rule-based analysis detected danger.\nRisk Score: {risk_score:.0f}/100\nDetails: {reason}',
            'urgency': 'WARNING'
        },
        'area_warning': {
            'title': '🟡 WARNING: Fire Area Too Large!',
            'message': f'Even though classified as safe fire, the area is concerning.\nRisk Score: {risk_score:.0f}/100\nDetails: {reason}',
            'urgency': 'WARNING'
        },
        'concentration_warning': {
            'title': '🟡 WARNING: Fire Concentration Too High!',
            'message': f'Fire concentration is higher than normal for safe fire.\nRisk Score: {risk_score:.0f}/100\nDetails: {reason}',
            'urgency': 'WARNING'
        },
        'risk_warning': {
            'title': '🟡 WARNING: Risk Score Too High!',
            'message': f'Fuzzy logic analysis indicates elevated risk.\nRisk Score: {risk_score:.0f}/100\nDetails: {reason}',
            'urgency': 'WARNING'
        },
        'smoke_detected': {
            'title': '🔴 ALERT: Smoke Detected!',
            'message': f'Smoke detected by model, potential fire hazard.\nRisk Score: {risk_score:.0f}/100\nDetails: {reason}',
            'urgency': 'CRITICAL'
        },
        'uncertain_high_risk': {
            'title': '🟠 INFO: Uncertain Detection with High Risk',
            'message': f'Classification uncertain but risk analysis shows elevated danger.\nRisk Score: {risk_score:.0f}/100\nDetails: {reason}',
            'urgency': 'INFO'
        },
        'no_alert': {
            'title': '🟢 INFO: No Fire Detected',
            'message': f'Detection analysis shows no immediate fire danger.\nRisk Score: {risk_score:.0f}/100\nDetails: {reason}',
            'urgency': 'NONE'
        }
    }
    
    return templates.get(alert_type, {
        'title': '🔍 Fire Detection Alert',
        'message': reason,
        'urgency': 'INFO'
    })
