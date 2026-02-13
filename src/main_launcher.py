#!/usr/bin/env python3
"""
AutoHeart Main Launcher
ระบบเมนูหลักที่รวมทุก Bot ไว้ในที่เดียว
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
import os
from pathlib import Path


class MainLauncher:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎹 AutoHeart - Main Launcher")
        self.root.geometry("600x800")
        self.root.resizable(False, False)
        
        # สีธีม (Modern White/Light Green)
        self.bg_color = "#f0fdf4"       # Very light green/white background
        self.accent_color = "#ffffff"   # White for cards
        self.text_color = "#166534"     # Dark green text
        self.text_sec = "#4b5563"       # Gray text for descriptions
        self.primary_green = "#22c55e"  # Green button
        self.primary_hover = "#16a34a"  # Darker green hover
        self.card_border = "#bbf7d0"    # Light green border
        self.hover_bg = "#dcfce7"       # Hover background for cards
        
        self.root.configure(bg=self.bg_color)
        
        self.setup_ui()
        
    def setup_ui(self):
        """สร้าง UI ทั้งหมด"""
        
        # ======= Header =======
        header_frame = tk.Frame(self.root, bg=self.accent_color, height=120)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Decorative green line at top
        tk.Frame(header_frame, bg=self.primary_green, height=5).pack(fill=tk.X, side=tk.TOP)
        
        title_label = tk.Label(
            header_frame,
            text="🎹 AutoHeart Collection",
            font=("Segoe UI", 24, "bold"),
            bg=self.accent_color,
            fg=self.text_color
        )
        title_label.pack(pady=(25, 5))
        
        subtitle_label = tk.Label(
            header_frame,
            text="Modern Automation Tools",
            font=("Segoe UI", 11),
            bg=self.accent_color,
            fg=self.text_sec
        )
        subtitle_label.pack(pady=(0, 20))
        
        # ======= Main Content =======
        content_frame = tk.Frame(self.root, bg=self.bg_color)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # ======= Bot Buttons =======
        
        # Music Bot
        self.create_bot_button(
            content_frame,
            icon="🎵",
            title="Music Bot",
            description="เล่นเพลง MIDI อัตโนมัติ (3 Octaves)",
            command=lambda: self.launch_bot("music_bot_gui.py"),
            row=0
        )
        
        # Snowflake Bot
        self.create_bot_button(
            content_frame,
            icon="❄️",
            title="Snowflake Bot",
            description="จับหน้าจอและกดปุ่มหิมะอัตโนมัติ",
            command=lambda: self.launch_bot("snowflake_bot_gui.py"),
            row=1
        )
        
        # Dual Click Bot
        self.create_bot_button(
            content_frame,
            icon="👆",
            title="Dual Click Bot",
            description="คลิกจุดสองจุดอย่างรวดเร็ว",
            command=lambda: self.launch_bot("dual_click_bot_gui.py"),
            row=2
        )
        
        # Heartopia Painter
        self.create_bot_button(
            content_frame,
            icon="🎨",
            title="Heartopia Painter",
            description="วาดภาพในเกม Heartopia อัตโนมัติ",
            command=self.launch_heartopia_painter,
            row=3
        )
        
        # ======= Info Section =======
        info_frame = tk.Frame(content_frame, bg=self.accent_color, relief=tk.FLAT, bd=1)
        info_frame.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(20, 0))
        
        # Add subtle border effect to info frame
        tk.Frame(info_frame, bg=self.card_border, height=1).pack(fill=tk.X, side=tk.BOTTOM)
        
        info_label = tk.Label(
            info_frame,
            text="💡 Tips: แต่ละ Bot จะเปิดในหน้าต่างแยก สามารถใช้งานพร้อมกันได้",
            font=("Segoe UI", 9),
            bg=self.accent_color,
            fg=self.text_sec,
            justify=tk.LEFT,
            padx=15,
            pady=15
        )
        info_label.pack()
        
        # ======= Footer Buttons =======
        footer_frame = tk.Frame(self.root, bg=self.bg_color)
        footer_frame.pack(fill=tk.X, padx=30, pady=(0, 20))
        
        # ปุ่มเปิดโฟลเดอร์ MIDI
        midi_btn = tk.Button(
            footer_frame,
            text="📁 เปิดโฟลเดอร์เพลง",
            font=("Segoe UI", 10),
            bg="#ffffff",
            fg=self.text_color,
            activebackground=self.hover_bg,
            activeforeground=self.text_color,
            relief=tk.RIDGE,
            bd=1,
            cursor="hand2",
            command=self.open_midi_folder
        )
        midi_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5), ipady=5)
        
        # ปุ่มเปิดเอกสาร
        docs_btn = tk.Button(
            footer_frame,
            text="📚 คู่มือการใช้งาน",
            font=("Segoe UI", 10),
            bg="#ffffff",
            fg=self.text_color,
            activebackground=self.hover_bg,
            activeforeground=self.text_color,
            relief=tk.RIDGE,
            bd=1,
            cursor="hand2",
            command=self.open_docs_folder
        )
        docs_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0), ipady=5)
        
        # ======= Version Info =======
        version_label = tk.Label(
            self.root,
            text="AutoHeart v1.0 | Modern Edition",
            font=("Segoe UI", 8),
            bg=self.bg_color,
            fg="#9ca3af"
        )
        version_label.pack(side=tk.BOTTOM, pady=(0, 10))
        
    def create_bot_button(self, parent, icon, title, description, command, row):
        """สร้างปุ่ม Bot แบบ Modern Card"""
        
        # Frame หลัก (Card)
        btn_frame = tk.Frame(
            parent,
            bg=self.accent_color,
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            highlightbackground=self.card_border,
            highlightthickness=1
        )
        btn_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=8)
        btn_frame.grid_columnconfigure(1, weight=1)
        
        # Icon Container (Circle-ish look)
        icon_frame = tk.Frame(btn_frame, bg=self.bg_color, width=60, height=60)
        icon_frame.grid(row=0, column=0, rowspan=2, padx=15, pady=15)
        icon_frame.pack_propagate(False)
        
        icon_label = tk.Label(
            icon_frame,
            text=icon,
            font=("Segoe UI", 24),
            bg=self.bg_color,
            fg=self.text_color
        )
        icon_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        title_label = tk.Label(
            btn_frame,
            text=title,
            font=("Segoe UI", 14, "bold"),
            bg=self.accent_color,
            fg=self.text_color,
            anchor="w"
        )
        title_label.grid(row=0, column=1, sticky="w", padx=(5, 20), pady=(15, 0))
        
        # Description
        desc_label = tk.Label(
            btn_frame,
            text=description,
            font=("Segoe UI", 10),
            bg=self.accent_color,
            fg=self.text_sec,
            anchor="w"
        )
        desc_label.grid(row=1, column=1, sticky="w", padx=(5, 20), pady=(0, 15))
        
        # Launch button (Pill shaped look)
        launch_btn = tk.Button(
            btn_frame,
            text="OPEN",
            font=("Segoe UI", 10, "bold"),
            bg=self.primary_green,
            fg="white",
            activebackground=self.primary_hover,
            activeforeground="white",
            relief=tk.FLAT,
            cursor="hand2",
            width=8,
            command=command,
            bd=0
        )
        launch_btn.grid(row=0, column=2, rowspan=2, padx=20, pady=15)
        
        # Hover effects
        def on_enter(e):
            btn_frame.config(bg=self.hover_bg)
            title_label.config(bg=self.hover_bg)
            desc_label.config(bg=self.hover_bg)
            
        def on_leave(e):
            btn_frame.config(bg=self.accent_color)
            title_label.config(bg=self.accent_color)
            desc_label.config(bg=self.accent_color)
        
        btn_frame.bind("<Enter>", on_enter)
        btn_frame.bind("<Leave>", on_leave)
        title_label.bind("<Enter>", on_enter)
        title_label.bind("<Leave>", on_leave)
        desc_label.bind("<Enter>", on_enter)
        desc_label.bind("<Leave>", on_leave)
        icon_frame.bind("<Enter>", on_enter)
        icon_frame.bind("<Leave>", on_leave)
        icon_label.bind("<Enter>", on_enter)
        icon_label.bind("<Leave>", on_leave)
        
        # Click on entire frame
        btn_frame.bind("<Button-1>", lambda e: command())
        icon_label.bind("<Button-1>", lambda e: command())
        title_label.bind("<Button-1>", lambda e: command())
        desc_label.bind("<Button-1>", lambda e: command())
        icon_frame.bind("<Button-1>", lambda e: command())
        
    def launch_bot(self, script_name):
        """เปิด Bot ในหน้าต่างแยก"""
        try:
            script_path = Path(__file__).parent / script_name
            
            if not script_path.exists():
                messagebox.showerror(
                    "ไม่พบไฟล์",
                    f"ไม่พบไฟล์ {script_name}\n"
                    f"ตำแหน่ง: {script_path}"
                )
                return
            
            # เปิด Bot ในหน้าต่างแยก
            subprocess.Popen([sys.executable, str(script_path)])
            
            messagebox.showinfo(
                "เปิดสำเร็จ",
                f"เปิด {script_name.replace('_', ' ').replace('.py', '').title()} แล้ว!\n"
                f"หน้าต่างจะเปิดอีกหน้าต่างหนึ่ง"
            )
            
        except Exception as e:
            messagebox.showerror(
                "เกิดข้อผิดพลาด",
                f"ไม่สามารถเปิด {script_name} ได้\n\n"
                f"Error: {str(e)}"
            )
    
    def launch_heartopia_painter(self):
        """เปิด Heartopia Painter"""
        try:
            # Heartopia Painter อยู่ในโฟลเดอร์ heartopia_painter
            script_path = Path(__file__).parent.parent / "heartopia_painter" / "heartopia_painter.py"
            
            if not script_path.exists():
                messagebox.showerror(
                    "ไม่พบไฟล์",
                    f"ไม่พบไฟล์ heartopia_painter.py\n"
                    f"ตำแหน่ง: {script_path}"
                )
                return
            
            # เปิด Heartopia Painter ในหน้าต่างแยก
            subprocess.Popen([sys.executable, str(script_path)])
            
            messagebox.showinfo(
                "เปิดสำเร็จ",
                "เปิด Heartopia Painter แล้ว!\n"
                "หน้าต่างจะเปิดอีกหน้าต่างหนึ่ง"
            )
            
        except Exception as e:
            messagebox.showerror(
                "เกิดข้อผิดพลาด",
                f"ไม่สามารถเปิด Heartopia Painter ได้\n\n"
                f"Error: {str(e)}"
            )
    
    def open_midi_folder(self):
        """เปิดโฟลเดอร์ MIDI"""
        try:
            midi_folder = Path(__file__).parent.parent / "midi"
            if midi_folder.exists():
                os.startfile(str(midi_folder))
            else:
                messagebox.showwarning(
                    "ไม่พบโฟลเดอร์",
                    f"ไม่พบโฟลเดอร์ midi\n{midi_folder}"
                )
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"เปิดโฟลเดอร์ไม่ได้: {str(e)}")
    
    def open_docs_folder(self):
        """เปิดโฟลเดอร์เอกสาร"""
        try:
            docs_folder = Path(__file__).parent.parent / "docs"
            if docs_folder.exists():
                os.startfile(str(docs_folder))
            else:
                messagebox.showwarning(
                    "ไม่พบโฟลเดอร์",
                    f"ไม่พบโฟลเดอร์ docs\n{docs_folder}"
                )
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"เปิดโฟลเดอร์ไม่ได้: {str(e)}")
    
    def run(self):
        """เริ่มต้นโปรแกรม"""
        self.root.mainloop()


def main():
    """Main entry point"""
    app = MainLauncher()
    app.run()


if __name__ == "__main__":
    main()
