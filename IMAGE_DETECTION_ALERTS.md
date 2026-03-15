# 📸 Image Detection Email Alerts

## Overview
আপনার **Image Detection** এখন **Live Camera** এর মতোই email alerts পাঠায়! 

যখনই কোনো image এ fire/smoke detect হয়, সাথে সাথে detection details সহ email আসে।

---

## Features

### ✅ What's Included in Email Alerts

```
📧 EMAIL ALERT CONTAINS:
├── 🔴 FIRE TYPE
│   ├── Bad Fire (Dangerous/Uncontrolled)
│   ├── Good Fire (Controlled/Safe)  
│   └── Smoke (Potential Threat)
├── 📊 DETECTION DETAILS
│   ├── Model Class (detected class)
│   ├── Confidence (% from model)
│   └── Danger Level (0-100)
├── 📸 SCREENSHOT
│   └── Fire highlighted with bounding box
└── 🕐 TIMESTAMP
    └── When detection occurred
```

### ✅ Alert Priority Levels

| Detection Type | Email Sent | Subject | Color |
|---|---|---|---|
| **Bad Fire** | ✅ Immediate | 🔴 ALERT: Dangerous Fire! | Red |
| **Smoke** | ✅ Immediate | 🟠 INFO: Smoke Detected | Orange |
| **High Danger** | ✅ Immediate | 🔴 ALERT | Red |
| **Good Fire** | ✅ Info | 🟢 INFO: Controlled Fire | Green |

---

## How It Works

### Step 1: Upload Image
User uploads fire/smoke image via web interface or API

### Step 2: Detection
YOLOv11 model detects fire/smoke with fuzzy classification

### Step 3: Alert Trigger
System checks detection type and danger level:
```python
if fire_type in ['bad_fire', 'smoke'] or danger_level > 60:
    # Send alert immediately
    send_email_alert(screenshot, fire_type, detection_details)
elif fire_type == 'good_fire':
    # Send info email
    send_email_alert(screenshot, fire_type, detection_details)
```

### Step 4: Email Delivery
Google SMTP sends formatted HTML email with embedded image

---

## Email Template

### Bad Fire Alert 🔴
```html
EMAIL PREVIEW:
┌──────────────────────────────┐
│ 🔴 DANGEROUS FIRE ALERT!     │
│ Fire Detection System Alert  │
├──────────────────────────────┤
│ A dangerous/uncontrolled     │
│ fire has been detected!      │
│                              │
│ 📊 DETECTION DETAILS:        │
│ Fire Type: Bad Fire          │
│ Model Class: Bad_Fire        │
│ Confidence: 0.95 (95%)       │
│ Danger Level: 85/100         │
│ Timestamp: 2026-03-09 ...    │
│ [SCREENSHOT IMAGE]           │
│ ⚠️ Please take action!       │
└──────────────────────────────┘
```

### Good Fire Alert 🟢
```html
EMAIL PREVIEW:
┌──────────────────────────────┐
│ 🟢 CONTROLLED FIRE DETECTED  │
│ Fire Detection System Alert  │
├──────────────────────────────┤
│ A safe/controlled fire has   │
│ been detected.               │
│                              │
│ 📊 DETECTION DETAILS:        │
│ Fire Type: Good Fire         │
│ Model Class: Good_Fire       │
│ Confidence: 0.85 (85%)       │
│ Danger Level: 30/100         │
│ Timestamp: 2026-03-09 ...    │
│ [SCREENSHOT IMAGE]           │
│ ℹ️ For information only      │
└──────────────────────────────┘
```

### Smoke Alert 🟠
```html
EMAIL PREVIEW:
┌──────────────────────────────┐
│ 🟠 SMOKE DETECTED            │
│ Fire Detection System Alert  │
├──────────────────────────────┤
│ Smoke has been detected by   │
│ the monitoring system.       │
│                              │
│ 📊 DETECTION DETAILS:        │
│ Fire Type: Smoke             │
│ Model Class: Smoke           │
│ Confidence: 0.40 (40%)       │
│ Danger Level: 70/100         │
│ Timestamp: 2026-03-09 ...    │
│ [SCREENSHOT IMAGE]           │
│ ⚠️ Potential threat detected │
└──────────────────────────────┘
```

---

## Testing the Feature

### Method 1: Web Interface (Easiest)
```
1. Open: http://127.0.0.1:5000
2. Click "Upload Image" button
3. Select fire/smoke image
4. Click "Detect"
5. Check email: sakibahamed23k@gmail.com
   - Alert should arrive within 1-2 seconds!
```

### Method 2: Using Python Script
```bash
python test_image_alert.py
```

### Method 3: Using cURL
```bash
curl -X POST -F "file=@fire_image.jpg" http://127.0.0.1:5000/detect-image
# Check email immediately after
```

### Method 4: Using Python Requests
```python
import requests

with open('fire_image.jpg', 'rb') as f:
    response = requests.post(
        'http://127.0.0.1:5000/detect-image',
        files={'file': f}
    )
# Email should arrive now!
```

---

## Configuration

### Email Settings (.env file)
```env
# Gmail Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
ALERT_EMAIL=recipient@gmail.com
```

### Alert Thresholds (in app.py detect_image route)
```python
# Current settings:
if fire_type in ['bad_fire', 'smoke'] or danger_level > 60:
    send_alert()  # High priority - immediate
elif fire_type == 'good_fire':
    send_alert()  # Info only
```

---

## Detection Details Explained

### Fire Type
- **bad_fire** 🔴: Large, uncontrolled, dangerous fire
- **good_fire** 🟢: Small, controlled, safe fire (campfire, event)
- **smoke** 🟠: Smoke detected (potential danger sign)

### Confidence
- **0.00 - 0.50** (0-50%): Low confidence detection
- **0.50 - 0.80** (50-80%): Medium confidence
- **0.80 - 1.00** (80-100%): High confidence (trust model)

### Danger Level (Fuzzy Output)
- **0-30**: Safe/Controlled fire
- **30-60**: Medium risk/Uncertain
- **60-100**: High risk/Dangerous fire

---

## Real-World Examples

### Example 1: Campfire (Safe)
```
Image: Campfire photo
Detection: Good_Fire, 0.88 conf
Danger: 22/100
Email Alert: ✅ Info email (green)
Body: "Controlled fire detected - safe"
```

### Example 2: Forest Fire (Dangerous)  
```
Image: Large wildfire
Detection: Bad_Fire, 0.95 conf
Danger: 88/100
Email Alert: ✅ Urgent alert (red)
Body: "Dangerous fire detected - take action!"
```

### Example 3: Smoke (Warning)
```
Image: Smoke plume
Detection: Smoke, 0.45 conf
Danger: 72/100
Email Alert: ✅ Alert (orange)
Body: "Smoke detected - potential threat"
```

---

## Troubleshooting

### Email not arriving?
```
❌ Problem: No email received
✅ Solutions:
   1. Check ALERT_EMAIL in .env is correct
   2. Check .env SENDER_EMAIL/PASSWORD are set
   3. Check Flask console for errors
   4. Verify image has fire/smoke (small objects may not detect)
   5. Try uploading different image
```

### Wrong detection type?
```
❌ Problem: Campfire detected as "bad_fire"
✅ Solutions:
   1. The fuzzy classifier may need tuning
   2. Try image with clearer campfire
   3. Check model confidence - if <50%, might be misclassified
```

### Screenshot not in email?
```
❌ Problem: Email has no image attachment
✅ Solutions:
   1. Check if image_path is valid
   2. Check permissions on static/alerts/ folder
   3. Check email client settings (may block images)
```

---

## File Structure

```
fire-web (copy)/
├── app.py                          # ✨ Updated: detect_image route
├── services/
│   ├── alert_service.py            # ✨ Enhanced: email template
│   ├── detector.py                 # Fire detection logic
│   └── fuzzy_classifier.py         # Fuzzy classification
├── static/
│   ├── uploads/                    # User uploaded images
│   ├── results/                    # Detected & annotated images
│   └── alerts/                     # Email alert screenshots
├── .env                            # Email configuration
└── test_image_alert.py             # ✨ New: Test script
```

---

## Advanced Features Coming Soon 🚀

- [ ] Multiple recipient emails
- [ ] Alert scheduling (don't alert between hours X-Y)
- [ ] Detection history dashboard
- [ ] Confidence threshold customization
- [ ] Danger level recalibration

---

## Summary

✅ **Image detection** এখন **Live camera** এর মতোই email alerts পাঠায়  
✅ সব detection type (Good Fire, Bad Fire, Smoke) covered  
✅ Detailed info সহ: Confidence, Danger Level, Screenshot  
✅ Color-coded emails: Red/Green/Orange based on severity  
✅ Ready for **immediate testing**!

**Quick Start:**
1. Go to http://127.0.0.1:5000
2. Upload fire/smoke image
3. Check email → Alert received! 🎉
