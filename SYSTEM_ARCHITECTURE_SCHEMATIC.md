# 🔥 COMPLETE SYSTEM ARCHITECTURE SCHEMATIC

**Fire & Smoke Detection System - Complete Flow**

---

## 🎯 HIGH-LEVEL SYSTEM DIAGRAM

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          USER INTERFACE (Web Browser)                        │
│                  http://127.0.0.1:5000/ (Flask Application)                 │
│                                                                              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐                 │
│  │ Upload Image │    │Upload Video  │    │ Live Camera  │                 │
│  │  (JPG/PNG)   │    │  (MP4/AVI)   │    │  (Streaming) │                 │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘                 │
└─────────┼──────────────────┼──────────────────┼───────────────────────────┘
          │                  │                  │
          │ POST /detect-image   POST /detect-video   POST /start-camera
          │                  │                  │
          ↓                  ↓                  ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                         FLASK APPLICATION (app.py)                          │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │  Route Handlers:                                                      │  │
│  │  • /detect-image → Saves file → Calls detector.predict_image()     │  │
│  │  • /detect-video → Saves file → Calls process_video()              │  │
│  │  • /start-camera → Initializes CameraStream                        │  │
│  │  • /video-feed   → Streams MJPEG from camera buffer                │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│  Directories:                                                               │
│  • static/uploads/ ← Input files stored here                              │
│  • static/results/ ← Output annotations stored here                       │
│  • static/alerts/  ← Screenshot alerts stored here                        │
└─────────────────────────────────────────────────────────────────────────────┘
                    │                    │                    │
                    ↓                    ↓                    ↓
        ┌──────────────────────────────────────────────────┐
        │        FIRE DETECTOR (services/detector.py)       │
        │                                                   │
        │  YOLOv8m Model: models/yolov8m.pt (49.7 MB)     │
        │  ├─ 80 COCO classes                             │
        │  ├─ 640x640 input                               │
        │  ├─ Confidence threshold: 0.03 (3%)             │
        │  ├─ IOU threshold: 0.40 (40%)                   │
        │  └─ Outputs: Bounding boxes + confidence        │
        │                                                   │
        │  Processes:                                      │
        │  1. predict_image() → Batch inference           │
        │  2. predict_frame() → Single frame inference    │
        │                                                   │
        │  Outputs for each detection:                    │
        │  ├─ class: Detected object class                │
        │  ├─ confidence: 0.0-1.0 model confidence       │
        │  ├─ x1, y1, x2, y2: Bounding box coordinates  │
        │  └─ Passed to Fuzzy Classifier                 │
        └──────────────────────────────────────────────────┘
                            ↓
        ┌──────────────────────────────────────────────────┐
        │     FUZZY LOGIC CLASSIFIER                        │
        │     (services/fuzzy_classifier.py)                │
        │                                                   │
        │     8 Fuzzy Rules Engine:                        │
        │     ┌─ Rule 1: High Conf + Large + High Conc    │
        │     ├─ Rule 2: High Conf + Large + Med Conc     │
        │     ├─ Rule 3: High Conf + Medium Area          │
        │     ├─ Rule 4: Medium Confidence (any)          │
        │     ├─ Rule 5: Small + Low Conf + Low Conc      │
        │     ├─ Rule 6: High Concentration               │
        │     ├─ Rule 7: Med Conf + Large Area            │
        │     └─ Rule 8: Narrow + High Concentration      │
        │                                                   │
        │     Inputs (per detection):                      │
        │     ├─ Confidence: 0-1 (model confidence)       │
        │     ├─ BBox Area: 0-100% (% of frame)          │
        │     ├─ Aspect Ratio: W/H (shape)                │
        │     └─ Concentration: 0-100% (compactness)      │
        │                                                   │
        │     Output:                                      │
        │     ├─ fire_type: "bad_fire" / "uncertain" /    │
        │     │              "good_fire"                   │
        │     ├─ danger_level: 0-100                       │
        │     └─ confidence: Original model confidence     │
        └──────────────────────────────────────────────────┘
                            ↓
        ┌──────────────────────────────────────────────────┐
        │        ANNOTATION ENGINE                          │
        │                                                   │
        │  For Each Detection:                            │
        │  ├─ Draw Bounding Box                           │
        │  │  ├─ RED (bad_fire, danger > 65)             │
        │  │  ├─ YELLOW (uncertain, 30 < danger ≤ 65)   │
        │  │  └─ ORANGE (good_fire, danger < 35)       │
        │  │                                               │
        │  ├─ Add Label Text:                             │
        │  │  Format: "[Type]: [Conf] (D:[Danger])"      │
        │  │  Example: "bad_fire: 0.89 (D:85)"          │
        │  └─                                              │
        │  Output Frame/Image with annotations            │
        └──────────────────────────────────────────────────┘
                            ↓
                    ┌───────┴────────┐
                    ↓                ↓
        ┌──────────────────┐  ┌──────────────────┐
        │    SAVE OUTPUT   │  │  ALERT SYSTEM    │
        ├──────────────────┤  ├──────────────────┤
        │ Image Detection: │  │  if danger > 60: │
        │ results/[uuid]   │  │  ├─ Save screenshot
        │ .jpg             │  │  ├─ Send Email Alert
        │                  │  │  ├─ Send WhatsApp Alert
        │ Video Detection: │  │  └─ Apply cooldown (60s)
        │ results/[uuid]   │  └──────────────────┘
        │ .mp4             │
        └──────────────────┘
```

---

## 📊 DECISION TREE FOR DETECTION

```
Input Frame / Image
    ↓
[YOLOv8m Inference]
    ↓
Detected Objects? 
    ├─ NO → Return "No detections"
    └─ YES ↓
        For Each Detection:
            ↓
        Calculate Features:
        ├─ Bounding box area (% of frame)
        ├─ Aspect ratio (W/H)
        └─ Fire concentration (shape compactness)
            ↓
        [Fuzzy Logic Classification]
        ├─ Rule 1 Triggers? → BAD_FIRE (80-100 danger)
        ├─ Rule 2 Triggers? → BAD_FIRE (75-95 danger)
        ├─ Rule 3 Triggers? → UNCERTAIN (45-65 danger)
        ├─ Rule 4 Triggers? → UNCERTAIN (40-60 danger)
        ├─ Rule 5 Triggers? → GOOD_FIRE (5-30 danger)
        ├─ Rule 6 Triggers? → BAD_FIRE (85-100 danger)
        ├─ Rule 7 Triggers? → BAD_FIRE (70-95 danger)
        └─ Rule 8 Triggers? → BAD_FIRE (90-100 danger)
            ↓
        [Determine Fire Type]
        danger_level > 65?
            ├─ YES: fire_type = "bad_fire" → ALERT! 🔴
            ├─ 30 < danger ≤ 65: fire_type = "uncertain" → MONITOR ⚠️
            └─ danger < 30: fire_type = "good_fire" → INFO 🟠
            ↓
        [Create Annotation]
        bbox_color = RED/YELLOW/ORANGE based on danger_level
        label = "{fire_type}: {conf:.2f} (D:{danger:.0f})"
            ↓
        [Draw on Frame/Image]
        ├─ Rectangle (x1,y1,x2,y2) with bbox_color
        ├─ Label text above box
        └─ Return annotated frame
            ↓
        [Alert Decision]
        danger_level > 60?
            ├─ YES:
            │   ├─ Check cooldown (60s)
            │   ├─ If allowed:
            │   │   ├─ Save screenshot
            │   │   ├─ Send Email Alert
            │   │   ├─ Send WhatsApp Alert
            │   │   └─ Record timestamp
            │   └─ Else: Block (cooldown active)
            └─ NO: No alert
                ↓
        Return: (annotated_frame, detections_list)
```

---

## 🔄 IMAGE PROCESSING PIPELINE

```
IMAGE INPUT (JPG/PNG max 50MB)
    ↓
[Load with cv2.imread()]
    ↓ (BGR format)
[Convert BGR → RGB]
    ↓
[YOLOv8m Inference on 640x640]
    ├─ Backbone extraction
    ├─ Feature pyramid network
    ├─ Decoupled detection head
    └─ NMS post-processing
    ↓ (Get: boxes, confidences)
[For each detection]:
    ├─ Extract bbox coordinates
    ├─ Calculate fuzzy inputs
    ├─ Apply fuzzy rules
    ├─ Determine fire type
    └─ Draw annotation
    ↓
[Annotated Image Ready]
    ├─ Bounding boxes drawn
    ├─ Labels added
    └─ Color-coded severity
    ↓
[Save Output (JPEG)]
    └─ static/results/[uuid].jpg
    ↓
[Return to Web Interface]
    └─ Display with detection details
        ├─ Alert sent? (if danger > 60)
        ├─ Detections count
        ├─ Fire type breakdown
        └─ Danger levels
```

---

## 🎬 VIDEO PROCESSING PIPELINE

```
VIDEO INPUT (MP4/AVI max 500MB)
    ↓
[Open with cv2.VideoCapture()]
    ├─ Get: FPS, width, height, total frames
    └─ Create VideoWriter for output
    ↓
[Frame Loop: for each frame in video]
    ├─ Read frame
    │   ↓
    │   [YOLOv8m Inference]
    │   ├─ Get: detections for this frame
    │   └─ Pass to Fuzzy Classifier
    │   ↓
    │   [Draw annotations on frame]
    │   ├─ Color-coded bounding boxes
    │   ├─ Fire type labels
    │   ├─ Confidence scores
    │   └─ Danger levels
    │   ↓
    │   [Write annotated frame to output video]
    │   ├─ Codec: mp4v
    │   ├─ Resolution: Same as input
    │   └─ FPS: Same as input
    │   ↓
    │   [Track statistics]
    │   ├─ frames_processed++
    │   ├─ total_detections += detection_count
    │   └─ class_counter[class]++
    │   ↓
    └─ [Next frame]
    ↓
[Video Processing Complete]
    ├─ Release cv2.VideoCapture()
    ├─ Release cv2.VideoWriter()
    ↓
[Save Output (MP4)]
    └─ static/results/[uuid].mp4
    ↓
[Return Statistics]
    ├─ frames_processed: 60
    ├─ total_detections: 61
    └─ class_detections: {class: count}
    ↓
[Return to Web Interface]
    └─ Display video player + stats
        ├─ Playable annotated video
        ├─ Frame count
        ├─ Detection breakdown
        └─ Processing time
```

---

## 📹 LIVE CAMERA PIPELINE

```
CAMERA REQUEST (/start-camera)
    ↓
[Initialize CameraStream]
    ├─ cv2.VideoCapture(0) [default camera]
    ├─ Set resolution: 640x480
    ├─ Set FPS: 30
    └─ Create frame buffer (2 frames)
    ↓
[Start threaded processing]
    ├─ Thread 1: Capture frames
    ├─ Thread 2: Detect & annotate
    └─ Thread 3: Stream to browser
    ↓
[Continuous Loop (while camera_running)]
    ├─ Capture frame from camera (~30ms)
    ├─ YOLOv8m inference (~45-55ms)
    ├─ Fuzzy classification (~5-10ms)
    ├─ Draw annotations (~5-10ms)
    ├─ Check alerts
    │   └─ if danger > 60 && cooldown_ok:
    │       ├─ Save screenshot
    │       ├─ Send Email
    │       ├─ Send WhatsApp
    │       └─ Update cooldown timer
    ├─ Encode frame as JPEG
    ├─ Add to frame buffer
    └─ Update detection_info
    ↓
[HTML Stream Generation (/video-feed)]
    ├─ Continuous MJPEG streaming
    │   └─ Boundary: --frame
    │   └─ Header: Content-Type: image/jpeg
    │   └─ Data: JPEG buffer
    └─ Browser: Displays live video
    ↓
[Get Detection Updates (/get-detections)]
    ├─ Latest detection info in JSON
    ├─ Update web dashboard
    └─ Refresh every 100-200ms
    ↓
[CAMERA STOP REQUEST (/stop-camera)]
    ├─ Set camera_running = False
    ├─ Release cv2.VideoCapture()
    ├─ Stop frame processing thread
    └─ Clean up resources
```

---

## 🚨 ALERT SYSTEM FLOW

```
Detection Results Ready
    ↓
[Check Alert Condition]
danger_level > 60?
    ├─ NO: Skip alerts
    └─ YES: ↓
        [Determine Fire Type]
        ├─ bad_fire: Dangerous (🔴)
        │   └─ Alert priority: HIGH
        ├─ smoke: Potential threat (🟠)
        │   └─ Alert priority: MEDIUM
        └─ good_fire: Controlled (🟠)
            └─ Alert priority: LOW
        ↓
        [Check Cooldown]
        Last alert < 60 seconds ago?
            ├─ YES: Block this alert (cooldown active)
            └─ NO: ↓
                [Save Screenshot]
                ├─ cv2.imwrite() on frame
                ├─ Filename: fire_[timestamp].jpg
                └─ Location: static/alerts/
                ↓
                [Send Email Alert]
                ├─ Connected to Gmail SMTP?
                │   ├─ YES: ↓
                │   │   ├─ Format HTML email
                │   │   ├─ Add detection image
                │   │   ├─ Include danger level
                │   │   ├─ Add timestamp
                │   │   └─ Send via SMTP
                │   └─ NO: Skip
                └─
                [Send WhatsApp Alert]
                ├─ Connected to Twilio?
                │   ├─ YES: ↓
                │   │   ├─ Format WhatsApp message
                │   │   ├─ Attach screenshot
                │   │   └─ Send via Twilio API
                │   └─ NO: Skip
                └─
                [Update Cooldown Timer]
                └─ Record timestamp for next 60s block
                ↓
                EMAIL_SUBJECTS:
                ├─ bad_fire: "🔴 ALERT: Dangerous Fire Detected!"
                ├─ good_fire: "🟢 INFO: Controlled Fire Detected"
                └─ smoke: "🟠 INFO: Smoke Detected"
```

---

## 💾 DATA STORAGE STRUCTURE

```
static/
├── uploads/
│   ├── test_fire.jpg                          (Original user uploads)
│   ├── test_fire_video.mp4
│   ├── [uuid_1].jpg / .mp4 / .avi
│   ├── [uuid_2].jpg / .mp4 / .avi
│   └── ...                                    (Cleaned periodically)
│
├── results/
│   ├── 2ed5056a65164cc2a5719da88209ce26.jpg  (Annotated outputs)
│   ├── 7aae163668ba4467b1f3c4032c5efcb3.mp4
│   ├── [output_uuid].jpg / .mp4
│   └── ...                                    (Kept for reference)
│
└── alerts/
    ├── fire_20260309_235243.jpg               (Alert screenshots)
    ├── fire_20260309_235304.jpg
    ├── fire_[timestamp].jpg
    └── ...                                    (Audit trail)

models/
├── best.pt                                    (Legacy model - 5.3 MB)
└── yolov8m.pt                                 (Active model - 49.7 MB) ✨

services/
├── detector.py                                (YOLOv8m wrapper + inference)
├── fuzzy_classifier.py                        (8-rule fuzzy engine)
├── alert_service.py                           (Email + WhatsApp)
├── camera_utils.py                            (Live camera streaming)
├── video_utils.py                             (Video processing)
└── __pycache__/                               (Compiled Python)

templates/
├── index.html                                 (Home dashboard)
├── live_camera.html                           (Camera interface)
└── result.html                                (Results display)
```

---

## 🔗 SYSTEM INTEGRATION POINTS

```
┌─────────────────────────────────────────────────────────────────┐
│                    FLASK APPLICATION (app.py)                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Imports & Initialization:                                     │
│  ├─ from services.detector import FireDetector                │
│  ├─ from services.video_utils import process_video            │
│  ├─ from services.camera_utils import CameraStream            │
│  └─ from services.alert_service import AlertService           │
│                                                                  │
│  Route Implementations:                                        │
│  ├─ @app.route("/")                                           │
│  │  └─ GET: Render index.html                                │
│  │                                                              │
│  ├─ @app.route("/detect-image", methods=["POST"])            │
│  │  └─ POST: File → detector.predict_image() → Template     │
│  │     └─ Calls: alert_service.send_email_alert()          │
│  │                                                              │
│  ├─ @app.route("/detect-video", methods=["POST"])            │
│  │  └─ POST: File → process_video() → Template              │
│  │                                                              │
│  ├─ @app.route("/live-camera")                               │
│  │  └─ GET: Render live_camera.html                         │
│  │                                                              │
│  ├─ @app.route("/start-camera", methods=["POST"])            │
│  │  └─ POST: Start CameraStream → JSON response             │
│  │                                                              │
│  └─ @app.route("/video-feed")                                │
│     └─ GET: MJPEG stream → camera_stream.get_frame()        │
│                                                                  │
│  Global Variables:                                            │
│  ├─ detector: FireDetector instance (loaded once)            │
│  ├─ alert_service: AlertService instance (loaded once)       │
│  └─ camera_stream: CameraStream instance (created on demand)  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎨 COLOR CODING LEGEND

```
BOUNDING BOX COLORS:
┌──────────────────────────────────────────────────────────────┐
│ 🔴 RED BOX                                                    │
│    └─ Fire Type: BAD_FIRE                                    │
│    └─ Danger Level: > 65                                     │
│    └─ Action: ALERT IMMEDIATELY                             │
│    └─ Color Code: (0, 0, 255) in BGR                         │
│                                                               │
│ 🟡 YELLOW BOX                                                 │
│    └─ Fire Type: UNCERTAIN                                   │
│    └─ Danger Level: 30-65                                    │
│    └─ Action: MONITOR & REVIEW                              │
│    └─ Color Code: (0, 255, 255) in BGR                       │
│                                                               │
│ 🟠 ORANGE BOX                                                 │
│    └─ Fire Type: GOOD_FIRE                                   │
│    └─ Danger Level: < 30                                     │
│    └─ Action: INFO ALERT ONLY                               │
│    └─ Color Code: (0, 165, 255) in BGR                       │
└──────────────────────────────────────────────────────────────┘

TEXT & LABEL COLORS:
┌──────────────────────────────────────────────────────────────┐
│ White Text: (255, 255, 255) BGR                              │
│    └─ Labels on bounding boxes                              │
│    └─ High contrast for visibility                          │
│                                                               │
│ Label Format: "[FireType]: [Conf] (D:[DangerLevel])"        │
│    Example: "bad_fire: 0.89 (D:85)"                         │
│    Example: "good_fire: 0.91 (D:22)"                        │
│    Example: "uncertain: 0.67 (D:52)"                        │
└──────────────────────────────────────────────────────────────┘
```

---

## ⚙️ CONFIGURATION PARAMETERS

```
DETECTION PARAMETERS (in app.py):
├─ model_path: "models/yolov8m.pt"
├─ conf: 0.03                           (3% threshold - HIGH sensitivity)
├─ iou: 0.40                            (40% overlap - MODERATE strictness)
├─ opacity: 0.99                        (99% visible annotations)
└─ labels: True                         (Show class labels)

FUZZY LOGIC PARAMETERS (in fuzzy_classifier.py):
├─ Confidence intervals: [0, 0.3], [0.2, 0.8], [0.7, 1]
├─ BBox area intervals: [0, 15%], [5%, 45%], [35%, 100%]
├─ Aspect ratio intervals: [0, 1], [0.7, 2], [1.5, 3]
└─ Fire concentration: [0%, 30%], [20%, 80%], [70%, 100%]

ALERT PARAMETERS (in alert_service.py):
├─ cooldown_duration: 60 seconds        (Prevent alert spam)
├─ alert_threshold: danger_level > 60   (Trigger alert)
├─ email_retry: 3 times                 (If SMTP fails)
└─ whatsapp_retry: 2 times              (If Twilio fails)

CAMERA PARAMETERS (in camera_utils.py):
├─ camera_index: 0                      (Default webcam)
├─ resolution: 640x480                  (Standard size)
├─ fps: 30                              (Smooth streaming)
└─ buffer_size: 2 frames                (Low latency)

VIDEO PARAMETERS (in video_utils.py):
├─ codec: mp4v                          (H.264 compatible)
├─ max_memory: ~1GB per 1hr video      (Streaming write)
└─ frame_skip: None                     (Process all frames)
```

---

**System Architecture Version:** 2.0  
**Last Updated:** March 9, 2026  
**Status:** ✅ Production Ready
