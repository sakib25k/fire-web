# 🚨 Fire Detection Alert System - Setup Guide

## Features
✅ Email alerts with annotated fire detection images
✅ SMS alerts for dangerous fire detection
✅ Automatic fire classification (good fire vs bad fire)
✅ Works with images, videos, and live camera
✅ Easy setup with .env file

---

## Step 1: Configure Email (Gmail Recommended)

### Setup Gmail:
1. Go to https://myaccount.google.com/security
2. Enable **2-Step Verification**
3. Generate **App Password**:
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and "Windows Computer" (or your OS)
   - Copy the 16-character app password

### Update `.env` file:
```
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your-gmail@gmail.com
SENDER_PASSWORD=your-16-char-app-password
ALERT_EMAIL=where-to-send-alerts@example.com
```

**Note:** Use the 16-character password (not your Gmail password)

---

## Step 2: Setup SMS Alerts (Optional - Twilio)

### Get Twilio Account:
1. Sign up at https://www.twilio.com/console
2. Get your **Account SID**
3. Get your **Auth Token**
4. Get a **Twilio Phone Number** (format: +1234567890)
5. Add your **Alert Phone** (format: +9876543210)

### Update `.env` file:
```
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE=+1234567890
ALERT_PHONE=+9876543210
```

---

## Step 3: Create `.env` File

Copy `.env.example` to `.env` and fill in your details:

```bash
cp .env.example .env
```

Then edit `.env` with your email and SMS credentials.

---

## Step 4: Run the Application

```bash
cd /home/sakib/Desktop/fire-web
python app.py
```

Open your browser: **http://127.0.0.1:5000**

---

## How It Works

### Fire Detection:
- **Bad Fire**: House fire, wild fire, uncontrolled fire → 🚨 **ALERT SENT**
- **Good Fire**: Campfire, controlled fire → ✅ No alert

### Alert System:
1. When **BAD FIRE** detected:
   - 📧 Email sent with annotated image
   - 📱 SMS alert sent (if configured)
   - Alert spam prevention (max 1 alert per 60 seconds)

2. Upload Image/Video:
   - Detection runs automatically
   - Alert triggers if bad fire found

3. Live Camera:
   - Real-time detection
   - Alert triggers immediately when bad fire appears

---

## Alert Email Content

Email includes:
- 🚨 Alert level (DANGEROUS/SAFE)
- 📊 Detection details (confidence %, fire type)
- 🖼️ Annotated image with bounding boxes
- ⏰ Timestamp of detection
- 📍 Model information

---

## Testing

### Test Email:
Upload an image with fire and check your email inbox

### Test SMS:
Make sure Twilio is configured and phone number is valid

### Without Email/SMS:
System works fine - just shows detections without alerts

---

## Troubleshooting

### Email Not Working?
1. Check `.env` credentials
2. Verify Gmail 2FA is enabled
3. Check spam folder
4. Review app logs in terminal

### SMS Not Working?
1. Verify Twilio credentials
2. Check phone number format (+1234567890)
3. Ensure SMS balance in Twilio account

### Model Not Found?
Place your `infernoguard_best.pt` file in `models/infernoguard_best.pt`

---

## File Structure

```
fire-web/
├── app.py
├── .env (create this with your settings)
├── .env.example (template)
├── requirements.txt
├── models/
│   └── infernoguard_best.pt (your YOLOv8 model)
├── services/
│   ├── detector.py (fire detection + classification)
│   ├── alert_service.py (email + SMS)
│   ├── camera_utils.py (live camera)
│   └── video_utils.py (video processing)
├── templates/
│   ├── index.html
│   ├── result.html
│   └── live_camera.html
└── static/
    ├── uploads/
    └── results/
```

---

## Security Notes

⚠️ **Never commit `.env` file to git** (add to .gitignore)

⚠️ Keep credentials safe - use environment variables

⚠️ For production: Use stronger SMTP/SMS providers

---

## Support

For issues:
1. Check terminal logs
2. Verify .env configuration
3. Check email/SMS provider settings
4. Ensure model file exists at models/best.pt

---

**🎉 Your Fire Detection Alert System is Ready!**
