"""
AI Posture Guard v1.0 - Main Entry Point (app.py)
-------------------------------------------------
Ultra-compact entry point linking detector.py (AI Engine) and ui.py (Tkinter GUI).

Author: Senior Python & Computer Vision Engineer
"""

import time
import threading
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import cv2

from detector import PostureDetector
from ui import PostureGuardUI


class PostureGuardApp:
    """Main Orchestrator connecting detector.py and ui.py."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.is_monitoring = False
        self.video_thread = None
        self.cap = None
        self.last_alert_time = 0
        self.last_dist = 0.0

        cbs = {
            "start": self.start_monitoring,
            "stop": self.stop_monitoring,
            "calibrate": self.calibrate_posture,
            "clear_canvas": self.clear_air_canvas
        }

        self.ui = PostureGuardUI(self.root, cbs)
        self.detector = PostureDetector(log_cb=lambda m: self.root.after(0, self.ui.add_log, m))
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def start_monitoring(self):
        if self.is_monitoring:
            return
        self.is_monitoring = True
        self.ui.btn_start.config(state="disabled")
        self.ui.btn_stop.config(state="normal")
        self.ui.add_log(f"[{datetime.now().strftime('%H:%M:%S')}] POSTURE GUARD STARTED.")

        self.video_thread = threading.Thread(target=self._video_loop, daemon=True)
        self.video_thread.start()

    def stop_monitoring(self):
        if not self.is_monitoring:
            return
        self.is_monitoring = False
        self.ui.btn_start.config(state="normal")
        self.ui.btn_stop.config(state="disabled")
        self.ui.lbl_dist_val.config(text="-- px")
        self.ui.lbl_status_val.config(text="NOT GUARDING", fg=self.ui.TEXT_MUTED)
        self.ui.lbl_emotion_icon.config(text="😐")
        self.ui.lbl_emotion_val.config(text="NEUTRAL")
        self.ui.video_card.config(highlightbackground=self.ui.BORDER_COLOR)
        self.ui.video_label.config(image="", text="🎥 Camera Off\n\nClick 'Start Guard' to begin.")
        self.ui.add_log(f"[{datetime.now().strftime('%H:%M:%S')}] POSTURE GUARD STOPPED.")

    def calibrate_posture(self):
        if not self.is_monitoring:
            messagebox.showwarning("Setup Required", "Click 'Start Guard' first before saving posture!")
            return
        if self.last_dist > 0:
            val = int(max(50, min(150, self.last_dist)))
            self.ui.sensitivity_slider.set(val)
            self.ui.lbl_thresh_val.config(text=f"{val} px")
            self.ui.add_log(f"[{datetime.now().strftime('%H:%M:%S')}] POSTURE SAVED: Limit set to {val}px.")
            messagebox.showinfo("Posture Saved!", f"Ideal posture limit set to {val}px.")

    def clear_air_canvas(self):
        if self.detector:
            self.detector.clear_air_canvas()

    def _video_loop(self):
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(0)

        while self.is_monitoring:
            ret, frame = self.cap.read()
            if not ret:
                time.sleep(0.01)
                continue

            frame = cv2.flip(frame, 1)
            thresh = self.ui.sensitivity_slider.get()

            proc_frame, metrics = self.detector.process_frame(frame, thresh, enable_air_canvas=True)
            self.last_dist = metrics.get("distance", 0.0)
            stage = metrics.get("posture_stage", 1)

            # Desktop Alert Cooldown
            now = time.time()
            cooldown = self.ui.cooldown_slider.get()
            if stage != 1 and (now - self.last_alert_time) >= cooldown:
                self.last_alert_time = now
                ts = datetime.now().strftime("%H:%M:%S")
                if stage == 2:
                    self.root.after(0, self.ui.add_log, f"[{ts}] NOTICE: Mild slouch / leaning detected.")
                    self.ui.show_desktop_notification("Posture Reminder ⚠️", "Slight slouching! Sit upright.")
                else:
                    self.root.after(0, self.ui.add_log, f"[{ts}] WARNING: Severe posture breach!")
                    self.ui.show_desktop_notification("Posture Alert 🚨", "Bad posture / too close to screen!")

            # Render Frame to Tkinter
            rgb = cv2.cvtColor(proc_frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb)
            fw = max(300, self.ui.video_label.winfo_width())
            fh = max(200, self.ui.video_label.winfo_height())
            pil_img = pil_img.resize((fw, fh), Image.Resampling.LANCZOS)
            img_tk = ImageTk.PhotoImage(image=pil_img)

            self.root.after(0, self.ui.update_metrics, img_tk, metrics, self.is_monitoring)
            time.sleep(0.03)

        if self.cap and self.cap.isOpened():
            self.cap.release()

    def on_close(self):
        self.is_monitoring = False
        if self.cap and self.cap.isOpened():
            self.cap.release()
        cv2.destroyAllWindows()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = PostureGuardApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
