# 📧 Email Alert System - Complete Setup & Usage Guide

## ✅ System Status

Your email alert system is **FULLY CONFIGURED** and **WORKING** ✅

```
✓ Gmail Credentials: sakibahamed33@gmail.com
✓ Alert Email: sakibahamed23k@gmail.com  
✓ Email Trigger Mode: ALWAYS (sends every alert)
✓ Server Status: Running on http://127.0.0.1:5000
✓ Connection Test: PASSED
```

---

## 🎯 How Email Alerts Work

### **Scenario 1: Fire Detected**
```
Upload Image → Model detects Fire → Email sent
Subject: 🔴 ALERT: Fire Detected!
Content:
  • Detection type: FIRE
  • Confidence: X.X%
  • Image with bounding box (attached)
```

### **Scenario 2: Smoke Detected**
```
Upload Image → Model detects Smoke → Email sent
Subject: 🟠 ALERT: Smoke Detected!
Content:
  • Detection type: SMOKE
  • Confidence: X.X%
  • Image with bounding box (attached)
```

### **Scenario 3: Both Fire AND Smoke Detected**
```
Upload Image → Model detects Fire + Smoke → Email sent
Subject: 🔴 ALERT: Fire AND Smoke Detected!
Content:
  • Detection types: FIRE + SMOKE
  • Fire Confidence: X.X%
  • Smoke Confidence: X.X%
  • Image with bounding box (attached)
```

### **Scenario 4: No Detection**
```
Upload Image → No fire/smoke detected → No email sent
Result: Shows on web UI only
```

---

## 📋 Email Content Details

### Email Includes:
1. **Clear Subject Line** - Indicates what was detected
2. **Detection List** - Each object detected with confidence
3. **HTML Formatted Body** - Professional and readable
4. **Bounding Box Image** - The uploaded image with detection boxes (attached)

### Example Email Structure:
```
To: sakibahamed23k@gmail.com
From: sakibahamed33@gmail.com
Subject: 🔴 ALERT: Fire AND Smoke Detected!

---HTML BODY---
🔴 ALERT: Fire AND Smoke Detected!

FIRE has been detected in the uploaded image.

📊 Detected Objects:
• Fire - 78.5% confidence
• Smoke - 65.3% confidence

🖼️ Please see the attached image with bounding boxes 
   for visual confirmation.

If this is a false alarm, you can ignore this email.

---ATTACHMENT---
Image file: result_XXXXX.jpg (with bounding boxes)
```

---

## 🔧 Current Configuration (.env)

```env
# Email Settings
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=sakibahamed33@gmail.com
SENDER_PASSWORD=zbkg sikv cyar eqsg  ← App-specific password
ALERT_EMAIL=sakibahamed23k@gmail.com
EMAIL_TRIGGER_MODE=ALWAYS  ← Sends every alert
```

### Email Trigger Modes Explained:

| Mode | What Happens | Use Case |
|------|-------------|----------|
| **ALWAYS** | Email for every detection | ✅ Current |
| COOLDOWN_60 | Max 1 email per 60 seconds | High-traffic areas |
| COOLDOWN_300 | Max 1 email per 5 minutes | Reduce spam |
| COOLDOWN_3600 | Max 1 email per hour | Daily summary |
| MANUAL | No auto-emails | Admin review only |

---

## 🧪 Testing the System

### Test 1: Email Configuration
```bash
python test_email_setup.py
```
✅ Result: Test email should arrive in inbox

### Test 2: Fire Detection Emails
```bash
python test_fire_detection_email.py
```
This will:
- Upload test images
- Trigger detections
- Send alert emails
- Show what to expect

---

## 🌐 Using the Web UI

### Step 1: Go to Homepage
```
http://127.0.0.1:5000/
```

### Step 2: Upload Image/Video
- Click upload button
- Select image or video file
- Large files are OK (videos will be processed)

### Step 3: Wait for Processing
- Model processes the upload
- Detections shown on result page
- Email sent automatically (if fire/smoke detected)

### Step 4: Check Results
```
Web UI Shows:
✓ Annotated image with bounding boxes
✓ Detection confidence levels
✓ Decision (alert/safe)

Email Contains:
✓ Same annotated image
✓ Clear detection message
✓ Confidence levels
```

---

## 📊 Detection Flow

```
┌─────────────────────────────────────────────────┐
│ User Uploads Image/Video                        │
└─────────────────┬───────────────────────────────┘
                  ↓
┌─────────────────────────────────────────────────┐
│ Model Processes (conf=0.35)                     │
│ • Fire Detection: 71.7% mAP                     │
│ • Smoke Detection: 82.9% mAP                    │
└─────────────────┬───────────────────────────────┘
                  ↓
┌─────────────────────────────────────────────────┐
│ Analyze Results                                 │
│ ├─ Fire detected? → Track ✓                     │
│ ├─ Smoke detected? → Track ✓                    │
│ └─ Both? → Combine message                      │
└─────────────────┬───────────────────────────────┘
                  ↓
           ┌──────┴──────┐
           ↓             ↓
      Fire/Smoke?    Only False Alarms?
           ✓             ✗
           ↓             ↓
    ┌──────────┐    No Email
    │ Send      │    Display
    │ Email(s)  │    Only
    └──────────┘
           ↓
    ├─ Subject Line
    ├─ Detection List
    ├─ Confidence %
    ├─ Bounding Box Image
    └─ HTML Formatted

    📧 → inbox
```

---

## ⚡ Quick Start Commands

### Start the System:
```bash
cd "/home/sakib/data/fire-web (4th copy)"
python app.py
```

### Check Email Settings:
```bash
python test_email_setup.py
```

### Test Fire Detection Emails:
```bash
python test_fire_detection_email.py
```

### View Server Logs:
```bash
# Check background terminal for logs
# Or use: curl -s http://127.0.0.1:5000/
```

---

## 🔐 Security Notes

✓ Gmail App-Specific Password (not actual password)  
✓ Credentials stored in .env (not in code)  
✓ SMTP over TLS encryption  
✓ Separate sender and alert email for monitoring  

---

## 🆘 Troubleshooting

### Email Not Sending?

**Check 1: Is Gmail configured?**
```bash
python test_email_setup.py
```

**Check 2: Is server running?**
```bash
curl http://127.0.0.1:5000/
```

**Check 3: Check .env file**
```bash
cat .env | grep EMAIL
```

### Lost Emails?

- Check **Spam/Promotions** folder
- Verify **ALERT_EMAIL** in .env
- Check Gmail allows "Less Secure Apps"

### Want to Change Email Address?

Edit `.env`:
```env
ALERT_EMAIL=new-email@gmail.com
```

Then restart:
```bash
pkill -f "python app.py"
python app.py
```

---

## 📱 Email Examples

### Fire Detected:
```
To: sakibahamed23k@gmail.com
Subject: 🔴 ALERT: Fire Detected!

FIRE has been detected in the uploaded image.

📊 Detected Objects:
• Fire - 67.8% confidence

[Attached: Image with bounding box]
```

### Smoke Detected:
```
To: sakibahamed23k@gmail.com
Subject: 🟠 ALERT: Smoke Detected!

SMOKE has been detected in the uploaded image.

📊 Detected Objects:
• Smoke - 45.2% confidence

[Attached: Image with bounding box]
```

### Both Fire and Smoke:
```
To: sakibahamed23k@gmail.com
Subject: 🔴 ALERT: Fire AND Smoke Detected!

Both FIRE and SMOKE have been detected in the uploaded image.

📊 Detected Objects:
• Fire - 72.5% confidence
• Smoke - 89.1% confidence

[Attached: Image with bounding box]
```

---

## 📈 Performance Details

| Metric | Current Setting | Value |
|--------|-----------------|-------|
| **Confidence Threshold** | conf=0.35 | Balanced (Official) |
| **Email Trigger Mode** | EMAIL_TRIGGER_MODE | ALWAYS |
| **Fire Detection** | Smoke mAP50 | 82.9% (Excellent) |
| **Smoke Detection** | Fire mAP50 | 71.7% (Strong) |
| **Response Time** | Avg Processing | < 5 seconds |
| **Image Size** | Max Supported | No limit |

---

## ✨ Features Summary

✅ **Automatic Emails** - Fire/Smoke detection → Email  
✅ **Bounding Boxes** - Visual confirmation with boxes  
✅ **Confidence Scores** - Know how certain detection is  
✅ **Multiple Detections** - Fire + Smoke in one email  
✅ **Web UI** - Upload and view results instantly  
✅ **History** - All results saved locally  
✅ **Mobile Friendly** - Responsive web design  

---

## 🚀 Next Steps

1. ✅ **Email configured** - Start uploading images!
2. Upload test images through web UI
3. Check emails for detections
4. Adjust settings if needed
5. Deploy to production when ready

---

**System Ready!** 🎉
- Web UI: http://127.0.0.1:5000/
- Test Email: python test_email_setup.py
- All features active ✓
