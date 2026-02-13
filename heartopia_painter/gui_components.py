import customtkinter as ctk
from tkinter import Toplevel, Canvas
from PIL import Image, ImageTk
import pyautogui
import pydirectinput
import keyboard
import time
import config
from utils import load_json, save_json
import ctypes

# --- HELPER: ZOOM LENS ---
class ZoomLens(Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.geometry("150x150+50+50")
        self.canvas = Canvas(self, width=150, height=150, bg="black", highlightthickness=2, highlightbackground="#5865F2")
        self.canvas.pack(fill="both", expand=True)
        self.running = True
        self.update_zoom()

    def update_zoom(self):
        if not self.running: return
        try:
            x, y = pyautogui.position()
            self.geometry(f"+{x + 30}+{y + 30}")
            grab_size = 20
            screenshot = pyautogui.screenshot(region=(x - grab_size//2, y - grab_size//2, grab_size, grab_size))
            zoomed = screenshot.resize((150, 150), Image.Resampling.NEAREST)
            self.tk_image = ImageTk.PhotoImage(zoomed)
            self.canvas.create_image(0, 0, image=self.tk_image, anchor="nw")

            cw, ch = 150, 150
            self.canvas.create_line(cw//2, 0, cw//2, ch, fill="red", width=2)
            self.canvas.create_line(0, ch//2, cw, ch//2, fill="red", width=2)

            pixel_size = 150 / grab_size
            half = pixel_size / 2
            cx, cy = 75, 75
            self.canvas.create_rectangle(cx-half, cy-half, cx+half, cy+half, outline="yellow", width=2)
        except: pass
        if self.running: self.after(50, self.update_zoom)

    def stop(self):
        self.running = False
        self.destroy()

# --- HELPER: BOUNDS OVERLAY ---
class BoundsOverlay(Toplevel):
    def __init__(self, master, config_data):
        super().__init__(master)
        self.app = master
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.attributes("-alpha", 0.6)
        self.attributes("-transparentcolor", "black")
        w, h = pyautogui.size()
        self.geometry(f"{w}x{h}+0+0")
        self.canvas = Canvas(self, width=w, height=h, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.draw_bounds(config_data)

    def draw_bounds(self, c):
        self.canvas.delete("all")
        if 'canvas_tl' in c and 'canvas_br' in c:
            tl = c['canvas_tl']; br = c['canvas_br']
            # Green Box
            self.canvas.create_rectangle(tl[0], tl[1], br[0], br[1], outline="#00FF00", width=3)
            self.canvas.create_text(tl[0], tl[1]-25, text="CANVAS ALIGNMENT GRID", fill="#00FF00", font=("Arial", 12, "bold"), anchor="w")

            cw = br[0] - tl[0]; ch = br[1] - tl[1]
            w_count = self.app.canvas_width; h_count = self.app.canvas_height
            step_x = cw / (w_count - 1); step_y = ch / (h_count - 1)

            # Solid Lines with Dots - ใช้ int() เพื่อให้ตรงกับจุด pixel
            for i in range(w_count):
                x = int(tl[0] + (i * step_x))
                self.canvas.create_line(x, tl[1], x, br[1], fill="#DDDDDD", width=1)
            for i in range(h_count):
                y = int(tl[1] + (i * step_y))
                self.canvas.create_line(tl[0], y, br[0], y, fill="#DDDDDD", width=1)

            # Intersection Dots (Skip some for performance)
            step = 2 if w_count > 100 else 1
            for y in range(0, h_count, step):
                for x in range(0, w_count, step):
                    # ใช้สูตรเดียวกับที่ใช้ตอนวาดจริงใน core.py
                    px = int(tl[0] + (x * step_x))
                    py = int(tl[1] + (y * step_y))
                    self.canvas.create_oval(px-1, py-1, px+1, py+1, fill="red", outline="")

        if 'palette_tl' in c and 'palette_br' in c:
            tl = c['palette_tl']; br = c['palette_br']
            self.canvas.create_rectangle(tl[0], tl[1], br[0], br[1], outline="#00FFFF", width=3)
            self.canvas.create_text(tl[0], tl[1]-20, text="PALETTE CHECK", fill="#00FFFF", font=("Arial", 11, "bold"), anchor="w")
            w = br[0] - tl[0]; h = br[1] - tl[1]
            swatch_gap = h / 5; col_x_offsets = [w * 0.25, w * 0.75]; current_y = swatch_gap / 2
            for _ in range(5):
                for x_off in col_x_offsets:
                    px = tl[0] + x_off; py = tl[1] + current_y
                    self.canvas.create_oval(px-3, py-3, px+3, py+3, fill="#00FF00", outline="black")
                current_y += swatch_gap

        if 'swipe_start' in c and 'swipe_end' in c:
            p1 = c['swipe_start']; p2 = c['swipe_end']
            self.canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill="#FF00FF", width=3, arrow="last")

class PathOverlay(Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.attributes("-alpha", 0.5)
        self.attributes("-transparentcolor", "black")
        w, h = pyautogui.size()
        self.geometry(f"{w}x{h}+0+0")
        self.canvas = Canvas(self, width=w, height=h, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.after(100, self.set_click_through)

    def set_click_through(self):
        try:
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            style = ctypes.windll.user32.GetWindowLongW(hwnd, -20) # GWL_EXSTYLE
            style = style | 0x80000 | 0x20 # WS_EX_LAYERED | WS_EX_TRANSPARENT
            ctypes.windll.user32.SetWindowLongW(hwnd, -20, style)
        except: pass

    def draw_path(self, points):
        self.canvas.delete("all")
        if not points or len(points) < 4: return
        self.canvas.create_line(points, fill="#00FFFF", width=2, arrow="last")
        self.canvas.create_oval(points[0]-5, points[1]-5, points[0]+5, points[1]+5, fill="#FF00FF", outline="white")

    def clear(self): self.canvas.delete("all")

def get_single_point(log_callback, lens_root, on_move_callback=None):
    config.c_stop_event.clear()
    zoom = ZoomLens(lens_root)
    log_callback("Use ARROW KEYS to nudge. Press 'F' to save.")
    selected_point = None
    last_x, last_y = pyautogui.position()

    while not config.c_stop_event.is_set():
        moved = False
        if keyboard.is_pressed('up'): pydirectinput.moveRel(0, -1); moved=True; time.sleep(0.1)
        elif keyboard.is_pressed('down'): pydirectinput.moveRel(0, 1); moved=True; time.sleep(0.1)
        elif keyboard.is_pressed('left'): pydirectinput.moveRel(-1, 0); moved=True; time.sleep(0.1)
        elif keyboard.is_pressed('right'): pydirectinput.moveRel(1, 0); moved=True; time.sleep(0.1)
        curr_x, curr_y = pyautogui.position()
        if curr_x != last_x or curr_y != last_y: moved = True; last_x, last_y = curr_x, curr_y
        if moved and on_move_callback: on_move_callback(curr_x, curr_y)
        if keyboard.is_pressed('f'): selected_point = pyautogui.position(); break
        if keyboard.is_pressed('esc'): break
        time.sleep(0.01)
    zoom.stop()
    if selected_point: return [selected_point.x, selected_point.y]
    return None

class CalibrationEditor(ctk.CTkToplevel):
    def __init__(self, master, log_callback):
        super().__init__(master)
        self.title("Granular Calibration Editor")
        self.geometry("500x600")
        self.attributes("-topmost", True)
        self.log = log_callback
        self.master_app = master
        self.config_data = load_json(config.CURRENT_CONFIG_FILE)

        ctk.CTkLabel(self, text=f"Editing: {config.CURRENT_CONFIG_FILE}", font=("Arial", 16, "bold")).pack(pady=10)
        self.scroll = ctk.CTkScrollableFrame(self)
        self.scroll.pack(fill="both", expand=True, padx=10, pady=10)

        self.mapping = [
            ("Canvas Top-Left", "canvas_tl"), ("Canvas Bottom-Right", "canvas_br"),
            ("Palette Icon", "open_btn"), ("Verify Spot (Border)", "verify_spot"),
            ("Palette Box TL", "palette_tl"), ("Palette Box BR", "palette_br"),
            ("Swipe Start", "swipe_start"), ("Swipe End", "swipe_end"),
            ("Tab End Check", "tab_end_spot")
        ]

        self.labels = {}
        for name, key in self.mapping:
            row = ctk.CTkFrame(self.scroll)
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=name, width=150, anchor="w").pack(side="left", padx=5)
            val_text = str(self.config_data.get(key, "Not Set"))
            lbl_val = ctk.CTkLabel(row, text=val_text, width=150, text_color="gray")
            lbl_val.pack(side="left", padx=5)
            self.labels[key] = lbl_val
            ctk.CTkButton(row, text="Update", width=80, fg_color="#E58E26",
                                command=lambda k=key, n=name: self.update_key(k, n)).pack(side="right", padx=5)
        ctk.CTkButton(self, text="Recapture End Color", fg_color="#5865F2", command=self.capture_end_color).pack(pady=10)

    def update_key(self, key, name):
        old_pos = self.config_data.get(key)
        if old_pos: pydirectinput.moveTo(int(old_pos[0]), int(old_pos[1]))
        self.attributes("-alpha", 0.0)
        self.log(f"Calibrating: {name}...")
        time.sleep(0.2)
        def on_move(x, y):
            self.config_data[key] = [x, y]
            if self.master_app.bounds_overlay: self.master_app.bounds_overlay.draw_bounds(self.config_data)
        pt = get_single_point(self.log, self.master_app, on_move_callback=on_move)
        self.attributes("-alpha", 1.0)
        if pt:
            self.config_data[key] = pt
            save_json(self.config_data, config.CURRENT_CONFIG_FILE)
            self.labels[key].configure(text=str(pt))
            self.log(f"Updated {name} to {pt}")
        else:
            if old_pos: self.config_data[key] = old_pos
            if self.master_app.bounds_overlay: self.master_app.bounds_overlay.draw_bounds(self.config_data)
            self.log("Cancelled.")

    def capture_end_color(self):
        if "tab_end_spot" not in self.config_data: self.log("Error: Set Tab End Spot first."); return
        x, y = self.config_data['tab_end_spot']
        rgb = pyautogui.pixel(int(x), int(y))
        self.config_data['end_rgb'] = rgb
        save_json(self.config_data, config.CURRENT_CONFIG_FILE)
        self.log(f"Saved End Color: {rgb}")