import customtkinter as ctk
from PIL import Image, ImageTk
import os
import sys
import subprocess
from pathlib import Path

# Configuration
ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("green")  # Themes: "blue" (standard), "green", "dark-blue"

class AutoHeartApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("AutoHeart Collection")
        self.geometry("1100x700")
        self.minsize(900, 600)

        # Theme Colors (Custom)
        self.colors = {
            "bg": "#1a1a1a",
            "sidebar": "#2b2b2b",
            "card": "#333333",
            "accent": "#00ff88",  # Neon Green
            "text": "#ffffff",
            "text_secondary": "#a0a0a0",
            "hover": "#3a3a3a"
        }
        
        # Configure Main Layout (Grid)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Current page
        self.current_page = "Dashboard"

        # Create UI Components
        self.create_sidebar()
        self.create_main_area()
        self.create_footer()

    def create_sidebar(self):
        """Creates the left sidebar with navigation."""
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0, fg_color=self.colors["sidebar"])
        self.sidebar_frame.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1) # Spacer

        # Logo
        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="AutoHeart\nCollection", 
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=self.colors["accent"]
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 30))

        # Menu Buttons
        self.menu_buttons = []
        menu_items = [
            ("Dashboard", "🏠"),
            ("All Bots", "🤖"),
            ("Settings", "⚙️"),
            ("Help", "❓")
        ]

        for i, (text, icon) in enumerate(menu_items):
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=f"  {icon}  {text}",
                anchor="w",
                fg_color="transparent",
                text_color=self.colors["text"],
                hover_color=self.colors["hover"],
                height=45,
                font=ctk.CTkFont(size=16),
                command=lambda t=text: self.on_menu_click(t)
            )
            btn.grid(row=i+1, column=0, sticky="ew", padx=10, pady=5)
            self.menu_buttons.append(btn)

    def create_main_area(self):
        """Creates the right dashboard area."""
        self.main_frame = ctk.CTkFrame(self, fg_color=self.colors["bg"], corner_radius=0)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        
        # Dashboard Header
        self.header_label = ctk.CTkLabel(
            self.main_frame, 
            text="Dashboard", 
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=self.colors["text"]
        )
        self.header_label.pack(pady=(40, 20), padx=40, anchor="w")

        # Grid Container for Bot Cards
        self.cards_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.cards_container.pack(fill="both", expand=True, padx=40, pady=20)
        
        # Configure Grid 2x2
        self.cards_container.grid_columnconfigure(0, weight=1)
        self.cards_container.grid_columnconfigure(1, weight=1)

        # Bot Data
        self.bots = [
            {
                "title": "Music Bot", 
                "icon": "🎵", 
                "status": "Ready", 
                "status_color": "#00ff88",
                "script": "music_bot_gui.py",
                "description": "เล่นเพลง MIDI อัตโนมัติ"
            },
            {
                "title": "Snowflake Bot", 
                "icon": "❄️", 
                "status": "Ready", 
                "status_color": "#00ff88",
                "script": "snowflake_bot_gui.py",
                "description": "จับหิมะอัตโนมัติ"
            },
            {
                "title": "Dual Click", 
                "icon": "🖱️", 
                "status": "Ready", 
                "status_color": "#00ff88",
                "script": "dual_click_bot_gui.py",
                "description": "คลิกสองจุดรวดเร็ว"
            },
            {
                "title": "Heartopia Painter", 
                "icon": "🎨", 
                "status": "Ready", 
                "status_color": "#00aaff",
                "script": "../heartopia_painter/heartopia_painter.py",
                "description": "วาดภาพในเกม Heartopia"
            }
        ]

        for i, bot in enumerate(self.bots):
            row = i // 2
            col = i % 2
            self.create_bot_card(self.cards_container, row, col, bot)

    def create_bot_card(self, parent, row, col, bot_data):
        """Creates a single bot card."""
        card = ctk.CTkFrame(parent, fg_color=self.colors["card"], corner_radius=15, border_width=1, border_color="#444")
        card.grid(row=row, column=col, sticky="nsew", padx=15, pady=15)
        
        # Grid layout within card
        card.grid_columnconfigure(1, weight=1)

        # Icon
        icon_label = ctk.CTkLabel(
            card, 
            text=bot_data["icon"], 
            font=ctk.CTkFont(size=40)
        )
        icon_label.grid(row=0, column=0, rowspan=2, padx=(20, 10), pady=20)

        # Title
        title_label = ctk.CTkLabel(
            card, 
            text=bot_data["title"], 
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.colors["text"]
        )
        title_label.grid(row=0, column=1, sticky="w", padx=10, pady=(25, 5))

        # Description (New)
        desc_label = ctk.CTkLabel(
            card, 
            text=bot_data["description"], 
            font=ctk.CTkFont(size=12),
            text_color=self.colors["text_secondary"]
        )
        desc_label.grid(row=1, column=1, sticky="w", padx=10, pady=(0, 5))

        # Status
        status_label = ctk.CTkLabel(
            card, 
            text=f"● {bot_data['status']}", 
            font=ctk.CTkFont(size=13),
            text_color=bot_data["status_color"]
        )
        status_label.grid(row=2, column=1, sticky="w", padx=10, pady=(0, 10))

        # Launch Button
        launch_btn = ctk.CTkButton(
            card,
            text="Launch",
            fg_color=self.colors["accent"],
            text_color="#000000",
            hover_color="#00cc6a",
            font=ctk.CTkFont(weight="bold"),
            height=35,
            corner_radius=20,
            command=lambda b=bot_data: self.launch_bot(b)
        )
        launch_btn.grid(row=3, column=0, columnspan=2, padx=20, pady=(10, 20), sticky="ew")

        # Hover Effect Binding
        for widget in [card, icon_label, title_label, desc_label, status_label]:
            widget.bind("<Enter>", lambda e, c=card: self.on_card_hover(c, True))
            widget.bind("<Leave>", lambda e, c=card: self.on_card_hover(c, False))

    def create_footer(self):
        """Creates the bottom status bar."""
        self.footer = ctk.CTkFrame(self, height=30, corner_radius=0, fg_color="#111111")
        self.footer.grid(row=1, column=1, sticky="ew")
        
        # Version
        version_lbl = ctk.CTkLabel(
            self.footer, 
            text="AutoHeart v2.0 - Modern Edition", 
            text_color="#666", 
            font=ctk.CTkFont(size=12)
        )
        version_lbl.pack(side="left", padx=20)

        # Status
        self.status_label = ctk.CTkLabel(
            self.footer,
            text="● Ready",
            text_color=self.colors["accent"],
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(side="left", padx=10)

        # Manual Link
        manual_btn = ctk.CTkButton(
            self.footer, 
            text="📖 User Manual", 
            fg_color="transparent", 
            text_color=self.colors["accent"],
            font=ctk.CTkFont(size=12),
            hover=False,
            width=120,
            command=self.open_manual
        )
        manual_btn.pack(side="right", padx=20)

        # Quick Start
        quickstart_btn = ctk.CTkButton(
            self.footer,
            text="🚀 Quick Start",
            fg_color="transparent",
            text_color=self.colors["text_secondary"],
            font=ctk.CTkFont(size=12),
            hover=False,
            width=100,
            command=self.open_quickstart
        )
        quickstart_btn.pack(side="right", padx=10)

    def on_menu_click(self, item):
        """Handle menu navigation."""
        print(f"Menu clicked: {item}")
        self.current_page = item
        self.header_label.configure(text=item)
        
        if item == "Help":
            self.show_help_page()
        elif item == "Settings":
            self.show_settings_page()
        elif item == "All Bots":
            self.show_all_bots_page()
        else:  # Dashboard
            # Refresh dashboard (could reload cards)
            pass

    def launch_bot(self, bot_data):
        """Launch selected bot."""
        try:
            # Get the script path
            script_path = Path(__file__).parent / bot_data["script"]
            
            if not script_path.exists():
                self.show_error(f"ไม่พบไฟล์\n{script_path}")
                return
            
            # Update status
            self.status_label.configure(text=f"● Launching {bot_data['title']}...")
            self.update()
            
            # Launch bot in separate process
            subprocess.Popen([sys.executable, str(script_path)])
            
            # Update status
            self.status_label.configure(text=f"● {bot_data['title']} launched!")
            self.after(3000, lambda: self.status_label.configure(text="● Ready"))
            
            print(f"✓ Launched {bot_data['title']}")
            
        except Exception as e:
            self.show_error(f"ไม่สามารถเปิด {bot_data['title']} ได้\n\nError: {str(e)}")
            self.status_label.configure(text="● Error")

    def on_card_hover(self, card_frame, is_hovering):
        """Handle card hover effects."""
        if is_hovering:
            card_frame.configure(fg_color=self.colors["hover"], border_color=self.colors["accent"])
        else:
            card_frame.configure(fg_color=self.colors["card"], border_color="#444")

    def open_manual(self):
        """Open user manual."""
        try:
            readme_path = Path(__file__).parent.parent / "README.md"
            if readme_path.exists():
                if sys.platform == "win32":
                    os.startfile(str(readme_path))
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", str(readme_path)])
                else:
                    subprocess.Popen(["xdg-open", str(readme_path)])
            else:
                self.show_info("กรุณาดูคู่มือที่\nREADME.md ในโฟลเดอร์โปรเจค")
        except Exception as e:
            print(f"Error opening manual: {e}")
            self.show_info("กรุณาเปิดไฟล์ README.md ด้วยตนเอง")

    def open_quickstart(self):
        """Open quick start guide."""
        try:
            quickstart_path = Path(__file__).parent.parent / "QUICKSTART.md"
            if quickstart_path.exists():
                if sys.platform == "win32":
                    os.startfile(str(quickstart_path))
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", str(quickstart_path)])
                else:
                    subprocess.Popen(["xdg-open", str(quickstart_path)])
            else:
                self.show_info("กรุณาดูคู่มือเริ่มด่วนที่\nQUICKSTART.md")
        except Exception as e:
            print(f"Error opening quickstart: {e}")

    def show_help_page(self):
        """Show help information."""
        self.show_info(
            "🎯 AutoHeart Collection\n\n"
            "📖 คู่มือการใช้งาน:\n"
            "- กด Launch เพื่อเปิด Bot\n"
            "- แต่ละ Bot จะเปิดในหน้าต่างแยก\n"
            "- สามารถเปิดได้พร้อมกัน\n\n"
            "📚 เอกสาร:\n"
            "- README.md - คู่มือหลัก\n"
            "- QUICKSTART.md - เริ่มด่วน\n"
            "- FILE_STRUCTURE.md - โครงสร้าง\n\n"
            "⌨️ Keyboard Shortcuts:\n"
            "- Ctrl+C - หยุดโปรแกรม\n"
            "- เลื่อนเมาส์มุมซ้ายบน - Emergency Stop"
        )

    def show_settings_page(self):
        """Show settings (placeholder)."""
        self.show_info(
            "⚙️ Settings\n\n"
            "ฟีเจอร์นี้กำลังพัฒนา\n\n"
            "สามารถแก้ไข config ได้ที่:\n"
            "- heartopia_painter/*.json\n"
            "- source code ของแต่ละ Bot"
        )

    def show_all_bots_page(self):
        """Show all bots info."""
        bot_info = "\n".join([
            f"{bot['icon']} {bot['title']}\n   {bot['description']}"
            for bot in self.bots
        ])
        
        self.show_info(
            f"🤖 All Bots\n\n{bot_info}\n\n"
            "💡 คุณสามารถเปิด Bot ได้พร้อมกัน"
        )

    def show_error(self, message):
        """Show error dialog."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Error")
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        label = ctk.CTkLabel(
            dialog, 
            text=f"❌ Error\n\n{message}",
            font=ctk.CTkFont(size=14)
        )
        label.pack(pady=30, padx=20)
        
        btn = ctk.CTkButton(
            dialog,
            text="OK",
            command=dialog.destroy,
            fg_color=self.colors["accent"],
            text_color="#000000"
        )
        btn.pack(pady=10)
        
        dialog.transient(self)
        dialog.grab_set()

    def show_info(self, message):
        """Show info dialog."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Information")
        dialog.geometry("500x400")
        dialog.resizable(False, False)
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        textbox = ctk.CTkTextbox(
            dialog,
            font=ctk.CTkFont(size=14),
            wrap="word"
        )
        textbox.pack(pady=20, padx=20, fill="both", expand=True)
        textbox.insert("1.0", message)
        textbox.configure(state="disabled")
        
        btn = ctk.CTkButton(
            dialog,
            text="OK",
            command=dialog.destroy,
            fg_color=self.colors["accent"],
            text_color="#000000"
        )
        btn.pack(pady=10)
        
        dialog.transient(self)
        dialog.grab_set()


def main():
    """Main entry point."""
    app = AutoHeartApp()
    app.mainloop()


if __name__ == "__main__":
    main()
