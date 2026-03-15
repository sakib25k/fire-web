# 📧 Email Trigger Control - Complete Guide

**Version**: 2.0  
**Status**: ✅ Production Ready  
**Date**: March 10, 2026

---

## 🎯 Overview

The **Email Trigger Control** system prevents alert spam by controlling how often emails are sent. Instead of getting multiple emails per minute for the same fire, you can now:

✅ Set cooldown periods (60s, 5min, 1hr)  
✅ Send every alert (for testing)  
✅ Disable auto-sending (manual mode)  
✅ Send alerts immediately when needed  

---

## 📊 Trigger Modes

### 1. **ALWAYS** - Send Every Alert
```
📧 Email sent for: Every detection
⏱️  Cooldown: None (0 seconds)
💡 Use case: Development & testing
⚠️  Risk: Email spam - not recommended for production
```

### 2. **COOLDOWN_60** ⭐ (Default)
```
📧 Email sent for: First detection, then maximum 1 per 60 seconds
⏱️  Cooldown: 60 seconds
💡 Use case: Most systems (good balance)
✅ Recommended: YES - Works for most scenarios
```

### 3. **COOLDOWN_300** - 5 Minutes
```
📧 Email sent for: First detection, then maximum 1 per 5 minutes
⏱️  Cooldown: 300 seconds
💡 Use case: Systems with frequent fire detections
✅ Recommended: For busy areas
```

### 4. **COOLDOWN_3600** - 1 Hour
```
📧 Email sent for: First detection, then maximum 1 per 1 hour
⏱️  Cooldown: 3600 seconds
💡 Use case: High-traffic areas with many false positives
✅ Recommended: For crowded locations
```

### 5. **MANUAL** - Disable Auto-Sending
```
📧 Email sent for: Only when explicitly triggered
⏱️  Cooldown: Never auto-send
💡 Use case: Manual review before sending
✅ Recommended: For critical environments needing approval
```

---

## 🔧 How to Set Email Trigger Mode

### Method 1: Environment Variable (Persistent)

```bash
# Set before running app
export EMAIL_TRIGGER_MODE=COOLDOWN_300
python3 app.py
```

In `.env` file:
```
EMAIL_TRIGGER_MODE=COOLDOWN_60
```

### Method 2: API Endpoint (Temporary - resets on restart)

```bash
# Change mode to COOLDOWN_300
curl -X POST http://127.0.0.1:5000/api/email-trigger-set \
  -H "Content-Type: application/json" \
  -d '{"mode": "COOLDOWN_300"}'

# Response:
{
  "success": true,
  "message": "Email trigger mode changed to COOLDOWN_300",
  "new_mode": "COOLDOWN_300",
  "cooldown_seconds": 300,
  "note": "Changes revert on app restart..."
}
```

---

## 📱 API Reference

### 1. Get Trigger Status
```
GET /api/email-trigger-status
```

**Response:**
```json
{
  "success": true,
  "trigger_mode": "COOLDOWN_60",
  "cooldown_seconds": 60,
  "time_since_last_email": 45.5,
  "remaining_cooldown": 14.5,
  "can_send_now": false
}
```

### 2. Get Available Modes
```
GET /api/email-trigger-modes
```

**Response:**
```json
{
  "success": true,
  "current_mode": "COOLDOWN_60",
  "available_modes": {
    "ALWAYS": "Send every alert (no cooldown)",
    "COOLDOWN_60": "Max 1 email per 60 seconds",
    "COOLDOWN_300": "Max 1 email per 5 minutes",
    "COOLDOWN_3600": "Max 1 email per hour",
    "MANUAL": "Disable auto-sending (manual only)"
  }
}
```

### 3. Set Trigger Mode
```
POST /api/email-trigger-set
Content-Type: application/json

{
  "mode": "COOLDOWN_300"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Email trigger mode changed to COOLDOWN_300",
  "new_mode": "COOLDOWN_300",
  "cooldown_seconds": 300,
  "note": "Changes revert on app restart. Set EMAIL_TRIGGER_MODE env var to persist."
}
```

### 4. Send Alert Immediately (Bypass Cooldown)
```
POST /api/send-alert-now
Content-Type: application/json

{
  "image_path": "/path/to/image.jpg",
  "title": "🔴 CRITICAL: Fire Detected",
  "message": "Dangerous fire detected in warehouse",
  "urgency": "CRITICAL",
  "alert_details": {
    "model_class": "bad_fire",
    "confidence": 0.95,
    "danger_level": 95,
    "reason": "Model detected dangerous fire"
  }
}
```

**Response:**
```json
{
  "success": true,
  "message": "Alert email sent immediately (forced)"
}
```

---

## 💡 Real-World Examples

### Example 1: Development Setup
```bash
# Test with frequent alerts
export EMAIL_TRIGGER_MODE=ALWAYS
python3 app.py

# Get lots of emails for each detection
# Good for debugging
```

### Example 2: Small Building
```bash
# Office or small warehouse
export EMAIL_TRIGGER_MODE=COOLDOWN_60
python3 app.py

# Get an email, then wait 60s before next email
# Prevents spam, catches multiple fires
```

### Example 3: Large Facility
```bash
# Shopping mall, factory, airport
export EMAIL_TRIGGER_MODE=COOLDOWN_300
python3 app.py

# Less frequent emails
# Still alerts you to fires
# Reduces noise from false positives
```

### Example 4: Critical System
```bash
# Nuclear plant, data center
export EMAIL_TRIGGER_MODE=MANUAL
python3 app.py

# No automatic emails
# Manual review of detections required
# Human checks before alerting
```

---

## 🔌 Python Usage Examples

### Check Current Status
```python
from services.alert_service import AlertService

alert_service = AlertService()
status = alert_service.get_trigger_status()

print(f"Mode: {status['mode']}")
print(f"Can send email now: {status['can_send']}")
print(f"Time until next email: {status['remaining_cooldown']:.1f}s")
```

### Check If Email Should Be Sent
```python
should_send, reason = alert_service.should_send_email()

if should_send:
    print("Sending email...")
    alert_service.send_email_alert(image_path, fire_type='bad_fire')
else:
    print(f"Email skipped: {reason}")
```

### Send Email Immediately (Bypass Cooldown)
```python
# Force send regardless of cooldown
success = alert_service.send_email_alert(
    image_path="fire_image.jpg",
    fire_type="bad_fire",
    force=True  # ← Bypass cooldown
)

if success:
    print("Emergency email sent!")
```

---

## 📊 Cooldown Behavior Diagram

```
Fire Detected (t=0s)
   ↓
   ├─→ Check trigger mode
   ├─→ ALWAYS? → Send immediately
   ├─→ MANUAL? → Skip, wait for manual trigger
   └─→ COOLDOWN_X?
       ├─→ If (time_since_last_email >= X)? → Send, update timer
       └─→ Else? → Skip email
              ↓
              Wait for cooldown to expire
              ↓
         Next email possible

Example Timeline (COOLDOWN_60):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

t=0s:   Fire detected → 📧 Email sent #1
t=10s:  Fire detected → ⏸️  Email blocked (10s < 60s)
t=20s:  Fire detected → ⏸️  Email blocked (20s < 60s)
t=45s:  Fire detected → ⏸️  Email blocked (45s < 60s)
t=60s:  Fire detected → 📧 Email sent #2
t=75s:  Fire detected → ⏸️  Email blocked (75s - 60s = 15s < 60s)
t=120s: Fire detected → 📧 Email sent #3

Result: 3 emails in 120 seconds (vs. 4 without cooldown)
```

---

## ⚠️ Important Notes

### 1. Cooldown is Per Alert Type
```
- Each detection type has its own cooldown
- bad_fire and smoke alerts tracked separately
- If bad_fire just sent, smoke can still send
```

### 2. Timestamps Track Across Sessions
```
- Session 1: Fire detected → Email sent at t=0
- App restarts
- Session 2: Last email time reset
- Next fire → Can send immediately
```

### 3. Force Send Doesn't Reset Cooldown
```
If you use force=True at t=30s:
- Email sends immediately
- Timer updates to t=30s
- Next auto-send available at t=90s (30+60)
```

### 4. API Changes Are Temporary
```
If you use POST /api/email-trigger-set:
- Mode changes in memory only
- Reverts to environment variable on restart
- For persistent changes: Edit .env or export before running
```

---

## 🧪 Testing Email Trigger

### Option 1: Run Test Script
```bash
python3 test_email_trigger.py
```

**Output:**
```
🧪 EMAIL TRIGGER API TEST

1️⃣  Getting current email trigger status...
   ✅ Status: COOLDOWN_60
   ⏱️  Cooldown: 60s
   ...
```

### Option 2: Manual API Testing
```bash
# Check status
curl http://127.0.0.1:5000/api/email-trigger-status | jq

# Get available modes
curl http://127.0.0.1:5000/api/email-trigger-modes | jq

# Change mode
curl -X POST http://127.0.0.1:5000/api/email-trigger-set \
  -H "Content-Type: application/json" \
  -d '{"mode": "ALWAYS"}'
```

### Option 3: Trigger System Test
```bash
# With ALWAYS mode, test multiple detections
export EMAIL_TRIGGER_MODE=ALWAYS
python3 app.py

# Upload same image 5 times
# Should get 5 emails (one per upload)
```

---

## 📋 Configuration Checklist

- [ ] Check `.env` file for `EMAIL_TRIGGER_MODE` setting
- [ ] Verify email is configured (SENDER_EMAIL, ALERT_EMAIL, etc.)
- [ ] Test API endpoints are accessible
- [ ] Review current trigger mode using `/api/email-trigger-status`
- [ ] Set appropriate mode for your use case
- [ ] Test sending alert email
- [ ] Verify cooldown is working as expected

---

## 🆘 Troubleshooting

### Problem: Getting too many emails
**Solution**: Increase cooldown
```bash
export EMAIL_TRIGGER_MODE=COOLDOWN_300
# or use API to change mode
```

### Problem: Missing alerts
**Solution**: Check if in MANUAL mode or cooldown hasn't expired
```bash
curl http://127.0.0.1:5000/api/email-trigger-status | jq
# Check: can_send_now and remaining_cooldown
```

### Problem: Changes not persisting after restart
**Solution**: Use environment variable or .env file (not API)
```bash
# Wrong way (API - temporary):
curl -X POST http://localhost:5000/api/email-trigger-set \
  -d '{"mode":"COOLDOWN_300"}'

# Right way (persistent):
echo "EMAIL_TRIGGER_MODE=COOLDOWN_300" >> .env
# or
export EMAIL_TRIGGER_MODE=COOLDOWN_300
python3 app.py
```

---

## 📚 Files Reference

| File | Purpose |
|------|---------|
| `email_trigger_control.py` | Configuration manager & CLI |
| `test_email_trigger.py` | API test script |
| `services/alert_service.py` | Core trigger logic |
| `app.py` | API endpoints |

---

## ✅ Summary

| Feature | Status | Notes |
|---------|--------|-------|
| ALWAYS mode | ✅ | Every alert sent |
| COOLDOWN_60 | ✅ | Default, recommended |
| COOLDOWN_300 | ✅ | For busy areas |
| COOLDOWN_3600 | ✅ | For high-traffic zones |
| MANUAL mode | ✅ | Requires explicit trigger |
| Force send | ✅ | Bypass cooldown |
| API control | ✅ | Temporary changes |
| Persistent config | ✅ | Via environment variable |

---

**🎉 Email Trigger Control is ready to use!**  
Choose your mode and never get spam alerts again.

