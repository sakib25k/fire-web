import os
import uuid
import cv2

def process_video(video_path, detector, save_dir="static/results"):
    """
    video_path: path to input video
    detector: instance of FireDetector
    save_dir: directory to save output video
    returns: output_video_path, summary_dict
    """
    os.makedirs(save_dir, exist_ok=True)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 25  # fallback
    
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    if w <= 0 or h <= 0:
        cap.release()
        raise RuntimeError(f"Invalid video dimensions: {w}x{h}")

    out_name = f"{uuid.uuid4().hex}.mp4"
    out_path = os.path.join(save_dir, out_name)

    # mp4 writer with proper codec
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(out_path, fourcc, fps, (w, h))
    
    if not writer.isOpened():
        cap.release()
        raise RuntimeError(f"Could not open video writer at: {out_path}")

    total_frames = 0
    total_detections = 0
    class_counter = {}

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        try:
            # Ensure frame has correct shape
            if frame is None or frame.size == 0:
                continue
            
            annotated, detections = detector.predict_frame(frame)
            
            # ✅ Keep only highest confidence detection per frame
            if detections:
                max_detection = max(detections, key=lambda d: d.get('confidence', 0))
                detections = [max_detection]
                # Remove unnecessary fields
                for det in detections:
                    det.pop('fire_type', None)
                    det.pop('fire_category', None)
            
            # Ensure annotated frame matches output dimensions
            if annotated.shape[:2] != (h, w):
                annotated = cv2.resize(annotated, (w, h))
            
            writer.write(annotated)

            total_frames += 1
            total_detections += len(detections)
            for d in detections:
                cls = d["class"]
                class_counter[cls] = class_counter.get(cls, 0) + 1
        except Exception as e:
            print(f"Error processing frame {total_frames}: {e}")
            continue

    cap.release()
    writer.release()

    summary = {
        "frames_processed": total_frames,
        "total_detections": total_detections,
        "class_detections": class_counter
    }

    return out_path.replace("\\", "/"), summary
