# 🎯 Detection Configuration - Customize Confidence Thresholds

## 📝 Edit this file to change detection sensitivity

```python
# File: app.py (lines 30-47)

# IMAGE DETECTION
detector = FireDetector(
    model_path=os.getenv('MODEL_PATH', 'models/infernoguard_best.pt'),
    conf=0.35,  # ← CHANGE THIS for images (0.1 to 0.5)
    iou=0.40,
    opacity=0.99
)

# VIDEO DETECTION
detector_video = FireDetector(
    model_path=os.getenv('MODEL_PATH', 'models/infernoguard_best.pt'),
    conf=0.20,  # ← CHANGE THIS for videos (0.1 to 0.5)
    iou=0.40,
    opacity=0.99
)

# LIVE CAMERA DETECTION
detector_live = FireDetector(
    model_path=os.getenv('MODEL_PATH', 'models/infernoguard_best.pt'),
    conf=0.25,  # ← CHANGE THIS for live camera (0.1 to 0.5)
    iou=0.40,
    opacity=0.99
)
```

---

## 🔧 Confidence Threshold Guide

### Recommended Values:

```
Image Detection:
  - 0.35 (Default) ← Best for general images
  - 0.25 (Sensitive) ← If missing some fire
  - 0.15 (Very Sensitive) ← Catch faint fire/smoke

Video Detection:
  - 0.20 (Default) ← Good frame-by-frame
  - 0.15 (Sensitive) ← For harder-to-detect videos
  - 0.10 (Very Sensitive) ← Maximum detection

Live Camera:
  - 0.25 (Default) ← Real-time monitoring
  - 0.20 (Sensitive) ← More alerts
  - 0.15 (Very Sensitive) ← Maximum real-time detection
```

---

## 📊 What Each Setting Controls

| Setting | Use Case | Range |
|---------|----------|-------|
| **conf=0.35** | High precision, fewer false alarms | 0.30-0.40 |
| **conf=0.25** | Balanced, good for videos | 0.20-0.35 |
| **conf=0.20** | Good sensitivity, some false alarms | 0.15-0.25 |
| **conf=0.10** | Maximum sensitivity, more false alarms | 0.05-0.15 |

---

## 🚀 How to Change Settings

### Step 1: Edit app.py
```bash
nano app.py
```

### Step 2: Find the detector definitions (around line 30)

### Step 3: Change the `conf` values:
- Lower value = More sensitive (catches weaker signals)
- Higher value = Less sensitive (fewer false alarms)

### Step 4: Save and restart
```bash
pkill -9 -f "python app.py"
cd "/home/sakib/data/fire-web (4th copy)" && python app.py
```

---

## 🎥 Video Detection Not Working?

Try lowering from 0.20 to 0.10:

```python
detector_video = FireDetector(
    model_path=os.getenv('MODEL_PATH', 'models/infernoguard_best.pt'),
    conf=0.10,  # Changed from 0.20
    iou=0.40,
    opacity=0.99
)
```

---

## 📱 Live Camera Not Detecting?

Try lowering from 0.25 to 0.15:

```python
detector_live = FireDetector(
    model_path=os.getenv('MODEL_PATH', 'models/infernoguard_best.pt'),
    conf=0.15,  # Changed from 0.25
    iou=0.40,
    opacity=0.99
)
```

---

## ⚡ Quick Presets

### Conservative (Fewer False Alarms)
```python
detector:       conf=0.45
detector_video: conf=0.35
detector_live:  conf=0.40
```

### Balanced (Default)
```python
detector:       conf=0.35
detector_video: conf=0.20
detector_live:  conf=0.25
```

### Sensitive (Max Detection)
```python
detector:       conf=0.15
detector_video: conf=0.10
detector_live:  conf=0.15
```

### Very Sensitive (Catch Everything)
```python
detector:       conf=0.05
detector_video: conf=0.05
detector_live:  conf=0.05
```

---

## 📋 Current Settings

```
✓ Image Detection: conf=0.35
✓ Video Detection: conf=0.20  ← Lower for better video detection
✓ Live Detection:  conf=0.25
```

---

## 💡 Tips

✅ **Video too sensitive?** → Increase conf from 0.20 to 0.30  
✅ **Video not detecting?** → Lower conf from 0.20 to 0.10  
✅ **Live camera lag?** → Keep conf at 0.20-0.30  
✅ **Too many false alarms?** → Increase conf to 0.40-0.50  

---

## 🔄 After Changing Settings

Always restart the server:
```bash
pkill -9 -f "python app.py"
cd "/home/sakib/data/fire-web (4th copy)" && python app.py
```

Then test with your videos/images again.
