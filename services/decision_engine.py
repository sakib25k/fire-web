"""
Practical Decision Engine for Fire Detection System
Handles consensus logic and model-fuzzy mismatches

LOGIC:
- Case 1: Model = "bad fire" AND Fuzzy = "bad fire" → Direct Alert (Critical Risk)
- Case 2: Model = "good fire" BUT Fuzzy = "bad fire" → Alert with Mismatch Explanation
"""

class DecisionEngine:
    """
    Makes final fire alert decisions based on model and fuzzy classifications
    """
    
    def __init__(self):
        self.last_decision = None
    
    def decide(self, model_class, model_confidence):
        """
        Make alert decision based on model output only
        
        Args:
            model_class: str - Model detected class (e.g., 'fire', 'smoke', 'good_fire')
            model_confidence: float - Model confidence (0-1)
        
        Returns:
            {
                'should_alert': bool,
                'alert_type': str,  # 'direct_alert' | 'info_only'
                'fire_category': str,  # 'bad_fire' | 'good_fire' | 'unknown'
                'risk_score': float,  # 0-100
                'model_decision': str,  # 'bad_fire' | 'good_fire' | 'unknown'
                'mismatch_detected': bool,  # Always False now
                'explanation': str,  # User-friendly explanation
                'email_title': str,  # For email subject
                'email_message': str  # For email body
            }
        """
        
        # ========== Step 1: Determine Model Decision ==========
        model_decision = self._classify_model_output(model_class, model_confidence)
        
        # ========== Step 2: Make Decision Based on Model Only ==========
        
        # 🔴 CASE 1: Bad fire detected
        if model_decision == 'bad_fire':
            decision = {
                'should_alert': True,
                'alert_type': 'direct_alert',
                'fire_category': 'bad_fire',
                'risk_score': max(70, model_confidence * 100),  # Minimum 70, based on confidence
                'model_decision': model_decision,
                'mismatch_detected': False,
                'explanation': 'Dangerous fire detected by AI model.',
                'email_title': '🔴 ALERT: Dangerous Fire Detected!',
                'email_message': f'Model detected dangerous fire with {model_confidence:.1%} confidence.'
            }
        
        # 🟢 CASE 2: Good fire confirmed
        elif model_decision == 'good_fire':
            decision = {
                'should_alert': False,
                'alert_type': 'info_only',
                'fire_category': 'good_fire',
                'risk_score': min(30, model_confidence * 100),  # Low risk
                'model_decision': model_decision,
                'mismatch_detected': False,
                'explanation': 'Safe, controlled fire detected.',
                'email_title': '🟢 INFO: Controlled Fire Detected',
                'email_message': 'A safe, controlled fire has been detected. No immediate action required.'
            }
        
        # 🟡 CASE 3: Uncertain detection
        else:  # unknown
            decision = {
                'should_alert': True,
                'alert_type': 'info_only',
                'fire_category': 'uncertain',
                'risk_score': 50,  # Medium risk
                'model_decision': model_decision,
                'mismatch_detected': False,
                'explanation': 'Fire classification uncertain. Manual verification recommended.',
                'email_title': '🟡 INFO: Uncertain Fire Detection',
                'email_message': f'Uncertain classification detected. Model confidence: {model_confidence:.1%}'
            }

        
        self.last_decision = decision
        return decision
    
    def _classify_model_output(self, model_class, confidence):
        """
        Classify model output to decision categories
        
        Returns: 'bad_fire' | 'good_fire' | 'unknown'
        """
        class_lower = model_class.lower() if model_class else ""
        
        # Bad fire indicators
        bad_keywords = ['fire', 'smoke', 'flame', 'blaze', 'danger', 'dangerous', 'bad']
        # Good fire indicators
        good_keywords = ['campfire', 'safe', 'controlled', 'good', 'normal', 'camp']
        
        # Check for good fire first (more specific)
        if any(keyword in class_lower for keyword in good_keywords):
            return 'good_fire'
        
        # Then check for bad fire
        if any(keyword in class_lower for keyword in bad_keywords):
            # High confidence on bad keywords = bad fire
            if confidence > 0.5:
                return 'bad_fire'
            # Low confidence = uncertain
            else:
                return 'unknown'
        
        # Default: treat fire detection as bad if confidence is high
        if 'fire' in class_lower or 'smoke' in class_lower:
            return 'bad_fire' if confidence > 0.3 else 'unknown'
        
        return 'unknown'
    
    def get_last_decision(self):
        """Return the last decision made"""
        return self.last_decision
    
    def get_alert_priority(self, decision):
        """
        Get alert priority based on decision
        Returns: 'critical' | 'warning' | 'info' | 'none'
        """
        if not decision.get('should_alert', False):
            return 'none'
        
        if decision['alert_type'] == 'direct_alert' and decision['risk_score'] > 80:
            return 'critical'
        elif decision['alert_type'] == 'direct_alert':
            return 'warning'
        elif decision['alert_type'] == 'mismatch_alert':
            return 'warning'
        else:
            return 'info'
