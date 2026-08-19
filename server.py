"""
AI Posture Guard v2.0 - Light Aesthetic Web Backend (server.py)
----------------------------------------------------------------
Zero-dependency HTTP & MJPEG Stream Server powering the Web UI.
Uses detector.py directly for 3D Face Laser Mesh, Emotion AI & Air Canvas.
"""

import os
import sys
import time
import json
import threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import cv2

from detector import PostureDetector

# Global App State
state = {
    "is_monitoring": False,
    "threshold": 90,
    "cooldown": 10,
    "last_dist": 0.0,
    "metrics": {
        "distance": 0,
        "tilt_angle": 0,
        "posture_stage": 1,
        "emotion_text": "NEUTRAL",
        "emotion_emoji": "😐"
    }
}

detector = None
cap = None
current_jpeg = None
lock = threading.Lock()
video_thread = None


def init_detector():
    global detector
    if detector is None:
        print("[SERVER] Initializing Python PostureDetector AI engine...")
        detector = PostureDetector(log_cb=lambda msg: print(f"[DETECTOR] {msg}"))


def video_worker():
    global cap, current_jpeg, state
    print("[SERVER] Starting camera capture worker thread...")
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)

    while state["is_monitoring"]:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.02)
            continue

        frame = cv2.flip(frame, 1)
        thresh = state["threshold"]

        proc_frame, metrics = detector.process_frame(frame, thresh, enable_air_canvas=True)
        
        with lock:
            state["last_dist"] = metrics.get("distance", 0.0)
            state["metrics"] = metrics

            # Encode frame to JPEG
            ret_jpg, jpeg_buf = cv2.imencode('.jpg', proc_frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
            if ret_jpg:
                current_jpeg = jpeg_buf.tobytes()

        time.sleep(0.03)

    if cap and cap.isOpened():
        cap.release()
    print("[SERVER] Camera worker stopped.")


class WebHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass # Suppress noisy log output in terminal

    def do_OPTIONS(self):
        self.send_response(200, "ok")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "X-Requested-With, Content-Type, Accept")
        self.end_headers()

    def do_GET(self):
        url_path = self.path.split('?')[0]

        if url_path in ["/", "/index.html"]:
            self._serve_static("index.html", "text/html")
        elif url_path == "/styles.css":
            self._serve_static("styles.css", "text/css")
        elif url_path == "/app_web.js":
            self._serve_static("app_web.js", "application/javascript")
        elif url_path == "/web_detector.js":
            self._serve_static("web_detector.js", "application/javascript")
        elif url_path == "/api/metrics":
            self._serve_json(state["metrics"])
        elif url_path == "/video_feed":
            self._serve_mjpeg_stream()
        else:
            self.send_error(404, "File Not Found")

    def do_POST(self):
        content_len = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_len).decode('utf-8') if content_len > 0 else ""

        try:
            req_json = json.loads(post_data) if post_data else {}
        except Exception:
            req_json = {}

        if self.path == "/api/start":
            if not state["is_monitoring"]:
                state["is_monitoring"] = True
                global video_thread
                video_thread = threading.Thread(target=video_worker, daemon=True)
                video_thread.start()
            self._serve_json({"status": "ok", "is_monitoring": True})

        elif self.path == "/api/stop":
            state["is_monitoring"] = False
            self._serve_json({"status": "ok", "is_monitoring": False})

        elif self.path == "/api/calibrate":
            if state["last_dist"] > 0:
                val = int(max(50, min(150, state["last_dist"])))
                state["threshold"] = val
                self._serve_json({"status": "ok", "threshold": val})
            else:
                self._serve_json({"status": "error", "message": "No distance data available"})

        elif self.path == "/api/clear_canvas":
            if detector:
                detector.clear_air_canvas()
            self._serve_json({"status": "ok"})

        elif self.path == "/api/settings":
            if "threshold" in req_json:
                state["threshold"] = int(req_json["threshold"])
            if "cooldown" in req_json:
                state["cooldown"] = int(req_json["cooldown"])
            self._serve_json({"status": "ok", "threshold": state["threshold"], "cooldown": state["cooldown"]})

        else:
            self.send_error(404, "Endpoint Not Found")

    def _serve_static(self, filename, content_type):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(base_dir, filename)

        if os.path.exists(file_path):
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            with open(file_path, "rb") as f:
                self.wfile.write(f.read())
        else:
            self.send_error(404, "File Not Found")

    def _serve_json(self, data):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "X-Requested-With, Content-Type, Accept")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def _serve_mjpeg_stream(self):
        self.send_response(200)
        self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache, private, no-store, must-revalidate")
        self.end_headers()


        try:
            while True:
                if not state["is_monitoring"]:
                    time.sleep(0.1)
                    continue

                with lock:
                    frame_bytes = current_jpeg

                if frame_bytes is not None:
                    self.wfile.write(b"--frame\r\n")
                    self.wfile.write(b"Content-Type: image/jpeg\r\n\r\n")
                    self.wfile.write(frame_bytes)
                    self.wfile.write(b"\r\n")

                time.sleep(0.04)
        except Exception:
            pass


def main():
    init_detector()
    port = 8000
    server_address = ('', port)
    httpd = ThreadingHTTPServer(server_address, WebHandler)
    print(f"==================================================")
    print(f"  AI POSTURE GUARD WEB SERVER RUNNING ON PORT {port}")
    print(f"  Open in Browser: http://localhost:{port}")
    print(f"==================================================")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        state["is_monitoring"] = False
        httpd.server_close()


if __name__ == "__main__":
    main()
