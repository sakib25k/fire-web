# app.py
import os
import uuid
import cv2
from flask import Flask, render_template, request, Response, jsonify
from dotenv import load_dotenv

from services.detector import FireDetector
from services.video_utils import process_video
from services.camera_utils import CameraStream
from services.alert_service import AlertService

# NEW: Full modern pipeline (replaces old DecisionEngine)
from services.feature_extractor import FeatureExtractor
from services.risk_utils import RiskCalculator
from services.alert_decision_logic import AlertDecisionLogic

# Load environment variables
load_dotenv()

app = Flask(__name__)

UPLOAD_DIR = "static/uploads"
RESULT_DIR = "static/results"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)

# =========================
# DETECTORS (OPTIMIZED)
# =========================
detector_image = FireDetector(
    model_path=os.getenv('MODEL_PATH', 'fire_smoke_train_t425/weights/best.pt'),
    conf=0.25,
    iou=0.40
)

detector_video = FireDetector(
    model_path=os.getenv('MODEL_PATH', 'fire_smoke_train_t425/weights/best.pt'),
    conf=0.20,
    iou=0.40
)

detector_live = FireDetector(
    model_path=os.getenv('MODEL_PATH', 'fire_smoke_train_t425/weights/best.pt'),
    conf=0.20,  # ⚡ Slightly increased for better detections in real-time
    iou=0.40
)

# =========================
# ALERT + DECISION COMPONENTS (NEW - single source of truth)
# =========================
alert_service = AlertService()

feature_extractor = FeatureExtractor()
risk_calculator = RiskCalculator()
alert_logic = AlertDecisionLogic()

# =========================
# GLOBAL CAMERA STREAM
# =========================
camera_stream = None

# =========================
# HELPERS
# =========================
def save_uploaded_file(file_storage, folder):
    ext = os.path.splitext(file_storage.filename)[1].lower()
    fname = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(folder, fname)
    file_storage.save(path)
    return path.replace("\\", "/")

# =========================
# ROUTES
# =========================
@app.route("/")
def home():
    return render_template("index.html")

# =========================
# IMAGE DETECTION (FULL GOOD/BAD FIRE PIPELINE)
# =========================
@app.route("/detect-image", methods=["POST"])
def detect_image():
    if "file" not in request.files:
        return "No file found", 400

    f = request.files["file"]
    if f.filename == "":
        return "Empty filename", 400

    img_path = save_uploaded_file(f, UPLOAD_DIR)
    out_path, detections = detector_image.predict_image(img_path, save_dir=RESULT_DIR)

    # DEFAULT decision
    decision = {
        "should_alert": False,
        "alert_type": "no_alert",
        "risk_score": 0,
        "reason": "No detections"
    }

    if detections:
        # Load image once to get shape for accurate area % calculation
        img = cv2.imread(img_path)
        if img is not None:
            # 1. Pick most dangerous detection
            best_det, risk_info = risk_calculator.select_most_dangerous(
                detections, frame_shape=img.shape
            )
            if best_det:
                # 2. Extract features (area, concentration, danger_level, fire_type)
                features_list = feature_extractor.extract_features(
                    [best_det], frame_shape=img.shape
                )
                enriched_det = features_list[0] if features_list else best_det

                # 3. FINAL DECISION (good_fire vs bad_fire)
                decision = alert_logic.decide_whether_to_alert({
                    **(risk_info or {}),
                    **best_det,
                    **enriched_det
                })

                # Send alert with smart title/message
                if decision["should_alert"]:
                    # Determine fire_type for email (not bad_fire always)
                    email_fire_type = enriched_det.get('fire_type', 'bad_fire')
                    if decision.get('alert_type') == 'smoke_detected':
                        email_fire_type = 'smoke'
                    
                    alert_service.send_email_alert(
                        image_path=out_path,
                        fire_type=email_fire_type,
                        detection_details={
                            'risk_score': decision.get('risk_score', 0),
                            'reason': decision.get('reason', ''),
                            'alert_type': decision.get('alert_type', ''),
                            'danger_level': enriched_det.get('danger_level', 0),
                            'confidence': enriched_det.get('confidence', 0),
                            'model_class': enriched_det.get('class', 'unknown'),
                            'fire_type': enriched_det.get('fire_type', 'unknown')
                        }
                    )

    return render_template(
        "result.html",
        kind="image",
        output_path=out_path,
        detections=detections,
        decision=decision
    )

# =========================
# VIDEO DETECTION (FULL PIPELINE)
# =========================
@app.route("/detect-video", methods=["POST"])
def detect_video():
    if "file" not in request.files:
        return "No file found", 400

    f = request.files["file"]
    if f.filename == "":
        return "Empty filename", 400

    video_path = save_uploaded_file(f, UPLOAD_DIR)

    out_path, summary = process_video(
        video_path,
        detector_video,
        alert_service=alert_service,
        save_dir=RESULT_DIR,
        clip_fps=15,
        clip_duration=5
        # decision_engine parameter removed - no longer needed
    )

    return render_template(
        "result.html",
        kind="video",
        output_path=out_path,
        summary=summary
    )

# =========================
# LIVE CAMERA
# =========================
@app.route("/live-camera")
def live_camera():
    return render_template("live_camera.html")

@app.route("/start-camera", methods=["POST"])
def start_camera():
    global camera_stream
    try:
        # Get optional parameters from request (handle both JSON and form data)
        if request.is_json:
            data = request.get_json() or {}
        else:
            data = request.form.to_dict() if request.form else {}
        flip_camera = data.get('flip_camera', False)  # Flip for laptop cameras
        
        if camera_stream is None:
            camera_stream = CameraStream(
                detector=detector_live,
                camera_index=0,
                alert_service=alert_service,
                cooldown_seconds=300,
                frame_skip=2,  # ⚡ Process more frames
                clip_fps=20,   # 📈 Higher FPS
                use_flipped_camera=flip_camera  # 📷 Camera flip option
            )

        camera_stream.start()
        return jsonify({
            "status": "success",
            "message": "Camera started ✅ | Optimizations Active: CLAHE, FP16, Adaptive Brightness"
        }), 200

    except Exception as e:
        print(f"❌ Error starting camera: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/stop-camera", methods=["POST"])
def stop_camera():
    global camera_stream
    try:
        if camera_stream:
            camera_stream.stop()
            camera_stream = None
            print("✅ Camera stopped successfully")
        return jsonify({"status": "success", "message": "Camera stopped"}), 200
    except Exception as e:
        print(f"❌ Error stopping camera: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

# =========================
# STREAMING
# =========================
def generate_frames():
    global camera_stream
    while camera_stream and camera_stream.running:
        frame = camera_stream.get_frame()
        if frame is not None:
            buffer = camera_stream.encode_frame(frame)
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer + b'\r\n')

@app.route("/video-feed")
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route("/get-detections")
def get_detections():
    global camera_stream
    if camera_stream:
        return jsonify(camera_stream.get_detections()), 200
    return jsonify({"count": 0, "detections": []}), 200

# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5001)
