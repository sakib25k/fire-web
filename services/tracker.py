# tracker.py
import numpy as np
from collections import OrderedDict


class CentroidTracker:
    def __init__(self, max_disappeared=10, distance_threshold=50):
        """
        Args:
            max_disappeared: number of frames to keep "lost" objects
            distance_threshold: max distance to match same object
        """
        self.next_object_id = 0
        self.objects = OrderedDict()
        self.disappeared = OrderedDict()

        self.max_disappeared = max_disappeared
        self.distance_threshold = distance_threshold

    # =========================
    # REGISTER NEW OBJECT
    # =========================
    def register(self, centroid, bbox, detection):
        x1, y1, x2, y2 = bbox
        area = (x2 - x1) * (y2 - y1)

        self.objects[self.next_object_id] = {
            "centroid": centroid,
            "bbox": bbox,
            "detection": detection,

            # ✅ ALERT CONTROL
            "alert_sent": False,

            # ✅ TEMPORAL FEATURES
            "frames_seen": 1,
            "history": [centroid],
            "area_history": [area],

            # ✅ MOTION
            "velocity": (0, 0)
        }

        self.disappeared[self.next_object_id] = 0
        self.next_object_id += 1

    # =========================
    # REMOVE OBJECT
    # =========================
    def deregister(self, object_id):
        del self.objects[object_id]
        del self.disappeared[object_id]

    # =========================
    # UPDATE TRACKER
    # =========================
    def update(self, detections):
        """
        Args:
            detections: list of detection dicts with bbox

        Returns:
            tracked_objects dict
        """

        # =========================
        # NO DETECTIONS
        # =========================
        if len(detections) == 0:
            for object_id in list(self.disappeared.keys()):
                self.disappeared[object_id] += 1

                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)

            return self.objects

        # =========================
        # COMPUTE CENTROIDS
        # =========================
        input_centroids = []
        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            cX = int((x1 + x2) / 2.0)
            cY = int((y1 + y2) / 2.0)
            input_centroids.append((cX, cY))

        # =========================
        # NO EXISTING OBJECTS
        # =========================
        if len(self.objects) == 0:
            for i in range(len(input_centroids)):
                self.register(
                    input_centroids[i],
                    detections[i]["bbox"],
                    detections[i]
                )
            return self.objects

        # =========================
        # MATCH EXISTING OBJECTS
        # =========================
        object_ids = list(self.objects.keys())
        object_centroids = [obj["centroid"] for obj in self.objects.values()]

        D = self._compute_distance(object_centroids, input_centroids)

        rows = D.min(axis=1).argsort()
        cols = D.argmin(axis=1)[rows]

        used_rows = set()
        used_cols = set()

        for (row, col) in zip(rows, cols):
            if row in used_rows or col in used_cols:
                continue

            if D[row][col] > self.distance_threshold:
                continue

            object_id = object_ids[row]

            # =========================
            # UPDATE OBJECT
            # =========================
            obj = self.objects[object_id]

            # Previous centroid
            prev_centroid = obj["centroid"]

            # New centroid
            new_centroid = input_centroids[col]

            # Update centroid + bbox
            obj["centroid"] = new_centroid
            obj["bbox"] = detections[col]["bbox"]
            obj["detection"] = detections[col]

            # =========================
            # UPDATE TEMPORAL DATA
            # =========================
            obj["frames_seen"] += 1
            obj["history"].append(new_centroid)

            # Limit history size
            if len(obj["history"]) > 30:
                obj["history"].pop(0)

            # =========================
            # AREA TRACKING
            # =========================
            x1, y1, x2, y2 = detections[col]["bbox"]
            area = (x2 - x1) * (y2 - y1)

            obj["area_history"].append(area)
            if len(obj["area_history"]) > 20:
                obj["area_history"].pop(0)

            # =========================
            # VELOCITY (MOTION)
            # =========================
            dx = new_centroid[0] - prev_centroid[0]
            dy = new_centroid[1] - prev_centroid[1]
            obj["velocity"] = (dx, dy)

            # Reset disappeared counter
            self.disappeared[object_id] = 0

            used_rows.add(row)
            used_cols.add(col)

        # =========================
        # HANDLE DISAPPEARED
        # =========================
        unused_rows = set(range(D.shape[0])).difference(used_rows)
        for row in unused_rows:
            object_id = object_ids[row]
            self.disappeared[object_id] += 1

            if self.disappeared[object_id] > self.max_disappeared:
                self.deregister(object_id)

        # =========================
        # REGISTER NEW OBJECTS
        # =========================
        unused_cols = set(range(len(input_centroids))).difference(used_cols)
        for col in unused_cols:
            self.register(
                input_centroids[col],
                detections[col]["bbox"],
                detections[col]
            )

        return self.objects

    # =========================
    # DISTANCE CALCULATION
    # =========================
    def _compute_distance(self, A, B):
        """
        Compute Euclidean distance between centroid lists
        """
        A = np.array(A)
        B = np.array(B)

        D = np.linalg.norm(A[:, np.newaxis] - B, axis=2)
        return D
