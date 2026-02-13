#!/usr/bin/env python3
"""
Music Bot GUI - Full Chromatic Scale MIDI Player with GUI
ระบบบอทเล่นเพลงด้วย GUI ที่ใช้งานง่าย
"""

import mido
import pyautogui
import keyboard
import time
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
from pathlib import Path
import random  # Added for humanization

# Import core functions from music_bot
from collections import Counter


# --- DirectInput for Games (SendInput) ---
import ctypes
from ctypes import wintypes

# DirectInput Scan Codes
DI_KEYS = {
    'esc': 0x01, '1': 0x02, '2': 0x03, '3': 0x04, '4': 0x05, '5': 0x06, '6': 0x07, '7': 0x08, '8': 0x09, '9': 0x0A, '0': 0x0B, '-': 0x0C, '=': 0x0D,
    'q': 0x10, 'w': 0x11, 'e': 0x12, 'r': 0x13, 't': 0x14, 'y': 0x15, 'u': 0x16, 'i': 0x17, 'o': 0x18, 'p': 0x19, '[': 0x1A, ']': 0x1B,
    'a': 0x1E, 's': 0x1F, 'd': 0x20, 'f': 0x21, 'g': 0x22, 'h': 0x23, 'j': 0x24, 'k': 0x25, 'l': 0x26, ';': 0x27, "'": 0x28,
    'z': 0x2C, 'x': 0x2D, 'c': 0x2E, 'v': 0x2F, 'b': 0x30, 'n': 0x31, 'm': 0x32, ',': 0x33, '.': 0x34, '/': 0x35,
}

PUL = ctypes.POINTER(ctypes.c_ulong)
class KeyBdInput(ctypes.Structure):
    _fields_ = [("wVk", ctypes.c_ushort),
                ("wScan", ctypes.c_ushort),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", PUL)]
class HardwareInput(ctypes.Structure):
    _fields_ = [("uMsg", ctypes.c_ulong),
                ("wParamL", ctypes.c_short),
                ("wParamH", ctypes.c_ushort)]
class MouseInput(ctypes.Structure):
    _fields_ = [("dx", ctypes.c_long),
                ("dy", ctypes.c_long),
                ("mouseData", ctypes.c_ulong),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", PUL)]
class Input_I(ctypes.Union):
    _fields_ = [("ki", KeyBdInput),
                ("mi", MouseInput),
                ("hi", HardwareInput)]
class Input(ctypes.Structure):
    _fields_ = [("type", ctypes.c_ulong),
                ("ii", Input_I)]

def PressKey(hexKeyCode):
    extra = ctypes.c_ulong(0)
    ii_ = Input_I()
    ii_.ki = KeyBdInput(0, hexKeyCode, 0x0008, 0, ctypes.pointer(extra))
    x = Input(ctypes.c_ulong(1), ii_)
    ctypes.windll.user32.SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))

def ReleaseKey(hexKeyCode):
    extra = ctypes.c_ulong(0)
    ii_ = Input_I()
    ii_.ki = KeyBdInput(0, hexKeyCode, 0x0008 | 0x0002, 0, ctypes.pointer(extra))
    x = Input(ctypes.c_ulong(1), ii_)
    ctypes.windll.user32.SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))

def game_press(key_char):
    """Press a key using DirectInput (Scan Code) with Human Timing"""
    if key_char not in DI_KEYS:
        return False
        
    scancode = DI_KEYS[key_char]
    PressKey(scancode)
    
    # Humanize: Random press duration (5ms - 15ms)
    # This creates slight timing variations and "strumming" effect on chords
    time.sleep(random.uniform(0.005, 0.015))
    
    ReleaseKey(scancode)
    return True

class MusicBotGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎹 Music Bot - Full Chromatic Scale Player")
        self.root.geometry("700x600")
        self.root.resizable(False, False)
        
        # สถานะ
        self.is_playing = False
        self.is_paused = False
        self.bot_thread = None
        self.midi_library = []  # รายการไฟล์ MIDI
        self.current_file = None
        self.transpose_value = tk.IntVar(value=0)
        self.auto_transpose = tk.BooleanVar(value=True)
        
        # Seek/Skip support
        self.seek_offset = 0.0
        self.playback_start_time = 0
        self.total_duration = 0
        self.messages_list = []
        
        # สถิติ
        self.notes_played = tk.StringVar(value="0")
        self.notes_skipped = tk.StringVar(value="0")
        self.playback_time = tk.StringVar(value="00:00 / 00:00")
        self.current_status = tk.StringVar(value="พร้อมใช้งาน")
        self.progress_var = tk.DoubleVar(value=0)
        
        # MIDI Note Mapping (Updated per user request)
        self.NOTE_TO_KEY = {
            # === Low Octave (แถวล่างสุด) ===
            # ขาว: , . / o p [ ]
            # ดำ:  l ; 0 - =
            48: ',',  # C3 (โด)
            49: 'l',  # C#3 (ตัวแอล)
            50: '.',  # D3 (เร)
            51: ';',  # D#3
            52: '/',  # E3 (มี)
            53: 'o',  # F3 (ฟา)
            54: '0',  # F#3 (เลขศูนย์)
            55: 'p',  # G3 (ซอล)
            56: '-',  # G#3 (ขีดลบ)
            57: '[',  # A3 (ลา)
            58: '=',  # A#3 (เครื่องหมายเท่ากับ)
            59: ']',  # B3 (ที)

            # === Middle Octave (แถวกลาง) ===
            # ขาว: z x c v b n m
            # ดำ:  s d g h j
            60: 'z', 61: 's', 
            62: 'x', 63: 'd', 
            64: 'c', 
            65: 'v', 66: 'g', 
            67: 'b', 68: 'h', 
            69: 'n', 70: 'j', 
            71: 'm',

            # === High Octave (แถวบนสุด) ===
            # ขาว: q w e r t y u i
            # ดำ:  2 3 5 6 7
            72: 'q', 73: '2', 
            74: 'w', 75: '3', 
            76: 'e', 
            77: 'r', 78: '5', 
            79: 't', 80: '6', 
            81: 'y', 82: '7', 
            83: 'u', 
            84: 'i'
        }
        
        # Guitar Mode Mapping
        self.GUITAR_NOTE_TO_KEY = {
            # High Fret (แถวบน)
            72: 'q',   # 1
            73: '2',   # ดำ
            74: 'w',   # 2
            75: '3',   # ดำ
            76: 'e',   # 3
            77: 'r',   # 4
            78: '5',   # ดำ
            79: 't',   # 5
            80: '6',   # ดำ
            81: 'y',   # 6
            82: '7',   # ดำ
            83: 'u',   # 7
            84: 'i',   # 1 (octave)
            
            # Mid Fret (แถวกลาง)
            60: 'a',   # 1
            61: 's',   # 2
            62: 'd',   # 3
            63: 'f',   # 4
            64: 'g',   # 5
            65: 'h',   # 6
            66: 'j',   # 7
        }
        
        # Instrument mode
        self.instrument_mode = tk.StringVar(value="piano")
        
        # Note handling mode
        self.note_handling_mode = tk.StringVar(value="clamp")
        
        self.MIN_NOTE = 48
        self.MAX_NOTE = 84
        
        self.setup_ui()
        self.setup_hotkeys()
        
        # Auto-load MIDI files from current directory
        self.autoload_midis()
        
    def autoload_midis(self):
        """โหลดไฟล์ MIDI ทั้งหมดในโฟลเดอร์ปัจจุบันอัตโนมัติ"""
        try:
            current_dir = os.getcwd()
            files = [f for f in os.listdir(current_dir) if f.lower().endswith('.mid') or f.lower().endswith('.midi')]
            
            count = 0
            for f in files:
                full_path = os.path.join(current_dir, f)
                if full_path not in self.midi_library:
                    self.midi_library.append(full_path)
                    self.midi_listbox.insert(tk.END, f"♪ {f}")
                    count += 1
            
            if count > 0:
                print(f"📂 Auto-loaded {count} MIDI files.")
                self.current_status.set(f"✅ Auto-loaded {count} songs from folder")
        except Exception as e:
            print(f"⚠️ Auto-load error: {e}")

    def setup_ui(self):
        """สร้าง UI ทั้งหมด"""
        # Theme Colors
        self.colors = {
            "bg": "#f0fdf4",
            "card_bg": "#ffffff",
            "header_text": "#166534",
            "text": "#1f2937",
            "text_light": "#6b7280",
            "primary": "#22c55e",
            "primary_hover": "#16a34a",
            "danger": "#ef4444",
            "danger_hover": "#dc2626",
            "neutral": "#9ca3af",
            "border": "#bbf7d0"
        }
        
        # Configure fonts
        self.default_font = ("Segoe UI", 9)
        self.bold_font = ("Segoe UI", 9, "bold")
        self.header_font = ("Segoe UI", 12, "bold")
        
        # สไตล์
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TProgressbar", thickness=10, troughcolor=self.colors["bg"], background=self.colors["primary"])
        
        self.root.configure(bg=self.colors["bg"])
        
        # --- Header ---
        header = tk.Frame(self.root, bg=self.colors["card_bg"], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        # Top accent line
        tk.Frame(header, bg=self.colors["primary"], height=4).pack(fill=tk.X, side=tk.TOP)
        
        title = tk.Label(
            header,
            text="🎹 Music Bot",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors["card_bg"],
            fg=self.colors["header_text"]
        )
        title.pack(side=tk.LEFT, padx=20)
        
        subtitle = tk.Label(
            header,
            text="|  Full Chromatic Scale Player",
            font=("Segoe UI", 12),
            bg=self.colors["card_bg"],
            fg=self.colors["text_light"]
        )
        subtitle.pack(side=tk.LEFT, pady=18)
        
        # --- Main Content ---
        main_frame = tk.Frame(self.root, bg=self.colors["bg"], padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # --- MIDI Library Section ---
        library_frame = tk.LabelFrame(
            main_frame,
            text="📂 MIDI Library",
            font=self.header_font,
            bg=self.colors["bg"],
            fg=self.colors["header_text"],
            padx=10,
            pady=10,
            relief=tk.FLAT
        )
        library_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Listbox with scrollbar
        list_container = tk.Frame(library_frame, bg=self.colors["card_bg"], bd=1, relief=tk.SOLID)
        list_container.pack(fill=tk.BOTH, expand=True)
        
        list_frame = tk.Frame(list_container, bg=self.colors["card_bg"])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.midi_listbox = tk.Listbox(
            list_frame,
            height=8,
            font=("Consolas", 10),
            yscrollcommand=scrollbar.set,
            selectmode=tk.SINGLE,
            bg=self.colors["card_bg"],
            fg=self.colors["text"],
            selectbackground=self.colors["primary"],
            selectforeground="white",
            relief=tk.FLAT,
            bd=0,
            activestyle="none"
        )
        self.midi_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.midi_listbox.yview)
        
        self.midi_listbox.bind('<<ListboxSelect>>', self.on_midi_select)

        # Library buttons
        btn_frame = tk.Frame(library_frame, bg=self.colors["bg"])
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        def create_btn(parent, text, cmd, bg, hover):
            btn = tk.Button(
                parent,
                text=text,
                command=cmd,
                bg=bg,
                fg="white",
                font=("Segoe UI", 9, "bold"),
                relief=tk.FLAT,
                cursor="hand2",
                activebackground=hover,
                activeforeground="white",
                bd=0,
                padx=15,
                pady=5
            )
            return btn
            
        create_btn(btn_frame, "➕ Add MIDI", self.add_midi_file, self.colors["primary"], self.colors["primary_hover"]).pack(side=tk.LEFT, padx=(0, 5))
        create_btn(btn_frame, "🗑️ Remove", self.remove_midi_file, self.colors["danger"], self.colors["danger_hover"]).pack(side=tk.LEFT, padx=(0, 5))
        create_btn(btn_frame, "🔄 Clear All", self.clear_library, self.colors["neutral"], "#6b7280").pack(side=tk.LEFT)
        
        # --- Settings Section ---
        settings_frame = tk.LabelFrame(
            main_frame,
            text="⚙️ Settings",
            font=self.header_font,
            bg=self.colors["bg"],
            fg=self.colors["header_text"],
            padx=10,
            pady=10,
            relief=tk.FLAT
        )
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Instrument Mode Selection
        mode_frame = tk.Frame(settings_frame, bg=self.colors["bg"])
        mode_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            mode_frame,
            text="🎸 Instrument Mode:",
            font=self.bold_font,
            bg=self.colors["bg"],
            fg=self.colors["text"]
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Radiobutton(
            mode_frame,
            text="🎹 Piano (3 octaves)",
            variable=self.instrument_mode,
            value="piano",
            font=self.default_font,
            bg=self.colors["bg"],
            activebackground=self.colors["bg"],
            selectcolor="white",
            command=self.on_mode_change
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Radiobutton(
            mode_frame,
            text="🎸 Guitar (2 frets)",
            variable=self.instrument_mode,
            value="guitar",
            font=self.default_font,
            bg=self.colors["bg"],
            activebackground=self.colors["bg"],
            selectcolor="white",
            command=self.on_mode_change
        ).pack(side=tk.LEFT)
        
        # Note Handling Mode Selection
        handling_frame = tk.Frame(settings_frame, bg=self.colors["bg"])
        handling_frame.pack(fill=tk.X, pady=(10, 10))
        
        tk.Label(
            handling_frame,
            text="🎯 Note Handling:",
            font=self.bold_font,
            bg=self.colors["bg"],
            fg=self.colors["text"]
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        handling_opts = [
            ("Skip (เงียบ)", "skip"),
            ("Clamp (ใกล้เคียง) ✓", "clamp"),
            ("Fold (พับ octave)", "fold")
        ]
        
        for text, val in handling_opts:
            tk.Radiobutton(
                handling_frame,
                text=text,
                variable=self.note_handling_mode,
                value=val,
                font=self.default_font,
                bg=self.colors["bg"],
                activebackground=self.colors["bg"],
                selectcolor="white"
            ).pack(side=tk.LEFT, padx=(0, 10))
        
        # Auto Transpose
        auto_frame = tk.Frame(settings_frame, bg=self.colors["bg"])
        auto_frame.pack(fill=tk.X, pady=(0, 5))
        
        tk.Checkbutton(
            auto_frame,
            text="🎯 Auto Transpose (แนะนำ)",
            variable=self.auto_transpose,
            font=self.default_font,
            bg=self.colors["bg"],
            activebackground=self.colors["bg"],
            selectcolor="white",
            command=self.toggle_transpose_mode
        ).pack(side=tk.LEFT)
        
        # Manual Transpose
        transpose_frame = tk.Frame(settings_frame, bg=self.colors["bg"])
        transpose_frame.pack(fill=tk.X)
        
        tk.Label(
            transpose_frame,
            text="Manual Transpose:",
            font=self.default_font,
            bg=self.colors["bg"],
            fg=self.colors["text"]
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.transpose_slider = tk.Scale(
            transpose_frame,
            from_=-12,
            to=12,
            orient=tk.HORIZONTAL,
            variable=self.transpose_value,
            length=200,
            bg=self.colors["bg"],
            troughcolor="white",
            highlightthickness=0,
            showvalue=0,
            state=tk.DISABLED if self.auto_transpose.get() else tk.NORMAL
        )
        self.transpose_slider.pack(side=tk.LEFT)
        
        self.transpose_label = tk.Label(
            transpose_frame,
            textvariable=self.transpose_value,
            font=self.bold_font,
            bg=self.colors["bg"],
            fg=self.colors["primary"],
            width=4
        )
        self.transpose_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # --- Control Buttons ---
        control_frame = tk.Frame(main_frame, bg=self.colors["bg"])
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Main control buttons
        main_control_frame = tk.Frame(control_frame, bg=self.colors["bg"])
        main_control_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.start_btn = tk.Button(
            main_control_frame,
            text="▶️  START (F6)",
            command=self.start_playback,
            bg=self.colors["primary"],
            fg="white",
            font=("Segoe UI", 12, "bold"),
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground=self.colors["primary_hover"],
            activeforeground="white",
            bd=0
        )
        self.start_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        self.stop_btn = tk.Button(
            main_control_frame,
            text="⏹️  STOP (ESC)",
            command=self.stop_playback,
            bg=self.colors["danger"],
            fg="white",
            font=("Segoe UI", 12, "bold"),
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground=self.colors["danger_hover"],
            activeforeground="white",
            state=tk.DISABLED,
            bd=0
        )
        self.stop_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Progress bar and time display
        progress_frame = tk.Frame(control_frame, bg=self.colors["bg"])
        progress_frame.pack(fill=tk.X, pady=(5, 0))
        
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            maximum=100,
            length=400,
            mode='determinate',
            style="TProgressbar"
        )
        self.progress_bar.pack(fill=tk.X, pady=(0, 5))
        
        # Seek controls
        seek_frame = tk.Frame(control_frame, bg=self.colors["bg"])
        seek_frame.pack(fill=tk.X)
        
        def create_seek_btn(text, cmd):
            return tk.Button(
                seek_frame,
                text=text,
                command=cmd,
                bg="#3b82f6",
                fg="white",
                font=("Segoe UI", 9, "bold"),
                relief=tk.FLAT,
                cursor="hand2",
                activebackground="#2563eb",
                activeforeground="white",
                state=tk.DISABLED,
                bd=0,
                padx=10
            )
            
        self.skip_back_btn = create_seek_btn("⏪ -5s (←)", self.skip_backward)
        self.skip_back_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.skip_forward_btn = create_seek_btn("⏩ +5s (→)", self.skip_forward)
        self.skip_forward_btn.pack(side=tk.LEFT)
        
        tk.Label(
            seek_frame,
            text="Use arrow keys ← → to skip during playback",
            font=("Segoe UI", 8),
            bg=self.colors["bg"],
            fg=self.colors["text_light"]
        ).pack(side=tk.RIGHT)
        
        # --- Status Section ---
        status_frame = tk.LabelFrame(
            main_frame,
            text="📊 Status",
            font=self.header_font,
            bg=self.colors["bg"],
            fg=self.colors["header_text"],
            padx=10,
            pady=10,
            relief=tk.FLAT
        )
        status_frame.pack(fill=tk.X)
        
        # Status text
        status_text = tk.Label(
            status_frame,
            textvariable=self.current_status,
            font=("Segoe UI", 10),
            bg=self.colors["bg"],
            fg=self.colors["primary"],
            wraplength=600
        )
        status_text.pack(fill=tk.X, pady=(0, 10))
        
        # Stats grid
        stats_grid = tk.Frame(status_frame, bg=self.colors["bg"])
        stats_grid.pack(fill=tk.X)
        
        self.create_stat_box(stats_grid, "♪ Notes Played", self.notes_played, 0, "#3b82f6")
        self.create_stat_box(stats_grid, "⚠ Notes Skipped", self.notes_skipped, 1, "#f59e0b")
        self.create_stat_box(stats_grid, "⏱ Time", self.playback_time, 2, "#8b5cf6")
        
    def create_stat_box(self, parent, title, var, column, color):
        """สร้างกล่องแสดงสถิติ"""
        frame = tk.Frame(parent, bg="white", relief=tk.FLAT, bd=0, highlightbackground=color, highlightthickness=1)
        frame.grid(row=0, column=column, padx=5, sticky="ew")
        parent.grid_columnconfigure(column, weight=1)
        
        # Header (Color strip)
        tk.Frame(frame, bg=color, height=3).pack(fill=tk.X)
        
        tk.Label(
            frame,
            text=title,
            font=("Segoe UI", 9),
            bg="white",
            fg=self.colors["text_light"]
        ).pack(pady=(10, 0))
        
        tk.Label(
            frame,
            textvariable=var,
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg=color
        ).pack(pady=(0, 10))
    
    def setup_hotkeys(self):
        """ตั้งค่าคีย์ลัด"""
        keyboard.add_hotkey('f6', self.hotkey_start)
        keyboard.add_hotkey('esc', self.hotkey_stop)
        keyboard.add_hotkey('left', self.hotkey_skip_back)
        keyboard.add_hotkey('right', self.hotkey_skip_forward)
        
    def hotkey_start(self):
        """Hotkey F6 - Start"""
        if not self.is_playing:
            self.root.after(0, self.start_playback)
            
    def hotkey_stop(self):
        """Hotkey ESC - Stop"""
        if self.is_playing:
            self.root.after(0, self.stop_playback)
    
    def hotkey_skip_back(self):
        """Hotkey Left Arrow - Skip backward"""
        if self.is_playing:
            self.root.after(0, self.skip_backward)
    
    def hotkey_skip_forward(self):
        """Hotkey Right Arrow - Skip forward"""
        if self.is_playing:
            self.root.after(0, self.skip_forward)
    
    def skip_backward(self):
        """ข้ามกลับหลัง 5 วินาที"""
        if self.is_playing:
            self.seek_offset = max(0, self.seek_offset - 5.0)
            self.playback_start_time = time.time()
            print(f"⏪ Skip -5s → {self.format_time(self.seek_offset)}")
    
    def skip_forward(self):
        """ข้ามไปข้างหน้า 5 วินาที"""
        if self.is_playing:
            self.seek_offset = min(self.total_duration, self.seek_offset + 5.0)
            self.playback_start_time = time.time()
            print(f"⏩ Skip +5s → {self.format_time(self.seek_offset)}")
    
    def format_time(self, seconds):
        """Format seconds to MM:SS"""
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins:02d}:{secs:02d}"
    
    def on_mode_change(self):
        """เมื่อเปลี่ยนโหมดเครื่องดนตรี"""
        mode = self.instrument_mode.get()
        if mode == "guitar":
            self.current_status.set("🎸 Guitar mode: Q-W-E-R-T-Y-U / A-S-D-F-G-H-J")
        else:
            self.current_status.set("🎹 Piano mode: 3 octaves full chromatic")
    
    def toggle_transpose_mode(self):
        """สลับโหมด transpose"""
        if self.auto_transpose.get():
            self.transpose_slider.config(state=tk.DISABLED)
        else:
            self.transpose_slider.config(state=tk.NORMAL)
    
    def add_midi_file(self):
        """เพิ่มไฟล์ MIDI"""
        files = filedialog.askopenfilenames(
            title="Select MIDI Files",
            filetypes=[("MIDI Files", "*.mid"), ("All Files", "*.*")]
        )
        
        for file in files:
            if file not in self.midi_library:
                self.midi_library.append(file)
                filename = os.path.basename(file)
                self.midi_listbox.insert(tk.END, f"♪ {filename}")
        
        if files:
            self.current_status.set(f"✅ Added {len(files)} file(s)")
    
    def remove_midi_file(self):
        """ลบไฟล์ที่เลือก"""
        selection = self.midi_listbox.curselection()
        if selection:
            index = selection[0]
            self.midi_listbox.delete(index)
            del self.midi_library[index]
            self.current_status.set("🗑️ File removed")
        else:
            messagebox.showwarning("No Selection", "Please select a file to remove")
    
    def clear_library(self):
        """ล้างรายการทั้งหมด"""
        if messagebox.askyesno("Clear Library", "Remove all files from library?"):
            self.midi_listbox.delete(0, tk.END)
            self.midi_library.clear()
            self.current_file = None
            self.current_status.set("🔄 Library cleared")
    
    def on_midi_select(self, event):
        """เมื่อเลือกไฟล์ MIDI"""
        selection = self.midi_listbox.curselection()
        if selection:
            index = selection[0]
            self.current_file = self.midi_library[index]
            filename = os.path.basename(self.current_file)
            
            # Analyze if auto transpose is on
            if self.auto_transpose.get():
                self.analyze_and_suggest(self.current_file)
            else:
                self.current_status.set(f"📂 Selected: {filename}")
    
    def build_message_list(self, midi_file):
        """Build list of messages with absolute time for seeking"""
        messages = []
        current_time = 0.0
        
        for msg in midi_file:
            current_time += msg.time
            if msg.type in ['note_on', 'note_off']:
                messages.append((current_time, msg))
        
        total_duration = current_time if messages else 0
        return messages, total_duration
    
    def fold_note_to_range(self, note):
        """Fold notes outside range into playable range by octaves"""
        if self.MIN_NOTE <= note <= self.MAX_NOTE:
            return note
        
        while note < self.MIN_NOTE:
            note += 12
        while note > self.MAX_NOTE:
            note -= 12
        
        return note
    
    def clamp_note_to_range(self, note):
        """Clamp notes to nearest playable note (prevents distortion)"""
        if self.MIN_NOTE <= note <= self.MAX_NOTE:
            return note
        
        if note < self.MIN_NOTE:
            return self.MIN_NOTE
        if note > self.MAX_NOTE:
            return self.MAX_NOTE
        
        return note
    
    def get_adjusted_note(self, midi_note):
        """Apply note handling based on selected mode"""
        mode = self.note_handling_mode.get()
        
        if mode == "fold":
            return self.fold_note_to_range(midi_note)
        elif mode == "clamp":
            return self.clamp_note_to_range(midi_note)
        else:
            # Skip mode: return original note (caller checks if in mapping)
            return midi_note
    
    def analyze_and_suggest(self, midi_file):
        """วิเคราะห์และแนะนำ transpose (User's Algorithm)"""
        try:
            mid = mido.MidiFile(midi_file)
            notes = []
            
            for track in mid.tracks:
                for msg in track:
                    if msg.type == 'note_on' and msg.velocity > 0:
                        notes.append(msg.note)
            
            if not notes:
                self.current_status.set("⚠️ No notes found")
                return
            
            # Use current instrument mode mapping
            note_map = self.GUITAR_NOTE_TO_KEY if self.instrument_mode.get() == "guitar" else self.NOTE_TO_KEY
            
            # User's Brute Force Algorithm
            best_transpose = 0
            max_playable = 0
            
            for shift in range(-12, 13):
                playable_count = 0
                for n in notes:
                    shifted = n + shift
                    if shifted in note_map:
                        playable_count += 1
                
                if playable_count > max_playable:
                    max_playable = playable_count
                    best_transpose = shift
            
            # Calculate percentage
            percent = (max_playable / len(notes)) * 100 if notes else 0
            
            self.transpose_value.set(best_transpose)
            filename = os.path.basename(midi_file)
            mode_icon = "🎸" if self.instrument_mode.get() == "guitar" else "🎹"
            self.current_status.set(
                f"{mode_icon} {filename} | "
                f"Auto Transpose: {best_transpose:+d} ({percent:.1f}% playable)"
            )
            
        except Exception as e:
            self.current_status.set(f"❌ Error analyzing: {str(e)}")

    def start_playback(self):
        """เริ่มเล่น"""
        # ... (Keep existing checks) ...
        if self.is_playing: return
        if not self.current_file: return
        
        print(f"✅ Starting playback: {self.current_file}")
        
        self.is_playing = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.skip_back_btn.config(state=tk.NORMAL)
        self.skip_forward_btn.config(state=tk.NORMAL)
        
        # Reset stats and seek state
        self.notes_played.set("0")
        self.notes_skipped.set("0")
        self.playback_time.set("00:00 / 00:00")
        self.progress_var.set(0)
        self.seek_offset = 0.0
        
        self.bot_thread = threading.Thread(target=self.run_bot, daemon=True)
        self.bot_thread.start()
    
    def stop_playback(self):
        """หยุดเล่น"""
        if not self.is_playing: return
        self.is_playing = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.skip_back_btn.config(state=tk.DISABLED)
        self.skip_forward_btn.config(state=tk.DISABLED)
        self.current_status.set("⏹️ Playback stopped")

    def run_bot(self):
        """ลูปหลักของ bot พร้อม seeking support"""
        print("\n" + "🎹"*25)
        print("🎵 BOT PLAYBACK STARTED")
        try:
            mid = mido.MidiFile(self.current_file)
        except Exception as e:
            print(f"Error: {e}")
            self.stop_playback()
            return

        # Build message list for seeking
        print("🔄 Processing MIDI...")
        self.messages_list, self.total_duration = self.build_message_list(mid)
        
        if not self.messages_list:
            print("⚠️ No playable messages!")
            self.stop_playback()
            return
        
        print(f"⏱️ Total duration: {self.format_time(self.total_duration)}")
        transpose = self.transpose_value.get()
        mode = self.instrument_mode.get()
        print(f"🔥 Transpose: {transpose}")
        print(f"🎸 Instrument: {mode.upper()}")
        
        # Select note mapping based on mode
        note_map = self.GUITAR_NOTE_TO_KEY if mode == "guitar" else self.NOTE_TO_KEY
        
        # Countdown
        print("Click Game Window! Starting in 3...")
        self.root.after(0, lambda: self.current_status.set("Click Game Window! Starting in 3..."))
        time.sleep(1)
        print("2...")
        self.root.after(0, lambda: self.current_status.set("2..."))
        time.sleep(1)
        print("1... GO!")
        self.root.after(0, lambda: self.current_status.set("🚀 GO! Playing..."))

        played = 0
        skipped = 0
        self.playback_start_time = time.time()
        self.seek_offset = 0.0
        current_position = 0
        
        # Track held keys to release them on stop
        active_keys = set()

        try:
            # New seeking-based playback loop
            while current_position < len(self.messages_list) and self.is_playing:
                # Calculate current playback time
                elapsed = time.time() - self.playback_start_time
                current_time = self.seek_offset + elapsed
                
                # Update UI every 0.5 seconds
                if int(current_time * 2) % 1 == 0:
                    progress = (current_time / self.total_duration * 100) if self.total_duration > 0 else 0
                    time_str = f"{self.format_time(current_time)} / {self.format_time(self.total_duration)}"
                    
                    self.root.after(0, lambda: self.playback_time.set(time_str))
                    self.root.after(0, lambda p=progress: self.progress_var.set(p))
                    self.root.after(0, lambda: self.notes_played.set(str(played)))
                    self.root.after(0, lambda: self.notes_skipped.set(str(skipped)))
                
                # Play all messages that should have been played by now
                while current_position < len(self.messages_list):
                    msg_time, msg = self.messages_list[current_position]
                    
                    # If we've seeked backward, restart from beginning
                    if msg_time < current_time - 0.1 and current_position > 0:
                        # Check if we need to reset position
                        if self.seek_offset < msg_time:
                            current_position = 0
                            continue
                    
                    if msg_time > current_time:
                        # Wait for the next message time
                        break
                    
                    # Play note_on messages
                    if msg.type == 'note_on' and msg.velocity > 0:
                        shifted = msg.note + transpose
                        
                        # Apply note handling mode
                        adjusted = self.get_adjusted_note(shifted)
                        
                        # Check if adjusted note exists in mapping
                        if adjusted in note_map:
                            key_char = note_map[adjusted]
                            if key_char in DI_KEYS:
                                scancode = DI_KEYS[key_char]
                                PressKey(scancode)
                                active_keys.add(scancode)
                                played += 1
                        else:
                            skipped += 1
                    
                    # Release note_off messages
                    elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
                        shifted = msg.note + transpose
                        
                        # Apply note handling mode for release
                        adjusted = self.get_adjusted_note(shifted)
                        
                        if adjusted in note_map:
                            key_char = note_map[adjusted]
                            if key_char in DI_KEYS:
                                scancode = DI_KEYS[key_char]
                                ReleaseKey(scancode)
                                active_keys.discard(scancode)
                    
                    current_position += 1
                
                # Small sleep to prevent busy waiting
                time.sleep(0.001)

        except Exception as e:
            print(f"Playback Error: {e}")
        
        finally:
            print("Playback finished. Releasing keys...")
            # Release all held keys to prevent stuck keys
            for scancode in active_keys:
                ReleaseKey(scancode)
            
            if self.is_playing:
                self.root.after(0, self.stop_playback)
    
    def run(self):
        """เริ่มโปรแกรม"""
        # ให้หน้าต่างขึ้นมาด้านหน้าสุด
        self.root.attributes('-topmost', True)
        self.root.after(100, lambda: self.root.attributes('-topmost', False))
        self.root.lift()
        self.root.focus_force()
        self.root.mainloop()


def main():
    """Main entry point"""
    try:
        print("🎹 Starting Music Bot GUI...")
        app = MusicBotGUI()
        print("✅ GUI initialized successfully!")
        app.run()
    except Exception as e:
        print(f"❌ Error starting GUI: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
