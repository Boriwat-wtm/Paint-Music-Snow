import tkinter as tk
from tkinter import messagebox
import pyautogui
import threading
import time
import ctypes

# --- Low-Level Input Constants for Ctypes ---
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004

class DualClickBot:
    def __init__(self, root):
        self.root = root
        self.root.title("Dual Click Bot")
        self.root.geometry("400x500")
        self.root.resizable(False, False)
        
        # Theme Colors
        self.colors = {
            "bg": "#f0fdf4",
            "card_bg": "#ffffff",
            "text": "#1f2937",
            "text_light": "#6b7280",
            "primary": "#22c55e",
            "primary_hover": "#16a34a",
            "danger": "#ef4444",
            "border": "#bbf7d0"
        }
        
        self.root.configure(bg=self.colors["bg"])
        
        self.default_x1, self.default_y1 = 1766, 38
        self.default_x2, self.default_y2 = 1724, 975
        
        self.running = False
        self.create_widgets()

    def create_widgets(self):
        # Header
        header = tk.Frame(self.root, bg=self.colors["card_bg"], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Frame(header, bg=self.colors["primary"], height=4).pack(fill=tk.X, side=tk.TOP)
        
        tk.Label(
            header,
            text="👆 Dual Click Bot",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors["card_bg"],
            fg=self.colors["primary"]
        ).pack(pady=20)
        
        # Main Card
        main_card = tk.Frame(self.root, bg=self.colors["card_bg"], highlightbackground=self.colors["border"], highlightthickness=1)
        main_card.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Warning Label
        warning_frame = tk.Frame(main_card, bg="#fef2f2", padx=10, pady=10)
        warning_frame.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Label(
            warning_frame, 
            text="⚠️ IMPORTANT", 
            fg=self.colors["danger"], 
            bg="#fef2f2", 
            font=("Segoe UI", 10, "bold")
        ).pack()
        
        tk.Label(
            warning_frame, 
            text="Please RUN AS ADMINISTRATOR", 
            fg=self.colors["text"], 
            bg="#fef2f2", 
            font=("Segoe UI", 9)
        ).pack()

        # UI สำหรับกรอกพิกัด
        self.entry_x1 = self.create_input(main_card, "Point 1 (X, Y):", self.default_x1, self.default_y1)
        self.entry_x2 = self.create_input(main_card, "Point 2 (X, Y):", self.default_x2, self.default_y2)

        # Action Button
        self.status_label = tk.Label(
            main_card, 
            text="Ready", 
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["card_bg"], 
            fg=self.colors["text_light"]
        )
        self.status_label.pack(pady=(20, 10))

        self.btn_action = tk.Button(
            main_card, 
            text="▶ START (3s Delay)", 
            bg=self.colors["primary"], 
            fg="white", 
            font=("Segoe UI", 12, "bold"), 
            activebackground=self.colors["primary_hover"],
            activeforeground="white",
            relief=tk.FLAT,
            cursor="hand2",
            bd=0,
            width=20,
            height=2,
            command=self.start_countdown
        )
        self.btn_action.pack(pady=(0, 20))

    def create_input(self, parent, label, def_x, def_y):
        frame = tk.Frame(parent, bg=self.colors["card_bg"])
        frame.pack(pady=10)
        
        tk.Label(
            frame, 
            text=label,
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["card_bg"],
            fg=self.colors["text"]
        ).pack(anchor="w", padx=2)
        
        input_frame = tk.Frame(frame, bg=self.colors["card_bg"])
        input_frame.pack(pady=5)
        
        def make_entry(val):
            e = tk.Entry(
                input_frame, 
                width=8,
                font=("Consolas", 11),
                bg="#f9fafb",
                relief=tk.FLAT,
                bd=1,
                highlightthickness=1,
                highlightbackground=self.colors["border"],
                justify="center"
            )
            e.insert(0, str(val))
            return e
            
        ex = make_entry(def_x)
        ex.pack(side=tk.LEFT, padx=5)
        
        tk.Label(input_frame, text=",", bg=self.colors["card_bg"], font=("Arial", 12)).pack(side=tk.LEFT)
        
        ey = make_entry(def_y)
        ey.pack(side=tk.LEFT, padx=5)
        
        return (ex, ey)

    def start_countdown(self):
        if self.running: return
        self.running = True
        self.btn_action.config(state=tk.DISABLED, bg=self.colors["text_light"])
        threading.Thread(target=self.countdown_and_click, daemon=True).start()

    def click_point_low_level(self, x, y):
        """
        Move and click immediately.
        """
        try:
            ctypes.windll.user32.SetCursorPos(x, y)
            ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        except Exception as e:
            print(f"Error clicking: {e}")

    def countdown_and_click(self):
        for i in range(3, 0, -1):
            self.status_label.config(text=f"Status: Starting in {i}...", fg=self.colors["danger"])
            time.sleep(1)
        
        # ดึงพิกัดมาเตรียมไว้
        try:
            x1, y1 = int(self.entry_x1[0].get()), int(self.entry_x1[1].get())
            x2, y2 = int(self.entry_x2[0].get()), int(self.entry_x2[1].get())
        except ValueError:
             self.status_label.config(text="Status: Invalid Coords", fg=self.colors["danger"])
             self.btn_action.config(state=tk.NORMAL, bg=self.colors["primary"])
             self.running = False
             return

        self.status_label.config(text="Status: CLICKING!", fg=self.colors["danger"])
        
        # --- Sequential Low-Level Click (No threading race condition) ---
        # Windows มีเมาส์เดียว การใช้ Thread แย่งกันขยับเมาส์ทำให้พิกัดเพี้ยน
        # วิธีแก้คือทำเรียงกันแต่ทำให้เร็วที่สุดแทน
        
        self.click_point_low_level(x1, y1)
        # time.sleep(0.01) # Optional: uncomment if game needs slight delay between clicks
        self.click_point_low_level(x2, y2)
        
        self.status_label.config(text="Status: Done", fg=self.colors["primary"])
        self.btn_action.config(state=tk.NORMAL, bg=self.colors["primary"])
        self.running = False

if __name__ == "__main__":
    root = tk.Tk()
    app = DualClickBot(root)
    root.mainloop()
