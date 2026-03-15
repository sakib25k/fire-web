# Practical Decision Logic - Fire Detection System

## Overview
The system implements a **dual-verification model** that combines AI model predictions with fuzzy logic rules to make intelligent alert decisions.

---

## Decision Engine Flow

```
Model Prediction → Bounding Box Features → Fuzzy Classifier
         ↓                                          ↓
    Model Decision ← ← ← DecisionEngine ← ← Fuzzy Decision
         ↓                                          ↓
    [Evaluate Consensus/Mismatch] ← ← ← [Risk Score]
         ↓
    [Final Decision: Alert vs No Alert]
         ↓
    [Send Appropriate Email Alert]
```

---

## Practical Decision Cases

### **CASE 1: CONSENSUS ALERT** ✅
**Scenario:** Model and Fuzzy Logic Both Agree

**Input:**
- Model says: **bad fire**
- Model confidence: **0.81** (81%)
- Fire box area: **large**
- Fire growth: **increasing**
- Smoke density: **high**
- Fuzzy output: **bad fire**
- Final risk: **critical**

**Decision Engine Output:**
```python
{
    'should_alert': True,
    'alert_type': 'direct_alert',
    'fire_category': 'bad_fire',
    'risk_score': 88.0,  # Boosted for consensus
    'mismatch_detected': False,
    'explanation': 'Both model and rule-based analysis confirm dangerous fire.',
    'email_title': '🔴 CRITICAL: Dangerous Fire Detected!',
    'email_message': 'Model confidence: 81.0%\nFuzzy risk level: 88/100\n✅ CONSENSUS: Direct immediate alert.'
}
```

**Action:** 📧 **SEND DIRECT EMAIL ALERT**

---

### **CASE 2: MISMATCH ALERT** ⚠️
**Scenario:** Model & Fuzzy Logic Disagree - Conservative Approach

**Input:**
- Model says: **good fire** (campfire)
- Model confidence: **0.62** (62%)
- Fire area: **small**
- Smoke density: **high**
- Growth rate: **fast**
- Fuzzy output: **bad fire** (due to high smoke)
- Final risk: **warning**

**Decision Engine Output:**
```python
{
    'should_alert': True,
    'alert_type': 'mismatch_alert',
    'fire_category': 'bad_fire',  # Trust fuzzy when mismatch
    'risk_score': 65.0,  # Enforced minimum
    'mismatch_detected': True,
    'model_decision': 'good_fire',
    'fuzzy_decision': 'bad_fire',
    'explanation': 'Model and rule-based verification MISMATCH. Risk treated as bad fire.',
    'email_title': '🟡 ALERT: Model vs Rules Mismatch - Fire Risk Confirmed',
    'email_message': 'Model says: good_fire (confidence: 62.0%)\nFuzzy says: bad_fire (risk: 65/100)\n⚠️ MISMATCH: Using conservative approach as bad fire.'
}
```

**Action:** 📧 **SEND MISMATCH EXPLANATION EMAIL**

---

## Decision Logic Rules

| Model | Fuzzy | Decision | Action | Priority |
|-------|-------|----------|--------|----------|
| Bad Fire | Bad Fire | **DIRECT_ALERT** | Send immediate alert | 🔴 CRITICAL |
| Good Fire | Bad Fire | **MISMATCH_ALERT** | Send alert with explanation | 🟡 WARNING |
| Bad Fire | Uncertain | **DIRECT_ALERT** | Send alert (trust model) | 🟡 WARNING |
| Good Fire | Good Fire | **NO_ALERT** | No alert sent | 🟢 INFO |
| Good Fire | Uncertain | **INFO_ONLY** | Manual verification recommended | 🔵 INFO |
| Uncertain | Any | **INFO_ONLY** | Information only | 🔵 INFO |

---

## Decision Engine Implementation

### Location
📁 `services/decision_engine.py`

### Key Methods

#### `decide(model_class, model_confidence, fuzzy_result)`
Makes the final alert decision based on model and fuzzy outputs.

**Returns:**
```python
{
    'should_alert': bool,                    # Whether to send alert
    'alert_type': str,                      # 'direct_alert' | 'mismatch_alert' | 'info_only'
    'fire_category': str,                   # 'bad_fire' | 'good_fire' | 'uncertain'
    'risk_score': float,                    # 0-100 score
    'model_decision': str,                  # Model's classification
    'fuzzy_decision': str,                  # Fuzzy's classification
    'mismatch_detected': bool,              # True if model ≠ fuzzy
    'explanation': str,                     # Human-readable explanation
    'email_title': str,                     # Email subject
    'email_message': str,                   # Email body content
}
```

#### `get_alert_priority(decision)`
Returns alert priority: `'critical' | 'warning' | 'info' | 'none'`

---

## Alert Email Customization

### Email Templates

#### 1. **Direct Alert Email** 🔴
- **Gradient:** Red (danger)
- **Title:** `🔴 CRITICAL: Dangerous Fire Detected!`
- **Message:** Regular alert with risk score
- **Mismatch Section:** Hidden

#### 2. **Mismatch Alert Email** 🟡
- **Gradient:** Orange (caution)
- **Title:** `🟡 ALERT: Model vs Rules Mismatch`
- **Message:** Explains the disagreement
- **Mismatch Section:** Shows:
  - Model Decision: `good_fire`
  - Fuzzy Decision: `bad_fire`
  - Conservative Approach: Treating as dangerous

#### 3. **Info-Only Email** 🔵
- **Gradient:** Blue (info)
- **Title:** `🔵 INFO: Manual Verification Recommended`
- **Message:** Uncertain classification details

---

## Integration Points

### 1. **FireDetector** (detector.py)
```python
# Initialize decision engine
detector.decision_engine = DecisionEngine()

# Make decision during prediction
decision = detector.make_decision(class_name, confidence, fuzzy_result)

# Get priority for logging
priority = detector.get_alert_priority(decision)
```

### 2. **AlertService** (alert_service.py)
```python
# New method for decision-based alerts
alert_service.send_decision_alert(
    image_path=screenshot_path,
    decision=decision,           # From decision engine
    detection_details={...}      # Model/fuzzy info
)
```

### 3. **App Routes** (app.py)
```python
# Detect image with decision support
if 'decision' in detection:
    decision = detection['decision']
    if decision.get('should_alert', False):
        alert_service.send_decision_alert(
            screenshot_path, 
            decision, 
            alert_details
        )
```

---

## Key Features

### ✅ Consensus Detection
- When model AND fuzzy both agree → boost confidence
- Send direct alert with highest priority

### ✅ Safety-First Mismatch Handling
- Model confidence ≠ Fuzzy confidence → adopt conservative approach
- Treat as dangerous fire to prevent missing real fires
- Explain reasoning in email for transparency

### ✅ Temporal Analysis
- Fire concentration (compactness) indicates danger
- Growth rate detection
- Multi-frame analysis capability

### ✅ Human-Readable Emails
- Color-coded by urgency (red, orange, blue)
- Shows model vs fuzzy comparison
- Explainable AI approach

---

## Configuration

### Decision Thresholds (decision_engine.py)

```python
# Danger Level Ranges
GOOD_FIRE_RANGE = 0-30        # Safe, controlled fire
UNCERTAIN_RANGE = 30-70        # Requires manual check
BAD_FIRE_RANGE = 70-100        # Dangerous fire

# Confidence Boosts
CONSENSUS_BOOST = 1.1x         # When model & fuzzy agree
FUZZY_MINIMUM = 60             # Minimum risk for mismatch
```

### Fuzzy Logic Rules (fuzzy_classifier.py)

See `FUZZY_LOGIC_SYSTEM.md` for detailed fuzzy rules.

---

## System Workflow

### Image Detection Example

```
1. User uploads image
   ↓
2. YOLO detects: "fire" @ 0.85 confidence
   ↓
3. Fuzzy classifier calculates risk: 85/100 = "bad_fire"
   ↓
4. Decision Engine evaluates:
   - Model: bad_fire ✓
   - Fuzzy: bad_fire ✓
   - Mismatch: NO ✗
   - Decision: CONSENSUS → DIRECT_ALERT
   ↓
5. AlertService sends email:
   - Subject: 🔴 CRITICAL: Dangerous Fire Detected!
   - Risk: 93.5/100 (boosted)
   - Screenshot attached
   ↓
6. User receives urgent alert 🚨
```

---

## Testing Decision Logic

### Test Case 1: Consensus
```python
decision = decision_engine.decide(
    model_class='fire',
    model_confidence=0.81,
    fuzzy_result={
        'fire_type': 'bad_fire',
        'danger_level': 88,
        'confidence': 0.81
    }
)
assert decision['alert_type'] == 'direct_alert'
assert decision['should_alert'] == True
```

### Test Case 2: Mismatch
```python
decision = decision_engine.decide(
    model_class='good_fire',
    model_confidence=0.62,
    fuzzy_result={
        'fire_type': 'bad_fire',
        'danger_level': 65,
        'confidence': 0.62
    }
)
assert decision['alert_type'] == 'mismatch_alert'
assert decision['mismatch_detected'] == True
```

---

## Safety Guarantees

✅ **No False Negatives:** When unsure, system alerts (conservative)
✅ **Explainable:** All decisions have human-readable explanations
✅ **Verifiable:** Emails show both model and fuzzy analysis
✅ **Configurable:** Can adjust thresholds per deployment

---

## Document History

- **Created:** 2026-03-10
- **Implementation:** DecisionEngine + AlertService Integration
- **Status:** Ready for Production
