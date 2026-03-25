# feature_extractor.py
"""
Feature Extractor (Updated for good/bad fire logic)

This is the foundation of your "candle = good_fire" vs "room burning = bad_fire" system.
It calculates exactly the fields that AlertDecisionLogic expects:
    - area (% of frame)
    - concentration
    - danger_level
    - fire_type ('good_fire' / 'bad_fire' / 'smoke')

AlertDecisionLogic will later use these to decide whether to alert or treat it as safe.
"""

class FeatureExtractor:
    """
    Extracts structured + semantic features from detections
    for downstream decision making (AlertDecisionLogic + RiskCalculator).
    """

    def __init__(self):
        pass

    def extract_features(self, detections, frame_shape=None):
        """
        Convert YOLO detections to structured feature vectors.

        Args:
            detections (list): List of detection dicts from FireDetector
            frame_shape (tuple, optional): (height, width) for accurate % calculations

        Returns:
            list of dicts ready for AlertDecisionLogic
        """
        features_list = []

        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            width = max(0, x2 - x1)
            height = max(0, y2 - y1)
            area_pixels = width * height

            feature = {
                "class": det["class"],                  # "fire" or "smoke"
                "confidence": float(det["confidence"]),
                "bbox": det["bbox"],
                "bbox_area": area_pixels
            }

            # Geometric features (area ratio, center)
            if frame_shape is not None:
                frame_h, frame_w = frame_shape[:2]
                frame_area = frame_w * frame_h
                area_ratio = area_pixels / frame_area if frame_area > 0 else 0
                feature["bbox_area_ratio"] = round(area_ratio, 4)
                feature["center_x"] = round((x1 + width / 2) / frame_w, 4)
                feature["center_y"] = round((y1 + height / 2) / frame_h, 4)
            else:
                area_ratio = 0.0
                feature["bbox_area_ratio"] = 0.0
                feature["center_x"] = 0.0
                feature["center_y"] = 0.0

            # =========================================
            # 🔥 SEMANTIC FEATURES (used by AlertDecisionLogic)
            # =========================================
            feature["area"] = round(area_ratio * 100, 2)                    # % of frame
            feature["concentration"] = round(min(100, feature["confidence"] * 100), 2)

            # Danger level = simple weighted proxy for fuzzy logic
            # (0.5 × area + 0.5 × confidence). You can replace this later with real fuzzy logic.
            danger = (0.5 * area_ratio + 0.5 * feature["confidence"]) * 100
            feature["danger_level"] = round(danger, 2)

            # =========================================
            # 🔥 PRELIMINARY FIRE TYPE (good vs bad)
            # =========================================
            # This is exactly what you asked for:
            #   Candle / small controlled fire → good_fire
            #   Large / high-risk fire       → bad_fire
            cls = feature["class"].lower()
            if cls == "fire":
                if feature["danger_level"] > 60:          # ← tunable threshold
                    feature["fire_type"] = "bad_fire"
                else:
                    feature["fire_type"] = "good_fire"
            elif cls == "smoke":
                feature["fire_type"] = "smoke"
            else:
                feature["fire_type"] = "unknown"

            features_list.append(feature)

        return features_list

    def summarize_frame_features(self, features_list):
        """
        Summary for logging / UI / debugging
        """
        if not features_list:
            return {
                "num_detections": 0,
                "max_confidence": 0.0,
                "total_area": 0,
                "avg_area": 0,
                "max_danger": 0,
                "dominant_type": None
            }

        num_detections = len(features_list)
        max_confidence = max(f["confidence"] for f in features_list)
        total_area = sum(f["area"] for f in features_list)
        avg_area = total_area / num_detections
        max_danger = max(f["danger_level"] for f in features_list)

        # Count good_fire / bad_fire / smoke
        type_counts = {}
        for f in features_list:
            t = f.get("fire_type", "unknown")
            type_counts[t] = type_counts.get(t, 0) + 1

        dominant_type = max(type_counts, key=type_counts.get) if type_counts else None

        return {
            "num_detections": num_detections,
            "max_confidence": round(max_confidence, 3),
            "total_area": round(total_area, 2),
            "avg_area": round(avg_area, 2),
            "max_danger": round(max_danger, 2),
            "dominant_type": dominant_type
        }
