# video_utils.py
"""
Video Processing (FINAL VERSION - Fully Integrated)

Now uses the exact same pipeline as live camera:
    Detector → FeatureExtractor → RiskCalculator → AlertDecisionLogic → AlertService

This means uploaded videos also correctly distinguish:
- "good_fire" (candle-style, controlled) → safe_fire (INFO only)
- "bad_fire" (room burning) → immediate alert

Short clips are saved and sent with proper decision info.
"""

import os
import uuid
import cv2
import time
from collections import deque

# NEW: Full modern pipeline imports
from services.feature_extractor import FeatureExtractor
from services.risk_utils import RiskCalculator
from services.alert_decision_logic import AlertDecisionLogic


# =========================
# MAIN VIDEO PROCESSING
# =========================
def process_video(
    video_path,
    detector,
    alert_service=None,
    decision_engine=None,      # ← kept for backward compatibility with old App.py (will be removed later)
    save_dir="static/results",
    frame_skip=2,
    resize_dim=(416, 416),
    clip_fps=15,
    clip_duration=5
):
    """
    Processes uploaded video with full good/bad fire logic.
    """
    os.makedirs(save_dir, exist_ok=True)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if w <= 0 or h <= 0:
        cap.release()
        raise RuntimeError("Invalid video dimensions")

    out_name = f"{uuid.uuid4().hex}.mp4"
    out_path = os.path.join(save_dir, out_name)

    writer = cv2.VideoWriter(
        out_path,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (w, h)
    )

    # =========================
    # NEW COMPONENTS (same as CameraStream)
    # =========================
    feature_extractor = FeatureExtractor()
    risk_calculator = RiskCalculator()
    alert_logic = AlertDecisionLogic()

    # =========================
    # STATS + BUFFER
    # =========================
    total_frames = 0
    total_detections = 0
    class_counter = {}

    clip_buffer = deque(maxlen=int(clip_fps * clip_duration))

    frame_count = 0
    last_alert_time = 0
    cooldown_seconds = 10  # short cooldown for video processing

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        total_frames += 1
        clip_buffer.append(frame.copy())

        # Frame skip
        if frame_count % frame_skip != 0:
            writer.write(frame)
            continue

        try:
            # 1. Fast inference
            small_frame = cv2.resize(frame, resize_dim)
            annotated_small, raw_detections = detector.predict_frame(small_frame)
            annotated = cv2.resize(annotated_small, (w, h))

            # 2. Filter low confidence
            detections = [d for d in raw_detections if d.get("confidence", 0) > 0.5]

            # 3. Risk-based selection (single-frame, no tracker)
            best_det = None
            best_risk_info = None
            if detections:
                # Use RiskCalculator (works without tracked_objects)
                best_det, best_risk_info = risk_calculator.select_most_dangerous(
                    detections,
                    tracked_objects=None,
                    frame_shape=frame.shape
                )

                if best_det:
                    cls = best_det.get("class", "unknown")
                    class_counter[cls] = class_counter.get(cls, 0) + 1
                    total_detections += 1

            # 4. Enrich with features (area %, concentration, danger_level, fire_type)
            if best_det:
                features_list = feature_extractor.extract_features(
                    [best_det], frame_shape=frame.shape
                )
                enriched_det = features_list[0] if features_list else best_det

                # 5. FINAL DECISION (good_fire vs bad_fire)
                decision = alert_logic.decide_whether_to_alert({
                    **(best_risk_info or {}),
                    **best_det,
                    **enriched_det
                })

                # 6. ALERT if needed
                if alert_service and decision["should_alert"]:
                    now = time.time()
                    alert_type = decision.get("alert_type", "unknown")

                    if now - last_alert_time > cooldown_seconds:
                        last_alert_time = now

                        # Send email with full decision (smart title + message)
                        image_path = None  # video doesn't save per-frame screenshot by default
                        fire_type = 'smoke' if alert_type == 'smoke_detected' else 'bad_fire'
                        alert_service.send_email_alert(
                            image_path=image_path,
                            fire_type=fire_type,
                            detection_details={
                                'risk_score': decision.get('risk_score', 0),
                                'reason': decision.get('reason', ''),
                                'alert_type': alert_type
                            }
                        )

                        print(f"🚨 VIDEO ALERT → {alert_type} | Risk: {decision['risk_score']}")

                        # Save short clip + attach decision
                        if len(clip_buffer) > 5:
                            record_short_clip(
                                frames=list(clip_buffer),
                                alert_service=alert_service,
                                fps=clip_fps,
                                decision=decision   # ← passes good/bad fire info
                            )

            # Write annotated frame
            writer.write(annotated)

        except Exception as e:
            print(f"[VideoUtils] Error at frame {frame_count}: {e}")
            writer.write(frame)
            continue

    cap.release()
    writer.release()

    summary = {
        "frames_processed": total_frames,
        "total_detections": total_detections,
        "class_detections": class_counter
    }

    return out_path.replace("\\", "/"), summary


# =========================
# SHORT CLIP RECORDER (UPDATED)
# =========================
def record_short_clip(
    frames,
    alert_service,
    fps=15,
    decision=None,          # ← NEW: optional decision from AlertDecisionLogic
    save_dir="static/alerts"
):
    """
    Save short clip and notify AlertService with decision info.
    Works for both live camera and video processing.
    """
    if not frames:
        return None

    os.makedirs(save_dir, exist_ok=True)

    h, w = frames[0].shape[:2]

    filename = f"{uuid.uuid4().hex}.mp4"
    path = os.path.join(save_dir, filename)

    writer = cv2.VideoWriter(
        path,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (w, h)
    )

    try:
        for f in frames:
            if f.shape[:2] != (h, w):
                f = cv2.resize(f, (w, h))
            writer.write(f)

        writer.release()

        # Send clip alert with decision (for correct title/message)
        alert_service.send_short_clip_alert(
            frames=frames,      # pass frames (new signature)
            decision=decision
        )

        return path.replace("\\", "/")

    except Exception as e:
        print(f"[VideoUtils] Clip save error: {e}")
        writer.release()
        return None
