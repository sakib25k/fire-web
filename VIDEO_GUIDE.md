# 🎥 Video Processing & Email Alerts Guide

## ✅ Video Feature - Now with Email Alerts!

আপনার সিস্টেমে এখন **ভিডিও processing** + **Email alerts** সব কিছু আছে।

---

## 📹 ভিডিও Upload করলে কি হয়?

### Step-by-Step Process:

```
1. ভিডিও Upload করুন
       ↓
2. প্রতিটি Frame এ Fire/Smoke Detection চলে
       ↓
3. যদি Detection পাওয়া যায় → Email পাঠায়
       ↓
4. Output video তৈরি হয় (সব Detections সহ)
       ↓
5. Web UI তে দেখতে পাবেন (সবগুলো বাক্স)
```

---

## 🎯 Email Alert - Video এর জন্য

### Example 1: প্রথম Fire পাওয়া গেলে

```
To: sakibahamed23k@gmail.com
Subject: 🔴 VIDEO ALERT: Fire Detected!

FIRE detected in video

📊 Video Processing Summary:
• Total Frames Processed: 240
• Total Detections: 15
• Detection Breakdown:
  - fire: 15

🎬 Processed video with bounding boxes is available.
```

### Example 2: Fire + Smoke দুটোই থাকলে

```
To: sakibahamed23k@gmail.com
Subject: 🔴 VIDEO ALERT: Fire AND Smoke Detected!

Both FIRE and SMOKE detected in video
Fire detections: 8
Smoke detections: 22

📊 Video Processing Summary:
• Total Frames Processed: 300
• Total Detections: 30
• Detection Breakdown:
  - fire: 8
  - smoke: 22
```

### Example 3: শুধু Smoke থাকলে

```
To: sakibahamed23k@gmail.com
Subject: 🟠 VIDEO ALERT: Smoke Detected!

SMOKE detected in video
Total smoke detections: 18
```

---

## 🎬 Video Processing Features

| Feature | Image | Video |
|---------|-------|-------|
| **Detection** | ✅ এক বার | ✅ প্রতিটি Frame |
| **Email Alert** | ✅ পাঠায় | ✅ পাঠায় |
| **Bounding Box** | ✅ দেখায় | ✅ দেখায় |
| **Output** | JPG Image | MP4 Video |
| **Processing Time** | সেকেন্ড | মিনিট (ভিডিও দৈর্ঘ্য অনুযায়ী) |

---

## 🚀 ভিডিও Upload করতে:

### Option 1: Web UI দিয়ে

```
1. যান: http://127.0.0.1:5000/
2. "Video Upload" সেকশনে ক্লিক করুন
3. ভিডিও ফাইল বেছে নিন (.mp4, .avi, .mov etc.)
4. Upload করুন
5. Processing হবে...
6. Results দেখা যাবে
```

### Option 2: Command দিয়ে (curl)

```bash
curl -X POST -F "file=@my_video.mp4" http://127.0.0.1:5000/detect-video
```

---

## 📊 Video Processing Summary - Output

আপনি এমন Response পাবেন:

```json
{
  "kind": "video",
  "output_path": "static/results/abc123.mp4",
  "summary": {
    "frames_processed": 240,
    "total_detections": 15,
    "class_detections": {
      "fire": 15
    }
  }
}
```

**Meaning:**
- ✓ 240 টি frames process হয়েছে
- ✓ মোট 15 টি fire detection পাওয়া গেছে
- ✓ Output video: `abc123.mp4`

---

## 📋 Supported Video Formats

```
✅ MP4   (.mp4)
✅ AVI   (.avi)
✅ MOV   (.mov)
✅ MKV   (.mkv)
✅ FLV   (.flv)
✅ WebM  (.webm)
✅ M4V   (.m4v)
```

---

## ⚡ Performance Tips

### Small Videos (< 1 minute):
- Processing time: 10-30 seconds
- Good for quick tests

### Medium Videos (1-5 minutes):
- Processing time: 1-2 minutes
- Standard use case

### Large Videos (> 5 minutes):
- Processing time: 5+ minutes
- May take longer depending on resolution

---

## 🎯 Key Differences: Image vs Video

### Image Upload:
```
1 image → 1 detection → 1 email (if fire/smoke found)
```

### Video Upload:
```
Multiple frames → Multiple detections → 1 email (summary)
```

---

## 📧 Email Summary Logic

ভিডিওর ক্ষেত্রে email.একবার পাঠায়, যাতে থাকে:

✅ কত frames process হয়েছে  
✅ মোট কতগুলো detection পাওয়া গেছে  
✅ কোন কোন objects detect হয়েছে  
✅ প্রতিটি object এর Count  

---

## 🎬 Live Example

### আপনার 30 সেকেন্ডের ভিডিও upload করলে:

```
📹 Input: fire_video.mp4 (30 sec, 25fps = 750 frames)

Processing:
├─ Frame 1: No detection
├─ Frame 2: Fire detected (65% confidence) ✓
├─ Frame 3: Fire detected (72% confidence) ✓
├─...
└─ Frame 750: Smoke detected (45% confidence) ✓

Output Summary:
├─ Total Frames: 750
├─ Total Detections: 45
└─ Breakdown:
   ├─ Fire: 30
   └─ Smoke: 15

📧 Email Sent:
Subject: 🔴 VIDEO ALERT: Fire AND Smoke Detected!
+ Detection summary
+ Video with all bounding boxes
```

---

## ✨ Latest Updates

✅ **Video Email Alerts**: ভিডিওতে fire/smoke পাওয়া গেলে email পাঠায়  
✅ **Highest Confidence**: প্রতি frame এ শুধু strongest detection রাখা হয়  
✅ **Summary Stats**: Email এ সব detection এর count দেখা যায়  
✅ **Output Video**: সব detections এর সাথে output MP4 তৈরি হয়  

---

## 🔧 Configuration

`.env` file এ এই settings আছে:

```env
SMTP_SERVER=smtp.gmail.com
SENDER_EMAIL=sakibahamed33@gmail.com
ALERT_EMAIL=sakibahamed23k@gmail.com
EMAIL_TRIGGER_MODE=ALWAYS
```

---

## 📚 Usage Examples

### Example 1: 3-minute fire video upload

```
1. Go to: http://127.0.0.1:5000/
2. Click "Video Upload"
3. Select my_fire_video.mp4 (3 min)
4. Click Upload
5. Wait... (1-2 minutes processing)
6. ✅ Email arrives with summary
7. 🎬 VideoResult loads with all detections
```

### Example 2: Check detection history

```
All processed videos saved in:
→ static/results/
```

---

## 🆘 Troubleshooting

### ❌ "Video not supported"
→ ব্যবহার করুন: .mp4 or .avi

### ❌ "Processing timeout"
→ ছোট video চেষ্টা করুন (1-2 min)

### ❌ "Email not sent"
→ `.env` এ correct credentials আছে কিনা চেক করুন

### ❌ "No detections found"
→ ভিডিওতে clear fire/smoke নেই, এটাই নর্মাল

---

## 📱 Next Steps

1. **Test with Video**: Any video upload করুন
2. **Check Email**: sakibahamed23k@gmail.com চেক করুন
3. **Review Output**: Web UI তে results দেখুন
4. **Adjust Settings**: প্রয়োজনে threshold পরিবর্তন করুন

---

## 🎥 Summary

```
ভিডিও upload → প্রতিটি frame এ detection
                ↓
           Alert email পাঠায়
                ↓
           Output video তৈরি হয়
                ↓
           Web UI তে সব দেখতে পারবেন
```

**System Ready:** ✅  
**Video Support:** ✅  
**Email Alerts:** ✅  

যান, ভিডিও upload করুন! 🚀
