# risk_utils.py
"""
Risk Calculator (Updated)

This file now works perfectly with the new pipeline:
    Detector → FeatureExtractor → RiskCalculator → AlertDecisionLogic

What it does:
1. Takes features from FeatureExtractor (danger_level, area, fire_type, etc.)
2. Adds tracking bonuses (persistence, growth, motion) that FeatureExtractor cannot see
3. Produces final risk_score (0-100) used for:
   - Selecting the most dangerous object in a frame
   - Feeding into AlertDecisionLogic (good_fire vs bad_fire decision)

Your candle vs room-burning logic lives in AlertDecisionLogic.
RiskCalculator only helps pick the "worst" object and adds temporal intelligence.
"""

class RiskCalculator:
    """
    Computes risk score using:
    - Base danger from FeatureExtractor (area + confidence)
    - Persistence (how long the object has been seen)
    - Growth / motion (expanding fire is more dangerous)
    """

    def __init__(
        self,
        w_conf=0.4,
        w_area=0.3,
        w_persistence=0.2,
        fire_boost=1.2,
        smoke_penalty=0.8
    ):
        self.w_conf = w_conf
        self.w_area = w_area
        self.w_persistence = w_persistence
        self.fire_boost = fire_boost
        self.smoke_penalty = smoke_penalty

    # =========================
    # MAIN RISK FUNCTION (now smarter)
    # =========================
    def compute_risk(self, detection, tracking_info=None, frame_shape=None):
        """
        detection: dict from FeatureExtractor or raw YOLO detection
                   (now contains danger_level, area, fire_type, etc.)
        """
        # ── Step 1: Base danger from FeatureExtractor (preferred) ──
        base_risk = detection.get("danger_level", 0.0)

        # Fallback if FeatureExtractor was not used yet (video processing)
        if base_risk == 0:
            confidence = detection.get("confidence", 0.0)
            conf_score = confidence * 100
            area_score = self._compute_area_score(detection.get("bbox", [0,0,0,0]), frame_shape)
            base_risk = self.w_conf * conf_score + self.w_area * area_score

        # ── Step 2: Tracking bonuses (persistence + growth) ──
        persistence_score = self._compute_persistence(tracking_info)
        growth_bonus = self._growth_bonus(tracking_info)

        # Combine: 70% base + 30% tracking (temporal intelligence)
        risk = (0.7 * base_risk) + (0.2 * persistence_score) + (0.1 * growth_bonus)

        # ── Step 3: Class modifier (fire is more dangerous than smoke) ──
        class_name = detection.get("class", "").lower()
        if "fire" in class_name:
            risk *= self.fire_boost
        elif "smoke" in class_name:
            risk *= self.smoke_penalty

        # Clamp 0–100
        risk = max(0, min(100, risk))

        return {
            "risk_score": round(risk, 2),
            "risk_level": self._risk_level(risk),
            "components": {
                "base_danger": round(base_risk, 2),
                "persistence": round(persistence_score, 2),
                "growth_bonus": round(growth_bonus, 2)
            }
        }

    # =========================
    # SELECT MOST DANGEROUS OBJECT (used in Camera & Video)
    # =========================
    def select_most_dangerous(self, detections, tracked_objects=None, frame_shape=None):
        """
        Returns (best_detection_dict, best_risk_info) tuple
        """
        if not detections:
            return None, None

        best_det = None
        best_info = None
        best_score = -1

        for det in detections:
            track_info = self._find_tracking_info(det, tracked_objects)

            risk_info = self.compute_risk(
                det,
                tracking_info=track_info,
                frame_shape=frame_shape
            )

            if risk_info["risk_score"] > best_score:
                best_score = risk_info["risk_score"]
                best_det = det
                best_info = risk_info

        return best_det, best_info

    # =========================
    # PRIVATE HELPERS (unchanged but cleaner)
    # =========================
    def _compute_area_score(self, bbox, frame_shape):
        if not frame_shape:
            return 0
        x1, y1, x2, y2 = bbox
        area = max(0, (x2 - x1)) * max(0, (y2 - y1))
        h, w = frame_shape[:2]
        frame_area = h * w
        if frame_area == 0:
            return 0
        ratio = area / frame_area
        return min(ratio * 150, 100)

    def _compute_persistence(self, tracking_info):
        if not tracking_info:
            return 0
        frames_seen = tracking_info.get("frames_seen", 1)
        return min(frames_seen * 3, 100)

    def _growth_bonus(self, tracking_info):
        if not tracking_info:
            return 0
        history = tracking_info.get("area_history", [])
        if len(history) < 3:
            return 0
        if history[-1] > history[-2] > history[-3]:
            growth_rate = history[-1] - history[-2]
            return min(growth_rate * 0.01, 15)
        return 0

    def _find_tracking_info(self, detection, tracked_objects):
        if not tracked_objects:
            return None

        best_match = None
        best_iou = 0

        for obj in tracked_objects.values():
            iou = self._iou(detection["bbox"], obj["bbox"])
            if iou > 0.3 and iou > best_iou:
                best_iou = iou
                best_match = obj

        return best_match

    def _iou(self, boxA, boxB):
        xA = max(boxA[0], boxB[0])
        yA = max(boxA[1], boxB[1])
        xB = min(boxA[2], boxB[2])
        yB = min(boxA[3], boxB[3])

        inter_area = max(0, xB - xA) * max(0, yB - yA)
        boxA_area = max(0, boxA[2] - boxA[0]) * max(0, boxA[3] - boxA[1])
        boxB_area = max(0, boxB[2] - boxB[0]) * max(0, boxB[3] - boxB[1])

        union = boxA_area + boxB_area - inter_area + 1e-6
        return inter_area / union

    def _risk_level(self, score):
        if score >= 80:
            return "CRITICAL"
        elif score >= 60:
            return "HIGH"
        elif score >= 40:
            return "MEDIUM"
        else:
            return "LOW"


# =========================================
# BACKWARD COMPATIBILITY FOR VIDEO_UTILS
# =========================================
def select_most_dangerous(detections, tracked_objects=None, frame_shape=None):
    """
    Top-level function so old import in video_utils.py works.
    Returns ONLY the best detection dict (as expected by video processing).
    """
    calc = RiskCalculator()
    best_det, _ = calc.select_most_dangerous(detections, tracked_objects, frame_shape)
    return best_det
