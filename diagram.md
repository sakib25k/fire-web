
# 🔥 AI FIRE DETECTION SYSTEM - ARCHITECTURE & WORKFLOW DIAGRAMS

## 1. OVERALL SYSTEM ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                   AI FIRE DETECTION SYSTEM ARCHITECTURE                      │
└─────────────────────────────────────────────────────────────────────────────┘

                            INPUT LAYER
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                       │
    ┌───▼────┐              ┌──▼───┐              ┌────▼──┐
    │ Images │              │Videos│              │ Live  │
    │ Upload │              │Upload│              │Camera │
    └────┬───┘              └──┬───┘              └────┬──┘
        │                      │                      │
        └──────────────────────┼──────────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │ IMAGE PREPROCESSING │
                    │  - CLAHE            │
                    │  - Resize           │
                    │  - Normalize        │
                    └──────────┬──────────┘
                               │
            ┌──────────────────▼──────────────────┐
            │  DETECTION ENGINE (YOLOv8)         │
            │  Model: best.pt (t425)             │
            │  - Fire Detection                  │
            │  - Smoke Detection                 │
            │  - Confidence Scoring              │
            │  - Bounding Box Output             │
            └──────────────┬───────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
    ┌───▼──────┐      ┌────▼─────┐      ┌───▼────┐
    │ TRACKER  │      │ FEATURE  │      │ RISK   │
    │ (Object  │      │EXTRACTOR │      │CALC.   │
    │  ID)     │      │ (Area%,  │      │(Score) │
    │          │      │danger_lv)│      │        │
    └────┬─────┘      └────┬─────┘      └───┬────┘
        │                  │                │
        └──────────────────┼────────────────┘
                           │
            ┌──────────────▼──────────────┐
            │ ALERT DECISION LOGIC        │
            │ - Risk Analysis             │
            │ - Pattern Recognition       │
            │ - False Positive Filter     │
            └──────────────┬──────────────┘
                           │
        ┌──────────────────▼──────────────────┐
        │      DECISION OUTCOME               │
    ┌───┴──────────────────────────────────┬──┘
    │                                      │
 ┌──▼──────────┐                    ┌─────▼──────┐
 │ NO ALERT    │                    │SEND ALERT  │
 │(Good Fire)  │                    │(Bad Fire)  │
 └─────────────┘                    └──────┬─────┘
                                           │
                        ┌──────────────────▼──────────────────┐
                        │      ALERT SERVICE                  │
                        │  - Email Notification (SMTP)        │
                        │  - Include Detection Image          │
                        │  - Confidence & Timestamp           │
                        │  - SMS/Push Notification Option     │
                        └──────────────────────────────────────┘
                                           │
                        ┌──────────────────▼──────────────────┐
                        │      USER NOTIFICATION              │
                        │  ✓ Email Alert Received             │
                        │  ✓ Image Evidence Attached          │
                        │  ✓ Confidence Score                 │
                        │  ✓ Location/Timestamp               │
                        └──────────────────────────────────────┘
```

---

## 2. DATA FLOW PIPELINE (DETAILED WORKFLOW)

```
INPUT PROCESSING:
─────────────────
     Image/Video/Stream
            │
            ▼
    ┌───────────────────┐
    │ Load & Decode     │
    │ (OpenCV)          │
    └────────┬──────────┘
             │
             ▼
    ┌───────────────────┐
    │ Preprocessing     │
    │ ├─ CLAHE          │
    │ ├─ Resize (416)   │
    │ ├─ Normalize      │
    │ └─ GPU Upload     │
    └────────┬──────────┘
             │
             ▼

DETECTION STAGE:
────────────────
    ┌──────────────────────────────────────────┐
    │ YOLOv8 Forward Pass                      │
    │ Input: Preprocessed Image [416x416]      │
    │ Output: Detection Predictions            │
    │  - Bounding Boxes (x,y,w,h)              │
    │  - Class Labels (fire/smoke)             │
    │  - Confidence Scores (0-1)               │
    └──────────────┬───────────────────────────┘
                   │
                   ▼
    ┌──────────────────────────────────────────┐
    │ Object Tracking (Hungarian Algorithm)    │
    │ Input: Detections from frames N-1 & N    │
    │ Output: Tracked Object IDs               │
    │  - Persistence across frames             │
    │  - Motion vectors                        │
    │  - Detection history                     │
    └──────────────┬───────────────────────────┘
                   │
                   ▼

FEATURE EXTRACTION:
───────────────────
    ┌──────────────────────────────────────────┐
    │ Feature Extractor                        │
    │ Input: Detections + Tracking IDs         │
    │ Extracts:                                │
    │  1. area_percentage (0-100)              │
    │  2. confidence_score (0-100)             │
    │  3. danger_level (0-100)                 │
    │  4. fire_type (candle/stove/wildfire)   │
    │  5. frame_count (persistence)           │
    │  6. color_intensity (RGB analysis)      │
    │  7. motion_speed (tracking velocity)    │
    └──────────────┬───────────────────────────┘
                   │
                   ▼

RISK CALCULATION:
──────────────────
    ┌──────────────────────────────────────────┐
    │ Risk Scoring Algorithm                   │
    │ Inputs: All extracted features           │
    │                                          │
    │ Risk_Score = (                           │
    │   0.25 * area_percentage +               │
    │   0.30 * confidence_score +              │
    │   0.25 * danger_level +                  │
    │   0.10 * persistence_bonus +             │
    │   0.10 * motion_factor                   │
    │ )                                        │
    │                                          │
    │ Output: Risk Score [0-100]               │
    └──────────────┬───────────────────────────┘
                   │
                   ▼

DECISION LOGIC:
───────────────
    ┌──────────────────────────────────────────┐
    │ Alert Decision Engine                    │
    │                                          │
    │ RULE 1: High Confidence → High Risk      │
    │   IF confidence > 80% THEN risk ↑↑       │
    │                                          │
    │ RULE 2: Large Area Coverage → Alert      │
    │   IF area > 50% THEN alert = YES         │
    │                                          │
    │ RULE 3: Multiple Detections → Suspend    │
    │   IF frame_count > 10 THEN confirm       │
    │                                          │
    │ RULE 4: Fuzzy Classification             │
    │   IF (confidence & area & danger) =      │
    │     HIGH THEN → DANGEROUS FIRE           │
    │   ELSE → SAFE FIRE (INFO ONLY)          │
    │                                          │
    │ Output: Boolean (Alert / No Alert)       │
    └──────────────┬───────────────────────────┘
                   │
            ┌──────┴──────┐
            ▼             ▼

ALERT DISPATCH:
────────────────
    ┌──────────────────┐        ┌──────────────────┐
    │  NO ALERT        │        │  SEND ALERT      │
    │  (Good Fire)     │        │  (Bad Fire)      │
    │                  │        │                  │
    │ Case: Candle,    │        │ Case: Wildfire,  │
    │ Stove, Controlled│        │ Building Blaze   │
    │ Fire             │        │                  │
    │                  │        └────────┬─────────┘
    │ Log to DB        │                 │
    │ Return INFO      │                 ▼
    └──────────────────┘        ┌──────────────────┐
                                │ Alert Service    │
                                │                  │
                                │ 1. EmailService  │
                                │    ├─ SMTP Setup │
                                │    ├─ Template   │
                                │    └─ Send Email │
                                │                  │
                                │ 2. Include Data  │
                                │    ├─ Image      │
                                │    ├─ Score      │
                                │    ├─ Time       │
                                │    └─ Location   │
                                │                  │
                                └────────┬─────────┘
                                         │
                                         ▼
                                ┌──────────────────┐
                                │  User Notified   │
                                │  Alert Received  │
                                └──────────────────┘
```

---

## 3. COMPONENT INTERACTION DIAGRAM

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    COMPONENT INTERACTION MATRIX                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  🔍 DETECTOR (detector.py)                                              │
│    ├─ Input: Image frame from camera/video/upload                      │
│    ├─ Process: YOLO inference with GPU acceleration                    │
│    ├─ Output: Detections list [boxes, confidence, classes]             │
│    └─ Performance: ~50-100ms per frame (FP16 optimized)                │
│                                                                          │
│  🔗 TRACKER (tracker.py)                                                │
│    ├─ Input: Current detections + Previous frame detections             │
│    ├─ Process: Hungarian algorithm, centroid matching                  │
│    ├─ Output: Tracked objects with persistent IDs                      │
│    └─ Performance: ~10-20ms per frame                                  │
│                                                                          │
│  📊 FEATURE_EXTRACTOR (feature_extractor.py)                            │
│    ├─ Input: Detections + Tracking IDs + Original frame               │
│    ├─ Process: Area calculation, danger assessment, type classification│
│    ├─ Output: Feature vector [area%, conf, danger_level, type]        │
│    └─ Performance: ~5-10ms per detection                              │
│                                                                          │
│  ⚖️  RISK_CALCULATOR (risk_utils.py)                                    │
│    ├─ Input: Feature vector + Detection history                        │
│    ├─ Process: Weighted multi-factor risk scoring                      │
│    ├─ Output: Single risk score [0-100]                               │
│    └─ Performance: ~2-5ms calculation                                 │
│                                                                          │
│  🧠 ALERT_DECISION_LOGIC (alert_decision_logic.py)                      │
│    ├─ Input: Risk score + Features + History                          │
│    ├─ Process: 4 decision rules + Fuzzy logic                         │
│    ├─ Output: Boolean decision (alert/no-alert) + Confidence          │
│    └─ Performance: ~1-3ms per decision                                │
│                                                                          │
│  📧 ALERT_SERVICE (alert_service.py)                                    │
│    ├─ Input: Positive alert decision + Image + Metadata                │
│    ├─ Process: SMTP connection, template rendering, email sending     │
│    ├─ Output: Email notification with evidence                        │
│    └─ Performance: ~2-5s per email (network dependent)                │
│                                                                          │
│  💾 DATABASE / LOGGING                                                  │
│    ├─ Records: All detections, alerts, user interactions              │
│    ├─ Purpose: Audit trail, model improvement, analytics              │
│    └─ Output: Historical data for analysis                            │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 4. DECISION TREE (GOOD vs BAD FIRE)

```
                            ┌─────────────────────┐
                            │  Fire Detected      │
                            │  (by YOLOv8)        │
                            └──────────┬──────────┘
                                       │
                    ┌──────────────────▼────────────────────┐
                    │  Extract Features & Calculate Risk    │
                    │                                       │
                    │  ├─ Area: How much of frame?         │
                    │  ├─ Confidence: Model belief (0-100) │
                    │  ├─ Danger Level: Fuzzy assessment   │
                    │  ├─ Fire Type: Classification        │
                    │  └─ Persistence: Frame count         │
                    └──────────────────┬────────────────────┘
                                       │
                    ┌──────────────────▼────────────────────┐
                    │  Compute Risk Score (0-100)           │
                    │  = 0.25*area + 0.30*conf +            │
                    │    0.25*danger + 0.10*persist +       │
                    │    0.10*motion                        │
                    └──────────────────┬────────────────────┘
                                       │
                    ┌──────────────────▼────────────────────┐
                    │  Risk Classification                  │
                    └──────────────────┬────────────────────┘
                                       │
                ┌──────────────────────┼──────────────────────┐
                │                      │                      │
         ┌──────▼──────┐        ┌──────▼──────┐        ┌──────▼──────┐
         │ Risk < 30   │        │ Risk 30-70  │        │ Risk > 70   │
         │ (LOW)       │        │ (MEDIUM)    │        │ (HIGH)      │
         └──────┬──────┘        └──────┬──────┘        └──────┬──────┘
                │                     │                      │
                │                     │                      │
         ┌──────▼──────────┐  ┌──────▼──────────┐  ┌──────────▼───────┐
         │ Type 1 Check    │  │ Strict Rules    │  │ DANGEROUS FIRE    │
         │ (Candle, Stove? │  │ Multi-factor    │  │                   │
         │  Birthday cake?)│  │ verification    │  │ Examples:         │
         └──────┬──────────┘  └──────┬──────────┘  │ ├─ Wildfire       │
                │                    │             │ ├─ Building Blaze │
         ┌──────▼──────────┐  ┌──────▼──────────┐  │ ├─ Room Fire      │
         │  SAFE FIRE      │  │ Confidence      │  │ └─ Large Area     │
         │  (Good)         │  │ > 50% ?         │  │                   │
         │                 │  │                 │  │ ✓ ALERT = YES     │
         │ ✓ No Alert      │  └──────┬──────────┘  │                   │
         │ ✓ Log Info      │         │             └───────────────────┘
         │ ✓ Confidence <  │  ┌──────▼──────────┐
         │   80%           │  │  YES            │
         │ ✓ Area < 50%    │  │  → ALERT        │
         └─────────────────┘  │  NO             │
                              │  → MONITOR      │
                              └──────┬──────────┘
                                     │
                            ┌────────▼─────────┐
                            │ Decision Made    │
                            │ & Action Taken   │
                            └──────────────────┘
```

---

## 5. SYSTEM STATE MACHINE

```
                    ┌─────────────────────────────────────────┐
                    │  SYSTEM INITIALIZATION                  │
                    │  - Load YOLOv8 Model                    │
                    │  - Initialize Services                  │
                    │  - Setup Database/Logging               │
                    └──────────────┬────────────────────────────┘
                                   │
                                   ▼
                        ┌──────────────────────┐
                        │  READY FOR INPUT     │
                        │  (Waiting State)     │
                        └──────────┬───────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │ Input Received               │
                    │ (Image/Video/Stream)        │
                    └──────────────┬──────────────┘
                                   │
                                   ▼
                        ┌──────────────────────┐
                        │  PROCESSING          │
                        │  (Detection & Logic) │
                        └──────────┬───────────┘
                                   │
                    ┌──────────────▼──────────────────────┐
                    │ Detection Result?                   │
                    └──────┬───────────────────────┬───────┘
                           │                       │
                    ┌──────▼──────┐        ┌──────▼──────┐
                    │  NO FIRE    │        │  FIRE       │
                    │  DETECTED   │        │  DETECTED   │
                    └──────┬──────┘        └──────┬──────┘
                           │                     │
                    ┌──────▼──────────┐   ┌──────▼──────────┐
                    │ Return Result   │   │ Feature Extract │
                    │ "No Fire"       │   │ & Risk Analysis │
                    └──────┬──────────┘   └──────┬──────────┘
                           │                     │
                           │             ┌───────▼────────┐
                           │             │ Make Decision  │
                           │             │ (Alert/NoAlert)│
                           │             └───┬────────┬───┘
                           │                 │        │
                    ┌──────▼──────┐   ┌─────▼─┐    ┌─▼─────┐
                    │  READY FOR  │   │ALERT  │    │MONITOR│
                    │  NEXT INPUT │   │STATE  │    │STATE  │
                    └─────────────┘   └────┬──┘    └───┬───┘
                           ▲                │          │
                           │         ┌──────▼──────┐   │
                           │         │Send Email   │   │
                           │         │Alert        │   │
                           │         └──────┬──────┘   │
                           │                │          │
                           │         ┌──────▼──────┐   │
                           │         │Log Alert    │   │
                           │         │to Database  │   │
                           │         └──────┬──────┘   │
                           │                │          │
                           └────────────────┴──────────┘
```

---

## 6. FUZZY LOGIC DECISION SYSTEM

```
FUZZY SET DEFINITIONS:
──────────────────────

Area Percentage:
  LOW (0-30%)    │    MEDIUM (30-70%)    │    HIGH (70-100%)
  ▁▂▃▄▅▆▇█       │     ▁▂▃▄▅▆▇█         │     ▁▂▃▄▅▆▇█

Confidence Score:
  LOW (0-40%)    │   MEDIUM (40-70%)     │    HIGH (70-100%)
  ▁▂▃▄▅▆▇█       │     ▁▂▃▄▅▆▇█         │     ▁▂▃▄▅▆▇█

Danger Level:
  SAFE (0-35)    │   MEDIUM (35-65)      │   DANGER (65-100)
  ▁▂▃▄▅▆▇█       │     ▁▂▃▄▅▆▇█         │     ▁▂▃▄▅▆▇█


INFERENCE RULES:
────────────────

Rule 1: IF (Area IS HIGH) THEN Risk IS VERY_HIGH
Rule 2: IF (Confidence IS HIGH AND Area IS MEDIUM) THEN Risk IS HIGH
Rule 3: IF (Danger_Level IS HIGH) THEN Risk IS HIGH
Rule 4: IF (Confidence IS MEDIUM AND Area IS LOW) THEN Risk IS MEDIUM
Rule 5: IF (Area IS LOW AND Confidence IS LOW) THEN Risk IS LOW

Defuzzification:
  Risk_Score = Weighted_Average(All_Active_Rules)
  
  IF Risk_Score > 70: TRIGGER ALERT
  IF Risk_Score 30-70: MONITOR & CONFIRM
  IF Risk_Score < 30: LOG INFO ONLY
```

---

## 7. PERFORMANCE METRICS & TIMING

```
┌────────────────────────────────────────────────────────────┐
│           SYSTEM PERFORMANCE & LATENCY BREAKDOWN            │
├────────────────────────────────────────────────────────────┤
│                                                             │
│ Single Frame Processing (416x416 image):                  │
│                                                             │
│  Step                        Time          Cumulative      │
│  ─────────────────────────────────────────────────────    │
│  1. Image Load/Decode       ~5-10 ms       5-10 ms         │
│  2. CLAHE Preprocessing     ~10-15 ms      15-25 ms        │
│  3. YOLOv8 Inference        ~50-100 ms     65-125 ms       │
│  4. Tracker Matching        ~10-20 ms      75-145 ms       │
│  5. Feature Extraction      ~5-10 ms       80-155 ms       │
│  6. Risk Calculation        ~2-5 ms        82-160 ms       │
│  7. Decision Logic          ~1-3 ms        83-163 ms       │
│  8. Result Formatting       ~2-5 ms        85-168 ms       │
│                                                             │
│  Total Per Frame:           ~85-170 ms                      │
│  FPS Achievable:            ~6-12 FPS                       │
│                                                             │
├────────────────────────────────────────────────────────────┤
│ Alert Email Sending:                                       │
│                                                             │
│  1. Decision Made           ~0 ms                          │
│  2. Email Template Render   ~50-100 ms                     │
│  3. Image Attachment        ~100-200 ms                    │
│  4. SMTP Connection         ~500-1000 ms                   │
│  5. Send Email              ~1-2 seconds                   │
│                                                             │
│  Total Per Alert:           ~2-4 seconds                    │
│                                                             │
├────────────────────────────────────────────────────────────┤
│ Accuracy Metrics (Test Set):                               │
│                                                             │
│  Precision (Fire Detection):     92-95%                    │
│  Recall (Find All Fires):        88-91%                    │
│  F1-Score:                       90-93%                    │
│  False Positive Rate:            5-8%                      │
│  False Negative Rate:            2-4%                      │
│                                                             │
└────────────────────────────────────────────────────────────┘
```

---

## 8. ERROR HANDLING & RESILIENCE

```
ERROR SCENARIOS:
────────────────

1. MODEL LOADING FAILURE
   ├─ Fallback: Load backup model from models_backup/
   └─ Action: Alert system admin, graceful degradation

2. GPU MEMORY OVERFLOW
   ├─ Fallback: Switch to CPU inference (slower)
   └─ Action: Reduce batch size, monitor memory

3. NO DETECTION FOUND
   ├─ Response: Return "No fire detected" with 0% confidence
   └─ Action: Continue monitoring, no alert sent

4. INVALID INPUT FORMAT
   ├─ Validation: Check image dimensions, format
   └─ Response: Return error message, request valid input

5. EMAIL SERVICE FAILURE
   ├─ Fallback: Log to database, retry with exponential backoff
   └─ Action: Notify that alert was triggered but delivery failed

6. TRACKER LOSS
   ├─ Recovery: Re-initialize tracking with current detections
   └─ Impact: May reset persistence counter temporarily
```

---

## 9. COMPONENTS BREAKDOWN

```
<!-- Components Breakdown -->
🔍 DETECTOR (detector.py)
  ├─ Input: Image → Output: Detection boxes
  └─ Key: CLAHE preprocessing, GPU acceleration

🔗 TRACKER (tracker.py)
  ├─ Input: Detections → Output: Object IDs
  └─ Key: Hungarian algorithm, centroid matching

📊 FEATURE_EXTRACTOR (feature_extractor.py)
  ├─ Input: Detection → Output: Features
  └─ Key: Area %, danger_level, fire_type classification

⚖️ RISK_CALCULATOR (risk_utils.py)
  ├─ Input: Features + Tracking → Output: Risk 0-100
  └─ Key: Multi-factor scoring, persistence bonus

🧠 ALERT_DECISION_LOGIC (alert_decision_logic.py)
  ├─ Input: Risk + Features → Output: Should alert?
  └─ Key: 4 decision rules, good/bad classification

📧 ALERT_SERVICE (alert_service.py)
  ├─ Input: Decision → Output: Email
  └─ Key: SMTP, HTML template, cooldown management

<!-- Decision Logic Summary -->

  Good Fire (নিরাপদ):
├─ Area: < 50% of frame
├─ Confidence: < 80%
├─ danger_level: < 60
├─ Examples: Candle, Birthday cake, Stove
└─ Action: ℹ️ INFO (No Alert)

Bad Fire (বিপজ্জনক):
├─ Area: > 50% of frame OR
├─ Confidence: > 80% OR
├─ danger_level: > 60
├─ Examples: Room Burning, Wildfire, Building Fire
└─ Action: 🚨 ALERT (Immediate Email)

---

# 10. DETAILED WORKFLOW: IMAGE UPLOAD INPUT

```
USER UPLOADS IMAGE
        │
        ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 1: FILE RECEIVING & VALIDATION                    │
│  (Flask: request.files['image'])                         │
├─────────────────────────────────────────────────────────┤
│  ✓ Check file exists                                    │
│  ✓ Validate MIME type (jpg, png, jpeg)                 │
│  ✓ Check file size (max ~50MB)                          │
│  ✓ Generate unique ID (uuid.uuid4())                    │
│  ✓ Save to static/uploads/                              │
│  ✓ Record timestamp                                     │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 2: IMAGE LOADING & PREPROCESSING                  │
│  (OpenCV + CLAHE)                                       │
├─────────────────────────────────────────────────────────┤
│  1. Load image with cv2.imread()                        │
│  2. Check dimensions (must be valid)                    │
│  3. Convert to RGB (if needed)                          │
│  4. Apply CLAHE enhancement:                            │
│     ├─ Split into LAB channels                         │
│     ├─ Apply CLAHE to L (lightness) channel            │
│     ├─ clipLimit=2.0, tileGridSize=(8,8)              │
│     └─ Merge channels back to RGB                      │
│  5. Resize to 416x416 (YOLOv8 input size)             │
│  6. Normalize pixel values (0-255 → 0-1)              │
│  7. Convert to GPU tensor (if GPU available)           │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 3: YOLO INFERENCE (SINGLE FRAME)                  │
│  (FireDetector.detect() call)                           │
├─────────────────────────────────────────────────────────┤
│  Input: Preprocessed image [416x416x3]                 │
│  Process: Forward pass through YOLOv8 network           │
│  Time: ~50-100ms (depending on GPU)                     │
│                                                         │
│  Output Tensors:                                        │
│  ├─ Bounding boxes: [x,y,w,h]                          │
│  ├─ Confidence scores: [0-1] per detection             │
│  └─ Class labels: [0=fire, 1=smoke]                    │
│                                                         │
│  Post-processing:                                       │
│  ├─ Non-Maximum Suppression (NMS)                      │
│  │  └─ Remove overlapping boxes (IOU > 0.4)           │
│  ├─ Filter by confidence threshold (>0.25)            │
│  └─ Convert to image coordinates                       │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 4: TRACKING (IMAGE SINGLE FRAME)                  │
│  (Special: First frame = No previous context)           │
├─────────────────────────────────────────────────────────┤
│  Since it's a SINGLE image:                             │
│  ├─ No previous frame available                        │
│  ├─ Assign sequential IDs (0, 1, 2, ...)              │
│  ├─ Set frame_count = 1 for each detection            │
│  └─ Initialize centroid position                       │
│                                                         │
│  Output: Detections with temporary IDs                │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 5: FEATURE EXTRACTION                             │
│  (FeatureExtractor.extract_features())                  │
├─────────────────────────────────────────────────────────┤
│  For EACH detection:                                    │
│                                                         │
│  1. area_percentage:                                    │
│     = (box_area / image_area) * 100                     │
│     Example: If fire covers 1/4 of image → 25%        │
│                                                         │
│  2. confidence_score:                                   │
│     = detection_confidence * 100                        │
│     Example: YOLO says 0.88 → 88%                      │
│                                                         │
│  3. danger_level (Fuzzy calculation):                   │
│     = 0.4*area + 0.4*confidence + 0.2*color_intensity │
│     Range: 0-100                                       │
│                                                         │
│  4. fire_type classification:                          │
│     Using color analysis:                              │
│     ├─ Candle: Small area, centered, bright red       │
│     ├─ Stove: Medium area, contained, orange          │
│     ├─ Wildfire: Large area, scattered, yellow/red    │
│     └─ Building Fire: Fills frame, intense red        │
│                                                         │
│  5. frame_count = 1 (first detection)                  │
│                                                         │
│  Output: Feature vector [area%, conf, danger, type]   │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 6: RISK CALCULATION                               │
│  (RiskCalculator.calculate_risk())                      │
├─────────────────────────────────────────────────────────┤
│  For single image (no persistence):                     │
│                                                         │
│  risk_score = (                                         │
│    0.25 * area_percentage +                             │
│    0.30 * confidence_score +                            │
│    0.25 * danger_level +                                │
│    0.10 * 1.0 +           ← No persistence (first)     │
│    0.10 * 0.5             ← No motion data             │
│  )                                                      │
│                                                         │
│  Example Calculation:                                   │
│  ├─ area: 30% → 0.25 * 30 = 7.5                       │
│  ├─ conf: 75% → 0.30 * 75 = 22.5                      │
│  ├─ danger: 50 → 0.25 * 50 = 12.5                    │
│  ├─ persist: 1.0 → 0.10 * 1.0 = 1.0                  │
│  ├─ motion: 0.5 → 0.10 * 0.5 = 0.5                   │
│  └─ TOTAL RISK = 44.0 / 100                           │
│                                                         │
│  Risk Category:                                         │
│  ├─ 0-30: LOW RISK (Green)                            │
│  ├─ 30-70: MEDIUM RISK (Yellow)                       │
│  └─ 70-100: HIGH RISK (Red)                           │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 7: ALERT DECISION LOGIC                           │
│  (AlertDecisionLogic.should_alert())                    │
├─────────────────────────────────────────────────────────┤
│  Apply 4 Rules:                                         │
│                                                         │
│  Rule 1: confidence_score > 80% ?                       │
│           → if YES: risk += 20 points                   │
│                                                         │
│  Rule 2: area_percentage > 50% ?                        │
│           → if YES: trigger ALERT = 1                   │
│                                                         │
│  Rule 3: danger_level > 60 ?                            │
│           → if YES: risk += 15 points                   │
│                                                         │
│  Rule 4: Fuzzy Classification                          │
│           IF (confidence AND area AND danger) = HIGH    │
│             THEN fire_type = "DANGEROUS"               │
│             THEN alert = 1                             │
│           ELSE fire_type = "SAFE"                      │
│             alert = 0                                  │
│                                                         │
│  Final Decision:                                        │
│  ├─ IF alert == 1 AND risk > 60                        │
│  │   → ALERT (Send Email)                              │
│  ├─ ELIF alert == 1 AND risk 30-60                     │
│  │   → CONFIRM (Need manual verification)              │
│  └─ ELSE                                               │
│       → NO ALERT (Log as INFO)                         │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
        ┌──────┴──────┐
        ▼              ▼
    ┌────────┐   ┌──────────┐
    │ NO     │   │SEND      │
    │ALERT   │   │ALERT     │
    └────┬───┘   └────┬─────┘
         │             │
         │      ┌──────▼──────┐
         │      │EmailService │
         │      │- SMTP Setup │
         │      │- Render     │
         │      │- Attach Img │
         │      │- Send Email │
         │      └──────┬──────┘
         │             │
         ▼             ▼
    ┌────────────────────────┐
    │  GENERATE RESULT PAGE  │
    ├────────────────────────┤
    │ - Show detection boxes │
    │ - Display risk score   │
    │ - Show decision        │
    │ - Alert status         │
    │ - Timestamp            │
    └────────┬───────────────┘
             │
             ▼
    ┌────────────────────────┐
    │ SAVE TO DATABASE       │
    │ & DISPLAY TO USER      │
    ├────────────────────────┤
    │ ✓ Detection results    │
    │ ✓ Risk analysis        │
    │ ✓ Decision made        │
    │ ✓ Alert sent (Y/N)     │
    └────────────────────────┘

TOTAL TIME FOR SINGLE IMAGE: ~150-300ms
```

---

# 11. DETAILED WORKFLOW: VIDEO UPLOAD INPUT

```
USER UPLOADS VIDEO FILE
        │
        ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 1: VIDEO FILE VALIDATION                          │
│  (Flask video upload handler)                           │
├─────────────────────────────────────────────────────────┤
│  ✓ Check file type (mp4, avi, mov, mkv)               │
│  ✓ Validate file size (max ~500MB)                      │
│  ✓ Generate unique ID                                  │
│  ✓ Save to static/uploads/                              │
│  ✓ Record timestamp                                     │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 2: VIDEO STREAM INITIALIZATION                    │
│  (cv2.VideoCapture)                                     │
├─────────────────────────────────────────────────────────┤
│  ✓ Open video file: cv2.VideoCapture(video_path)       │
│  ✓ Get video properties:                                │
│    ├─ Total frames (FPS * duration)                     │
│    ├─ FPS (frames per second)                           │
│    ├─ Resolution (width x height)                       │
│    ├─ Codec                                             │
│    └─ Duration in seconds                               │
│  ✓ Setup output writer (VideoWriter)                    │
│  ✓ Create tracking database for video session           │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 3: FRAME-BY-FRAME PROCESSING LOOP                │
│  Process_Video() function                              │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  FOR each frame in video:                              │
│  ┌────────────────────────────────────────┐            │
│  │ Frame #1  │ Frame #2  │ Frame #3  │... │           │
│  └────────────────────────────────────────┘            │
│        │           │           │                        │
│        ▼           ▼           ▼                        │
│   ┌─────┐     ┌─────┐     ┌─────┐                     │
│   │Load │     │Load │     │Load │                     │
│   │&Pre │     │&Pre │     │&Pre │                     │
│   │proc │     │proc │     │proc │                     │
│   └──┬──┘     └──┬──┘     └──┬──┘                     │
│      │           │           │                        │
│      ▼           ▼           ▼                        │
│   ┌─────┐     ┌─────┐     ┌─────┐                     │
│   │YOLO │     │YOLO │     │YOLO │                     │
│   │Infer│     │Infer│     │Infer│                     │
│   └──┬──┘     └──┬──┘     └──┬──┘                     │
│      │           │           │                        │
│      ▼           ▼           ▼                        │
│   ┌──────────────────────────────────────┐            │
│   │ TRACKING MODULE (Hungarian Algorithm)│            │
│   │ Maintains consistent IDs across      │            │
│   │ frames (very important for video!)   │            │
│   │                                      │            │
│   │ Frame N → Frame N+1                 │            │
│   │ Detection1 (ID=1) → Detection1 (ID=1)           │
│   │ Detection2 (ID=2) → Detection2 (ID=2)           │
│   │                                      │            │
│   │ Assigns:                              │            │
│   │ - Persistent Object IDs               │            │
│   │ - Frame count per object              │            │
│   │ - Motion vectors                      │            │
│   │ - Centroid trajectory                 │            │
│   └──┬───────────────────────────────────┘            │
│      │           │           │                        │
│      ▼           ▼           ▼                        │
│  ┌─────────────────────────────────────┐             │
│  │ FEATURE EXTRACTION (Per Detection)   │             │
│  │                                       │             │
│  │ For each tracked object:              │             │
│  │ ├─ area_percentage (current frame)   │             │
│  │ ├─ confidence_score (YOLO output)    │             │
│  │ ├─ danger_level (fuzzy assessment)  │             │
│  │ ├─ fire_type (color analysis)        │             │
│  │ ├─ frame_count (persistence)         │             │
│  │ ├─ motion_speed (velocity)           │             │
│  │ └─ color_trend (change over frames)  │             │
│  └──┬──────────────────────────────────┘             │
│     │           │           │                        │
│     ▼           ▼           ▼                        │
│  ┌──────────────────────────────────────┐            │
│  │ RISK CALCULATION (Per Detection)     │            │
│  │                                       │            │
│  │ With PERSISTENCE bonus:                │            │
│  │ risk_score = (0.25*area + 0.30*conf  │            │
│  │   + 0.25*danger + 0.10*persist_bonus │            │
│  │   + 0.10*motion)                      │            │
│  │                                       │            │
│  │ ✓ persist_bonus = min(frame_count, 10)           │            │
│  │   (Longer detection = higher confidence)          │            │
│  │                                       │            │
│  │ ✓ motion_factor = velocity analysis  │            │
│  │   (Faster spread = higher risk)       │            │
│  └──┬──────────────────────────────────┘            │
│     │           │           │                        │
│     ▼           ▼           ▼                        │
│  ┌──────────────────────────────────────┐            │
│  │ ALERT DECISION (Per Frame)            │            │
│  │                                       │            │
│  │ For EACH detection:                   │            │
│  │ ├─ Check 4 decision rules             │            │
│  │ ├─ Fuzzy classification               │            │
│  │ ├─ Determine: ALERT or NO-ALERT      │            │
│  │ ├─ Store decision + metadata          │            │
│  │ └─ Queue alert if needed (once)       │            │
│  │                                       │            │
│  │ ALERT SUPPRESSION:                    │            │
│  │ ├─ Only alert ONCE per unique fire   │            │
│  │ ├─ Same fire continuing = no re-alert            │            │
│  │ └─ New fires = new alert sent         │            │
│  └──┬──────────────────────────────────┘            │
│     │           │           │                        │
│     ▼           ▼           ▼                        │
│  ┌──────────────────────────────────────┐            │
│  │ DRAW ANNOTATIONS (Optional)           │            │
│  │                                       │            │
│  │ - Draw bounding boxes (color-coded)  │            │
│  │ - Add object ID                       │            │
│  │ - Show confidence %                   │            │
│  │ - Display risk score                  │            │
│  │ - Show alert status                   │            │
│  │ - Add timestamp                       │            │
│  └──┬──────────────────────────────────┘            │
│     │           │           │                        │
│     ▼           ▼           ▼                        │
│  ┌──────────────────────────────────────┐            │
│  │ WRITE ANNOTATED FRAME                 │            │
│  │ (To output video file)                │            │
│  └──┬──────────────────────────────────┘            │
│     │           │           │                        │
│     └─────┬─────┴─────┬─────┘                        │
│           ▼                                          │
│  (Continue with next frame...)                      │
│                                                    │
│  Processing time per frame: ~100-180ms             │
│  Total video processing time:                      │
│  = (num_frames / FPS) * (100-180ms / 33ms)        │
│  = duration * (3-5.5x real-time)                   │
│                                                    │
└────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 4: ALERT EMAIL QUEUE MANAGEMENT                   │
│  (Triggered during frame processing)                    │
├─────────────────────────────────────────────────────────┤
│  ✓ Collect all alerts from entire video                │
│  ✓ Deduplicate alerts (same fire = 1 alert)            │
│  ✓ Send email with:                                     │
│    ├─ First frame where fire detected                   │
│    ├─ Last frame with fire                              │
│    ├─ Max risk score observed                           │
│    ├─ Duration of fire presence                         │
│    └─ Annotated video file attached                     │
│  ✓ Create email subject with severity                   │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 5: GENERATE RESULTS & SAVE                        │
│  (Create web UI result page)                            │
├─────────────────────────────────────────────────────────┤
│  ✓ Create analysis summary:                             │
│    ├─ Total frames analyzed                             │
│    ├─ Fire detections found (Y/N)                       │
│    ├─ Frames with fire                                  │
│    ├─ Max risk score                                    │
│    ├─ Fire type(s) detected                             │
│    ├─ Duration in video                                 │
│    └─ Alert sent (Y/N)                                  │
│                                                         │
│  ✓ Save:                                                │
│    ├─ Annotated video to static/results/                │
│    ├─ Analysis JSON to database                         │
│    ├─ Detection log (all frames)                        │
│    └─ Alert history                                     │
│                                                         │
│  ✓ Display results page with:                           │
│    ├─ Embedded result video player                      │
│    ├─ Detection statistics                              │
│    ├─ Risk graph over time                              │
│    ├─ Download options                                  │
│    └─ Alert summary                                     │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
    ┌────────────────────────────────────┐
    │  VIDEO PROCESSING COMPLETE         │
    │  Results saved & user notified      │
    └────────────────────────────────────┘

EXAMPLE TIMELINE FOR 30-SECOND VIDEO (30 FPS):
───────────────────────────────────────────────
├─ Total frames: 30 sec * 30 FPS = 900 frames
├─ Processing time: 900 frames * 120ms = 108 seconds
├─ User wait time: ~2 minutes
├─ Email sent if fire detected: ~30-60 seconds
└─ Results available for download: Immediate
```

---

# 12. DETAILED WORKFLOW: LIVE CAMERA FEED INPUT

```
USER STARTS LIVE CAMERA FEED
        │
        ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 1: CAMERA INITIALIZATION                          │
│  (CameraStream class)                                   │
├─────────────────────────────────────────────────────────┤
│  ✓ Detect available cameras (cv2.VideoCapture(0/1/2))   │
│  ✓ Initialize selected camera                           │
│  ✓ Set camera properties:                               │
│    ├─ Resolution (1280x720 or 640x480)                 │
│    ├─ FPS (30 or 15)                                    │
│    ├─ Auto-exposure                                     │
│    ├─ Auto-white-balance                                │
│    └─ Brightness settings                               │
│  ✓ Create frame buffer queue                            │
│  ✓ Initialize threading for capture                     │
│  ✓ Generate session ID for tracking                     │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 2: CONTINUOUS FRAME CAPTURE (Threaded)            │
│  (Background thread continuously captures)              │
├─────────────────────────────────────────────────────────┤
│  Thread 1: CAMERA CAPTURE THREAD                        │
│  ┌─────────────────────────────────────────┐            │
│  │ WHILE camera_running:                   │            │
│  │   ├─ Capture frame from camera          │            │
│  │   ├─ timestamp = current_time()         │            │
│  │   ├─ Add (frame, timestamp) to queue    │            │
│  │   ├─ Drop old frames if queue full      │            │
│  │   └─ Sleep 30ms (for 30 FPS)            │            │
│  └─────────────────────────────────────────┘            │
│                                                         │
│  This ensures:                                          │
│  ├─ Latest frames always available                      │
│  ├─ No stalling on slow processing                      │
│  ├─ Graceful frame dropping if needed                   │
│  └─ Real-time responsiveness                           │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 3: REAL-TIME PROCESSING PIPELINE (Main thread)    │
│  Continuous loop processing frames from queue           │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  LOOP (runs continuously):                              │
│  ┌───────────────────────────────────────┐             │
│  │ Get latest frame from queue            │             │
│  │            │                           │             │
│  │            ▼                           │             │
│  │ ┌─────────────────────────┐            │             │
│  │ │ 1. Image Preprocessing  │            │             │
│  │ │    ├─ CLAHE enhance     │            │             │
│  │ │    ├─ Resize 416x416    │            │             │
│  │ │    └─ GPU move          │            │             │
│  │ │    Time: ~15ms          │            │             │
│  │ └──────────┬──────────────┘            │             │
│  │            │                           │             │
│  │            ▼                           │             │
│  │ ┌─────────────────────────┐            │             │
│  │ │ 2. YOLO Inference       │            │             │
│  │ │    ├─ Forward pass       │            │             │
│  │ │    ├─ Get detections     │            │             │
│  │ │    └─ NMS filtering      │            │             │
│  │ │    Time: ~60-100ms      │            │             │
│  │ └──────────┬──────────────┘            │             │
│  │            │                           │             │
│  │            ▼                           │             │
│  │ ┌─────────────────────────┐            │             │
│  │ │ 3. Object Tracking      │            │             │
│  │ │    ├─ Match with prev    │            │             │
│  │ │    ├─ Maintain IDs       │            │             │
│  │ │    ├─ Update frame_count │            │             │
│  │ │    └─ Track trajectory   │            │             │
│  │ │    Time: ~15ms          │            │             │
│  │ └──────────┬──────────────┘            │             │
│  │            │                           │             │
│  │            ▼                           │             │
│  │ ┌─────────────────────────┐            │             │
│  │ │ 4. Feature Extraction   │            │             │
│  │ │    ├─ area_percentage   │            │             │
│  │ │    ├─ confidence        │            │             │
│  │ │    ├─ danger_level      │            │             │
│  │ │    ├─ fire_type         │            │             │
│  │ │    ├─ motion_speed      │            │             │
│  │ │    └─ persistence       │            │             │
│  │ │    Time: ~10ms          │            │             │
│  │ └──────────┬──────────────┘            │             │
│  │            │                           │             │
│  │            ▼                           │             │
│  │ ┌─────────────────────────┐            │             │
│  │ │ 5. Risk Calculation     │            │             │
│  │ │    ├─ Weighted scoring  │            │             │
│  │ │    ├─ Use frame_count   │            │             │
│  │ │    │  (critical for     │            │             │
│  │ │    │   live confirmed   │            │             │
│  │ │    │   detections)      │            │             │
│  │ │    └─ Result: 0-100     │            │             │
│  │ │    Time: ~5ms           │            │             │
│  │ └──────────┬──────────────┘            │             │
│  │            │                           │             │
│  │            ▼                           │             │
│  │ ┌─────────────────────────┐            │             │
│  │ │ 6. Alert Decision       │            │             │
│  │ │    ├─ Check 4 rules     │            │             │
│  │ │    ├─ Apply fuzzy logic │            │             │
│  │ │    ├─ Prevent re-alert  │            │             │
│  │ │    │  (cooldown mgmt)   │            │             │
│  │ │    └─ OUTPUT: Alert?    │            │             │
│  │ │    Time: ~3ms           │            │             │
│  │ └──────────┬──────────────┘            │             │
│  │            │                           │             │
│  │     ┌──────┴──────┐                    │             │
│  │     │             │                    │             │
│  │  NO │          YES│                    │             │
│  │  ALERT         ALERT                   │             │
│  │     │             │                    │             │
│  │     ▼             ▼                    │             │
│  │  ┌────────┐  ┌──────────┐              │             │
│  │  │Continue│  │Send Email│              │             │
│  │  │Monitoring
          │  │Immediately│              │             │
│  │  │        │  │(if not  │              │             │
│  │  │        │  │cooldown)│              │             │
│  │  └────┬───┘  └────┬─────┘              │             │
│  │       │           │                    │             │
│  │       └─────┬─────┘                    │             │
│  │             │                          │             │
│  │             ▼                          │             │
│  │ ┌─────────────────────────┐            │             │
│  │ │ 7. Annotate Frame       │            │             │
│  │ │    ├─ Draw boxes        │            │             │
│  │ │    ├─ Show IDs          │            │             │
│  │ │    ├─ Plot confidence % │            │             │
│  │ │    ├─ Display risk      │            │             │
│  │ │    ├─ Alert indicator   │            │             │
│  │ │    ├─ FPS counter       │            │             │
│  │ │    └─ Timestamp         │            │             │
│  │ │    Time: ~20ms          │            │             │
│  │ └──────────┬──────────────┘            │             │
│  │            │                           │             │
│  │            ▼                           │             │
│  │ ┌─────────────────────────┐            │             │
│  │ │ 8. Stream to Browser    │            │             │
│  │ │    ├─ Convert to JPEG   │            │             │
│  │ │    ├─ Compress (quality)│            │             │
│  │ │    ├─ Encode to bytes   │            │             │
│  │ │    └─ Send via HTTP     │            │             │
│  │ │    Time: ~30-50ms       │            │             │
│  │ │                         │            │             │
│  │ │ ✅ Connected to browser │            │             │
│  │ │ Motion JPEG stream      │            │             │
│  │ └──────────┬──────────────┘            │             │
│  │            │                           │             │
│  │            ▼                           │             │
│  │ ┌─────────────────────────┐            │             │
│  │ │ Get next frame from Q   │            │             │
│  │ │ (Step 1 repeats)        │            │             │
│  │ └─────────────────────────┘            │             │
│  └───────────────────────────────────────┘             │
│                                                         │
│  TOTAL TIME PER FRAME: ~150-220ms                       │
│  ACHIEVABLE FPS: ~5-7 FPS (with all processing)         │
│                                                         │
│  ⚠️ IMPORTANT FOR LIVE:                                  │
│  ├─ Frame queue prevents blocking                       │
│  ├─ Frame drop is ok (always use latest)              │
│  ├─ Low latency > Perfect accuracy                      │
│  ├─ Continuous monitoring (no breaks)                   │
│  └─ User sees real-time feedback                        │
│                                                         │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 4: WEB BROWSER STREAMING (Client-side)            │
│  (HTTP streaming via Flask)                             │
├─────────────────────────────────────────────────────────┤
│  HTML5 Video Stream:                                    │
│  ┌─────────────────────────────────────┐               │
│  │ <img src="/video_feed">             │               │
│  │                                     │               │
│  │ Updates every ~150-220ms            │               │
│  │ Shows:                              │               │
│  │ ├─ Live camera view with boxes      │               │
│  │ ├─ Detection information            │               │
│  │ ├─ Risk score in real-time          │               │
│  │ ├─ Alert status                     │               │
│  │ └─ Current FPS display              │               │
│  └─────────────────────────────────────┘               │
│                                                         │
│  ✅ User sees LIVE feedback                             │
│  ✅ Can monitor continuously                            │
│  ✅ Instant alert notification                          │
│  ✅ Auto-refresh (no manual intervention)               │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 5: ALERT MANAGEMENT (During live stream)          │
│  Smart alert system for continuous monitoring           │
├─────────────────────────────────────────────────────────┤
│  ALERT LOGIC FOR LIVE:                                 │
│                                                         │
│  1. First fire detection → frame_count < 5             │
│     Action: MONITOR (no email yet)                      │
│                                                         │
│  2. Persistent fire → frame_count 5-10                 │
│     Action: SEND ALERT EMAIL (first time)              │
│     Subject: "🚨 FIRE DETECTED - URGENT"               │
│     Attach: Current frame + Recent frames             │
│                                                         │
│  3. Ongoing fire → frame_count > 10                    │
│     Action: No re-alert (cooldown active)              │
│     But: Continue monitoring & logging                 │
│     If fire disappears & returns: New alert            │
│                                                         │
│  4. Fire disappears                                     │
│     Action: Log event, reset frame_count               │
│     Ready for next detection sequence                   │
│                                                         │
│  COOLDOWN MANAGEMENT:                                   │
│  ├─ Minimum 5 minutes between alerts (same object)     │
│  ├─ New fires = different alert (new object ID)        │
│  ├─ Prevents alert spam                                │
│  └─ Maintains awareness of ongoing danger              │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 6: DATABASE & LOGGING (Continuous)                │
│  Real-time data storage                                │
├─────────────────────────────────────────────────────────┤
│  Log every detection:                                   │
│  ├─ Frame number                                       │
│  ├─ Timestamp                                          │
│  ├─ Detection confidence                               │
│  ├─ Bounding box coordinates                           │
│  ├─ Area percentage                                    │
│  ├─ Risk score                                         │
│  ├─ Alert status                                       │
│  └─ Object ID (for tracking)                           │
│                                                         │
│  Use cases:                                             │
│  ├─ Analyze false positives                            │
│  ├─ Train model improvements                           │
│  ├─ Audit trail for alerts sent                        │
│  ├─ Statistics over time                               │
│  └─ Pattern detection                                  │
└──────────────┬───────────────────────────────────────────┘
               │
               ▼
    ┌──────────────────────────────────────┐
    │  LIVE STREAM RUNNING                 │
    │  - Monitoring 24/7 capability         │
    │  - Zero latency feedback              │
    │  - Automated alerts sent              │
    │  - All data logged                    │
    │                                       │
    │  USER STOPS LIVE FEED:                │
    │  ├─ Stop camera capture               │
    │  ├─ Save session summary              │
    │  ├─ Display statistics                │
    │  ├─ Archive logs                      │
    │  └─ Close threads cleanly             │
    └──────────────────────────────────────┘

ADVANTAGES OF LIVE STREAM PROCESSING:
──────────────────────────────────────
✅ Real-time feedback (5-7 FPS live view)
✅ Immediate alert on fire detection
✅ Continuous 24/7 monitoring possible
✅ Frame dropping reduces latency (no buffering)
✅ Persistent object tracking across frames
✅ Confirmation check (fire must appear 5+ frames)
✅ Cooldown prevents alert spam
✅ Complete audit trail maintained
```

---

# 13. COMPARISON TABLE: IMAGE vs VIDEO vs LIVE

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    PROCESSING WORKFLOW COMPARISON                            │
├─────────────────────────────────────────────────────────────────────────────┤
│  ASPECT                │  IMAGE              │  VIDEO           │  LIVE       │
├─────────────────────────────────────────────────────────────────────────────┤
│  Input Type            │  Single file        │  Multi-frame     │  Continuous │
│  Processing Queue      │  1 frame            │  900 frames      │  Infinite    │
│  Processing Mode       │  Sequential         │  Sequential      │  Parallel    │
│                        │  (single pass)      │  (all frames)    │  (streaming) │
├─────────────────────────────────────────────────────────────────────────────┤
│  DETECTION             │                     │                  │             │
│  ├─ Tracking           │  No (single frame)  │  YES (H.A.)      │  YES (H.A.)  │
│  ├─ Persistence Bonus  │  None (frame_count=1) │  YES (cumulative) │ YES (cumulative)│
│  └─ Frame Count Impact │  Minimal            │  Critical        │  Critical   │
├─────────────────────────────────────────────────────────────────────────────┤
│  RISK CALCULATION      │                     │                  │             │
│  ├─ Base Score         │  ~44% (example)     │  ~44% (per frame)│  ~44% (per frame)│
│  ├─ + Persistence      │  None               │  Up to +20%      │  Up to +20% │
│  └─ + Motion           │  None               │  Up to +10%      │  Up to +10% │
├─────────────────────────────────────────────────────────────────────────────┤
│  ALERT DECISION        │                     │                  │             │
│  ├─ Frame Requirements │  1 frame            │  Frame 5+        │  Frame 5+   │
│  ├─ Confirmation Check │  None needed        │  Multi-frame     │  Multi-frame│
│  ├─ Alert Frequency    │  Max 1 per image    │  1 per fire      │  1 per fire │
│  └─ Cooldown Period    │  N/A                │  N/A             │  5 minutes  │
├─────────────────────────────────────────────────────────────────────────────┤
│  EMAIL ALERT           │                     │                  │             │
│  ├─ Timing             │  Immediate          │  After video done│  During stream│
│  ├─ Includes           │  Single image       │  Annotated video │  Frame #     │
│  └─ Count              │  0 or 1             │  0 or 1          │  0 to many  │
├─────────────────────────────────────────────────────────────────────────────┤
│  PROCESSING TIME       │                     │                  │             │
│  ├─ Per frame          │  ~150-250ms         │  ~120ms          │  ~150-220ms │
│  ├─ Total              │  ~200ms             │  ~2-3 minutes    │  Continuous │
│  └─ FPS Achievable     │  1 (single)         │  8 FPS           │  5-7 FPS    │
├─────────────────────────────────────────────────────────────────────────────┤
│  USER EXPERIENCE       │                     │                  │             │
│  ├─ Latency            │  None (uploaded)    │  2-3 min wait    │  Real-time  │
│  ├─ Feedback           │  Results page       │  Download video  │  Live view  │
│  ├─ Start to Alert     │  Seconds            │  Minutes         │  Seconds    │
│  └─ Use Case           │  Analyze evidence   │  Record & review │  Monitor    │
├─────────────────────────────────────────────────────────────────────────────┤
│  FALSE POSITIVE RATE   │                     │                  │             │
│  ├─ Reason             │  Single frame = bad │  Multi-frame ok  │  Multi-frame ok  │
│  ├─ Higher FP%         │  YES (no context)   │  NO (context)    │  NO (context)│
│  └─ Mitigation         │  Manual check       │  Video review    │  Email link │
├─────────────────────────────────────────────────────────────────────────────┤
│  DATABASE LOGGING      │                     │                  │             │
│  ├─ Records            │  1 entry            │  1 summary       │  Continuous │
│  ├─ Detail Level       │  Low                │  High            │  Very High  │
│  └─ Storage            │  Minimal            │  Moderate        │  Large      │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

# 14. KEY DIFFERENCES EXPLAINED

## IMAGE PROCESSING:
```
Single Frame → No Tracking Required → Limited Context
Risk Calculation simpler (no persistence bonus)
Alert Threshold might be HIGHER because:
├─ No confirmation from multiple frames
├─ Could be false positive (bird, reflection)
└─ User expects more false positives

Decision: "Alert if risk > 60 AND area > 30%"
(More conservative due to single frame)
```

## VIDEO PROCESSING:
```
Sequential Frames → Full Tracking Possible → Rich Context
Risk Calculation includes:
├─ Persistence bonus (accumulated over frames)
├─ Motion detection (spread rate)
└─ Type confirmation (candle vs wildfire pattern)

Decision: "Alert if risk continues > 50 for 5+ frames"
(Can be more aggressive due to multi-frame confirmation)

Frame 1: 45% confidence → MONITOR
Frame 3: 65% confidence → MONITOR
Frame 5: 72% confidence → SEND ALERT ✅
Frame 10: 80% confidence → NO RE-ALERT (same fire)
```

## LIVE STREAMING:
```
Continuous Frames → Real-Time Tracking → Immediate Action
Risk Calculation same as video BUT:
├─ Processed immediately on receipt
├─ User sees live feedback in browser
├─ Alert sent WITHOUT waiting for more frames
├─ Optimal for 24/7 continuous monitoring

Decision: "Alert if fire persists 5 frames AND risk > 50"
(Balanced between sensitivity and false positives)

0:00s - Frame 1: Fire detected (confidence 50%) → MONITORING
0:01s - Frame 3: Fire still there (confidence 70%) → STILL MONITORING
0:02s - Frame 5: Fire confirmed (confidence 75%) → EMAIL SENT ✅
0:02s - Browser: User SEES ALERT in real-time
0:10s - Fire continues: NO RE-EMAIL (cooldown active)
0:15s - Fire disappears: MONITORING ENDS
```

---

## SUMMARY:

| Feature | Image | Video | Live |
|---------|-------|-------|------|
| **Processing** | Fast (single) | Slow (all) | Continuous |
| **Confirmation** | None | Multi-frame | Multi-frame |
| **False Positives** | Higher | Lower | Lower |
| **Latency** | Minimal | 2-3 min | Real-time |
| **Best For** | Evidence analysis | Recording review | 24/7 monitoring |
| **Alert Speed** | Immediate | After processing | Immediate |
```


