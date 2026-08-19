"""
AI Posture Guard v1.0 - AI Detection & Sci-Fi Laser Face Scanner Engine (detector.py)
-------------------------------------------------------------------------------
Handles MediaPipe Task Landmarkers, 3-Stage Dynamic Posture Skeleton, Facial Emotion AI,
Virtual Air Canvas, 3D Face Shell Grid Mesh, and Slow-Motion Green Laser Scanner with Glowing Trail.

Author: Senior Python & Computer Vision Engineer
"""

import os
import math
import time
import urllib.request
import numpy as np
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


class PostureDetector:
    """High-Performance AI Detection & Sci-Fi Laser Face Scanner Engine."""

    def __init__(self, log_cb=None):
        self.log_cb = log_cb
        self.pose_detector = None
        self.face_detector = None
        self.hand_detector = None
        self.air_canvas = None
        self.prev_draw_pt = None
        self.DARK_BLUE = (180, 50, 20)  # BGR Dark Blue Air Canvas Color

        self._init_models()

    def _init_models(self):
        try:
            models_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
            os.makedirs(models_dir, exist_ok=True)
            paths = {
                "pose": os.path.join(models_dir, "pose_landmarker.task"),
                "face": os.path.join(models_dir, "face_landmarker.task"),
                "hand": os.path.join(models_dir, "hand_landmarker.task")
            }
            urls = {
                "pose": "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task",
                "face": "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task",
                "hand": "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
            }

            for k, p in paths.items():
                if not os.path.exists(p):
                    if self.log_cb:
                        self.log_cb(f"Downloading {k} AI model...")
                    urllib.request.urlretrieve(urls[k], p)

            self.pose_detector = vision.PoseLandmarker.create_from_options(
                vision.PoseLandmarkerOptions(base_options=python.BaseOptions(model_asset_path=paths["pose"]), num_poses=1)
            )
            self.face_detector = vision.FaceLandmarker.create_from_options(
                vision.FaceLandmarkerOptions(base_options=python.BaseOptions(model_asset_path=paths["face"]), num_faces=1)
            )
            self.hand_detector = vision.HandLandmarker.create_from_options(
                vision.HandLandmarkerOptions(base_options=python.BaseOptions(model_asset_path=paths["hand"]), num_hands=2)
            )

            if self.log_cb:
                self.log_cb("AI Detectors & Sci-Fi Face Shell Scanner initialized.")
        except Exception as e:
            if self.log_cb:
                self.log_cb(f"AI Model Error: {e}")

    def clear_air_canvas(self):
        if self.air_canvas is not None:
            self.air_canvas.fill(0)
            self.prev_draw_pt = None
            if self.log_cb:
                self.log_cb("AIR CANVAS: Cleared!")

    def process_frame(self, frame, threshold: float, enable_air_canvas: bool = True):
        h, w, _ = frame.shape
        if self.air_canvas is None or self.air_canvas.shape[:2] != (h, w):
            self.air_canvas = np.zeros((h, w, 3), dtype=np.uint8)

        dist, tilt, stage = 0.0, 0.0, 1
        emo_text, emo_emoji = "NEUTRAL", "😐"
        pt_l_eye, pt_r_eye, pt_nose, pt_mid_sh = None, None, None, None

        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

        # 1. 3D Face Mesh & Sci-Fi Face Shell Laser Scanner
        if self.face_detector:
            res = self.face_detector.detect(mp_img)
            if res and res.face_landmarks:
                lms = res.face_landmarks[0]
                pt_l_eye = (int(lms[33].x * w), int(lms[33].y * h))
                pt_r_eye = (int(lms[263].x * w), int(lms[263].y * h))
                pt_nose = (int(lms[1].x * w), int(lms[1].y * h))
                dist = math.hypot(pt_r_eye[0] - pt_l_eye[0], pt_r_eye[1] - pt_l_eye[1])
                emo_text, emo_emoji = self._get_emotion(lms, w, h)

                # Draw 3D Face Shell Grid Mesh & Slow-Motion Green Laser Scanner with Trailing Shadow
                self._draw_sci_fi_face_scanner(frame, lms, w, h)

        # 2. Pose Skeleton
        pose_lms = None
        if self.pose_detector:
            res = self.pose_detector.detect(mp_img)
            if res and res.pose_landmarks:
                pose_lms = res.pose_landmarks[0]
                lsh = (int(pose_lms[11].x * w), int(pose_lms[11].y * h))
                rsh = (int(pose_lms[12].x * w), int(pose_lms[12].y * h))
                pt_mid_sh = ((lsh[0] + rsh[0]) // 2, (lsh[1] + rsh[1]) // 2)
                if pt_nose is None:
                    pt_nose = (int(pose_lms[0].x * w), int(pose_lms[0].y * h))

        # 3. Air Canvas & Hand Skeleton
        if self.hand_detector:
            res = self.hand_detector.detect(mp_img)
            if res and res.hand_landmarks:
                for hlms in res.hand_landmarks:
                    pts = [(int(lm.x * w), int(lm.y * h)) for lm in hlms]
                    # Draw hand bone lines & dots
                    for s, e in [(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(0,9),(9,10),(10,11),(11,12),(0,13),(13,14),(14,15),(15,16),(0,17),(17,18),(18,19),(19,20)]:
                        cv2.line(frame, pts[s], pts[e], (255, 255, 255), 1, cv2.LINE_AA)
                    for p in pts:
                        cv2.circle(frame, p, 3, (0, 0, 230), -1)

                    if enable_air_canvas:
                        up = [pts[8][1] < pts[6][1], pts[12][1] < pts[10][1], pts[16][1] < pts[14][1], pts[20][1] < pts[18][1]]
                        if all(up):  # Open Palm -> Clear Canvas
                            self.air_canvas.fill(0)
                            self.prev_draw_pt = None
                        elif up[0] and not any(up[1:]):  # 1 Index Finger -> Draw
                            curr = pts[8]
                            cv2.circle(frame, curr, 8, self.DARK_BLUE, -1)
                            cv2.circle(frame, curr, 10, (255, 255, 255), 2)
                            if self.prev_draw_pt:
                                cv2.line(self.air_canvas, self.prev_draw_pt, curr, self.DARK_BLUE, 7, cv2.LINE_AA)
                            self.prev_draw_pt = curr
                        else:
                            self.prev_draw_pt = None

        if enable_air_canvas:
            mask = self.air_canvas > 0
            frame[mask] = self.air_canvas[mask]

        # 4. Posture Stage Evaluation & Distance in CM
        dist_cm = 0
        if dist > 0:
            # Physical distance formula: Larger eye pixel span = Face is CLOSER to camera (smaller cm)!
            dist_cm = int(round(4800.0 / max(25.0, dist)))
            if pt_nose and pt_mid_sh:
                tilt = math.degrees(math.atan2(abs(pt_nose[0] - pt_mid_sh[0]), max(1, abs(pt_mid_sh[1] - pt_nose[1]))))

            # min_safe_cm: Alert ONLY triggers if user gets closer than this exact limit (e.g. < 35 cm)
            min_safe_cm = threshold if (25 <= threshold <= 90) else 50

            if dist_cm < min_safe_cm or tilt > 24.0:
                stage = 3
                skel_color = (68, 68, 239)  # Red
            else:
                stage = 1
                skel_color = (129, 185, 16) # Green




            # Draw Pose Skeleton
            if pose_lms:
                pts = [(int(lm.x * w), int(lm.y * h)) for lm in pose_lms]
                connections = [(11,12),(11,23),(12,24),(23,24),(11,13),(13,15),(12,14),(14,16),(23,25),(25,27),(24,26),(26,28)]
                for s, e in connections:
                    cv2.line(frame, pts[s], pts[e], skel_color, 3, cv2.LINE_AA)

            # Top Status Banner Overlay (positioned with safe margin)
            banner_text = "GOOD POSTURE" if stage == 1 else ("MILD LEANING ⚠️" if stage == 2 else "WARNING: BAD POSTURE!")
            banner_bg = (16, 185, 129) if stage == 1 else ((11, 158, 245) if stage == 2 else (239, 68, 68))
            cv2.rectangle(frame, (20, 20), (390, 64), banner_bg, -1)
            cv2.putText(frame, banner_text, (30, 49), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)

        return frame, {
            "distance": dist_cm,
            "distance_px": int(round(dist)),
            "tilt_angle": int(round(tilt)),
            "posture_stage": stage,
            "emotion_text": emo_text,
            "emotion_emoji": emo_emoji
        }


    def _draw_sci_fi_face_scanner(self, frame, face_lms, w, h):
        """Draws 3D Face Shell Grid Mesh (vertical/horizontal thin lines) + Slow-Mo Green Laser with Glowing Trail."""
        pts = [(int(lm.x * w), int(lm.y * h)) for lm in face_lms]

        oval_indices = [
            10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365,
            379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93,
            234, 127, 162, 21, 54, 103, 67, 109
        ]

        # Bounding Box of Face
        x_coords = [pts[i][0] for i in oval_indices]
        y_coords = [pts[i][1] for i in oval_indices]
        x_min, x_max = min(x_coords), max(x_coords)
        y_min, y_max = min(y_coords), max(y_coords)

        # 1. Outer Face Contour Wireframe
        for i in range(len(oval_indices) - 1):
            cv2.line(frame, pts[oval_indices[i]], pts[oval_indices[i+1]], (245, 200, 20), 1, cv2.LINE_AA)
        cv2.line(frame, pts[oval_indices[-1]], pts[oval_indices[0]], (245, 200, 20), 1, cv2.LINE_AA)

        # 2. 3D Face Shell Grid Mesh (Thin Vertical & Horizontal Lines)
        horiz_lines = [
            [10, 338, 297, 332, 284, 251],          # Forehead
            [70, 63, 105, 66, 107, 336, 296, 334],   # Eyebrows level
            [33, 160, 158, 1, 385, 387, 263],        # Eye/Nose Bridge level
            [127, 116, 117, 1, 346, 345, 356],       # Cheeks level
            [61, 185, 40, 0, 270, 409, 291],         # Upper Lip level
            [146, 91, 181, 17, 405, 321, 375]        # Lower Lip/Chin level
        ]
        for line in horiz_lines:
            for i in range(len(line) - 1):
                if line[i] < len(pts) and line[i+1] < len(pts):
                    cv2.line(frame, pts[line[i]], pts[line[i+1]], (220, 180, 40), 1, cv2.LINE_AA)

        vert_lines = [
            [10, 151, 9, 8, 1, 2, 0, 17, 152],      # Center Line
            [109, 67, 103, 54, 33, 145, 153, 154, 155, 136, 152],  # Left Face Curve
            [337, 297, 332, 284, 263, 374, 380, 381, 382, 365, 152] # Right Face Curve
        ]
        for line in vert_lines:
            for i in range(len(line) - 1):
                if line[i] < len(pts) and line[i+1] < len(pts):
                    cv2.line(frame, pts[line[i]], pts[line[i+1]], (220, 180, 40), 1, cv2.LINE_AA)

        # 3. Corner Tech Reticle Ticks
        pad = 8
        rx1, ry1 = max(0, x_min - pad), max(0, y_min - pad)
        rx2, ry2 = min(w - 1, x_max + pad), min(h - 1, y_max + pad)
        clen = 15

        cv2.line(frame, (rx1, ry1), (rx1 + clen, ry1), (0, 255, 120), 2)
        cv2.line(frame, (rx1, ry1), (rx1, ry1 + clen), (0, 255, 120), 2)
        cv2.line(frame, (rx2, ry1), (rx2 - clen, ry1), (0, 255, 120), 2)
        cv2.line(frame, (rx2, ry1), (rx2, ry1 + clen), (0, 255, 120), 2)
        cv2.line(frame, (rx1, ry2), (rx1 + clen, ry2), (0, 255, 120), 2)
        cv2.line(frame, (rx1, ry2), (rx1, ry2 - clen), (0, 255, 120), 2)
        cv2.line(frame, (rx2, ry2), (rx2 - clen, ry2), (0, 255, 120), 2)
        cv2.line(frame, (rx2, ry2), (rx2, ry2 - clen), (0, 255, 120), 2)

        # 4. Slow Motion Emerald Green Laser Scanner with Glowing Trail/Shadow
        t = (time.time() * 0.8) % 2.0  # Slowed down speed (2.5s cycle)
        moving_down = (t <= 1.0)
        factor = (2.0 - t) if t > 1.0 else t
        scan_y = int(y_min + factor * (y_max - y_min))

        # Green Glowing Laser Trailing Shadow behind scan line
        overlay = frame.copy()
        trail_steps = 7
        for step in range(1, trail_steps + 1):
            offset = (step * 4) if moving_down else -(step * 4)
            trail_y = scan_y - offset
            if y_min <= trail_y <= y_max:
                alpha = max(0.04, 0.35 - (step * 0.04))
                cv2.line(overlay, (x_min - 3, trail_y), (x_max + 3, trail_y), (0, 255, 120), 2, cv2.LINE_AA)
                cv2.addWeighted(overlay, alpha, frame, 1.0 - alpha, 0, frame)

        # Main Glowing Green Laser Scan Line
        cv2.line(frame, (x_min - 5, scan_y), (x_max + 5, scan_y), (0, 255, 120), 2, cv2.LINE_AA)
        cv2.line(frame, (x_min - 5, scan_y), (x_max + 5, scan_y), (255, 255, 255), 1, cv2.LINE_AA)

        # Laser Core Glow
        glow = frame.copy()
        cv2.rectangle(glow, (x_min, scan_y - 3), (x_max, scan_y + 3), (0, 255, 120), -1)
        cv2.addWeighted(glow, 0.35, frame, 0.65, 0, frame)

        # Status Tag next to laser line
        cv2.putText(frame, "AI SCANNING...", (x_max + 8, scan_y + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 120), 1, cv2.LINE_AA)

    def _get_emotion(self, lms, w, h):
        try:
            pts = [(lm.x * w, lm.y * h) for lm in lms]
            mor = math.hypot(pts[14][0] - pts[13][0], pts[14][1] - pts[13][1]) / max(1.0, math.hypot(pts[291][0] - pts[61][0], pts[291][1] - pts[61][1]))
            smile = pts[13][1] - ((pts[61][1] + pts[291][1]) / 2.0)
            eyebrow_gap = pts[159][1] - pts[70][1]

            if mor > 0.38:
                return "SURPRISED", "😲"
            elif smile > 1.2:
                return "HAPPY", "😊"
            elif smile < -1.8:
                return "SAD", "😢"
            elif eyebrow_gap < 12.0:
                return "FOCUSED", "🧐"
            else:
                return "NEUTRAL", "😐"
        except Exception:
            return "NEUTRAL", "😐"
