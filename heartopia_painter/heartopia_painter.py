import customtkinter as ctk
from tkinter import filedialog
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import threading
import os
import sys
import ctypes

import config
from utils import load_json
from core import run_test_alignment, run_indexing, run_auto_tune_grid, run_painting_process, apply_dithering
from gui_components import BoundsOverlay, CalibrationEditor, PathOverlay
from calibration_pattern import draw_calibration_pattern, capture_and_analyze_pattern

# --- GUI FRONTEND ---
class HeartopiaApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Heartopia")
        self.geometry("1150x850") 
        ctk.set_appearance_mode("Dark")
        self.img_path = None; self.original_image = None; self.bounds_overlay = None; self.path_overlay = None
        self.calibration_window = None
        self.grid_columnconfigure(1, weight=1); self.grid_rowconfigure(0, weight=1)

        # --- RESTRUCTURED SIDEBAR LAYOUT ---
        # Container for the sidebar (Col 0)
        self.sidebar_container = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar_container.grid(row=0, column=0, sticky="nsew")
        self.sidebar_container.grid_rowconfigure(0, weight=1) # Top part (Scrollable) expands
        self.sidebar_container.grid_rowconfigure(1, weight=0) # Bottom part (Fixed) stays

        # 1. SCROLLABLE FRAME (Top) - For Settings
        self.sidebar_scroll = ctk.CTkScrollableFrame(self.sidebar_container, label_text="CONTROLS", width=250)
        self.sidebar_scroll.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        
        self.btn_admin = ctk.CTkButton(self.sidebar_scroll, text="🛡️ Run as Admin", fg_color="#D63031", command=self.elevate_privileges)
        self.btn_admin.pack(pady=5, padx=20)

        self.btn_bounds = ctk.CTkButton(self.sidebar_scroll, text="👁 View Bounds Overlay", fg_color="#3B8ED0", command=self.toggle_bounds)
        self.btn_bounds.pack(pady=5, padx=20)
        self.btn_edit = ctk.CTkButton(self.sidebar_scroll, text="✏️ Edit Calibration Steps", fg_color="#E58E26", command=self.open_calibration_editor)
        self.btn_edit.pack(pady=5, padx=20)
        
        # --- NEW: AUTO TUNE BUTTON ---
        ctk.CTkButton(self.sidebar_scroll, text="🪄 Auto-Tune Grid (Fix Gaps)", fg_color="#FF4757", command=self.start_auto_tune).pack(pady=5, padx=20)
        ctk.CTkButton(self.sidebar_scroll, text="🎯 Test Alignment", fg_color="#8E26E5", command=self.test_alignment).pack(pady=5, padx=20)
        
        # --- NEW: PATTERN CALIBRATION ---
        pattern_frame = ctk.CTkFrame(self.sidebar_scroll, fg_color="#2B2B2B", border_width=2, border_color="#00FF00")
        pattern_frame.pack(pady=10, padx=20, fill="x")
        ctk.CTkLabel(pattern_frame, text="📐 Pattern Auto-Calibration", font=("Arial", 11, "bold")).pack(pady=5)
        ctk.CTkButton(pattern_frame, text="1️⃣ Draw Pattern", fg_color="#FF6B6B", command=self.draw_pattern).pack(pady=3, padx=10, fill="x")
        ctk.CTkButton(pattern_frame, text="2️⃣ Capture & Analyze", fg_color="#4ECDC4", command=self.analyze_pattern).pack(pady=3, padx=10, fill="x")

        page_frame = ctk.CTkFrame(self.sidebar_scroll, fg_color="transparent")
        page_frame.pack(pady=(20,5), padx=20)
        ctk.CTkLabel(page_frame, text="Max Pages:").pack(side="left")
        self.entry_pages = ctk.CTkEntry(page_frame, width=50); self.entry_pages.insert(0, "13"); self.entry_pages.pack(side="right")
        
        ctk.CTkButton(self.sidebar_scroll, text="Scan Colors", fg_color="#5865F2", command=self.start_scan).pack(pady=5, padx=20)
        ctk.CTkButton(self.sidebar_scroll, text="Load Image", command=self.load_image).pack(pady=5, padx=20)

        self.lbl_dim = ctk.CTkLabel(self.sidebar_scroll, text="Canvas: 150x84 (W×H)")
        self.lbl_dim.pack(pady=(15, 0))
        ctk.CTkButton(self.sidebar_scroll, text="Switch Profile", fg_color="gray", height=25, command=self.open_preset_dialog).pack(pady=5, padx=20)
        # Default: 16:9 Landscape (กว้าง x สูง)
        self.canvas_width = 150; self.canvas_height = 84
        
        self.chk_dither = ctk.CTkCheckBox(self.sidebar_scroll, text="Enable Dithering", command=self.update_preview_no_event); self.chk_dither.pack(pady=(15, 5), padx=20)
        self.chk_flat = ctk.CTkCheckBox(self.sidebar_scroll, text="Solid / Flat Art Mode", command=self.update_preview_no_event); self.chk_flat.pack(pady=5, padx=20)
        self.chk_fill = ctk.CTkCheckBox(self.sidebar_scroll, text="Smart Fill (Holes)", command=self.update_preview_no_event); self.chk_fill.pack(pady=5, padx=20)
        self.chk_white = ctk.CTkCheckBox(self.sidebar_scroll, text="Paint Background (White)"); self.chk_white.select(); self.chk_white.pack(pady=5, padx=20)
        self.chk_force = ctk.CTkCheckBox(self.sidebar_scroll, text="Skip Verify (Faster)"); self.chk_force.pack(pady=5, padx=20)
        self.chk_neighbor = ctk.CTkCheckBox(self.sidebar_scroll, text="Nearest Neighbor (Pathing)"); self.chk_neighbor.pack(pady=5, padx=20)
        self.chk_preview_path = ctk.CTkCheckBox(self.sidebar_scroll, text="Show Path Preview"); self.chk_preview_path.pack(pady=5, padx=20)
        self.chk_nodrag = ctk.CTkCheckBox(self.sidebar_scroll, text="Disable Drag (Tap Only)"); self.chk_nodrag.pack(pady=5, padx=20)
        
        ctk.CTkLabel(self.sidebar_scroll, text="Active Color Target:").pack(pady=(20, 0))
        self.color_swatch = ctk.CTkFrame(self.sidebar_scroll, width=100, height=40, fg_color="black", border_width=2, border_color="white")
        self.color_swatch.pack(pady=5)
        self.lbl_target_info = ctk.CTkLabel(self.sidebar_scroll, text="Waiting...", font=("Arial", 10))
        self.lbl_target_info.pack(pady=0)

        ctk.CTkLabel(self.sidebar_scroll, text="Contrast").pack(pady=(10,0))
        self.slider_contrast = ctk.CTkSlider(self.sidebar_scroll, from_=1.0, to=3.0, command=self.update_preview); self.slider_contrast.set(1.0); self.slider_contrast.pack(pady=2, padx=20)
        
        ctk.CTkLabel(self.sidebar_scroll, text="Saturation").pack(pady=(10,0))
        self.slider_sat = ctk.CTkSlider(self.sidebar_scroll, from_=0.0, to=3.0, command=self.update_preview); self.slider_sat.set(1.0); self.slider_sat.pack(pady=2, padx=20)

        ctk.CTkLabel(self.sidebar_scroll, text="Click Speed").pack(pady=(10,0))
        self.slider_speed = ctk.CTkSlider(self.sidebar_scroll, from_=0.0, to=0.1); self.slider_speed.set(0.0); self.slider_speed.pack(pady=(2, 20), padx=20)

        # 2. FIXED FOOTER (Bottom) - For Action Buttons
        self.sidebar_footer = ctk.CTkFrame(self.sidebar_container, fg_color="transparent")
        self.sidebar_footer.grid(row=1, column=0, sticky="ew", padx=10, pady=10)

        self.btn_start = ctk.CTkButton(self.sidebar_footer, text="START PAINTING", fg_color="green", height=40, font=ctk.CTkFont(size=16, weight="bold"), command=self.start_painting)
        self.btn_start.pack(fill="x", pady=(5, 10))
        
        self.status_frame = ctk.CTkFrame(self.sidebar_footer)
        self.status_frame.pack(fill="x")
        self.progress = ctk.CTkProgressBar(self.status_frame, orientation="horizontal"); self.progress.set(0); self.progress.pack(pady=(10, 5), padx=10, fill="x")
        self.lbl_status = ctk.CTkLabel(self.status_frame, text="Ready", font=ctk.CTkFont(size=14, weight="bold")); self.lbl_status.pack(pady=(0, 10))

        # --- END SIDEBAR ---

        self.preview_area = ctk.CTkFrame(self); self.preview_area.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.lbl_preview = ctk.CTkLabel(self.preview_area, text="No Image Loaded"); self.lbl_preview.pack(expand=True, fill="both", padx=10)
        self.console_log = ctk.CTkTextbox(self.preview_area, height=120); self.console_log.pack(fill="x", side="bottom")
        
        # Ensure paths are absolute relative to script location
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))
        config.CURRENT_CONFIG_FILE = os.path.join(base_dir, os.path.basename(config.CURRENT_CONFIG_FILE))
        config.PALETTE_FILE = os.path.join(base_dir, os.path.basename(config.PALETTE_FILE))
        self.log(f"Active Profile: {config.CURRENT_CONFIG_FILE}")

        icon_path = os.path.join(base_dir, "icon.ico")
        if os.path.exists(icon_path):
            self.iconbitmap(icon_path)

    def update_live_color(self, rgb, info_text):
        hex_code = '#{:02x}{:02x}{:02x}'.format(*rgb)
        try:
            self.color_swatch.configure(fg_color=hex_code)
            self.lbl_target_info.configure(text=info_text)
        except: pass

    def toggle_bounds(self):
        if self.bounds_overlay:
            self.bounds_overlay.destroy(); self.bounds_overlay = None
            self.btn_bounds.configure(text="👁 View Bounds Overlay", fg_color="#3B8ED0")
        else:
            cfg = load_json(config.CURRENT_CONFIG_FILE)
            if not cfg: self.log("No config to display."); return
            self.bounds_overlay = BoundsOverlay(self, cfg)
            self.btn_bounds.configure(text="❌ Close Overlay", fg_color="red")

    def open_calibration_editor(self): CalibrationEditor(self, self.log)
    def open_calibration_editor(self):
        if self.calibration_window is None or not self.calibration_window.winfo_exists():
            self.calibration_window = CalibrationEditor(self, self.log)
        else:
            self.calibration_window.lift()

    def test_alignment(self): threading.Thread(target=run_test_alignment, args=(self.log,)).start()
    
    def elevate_privileges(self):
        if ctypes.windll.shell32.IsUserAnAdmin():
            self.log("Already running as Administrator.")
            return
        try:
            self.log("Requesting elevation...")
            if getattr(sys, 'frozen', False):
                ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, None, None, 1)
            else:
                script_path = os.path.abspath(sys.argv[0])
                args = ' '.join([f'"{a}"' for a in [script_path] + sys.argv[1:]])
                ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, args, os.path.dirname(script_path), 1)
            self.destroy(); os._exit(0)
        except Exception as e: 
            self.log(f"Failed to elevate: {e}")

    # --- NEW: AUTO TUNE START ---
    def start_auto_tune(self):
        config.c_stop_event.clear()
        t = threading.Thread(target=run_auto_tune_grid, args=(self.log, self))
        t.start()
    
    # --- NEW: PATTERN CALIBRATION ---
    def draw_pattern(self):
        config.c_stop_event.clear()
        t = threading.Thread(target=draw_calibration_pattern, args=(self.log, self))
        t.start()
    
    def analyze_pattern(self):
        config.c_stop_event.clear()
        t = threading.Thread(target=capture_and_analyze_pattern, args=(self.log, self))
        t.start()

    def start_painting(self):
        if not self.img_path: return self.log("Load an image first!")
        config.c_stop_event.clear()
        t = threading.Thread(target=run_painting_process, args=(
            self.img_path, self.canvas_width, self.canvas_height, self.slider_speed.get(), self.chk_dither.get(), self.chk_white.get(), self.slider_contrast.get(), self.slider_sat.get(), self.chk_flat.get(), self.chk_fill.get(), self.chk_force.get(), self.chk_nodrag.get(), False, self.chk_neighbor.get(), self.log, self.update_progress, self.update_live_color, self.draw_path_callback))
        t.start()
        
    def open_preset_dialog(self):
       dialog = ctk.CTkToplevel(self); dialog.title("Canvas Mode"); dialog.geometry("400x220"); dialog.attributes("-topmost", True)
       ctk.CTkLabel(dialog, text="Select Profile", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
       btn_frame = ctk.CTkFrame(dialog, fg_color="transparent"); btn_frame.pack(expand=True, fill="both", padx=20, pady=10)
       ctk.CTkButton(btn_frame, text="16:9 LANDSCAPE\n(150W × 84H)", height=100, width=160, fg_color="#2B2B2B", command=lambda: self.apply_preset(150, 84, "heartopia_config_16_9.json", dialog)).pack(side="left", padx=10)
       ctk.CTkButton(btn_frame, text="9:16 PORTRAIT\n(84W × 150H)", height=100, width=160, fg_color="#2B2B2B", command=lambda: self.apply_preset(84, 150, "heartopia_config_9_16.json", dialog)).pack(side="right", padx=10)

    def apply_preset(self, w, h, cfg_file, dialog):
        self.canvas_width = w; self.canvas_height = h
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))
        config.CURRENT_CONFIG_FILE = os.path.join(base_dir, cfg_file)
        config.PALETTE_FILE = os.path.join(base_dir, cfg_file.replace("config", "palette"))
        # อัพเดต label แสดงขนาดแคนวาส
        self.lbl_dim.configure(text=f"Canvas: {w}x{h} (W×H)")
        self.update_preview(None)
        self.log(f"Switched to: {os.path.basename(config.CURRENT_CONFIG_FILE)}")
        self.log(f"Palette File: {os.path.basename(config.PALETTE_FILE)}")
        dialog.destroy()

    def draw_path_callback(self, points):
        self.after(0, lambda: self._update_path_overlay(points))

    def _update_path_overlay(self, points):
        if not self.chk_preview_path.get(): return
        if not self.path_overlay or not self.path_overlay.winfo_exists(): self.path_overlay = PathOverlay(self)
        if points: self.path_overlay.draw_path(points)
        else: self.path_overlay.clear()
        
    def log(self, message): self.console_log.insert("end", message + "\n"); self.console_log.see("end")
    def update_progress(self, data): self.progress.set(data[0]); self.lbl_status.configure(text=data[1])
    
    def load_image(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg;*.png;*.jpeg")])
        if path:
            self.img_path = path; self.original_image = Image.open(path); self.update_preview(None)
            self.log(f"Loaded: {os.path.basename(path)}")

    def update_preview_no_event(self): self.update_preview(None)
    def update_preview(self, _):
        if not self.original_image: return
        w, h = self.canvas_width, self.canvas_height
        resized = self.original_image.copy()
        if self.slider_contrast.get() != 1.0: resized = ImageEnhance.Contrast(resized).enhance(self.slider_contrast.get())
        if self.slider_sat.get() != 1.0: resized = ImageEnhance.Color(resized).enhance(self.slider_sat.get())
        resized = resized.resize((w, h), Image.Resampling.NEAREST)
        if self.chk_flat.get(): resized = resized.filter(ImageFilter.MedianFilter(3)); resized = ImageOps.posterize(resized, 2)
        if self.chk_fill.get(): resized = resized.filter(ImageFilter.MinFilter(3))
        if self.chk_dither.get():
            idx = load_json(config.PALETTE_FILE)
            if idx: resized = apply_dithering(resized, [c['rgb'] for p in idx for c in p['colors']], lambda x: None)
        disp = resized.resize((500, int(500 * (h/w))), Image.Resampling.NEAREST)
        self.tk_image = ctk.CTkImage(light_image=disp, size=disp.size)
        self.lbl_preview.configure(image=self.tk_image, text="")

    def start_scan(self):
        config.c_stop_event.clear()
        try: pages = int(self.entry_pages.get())
        except: pages = 20
        t = threading.Thread(target=run_indexing, args=(self.log, self, pages)).start()

if __name__ == "__main__":
    app = HeartopiaApp()
    app.mainloop()