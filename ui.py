"""
AI Posture Guard v1.0 - Optimized UI System (ui.py)
------------------------------------------------
Streamlined Tkinter Layout, Warm Beige Aesthetics, Dynamic Glow, and Metrics.

Author: Senior Python & Computer Vision Engineer
"""

import tkinter as tk
from tkinter import ttk
from plyer import notification


class PostureGuardUI:
    """Sleek, High-Performance Tkinter GUI System."""

    def __init__(self, root: tk.Tk, callbacks: dict):
        self.root = root
        self.cb = callbacks

        # Warm Beige Theme Palette
        self.BG_BEIGE = "#F8F6F0"
        self.CARD_WHITE = "#FFFFFF"
        self.BORDER_COLOR = "#E5E0D8"
        self.ACCENT_AMBER = "#D97706"
        self.ACCENT_GREEN = "#10B981"
        self.ACCENT_RED = "#EF4444"
        self.TEXT_MAIN = "#1E293B"
        self.TEXT_MUTED = "#64748B"

        self.root.title("AI Posture Guard v1.0 - Posture & Emotion AI")
        self.root.geometry("1140x760")
        self.root.minsize(1020, 680)
        self.root.configure(bg=self.BG_BEIGE)

        self._setup_styles()
        self._build_layout()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=self.BG_BEIGE)
        style.configure("Header.TLabel", background=self.CARD_WHITE, foreground=self.TEXT_MAIN, font=("Segoe UI", 18, "bold"))
        style.configure("SubHeader.TLabel", background=self.CARD_WHITE, foreground=self.TEXT_MUTED, font=("Segoe UI", 10))
        style.configure("CardTitle.TLabel", background=self.CARD_WHITE, foreground=self.TEXT_MAIN, font=("Segoe UI", 12, "bold"))
        style.configure("CardLabel.TLabel", background=self.CARD_WHITE, foreground=self.TEXT_MUTED, font=("Segoe UI", 10))
        style.configure("Horizontal.TScale", background=self.CARD_WHITE, troughcolor="#E2E8F0")

    def _build_layout(self):
        self.root.columnconfigure(0, weight=6, minsize=580)
        self.root.columnconfigure(1, weight=4, minsize=400)
        self.root.rowconfigure(0, weight=1)

        # Left Column: Video Card with Dynamic Stage Glow Border
        left = ttk.Frame(self.root, padding=15)
        left.grid(row=0, column=0, sticky="nsew")
        left.rowconfigure(0, weight=1)
        left.columnconfigure(0, weight=1)

        self.video_card = tk.Frame(left, bg=self.CARD_WHITE, bd=0, highlightthickness=3, highlightbackground=self.BORDER_COLOR)
        self.video_card.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.video_card.rowconfigure(0, weight=1)
        self.video_card.columnconfigure(0, weight=1)

        self.video_label = tk.Label(self.video_card, text="🎥 Camera Off\n\nClick 'Start Guard' to begin.", font=("Segoe UI", 14), fg=self.TEXT_MUTED, bg="#1E293B")
        self.video_label.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        # Right Column: Dashboard Controls & Metrics
        right = ttk.Frame(self.root, padding=15)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)

        # Header Card
        h_card = self._create_card(right, row=0)
        ttk.Label(h_card, text="AI Posture Guard v1.0", style="Header.TLabel").pack(anchor="w")
        ttk.Label(h_card, text="Posture Alignment, Emotion AI & Air Painting", style="SubHeader.TLabel").pack(anchor="w", pady=(2, 0))

        # Metrics Card
        m_card = self._create_card(right, row=1)
        ttk.Label(m_card, text="Live Metrics", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 6))

        m_grid = tk.Frame(m_card, bg=self.CARD_WHITE)
        m_grid.pack(fill="x")
        m_grid.columnconfigure(0, weight=1)
        m_grid.columnconfigure(1, weight=1)

        dist_box = self._create_box(m_grid, row=0, col=0, padx=(0, 3))
        tk.Label(dist_box, text="Distance", font=("Segoe UI", 9), fg=self.TEXT_MUTED, bg="#F1F5F9").pack()
        self.lbl_dist_val = tk.Label(dist_box, text="-- px", font=("Segoe UI", 15, "bold"), fg=self.TEXT_MAIN, bg="#F1F5F9")
        self.lbl_dist_val.pack()

        status_box = self._create_box(m_grid, row=0, col=1, padx=(3, 0))
        tk.Label(status_box, text="Status", font=("Segoe UI", 9), fg=self.TEXT_MUTED, bg="#F1F5F9").pack()
        self.lbl_status_val = tk.Label(status_box, text="NOT GUARDING", font=("Segoe UI", 10, "bold"), fg=self.TEXT_MUTED, bg="#F1F5F9")
        self.lbl_status_val.pack(pady=(2, 0))

        # HUGE Emotion Emoji Display Box
        emo_box = tk.Frame(m_grid, bg="#F8FAFC", padx=10, pady=8, highlightthickness=1, highlightbackground=self.BORDER_COLOR)
        emo_box.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(5, 0))
        tk.Label(emo_box, text="Detected Facial Emotion", font=("Segoe UI", 9, "bold"), fg=self.TEXT_MUTED, bg="#F8FAFC").pack()

        self.lbl_emotion_icon = tk.Label(emo_box, text="😐", font=("Segoe UI Emoji", 34), bg="#F8FAFC")
        self.lbl_emotion_icon.pack(pady=(1, 0))

        self.lbl_emotion_val = tk.Label(emo_box, text="NEUTRAL", font=("Segoe UI", 11, "bold"), fg=self.TEXT_MAIN, bg="#F8FAFC")
        self.lbl_emotion_val.pack()

        # Sliders Card
        ctrl_card = self._create_card(right, row=2)
        self.sensitivity_slider, self.lbl_thresh_val = self._create_slider(ctrl_card, "Warning Limit:", 50, 150, 90, "px")
        self.cooldown_slider, self.lbl_cooldown_val = self._create_slider(ctrl_card, "Reminder Delay:", 5, 30, 10, "s")

        # Action Buttons Card
        btn_card = self._create_card(right, row=3)
        b_grid = tk.Frame(btn_card, bg=self.CARD_WHITE)
        b_grid.pack(fill="x")
        b_grid.columnconfigure(0, weight=1)
        b_grid.columnconfigure(1, weight=1)

        self.btn_start = self._create_btn(b_grid, "▶ Start Guard", self.ACCENT_GREEN, self.cb["start"], row=0, col=0, padx=(0, 3))
        self.btn_stop = self._create_btn(b_grid, "⏹ Stop Guard", self.ACCENT_RED, self.cb["stop"], row=0, col=1, padx=(3, 0), state="disabled")

        sub_grid = tk.Frame(btn_card, bg=self.CARD_WHITE)
        sub_grid.pack(fill="x", pady=(4, 0))
        sub_grid.columnconfigure(0, weight=1)
        sub_grid.columnconfigure(1, weight=1)

        self._create_btn(sub_grid, "🎯 Save Posture", self.ACCENT_AMBER, self.cb["calibrate"], row=0, col=0, padx=(0, 2))
        self._create_btn(sub_grid, "🧹 Clear Canvas", "#2563EB", self.cb["clear_canvas"], row=0, col=1, padx=(2, 0))

        # Log Card
        log_card = self._create_card(right, row=4, fill_expand=True)
        right.rowconfigure(4, weight=1)
        ttk.Label(log_card, text="Activity Log", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 4))

        log_f = tk.Frame(log_card, bg="#FAFAF9", highlightthickness=1, highlightbackground=self.BORDER_COLOR)
        log_f.pack(fill="both", expand=True)

        self.txt_log = tk.Text(log_f, bg="#FAFAF9", fg=self.TEXT_MAIN, font=("Consolas", 9), bd=0, relief="flat", wrap="word", state="disabled")
        sc = ttk.Scrollbar(log_f, orient="vertical", command=self.txt_log.yview)
        self.txt_log.configure(yscrollcommand=sc.set)
        sc.pack(side="right", fill="y")
        self.txt_log.pack(side="left", fill="both", expand=True, padx=4, pady=4)

    def _create_card(self, parent, row, fill_expand=False):
        c = tk.Frame(parent, bg=self.CARD_WHITE, padx=14, pady=10, highlightthickness=1, highlightbackground=self.BORDER_COLOR)
        c.grid(row=row, column=0, sticky="nsew" if fill_expand else "ew", pady=(0, 8))
        return c

    def _create_box(self, parent, row, col, padx=(0, 0)):
        b = tk.Frame(parent, bg="#F1F5F9", padx=8, pady=6, highlightthickness=1, highlightbackground=self.BORDER_COLOR)
        b.grid(row=row, column=col, sticky="nsew", padx=padx)
        return b

    def _create_slider(self, parent, label_text, f, t, val, unit):
        hdr = tk.Frame(parent, bg=self.CARD_WHITE)
        hdr.pack(fill="x")
        ttk.Label(hdr, text=label_text, style="CardLabel.TLabel").pack(side="left")
        lbl_v = tk.Label(hdr, text=f"{val} {unit}", font=("Segoe UI", 9, "bold"), fg=self.ACCENT_AMBER, bg=self.CARD_WHITE)
        lbl_v.pack(side="right")

        def _cmd(v):
            lbl_v.config(text=f"{int(float(v))} {unit}")

        s = ttk.Scale(parent, from_=f, to=t, value=val, orient="horizontal", style="Horizontal.TScale", command=_cmd)
        s.pack(fill="x", pady=(2, 6))
        return s, lbl_v

    def _create_btn(self, parent, text, bg, cmd, row=0, col=0, padx=(0, 0), state="normal"):
        b = tk.Button(parent, text=text, font=("Segoe UI", 9, "bold"), bg=bg, fg="#FFFFFF", bd=0, relief="flat", padx=8, pady=6, cursor="hand2", command=cmd, state=state)
        b.grid(row=row, column=col, sticky="ew", padx=padx)
        return b

    def add_log(self, msg: str):
        self.txt_log.config(state="normal")
        self.txt_log.insert(tk.END, msg + "\n")
        self.txt_log.see(tk.END)
        self.txt_log.config(state="disabled")

    def update_metrics(self, img_tk, metrics: dict, is_monitoring: bool):
        if not is_monitoring:
            return
        self.video_label.img_tk = img_tk
        self.video_label.config(image=img_tk, text="")

        dist = metrics.get("distance", 0.0)
        stage = metrics.get("posture_stage", 1)

        self.lbl_emotion_icon.config(text=metrics.get("emotion_emoji", "😐"))
        self.lbl_emotion_val.config(text=metrics.get("emotion_text", "NEUTRAL"))

        # Dynamic Glow Border Effect
        glow_color = self.ACCENT_GREEN if stage == 1 else (self.ACCENT_AMBER if stage == 2 else self.ACCENT_RED)
        status_str = "GOOD POSTURE 👍" if stage == 1 else ("MILD LEANING ⚠️" if stage == 2 else "SEVERE SLOUCH / CLOSE 🚨")
        
        self.video_card.config(highlightbackground=glow_color)
        self.lbl_status_val.config(text=status_str, fg=glow_color)
        self.lbl_dist_val.config(text=f"{int(dist)} px" if dist > 0 else "-- px")

    def show_desktop_notification(self, title: str, message: str):
        try:
            notification.notify(title=title, message=message, app_name="AI Posture Guard", timeout=3)
        except Exception:
            pass
