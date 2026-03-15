# 🚀 Quick Start: Decision Engine

## What Was Built?

✅ **Decision Engine** - Intelligent alert decision system based on AI model predictions

---

## Two Main Scenarios

### **Scenario 1: Bad Fire Detected** 🔴
**When:** Model detects "bad fire"

```
Model: bad fire @ 0.81
↓
DECISION: DIRECT ALERT 🔴
Risk: 81/100
Email: "🔴 ALERT: Dangerous Fire Detected!"
```

### **Scenario 2: Good Fire Detected** 🟢
**When:** Model detects "good fire"

```
Model: good_fire @ 0.62
↓
DECISION: NO ALERT 🟢
Risk: 72/100 (safety minimum enforced)
Email: "🟡 ALERT: Model vs Rules Mismatch"
Explanation: "Using conservative approach as bad fire"
```

---

## Quick Decision Reference

| Model Decision | Result | Action |
|----------------|--------|--------|
| bad_fire | Dangerous | 🔴 DIRECT ALERT |
| good_fire | Safe | 🟢 NO ALERT |
| unknown | Uncertain | 🔵 INFO ONLY |

---

## Email Templates

### Email Type 1: Direct Alert 🔴
```
Subject: 🔴 CRITICAL: Dangerous Fire Detected!

Body:
- Model confidence: 81.0%
- Fuzzy risk level: 88/100
- Risk Score: 96.8/100
- Screenshot attached
```

### Email Type 2: Mismatch Alert 🟡
```
Subject: 🟡 ALERT: Model vs Rules Mismatch

Body:
- Model Decision: good_fire (62%)
- Fuzzy Decision: bad_fire (65/100)
- ⚠️ MISMATCH: Using conservative approach as bad fire
- Risk Score: 72/100
- Screenshot attached
```

### Email Type 3: Info Only 🔵
```
Subject: 🔵 INFO: Uncertain Fire Detection

Body:
- Manual verification recommended
- Model: good_fire | Fuzzy: uncertain
- Risk Score: 40/100
- Screenshot attached
```

---

## Files Created/Modified

### New Files ✨
```
services/decision_engine.py     - Decision making engine
test_decision_engine.py         - Test suite (all pass ✅)
DECISION_ENGINE.md              - Detailed documentation
IMPLEMENTATION_SUMMARY.md       - This summary
```

### Modified Files ✏️
```
services/detector.py            - Added decision integration
services/alert_service.py       - Added send_decision_alert()
app.py                          - Updated /detect-image route
```

---

## Testing

Run the test suite:
```bash
python test_decision_engine.py
```

Expected output:
```
✅ Test Case 1: Consensus
✅ Test Case 2: Mismatch
✅ Test Case 3: Good Fire
✅ Test Case 4: Model Bad + Fuzzy Uncertain
✅ Test Case 5: Priority Levels

✅ ALL TESTS PASSED
```

---

## Using the Decision Engine

### In Your Code:

```python
# Get a decision
decision = detector.make_decision(
    model_class='fire',
    model_confidence=0.81,
    fuzzy_result={
        'fire_type': 'bad_fire',
        'danger_level': 88,
        'confidence': 0.81
    }
)

# Check if alert needed
if decision['should_alert']:
    # Send appropriate email
    alert_service.send_decision_alert(
        image_path,
        decision,
        detection_details
    )
    
    # Log priority
    priority = detector.get_alert_priority(decision)
    print(f"Alert Level: {priority.upper()}")
```

---

## Decision Output Structure

```python
{
    'should_alert': bool,              # Send alert?
    'alert_type': str,                 # 'direct_alert' | 'mismatch_alert' | 'info_only'
    'fire_category': str,              # 'bad_fire' | 'good_fire' | 'uncertain'
    'risk_score': float,               # 0-100 score
    'model_decision': str,             # Model's classification
    'fuzzy_decision': str,             # Fuzzy's classification
    'mismatch_detected': bool,         # True if disagree
    'explanation': str,                # Human-readable reason
    'email_title': str,                # Email subject
    'email_message': str               # Email body content
}
```

---

## Alert Priority Levels

```
CRITICAL    = High risk + Direct Alert (risk > 80)
WARNING     = Direct Alert OR Mismatch Alert
INFO        = Info Only alerts (uncertain)
NONE        = No alert needed (safe fire)
```

---

## Safety Features

✅ **Conservative by Default**
- Uncertain? Alert sent
- Mismatch? Trust fuzzy rules (bad fire)
- Model bad? Alert even if fuzzy uncertain

✅ **Explainable**
- Every decision has a reason
- Emails show both analyses
- Transparent about mismatches

✅ **Verifiable**
- Detection details included
- Screenshots attached
- Metrics visible

---

## Common Use Cases

### Use Case 1: Large Fire
```
📊 Metrics:
- Model confidence: 95%
- Fire area: 80% of frame
- Growth: Increasing
- Smoke: Very high

🔥 Detection:
- Model: bad_fire ✓
- Fuzzy: bad_fire ✓

📧 Result: 
- DIRECT ALERT (Consensus)
- Risk: 104/100 (capped at 100)
- Priority: CRITICAL
```

### Use Case 2: Small Fire with Smoke
```
📊 Metrics:
- Model confidence: 68%
- Fire area: 20% of frame
- Growth: Fast
- Smoke: High

🔥 Detection:
- Model: good_fire
- Fuzzy: bad_fire (smoke boost)

📧 Result:
- MISMATCH ALERT
- Risk: 72/100
- Priority: WARNING
```

### Use Case 3: Campfire
```
📊 Metrics:
- Model confidence: 85%
- Fire area: 15% of frame
- Growth: Stable
- Smoke: Medium

🔥 Detection:
- Model: good_fire ✓
- Fuzzy: good_fire ✓

📧 Result:
- NO ALERT
- Risk: 25/100
- Priority: NONE
```

---

## Configuration

### Thresholds (editable in decision_engine.py)

```python
# Risk Score Ranges
GOOD_FIRE_RANGE = 0-30
UNCERTAIN_RANGE = 30-70
BAD_FIRE_RANGE = 70-100

# Confidence Adjustments
CONSENSUS_BOOST = 1.1x      # When both agree
FUZZY_MINIMUM = 60          # Minimum for mismatch
```

---

## Troubleshooting

**Q: Email not sending?**
A: Check `.env` file for SENDER_EMAIL, SENDER_PASSWORD, ALERT_EMAIL

**Q: Always getting alerts?**
A: This is intentional (safety-first). Adjust fuzzy rules if needed.

**Q: Want to change alert thresholds?**
A: Edit `decision_engine.py` and run `test_decision_engine.py` to verify

---

## Next Steps

1. ✅ Review `DECISION_ENGINE.md` for detailed logic
2. ✅ Run `test_decision_engine.py` to verify
3. ✅ Test with live camera via `/live-camera` endpoint
4. ✅ Deploy to production
5. ✅ Monitor alert accuracy

---

**Status:** 🚀 Ready to use!

For detailed information, see [DECISION_ENGINE.md](DECISION_ENGINE.md)
