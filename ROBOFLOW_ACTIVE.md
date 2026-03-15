# 🔥 Roboflow API Detection System - LIVE

## ✅ System Status: RUNNING

| Status | Details |
|--------|---------|
| **Server** | ✅ Flask on http://127.0.0.1:5000/ |
| **Port** | ✅ 5000 LISTENING |
| **Detector** | ✅ Roboflow API (Cloud-based) |
| **Model** | ✅ custom-workflow-4 (sakib-r4pa1) |
| **API Key** | ✅ kq6xgu07S1BTWybs5D0q |

---

## 🎯 Current Setup

**Detection Method:** Roboflow Serverless API
- Workspace: `sakib-r4pa1`
- Workflow: `custom-workflow-4`
- API Endpoint: `https://serverless.roboflow.com/workflows/run`
- Base64 Image Encoding: ✅ Enabled

**Three Detection Modes:**
1. ✅ **Image Upload** → Send to Roboflow API
2. ✅ **Video Processing** → Frame-by-frame Roboflow detection
3. ✅ **Live Camera** → Real-time Roboflow streaming

**Additional Features:**
- 🧠 Fuzzy Logic Classification (8 rules)
- 📊 Danger Level Scoring (0-100)
- 🔴 Color-coded Detections
- 📧 Email/WhatsApp Alerts (optional)

---

## 🚀 Access Your System

```
http://127.0.0.1:5000/
```

1. Open the URL in your browser
2. Choose detection mode (Image/Video/Camera)
3. Upload or start camera
4. Results processed via Roboflow API

---

## 🔧 System Architecture

```
┌─ User Input (Image/Video/Camera)
│
├─ Frame Extraction
│  └─ Convert to Base64
│
├─ Roboflow API Call
│  ├─ Endpoint: serverless.roboflow.com
│  ├─ Workspace: sakib-r4pa1
│  ├─ Workflow: custom-workflow-4
│  └─ Method: POST JSON with base64 image
│
├─ API Response Parsing
│  └─ Extract predictions from workflow output
│
├─ Annotations
│  ├─ Draw bounding boxes
│  ├─ Add danger levels
│  └─ Color-code results (Red/Yellow/Orange)
│
├─ Fuzzy Classification (Backup)
│  └─ 8-rule system for fire type determination
│
└─ User Display
   └─ Web UI with annotated results
```

---

## 📝 Configuration Files

**Active Files:**
- `app.py` - Uses `RoboflowDetector` ✅
- `services/roboflow_detector.py` - Roboflow API client ✅
- `services/fuzzy_classifier.py` - Intelligent fire classification ✅

**Not Using:**
- `services/detector.py` - YOLOv8m (disabled)
- `models/yolov8m.pt` - Local model (not needed)

---

## 🌐 API Integration Details

**Roboflow Credentials:**
```python
API Key:       kq6xgu07S1BTWybs5D0q
Workspace:     sakib-r4pa1
Workflow ID:   custom-workflow-4
Endpoint:      https://serverless.roboflow.com/workflows/run
```

**Payload Format:**
```json
{
  "api_key": "kq6xgu07S1BTWybs5D0q",
  "workspace_name": "sakib-r4pa1",
  "workflow_id": "custom-workflow-4",
  "image": {
    "type": "base64",
    "value": "<base64_encoded_image>"
  },
  "use_cache": true
}
```

---

## ✨ Features

- ✅ Cloud-based fire detection (no GPU needed)
- ✅ Real-time processing
- ✅ Fuzzy logic fire classification
- ✅ Danger scoring
- ✅ Image, Video, Live Camera support
- ✅ Bounding box annotations
- ✅ Alert system ready

---

## 🎬 What to Do Next

1. **Test the System:**
   - Open http://127.0.0.1:5000/
   - Upload an image with fire
   - See Roboflow API results

2. **View Logs:**
   ```bash
   tail -f app.log
   ```

3. **Train Better Model:**
   - Collect fire/smoke images
   - Train Roboflow model on your data
   - Update workflow_id when ready

---

**Status:** ✅ SYSTEM RUNNING WITH ROBOFLOW API
**Access:** http://127.0.0.1:5000/
**Detection Method:** Cloud-based Roboflow Serverless API
