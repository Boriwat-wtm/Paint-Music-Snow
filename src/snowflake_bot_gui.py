"""
Snowflake Auto-Clicker Bot with GUI
โปรแกรมจับหน้าจอและกดปุ่มหิมะอัตโนมัติพร้อม UI
"""

import cv2
import numpy as np
import pyautogui
import time
from PIL import ImageGrab, Image, ImageTk
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import keyboard
import ctypes
import os
try:
    import win32api
    import win32con
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    print("⚠️ ไม่มี win32api - ติดตั้งด้วย: pip install pywin32")

class SnowflakeBotGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("❄️ Snowflake Auto-Clicker Bot")
        self.root.geometry("600x700")
        self.root.resizable(False, False)
        
        # สถานะ
        self.running = False
        self.paused = False
        self.clicks = 0
        self.max_combo = 1
        self.current_combo = 1
        self.detection_region = None
        self.start_time = None
        self.debug_mode = True  # แสดงข้อมูล debug
        self.click_method = 'all'  # วิธีคลิก: 'pyautogui', 'win32', 'ctypes', 'all'
        
        # ตั้งค่า pyautogui
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.05  # เพิ่มดีเลย์เพื่อให้คลิกทำงาน
        
        # สร้าง UI
        self.setup_ui()
        
        # ตั้งค่า hotkeys
        self.setup_hotkeys()
        
        # Thread สำหรับ bot
        self.bot_thread = None
        
    def setup_ui(self):
        """สร้าง UI ทั้งหมด"""
        # Modern Theme Colors
        self.colors = {
            "bg": "#f0fdf4",
            "card_bg": "#ffffff",
            "header_text": "#166534",
            "text": "#1f2937",
            "text_light": "#6b7280",
            "primary": "#22c55e",
            "primary_hover": "#16a34a",
            "warning": "#f59e0b",
            "warning_hover": "#d97706",
            "danger": "#ef4444",
            "info": "#3b82f6",
            "border": "#bbf7d0"
        }
        
        self.default_font = ("Segoe UI", 10)
        self.bold_font = ("Segoe UI", 10, "bold")
        self.header_font = ("Segoe UI", 12, "bold")
        
        self.root.configure(bg=self.colors["bg"])
        
        # ======= Header =======
        header_frame = tk.Frame(self.root, bg=self.colors["card_bg"], height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        tk.Frame(header_frame, bg=self.colors["info"], height=4).pack(fill=tk.X, side=tk.TOP)
        
        title_label = tk.Label(
            header_frame,
            text="❄️ Snowflake Bot",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["card_bg"],
            fg=self.colors["info"]
        )
        title_label.pack(pady=20)
        
        # ======= สถิติ =======
        stats_frame = tk.Frame(self.root, bg=self.colors["bg"])
        stats_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # สร้างกล่องสถิติ 3 กล่อง
        self.create_stat_box(stats_frame, "Score", "0", "score_label", 0, self.colors["primary"])
        self.create_stat_box(stats_frame, "Time", "00:00", "time_label", 1, self.colors["info"])
        self.create_stat_box(stats_frame, "CPS", "0.0", "cps_label", 2, self.colors["warning"])
        
        # ======= Main Content Card =======
        main_card = tk.Frame(self.root, bg=self.colors["card_bg"], highlightbackground=self.colors["border"], highlightthickness=1)
        main_card.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # ======= สถานะ =======
        status_frame = tk.Frame(main_card, bg=self.colors["card_bg"])
        status_frame.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Label(
            status_frame,
            text="STATUS",
            font=("Segoe UI", 9, "bold"),
            bg=self.colors["card_bg"],
            fg=self.colors["text_light"]
        ).pack(anchor="w")
        
        self.status_label = tk.Label(
            status_frame,
            text="🔴 Ready (Idle)",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors["card_bg"],
            fg=self.colors["danger"]
        )
        self.status_label.pack(pady=5)
        
        # ======= พื้นที่สแกน =======
        region_frame = tk.Frame(main_card, bg=self.colors["card_bg"])
        region_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        tk.Label(
            region_frame,
            text="SCAN REGION",
            font=("Segoe UI", 9, "bold"),
            bg=self.colors["card_bg"],
            fg=self.colors["text_light"]
        ).pack(anchor="w")
        
        self.region_label = tk.Label(
            region_frame,
            text="❌ Not Set",
            font=("Segoe UI", 11),
            bg=self.colors["card_bg"],
            fg=self.colors["warning"]
        )
        self.region_label.pack(pady=5)
        
        # ======= ปุ่มควบคุม =======
        control_frame = tk.Frame(main_card, bg=self.colors["card_bg"])
        control_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        def create_btn(text, cmd, bg, hover, row):
            btn = tk.Button(
                control_frame,
                text=text,
                font=("Segoe UI", 11, "bold"),
                bg=bg,
                fg="white",
                activebackground=hover,
                activeforeground="white",
                relief=tk.FLAT,
                cursor="hand2",
                command=cmd,
                height=2,
                bd=0
            )
            btn.pack(fill=tk.X, pady=(0, 10))
            return btn
        
        # ปุ่มกำหนดพื้นที่
        self.region_btn = create_btn("📍 Set Region", self.start_region_selection, self.colors["info"], "#2563eb", 0)
        
        # ปุ่มเริ่ม/หยุด
        self.start_btn = create_btn("▶️ START (F6)", self.toggle_bot, self.colors["primary"], self.colors["primary_hover"], 1)
        self.start_btn.config(state=tk.DISABLED, bg=self.colors["text_light"])
        
        self.pause_btn = create_btn("⏸️ PAUSE (F7)", self.toggle_pause, self.colors["warning"], self.colors["warning_hover"], 2)
        self.pause_btn.config(state=tk.DISABLED, bg=self.colors["text_light"])
        
        # ปุ่มรีเซ็ต
        self.reset_btn = tk.Button(
            control_frame,
            text="🔄 Reset Stats",
            font=("Segoe UI", 10),
            bg=self.colors["card_bg"],
            fg=self.colors["text_light"],
            activebackground=self.colors["bg"],
            relief=tk.FLAT,
            cursor="hand2",
            command=self.reset_stats,
            bd=0
        )
        self.reset_btn.pack(fill=tk.X)
        
        # ======= คำแนะนำ =======
        info_frame = tk.Frame(self.root, bg=self.colors["bg"])
        info_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        info_text = "💡 Tips: Set Region -> START (F6) -> PAUSE (F7)"
        
        info_label = tk.Label(
            info_frame,
            text=info_text,
            font=("Segoe UI", 9),
            bg=self.colors["bg"],
            fg=self.colors["text_light"],
            justify=tk.LEFT
        )
        info_label.pack()
        
    def create_stat_box(self, parent, title, value, var_name, column, color):
        """สร้างกล่องแสดงสถิติ"""
        frame = tk.Frame(parent, bg="white", relief=tk.FLAT, bd=0, highlightbackground=color, highlightthickness=1)
        frame.grid(row=0, column=column, padx=5, sticky="ew")
        parent.grid_columnconfigure(column, weight=1)
        
        tk.Label(
            frame,
            text=title,
            font=("Segoe UI", 9),
            bg="white",
            fg=self.colors["text_light"]
        ).pack(pady=(10, 0))
        
        value_label = tk.Label(
            frame,
            text=value,
            font=("Segoe UI", 18, "bold"),
            bg="white",
            fg=color
        )
        value_label.pack(pady=(0, 10))
        
        setattr(self, var_name, value_label)

    
    def setup_hotkeys(self):
        """ตั้งค่าคีย์ลัด"""
        try:
            keyboard.add_hotkey('f6', self.hotkey_toggle_bot)
            keyboard.add_hotkey('f7', self.hotkey_toggle_pause)
            print("✅ ตั้งค่าคีย์ลัดเรียบร้อย: F6 = เริ่ม/หยุด, F7 = พัก/ทำงานต่อ")
        except Exception as e:
            print(f"⚠️ ไม่สามารถตั้งค่าคีย์ลัดได้: {e}")
    
    def hotkey_toggle_bot(self):
        """Toggle bot ด้วย hotkey F6"""
        if self.detection_region:
            self.toggle_bot()
        else:
            print("⚠️ กรุณากำหนดพื้นที่สแกนก่อน")
    
    def hotkey_toggle_pause(self):
        """Toggle pause ด้วย hotkey F7"""
        if self.running:
            self.toggle_pause()
        else:
            print("⚠️ Bot ยังไม่ได้เริ่มทำงาน")
    
    def start_region_selection(self):
        """เริ่มการเลือกพื้นที่สแกน"""
        if self.running:
            messagebox.showwarning("คำเตือน", "กรุณาหยุดการทำงานก่อนกำหนดพื้นที่ใหม่")
            return
        
        # ซ่อนหน้าต่างหลัก
        self.root.withdraw()
        time.sleep(0.3)
        
        # สร้างหน้าต่างเลือกพื้นที่
        self.region_window = tk.Toplevel()
        self.region_window.attributes('-fullscreen', True)
        self.region_window.attributes('-alpha', 0.3)
        self.region_window.configure(bg='black')
        
        # Canvas สำหรับวาดกรอบ
        self.canvas = tk.Canvas(
            self.region_window,
            highlightthickness=0,
            bg='black',
            cursor='cross'
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # แสดงคำแนะนำ
        instruction_text = "🖱️ ลากเมาส์เพื่อเลือกพื้นที่สแกน (กด ESC เพื่อยกเลิก)"
        self.canvas.create_text(
            self.root.winfo_screenwidth() // 2,
            30,
            text=instruction_text,
            fill='white',
            font=('Arial', 16, 'bold')
        )
        
        # ตัวแปรสำหรับเก็บตำแหน่ง
        self.start_x = None
        self.start_y = None
        self.rect = None
        
        # Bind events
        self.canvas.bind('<ButtonPress-1>', self.on_press)
        self.canvas.bind('<B1-Motion>', self.on_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_release)
        self.region_window.bind('<Escape>', lambda e: self.cancel_region_selection())
    
    def on_press(self, event):
        """เมื่อกดเมาส์"""
        self.start_x = event.x
        self.start_y = event.y
        if self.rect:
            self.canvas.delete(self.rect)
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline='cyan', width=3
        )
    
    def on_drag(self, event):
        """เมื่อลากเมาส์"""
        if self.rect:
            self.canvas.coords(self.rect, self.start_x, self.start_y, event.x, event.y)
    
    def on_release(self, event):
        """เมื่อปล่อยเมาส์"""
        x1, y1 = min(self.start_x, event.x), min(self.start_y, event.y)
        x2, y2 = max(self.start_x, event.x), max(self.start_y, event.y)
        
        # ตรวจสอบว่ามีขนาดพอสมควร
        if (x2 - x1) < 50 or (y2 - y1) < 50:
            messagebox.showerror("ข้อผิดพลาด", "พื้นที่เลือกเล็กเกินไป กรุณาลองใหม่")
            self.cancel_region_selection()
            return
        
        self.detection_region = (x1, y1, x2 - x1, y2 - y1)
        
        # ปิดหน้าต่างเลือกพื้นที่
        self.region_window.destroy()
        self.root.deiconify()
        
        # อัพเดท UI
        region_text = f"✅ ({x1}, {y1}) → ({x2}, {y2}) | ขนาด: {x2-x1}x{y2-y1}"
        self.region_label.config(text=region_text, fg="#4CAF50")
        self.start_btn.config(state=tk.NORMAL)
        
        messagebox.showinfo("สำเร็จ", "กำหนดพื้นที่สแกนเรียบร้อยแล้ว!\nสามารถกด 'เริ่มการทำงาน' ได้เลย")
    
    def cancel_region_selection(self):
        """ยกเลิกการเลือกพื้นที่"""
        if hasattr(self, 'region_window'):
            self.region_window.destroy()
        self.root.deiconify()
    
    def toggle_bot(self):
        """เปิด/ปิด bot"""
        if not self.running:
            # เริ่มการทำงาน
            self.running = True
            self.paused = False
            self.start_time = time.time()
            
            # อัพเดท UI
            self.status_label.config(text="🟢 กำลังทำงาน...", fg="#4CAF50")
            self.start_btn.config(text="⏹️ หยุดการทำงาน", bg="#f44336", activebackground="#d32f2f")
            self.pause_btn.config(state=tk.NORMAL)
            self.region_btn.config(state=tk.DISABLED)
            
            # เริ่ม thread
            self.bot_thread = threading.Thread(target=self.run_bot, daemon=True)
            self.bot_thread.start()
            
            # เริ่ม thread อัพเดทสถิติ
            self.update_stats()
        else:
            # หยุดการทำงาน
            self.running = False
            self.paused = False
            
            # อัพเดท UI
            self.status_label.config(text="🔴 หยุดทำงาน", fg="#f44336")
            self.start_btn.config(text="▶️ เริ่มการทำงาน", bg="#4CAF50", activebackground="#45a049")
            self.pause_btn.config(state=tk.DISABLED, text="⏸️ หยุดชั่วคราว")
            self.region_btn.config(state=tk.NORMAL)
    
    def toggle_pause(self):
        """หยุดชั่วคราว/ทำงานต่อ"""
        if not self.running:
            return
        
        self.paused = not self.paused
        
        if self.paused:
            self.status_label.config(text="⏸️ หยุดชั่วคราว", fg="#FF9800")
            self.pause_btn.config(text="▶️ ทำงานต่อ", bg="#4CAF50")
        else:
            self.status_label.config(text="🟢 กำลังทำงาน...", fg="#4CAF50")
            self.pause_btn.config(text="⏸️ หยุดชั่วคราว", bg="#FF9800")
    
    def reset_stats(self):
        """รีเซ็ตสถิติ"""
        if self.running:
            messagebox.showwarning("คำเตือน", "กรุณาหยุดการทำงานก่อนรีเซ็ตคะแนน")
            return
        
        self.clicks = 0
        self.max_combo = 1
        self.current_combo = 1
        self.score_label.config(text="0")
        self.time_label.config(text="00:00")
        self.cps_label.config(text="0.0")
        
        messagebox.showinfo("สำเร็จ", "รีเซ็ตคะแนนเรียบร้อยแล้ว")
    
    def capture_screen(self):
        """จับภาพหน้าจอ"""
        x, y, w, h = self.detection_region
        screenshot = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    
    def detect_snowflake_buttons(self, img):
        """ตรวจจับปุ่มหิมะด้วย Template Matching"""
        # โหลด template ครั้งแรกเท่านั้น
        if not hasattr(self, 'template_loaded'):
            # ลองหาไฟล์ Snow.png ในหลายที่
            possible_paths = [
                os.path.join("User", "Snow.png"),  # ในโฟลเดอร์ User
                os.path.join(os.path.dirname(__file__), "User", "Snow.png"),
                "Snow.png",  # ในโฟลเดอร์เดียวกัน
            ]
            
            self.template = None
            for path in possible_paths:
                if os.path.exists(path):
                    self.template = cv2.imread(path)
                    if self.template is not None:
                        print(f"✅ โหลดรูป template: {path}")
                        break
            
            if self.template is None:
                print("⚠️ ไม่พบไฟล์ Snow.png - ใช้วิธีตรวจจับด้วยสีแทน")
            
            self.template_loaded = True
        
        # ถ้าไม่มี template ให้ใช้วิธีเก่า
        if self.template is None:
            return self.detect_snowflake_buttons_by_color(img)
        
        try:
            # แปลงเป็น grayscale
            img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            template_gray = cv2.cvtColor(self.template, cv2.COLOR_BGR2GRAY)
            
            # หาขนาด template
            h, w = template_gray.shape
            
            # Template Matching
            result = cv2.matchTemplate(img_gray, template_gray, cv2.TM_CCOEFF_NORMED)
            
            # กำหนด threshold (ลดลงเพื่อให้หาได้มากขึ้น)
            threshold = 0.55  # ลดจาก 0.65 ให้หาได้ง่ายขึ้น
            locations = np.where(result >= threshold)
            
            buttons = []
            
            # แปลง locations เป็น list ของ (x, y, confidence)
            for pt in zip(*locations[::-1]):
                x, y = pt
                confidence = result[y, x]
                
                # ใช้จุดกึ่งกลางของปุ่ม
                center_x = x + w // 2
                center_y = y + h // 2
                
                # เก็บเป็น (x, y, confidence*10000)
                buttons.append((center_x, center_y, int(confidence * 10000)))
            
            # กรองปุ่มที่ซ้อนกัน (Non-Maximum Suppression)
            if len(buttons) > 0:
                buttons = self.non_max_suppression(buttons, min_distance=40)
            
            return buttons
            
        except Exception as e:
            if self.debug_mode:
                print(f"⚠️ Template matching error: {e}")
            return self.detect_snowflake_buttons_by_color(img)
    
    def non_max_suppression(self, buttons, min_distance=30):
        """กรองปุ่มที่อยู่ใกล้กันเกินไป (ซ้อนกัน)"""
        if len(buttons) == 0:
            return []
        
        # เรียงตาม confidence (area/confidence)
        buttons = sorted(buttons, key=lambda x: x[2], reverse=True)
        
        filtered = []
        for btn in buttons:
            x, y, conf = btn
            
            # ตรวจสอบว่าอยู่ใกล้กับปุ่มที่เลือกไว้แล้วหรือไม่
            too_close = False
            for fx, fy, _ in filtered:
                distance = np.sqrt((x - fx)**2 + (y - fy)**2)
                if distance < min_distance:
                    too_close = True
                    break
            
            if not too_close:
                filtered.append(btn)
        
        return filtered
    
    def detect_snowflake_buttons_by_color(self, img):
        """ตรวจจับปุ่มหิมะด้วยสี (วิธีเก่า - สำรอง)"""
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # ช่วงสีฟ้าของปุ่มหิมะ
        lower_blue = np.array([80, 30, 180])
        upper_blue = np.array([110, 255, 255])
        
        mask = cv2.inRange(hsv, lower_blue, upper_blue)
        
        # ลด noise
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        # หา contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        buttons = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 500:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h
                if 0.7 < aspect_ratio < 1.3:
                    center_x = x + w // 2
                    center_y = y + h // 2
                    buttons.append((center_x, center_y, area))
        
        return buttons
    
    def perform_click(self, x, y):
        """คลิกโดยใช้หลายวิธี"""
        try:
            if self.click_method == 'all':
                # ลองทุกวิธี!
                
                # วิธีที่ 1: Win32 API (ดีที่สุดสำหรับเกม)
                if HAS_WIN32:
                    try:
                        win32api.SetCursorPos((x, y))
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, x, y, 0, 0)
                        time.sleep(0.01)
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, x, y, 0, 0)
                        if self.debug_mode:
                            print(f"  → ใช้ Win32 API")
                    except Exception as e:
                        if self.debug_mode:
                            print(f"  → Win32 ล้มเหลว: {e}")
                
                # วิธีที่ 2: ctypes mouse_event
                try:
                    ctypes.windll.user32.SetCursorPos(x, y)
                    ctypes.windll.user32.mouse_event(2, 0, 0, 0, 0)  # LEFTDOWN
                    time.sleep(0.01)
                    ctypes.windll.user32.mouse_event(4, 0, 0, 0, 0)  # LEFTUP
                    if self.debug_mode:
                        print(f"  → ใช้ ctypes")
                except Exception as e:
                    if self.debug_mode:
                        print(f"  → ctypes ล้มเหลว: {e}")
                
                # วิธีที่ 3: PyAutoGUI (สำรอง)
                try:
                    pyautogui.click(x, y, duration=0.05)
                    if self.debug_mode:
                        print(f"  → ใช้ PyAutoGUI")
                except Exception as e:
                    if self.debug_mode:
                        print(f"  → PyAutoGUI ล้มเหลว: {e}")
                        
            elif self.click_method == 'win32' and HAS_WIN32:
                win32api.SetCursorPos((x, y))
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, x, y, 0, 0)
                time.sleep(0.01)
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, x, y, 0, 0)
                
            elif self.click_method == 'ctypes':
                ctypes.windll.user32.SetCursorPos(x, y)
                ctypes.windll.user32.mouse_event(2, 0, 0, 0, 0)
                time.sleep(0.01)
                ctypes.windll.user32.mouse_event(4, 0, 0, 0, 0)
                
            else:  # pyautogui
                pyautogui.click(x, y, duration=0.05)
                
            return True
            
        except Exception as e:
            if self.debug_mode:
                print(f"✗ คลิกล้มเหลวทุกวิธี: {e}")
            return False
    
    def click_buttons(self, buttons):
        """กดปุ่มทั้งหมด"""
        if not buttons:
            return
        
        buttons.sort(key=lambda x: x[2], reverse=True)
        
        for i, (x, y, area) in enumerate(buttons):
            if not self.running or self.paused:
                break
            
            # คำนวณตำแหน่งจริงบนหน้าจอ
            screen_x = self.detection_region[0] + x
            screen_y = self.detection_region[1] + y
            
            if self.debug_mode:
                print(f"✓ คลิกที่: ({screen_x}, {screen_y}) | ปุ่มที่ {i+1}/{len(buttons)}")
            
            # ใช้ฟังก์ชันคลิกหลายวิธี
            if self.perform_click(screen_x, screen_y):
                self.clicks += 1
            
            # ดีเลย์เล็กน้อยระหว่างการคลิกแต่ละปุ่ม
            time.sleep(0.03)
    
    def run_bot(self):
        """ลูปหลักของ bot"""
        print("\n🚀 เริ่มการทำงาน! กด F6 เพื่อหยุด, F7 เพื่อพัก\n")
        
        while self.running:
            if self.paused:
                time.sleep(0.1)
                continue
            
            try:
                # จับภาพหน้าจอ
                screen = self.capture_screen()
                buttons = self.detect_snowflake_buttons(screen)
                
                if buttons:
                    if self.debug_mode:
                        print(f"🎯 พบปุ่ม {len(buttons)} ปุ่ม")
                    self.click_buttons(buttons)
                    
                    # **ดีเลย์หลังคลิกปุ่มทั้งหมด เพื่อให้เกมอัพเดท**
                    time.sleep(0.2)  # รอให้ปุ่มหายจากหน้าจอ
                
                # **ดีเลย์ระหว่างการสแกนครั้งต่อไป**
                time.sleep(0.1)  # ไม่ให้สแกนบ่อยเกินไป
                    
            except Exception as e:
                print(f"❌ Error: {e}")
                continue
        
        print("\n⏹️ หยุดการทำงานแล้ว")
    
    def update_stats(self):
        """อัพเดทสถิติบน UI"""
        if self.running and self.start_time:
            elapsed = time.time() - self.start_time
            
            # อัพเดทคะแนน
            self.score_label.config(text=str(self.clicks))
            
            # อัพเดทเวลา
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            self.time_label.config(text=f"{minutes:02d}:{seconds:02d}")
            
            # อัพเดท CPS
            cps = self.clicks / elapsed if elapsed > 0 else 0
            self.cps_label.config(text=f"{cps:.1f}")
            
            # เรียกตัวเองอีกครั้งหลัง 100ms
            self.root.after(100, self.update_stats)
    
    def run(self):
        """เริ่มโปรแกรม"""
        self.root.mainloop()


def main():
    app = SnowflakeBotGUI()
    app.run()


if __name__ == "__main__":
    main()
