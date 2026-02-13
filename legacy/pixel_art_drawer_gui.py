import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import pyautogui
import threading
import time

# =========================================================================================
# GAME COLOR PALETTE
# =========================================================================================
# Define the game's color palette organized by category and order
# Format: "Category Name": [(R, G, B), (R, G, B), ...]
GAME_PALETTE = {
    "หมวดที่ 1 - สีพื้นฐาน": [
        (255, 255, 255),  # ลำดับที่ 1: ขาว
        (0, 0, 0),        # ลำดับที่ 2: ดำ
        (255, 0, 0),      # ลำดับที่ 3: แดง
        (0, 255, 0),      # ลำดับที่ 4: เขียว
        (0, 0, 255),      # ลำดับที่ 5: น้ำเงิน
        (255, 255, 0),    # ลำดับที่ 6: เหลือง
        (255, 0, 255),    # ลำดับที่ 7: ม่วง
        (0, 255, 255),    # ลำดับที่ 8: ฟ้า
    ],
    "หมวดที่ 2 - สีโทนอ่อน": [
        (255, 200, 200),  # ชมพูอ่อน
        (200, 255, 200),  # เขียวอ่อน
        (200, 200, 255),  # น้ำเงินอ่อน
        (255, 255, 200),  # เหลืองอ่อน
        (255, 200, 255),  # ม่วงอ่อน
        (200, 255, 255),  # ฟ้าอ่อน
    ],
    "หมวดที่ 3 - สีโทนเข้ม": [
        (128, 0, 0),      # แดงเข้ม
        (0, 128, 0),      # เขียวเข้ม
        (0, 0, 128),      # น้ำเงินเข้ม
        (128, 128, 0),    # เหลืองเข้ม
        (128, 0, 128),    # ม่วงเข้ม
        (0, 128, 128),    # ฟ้าเข้ม
    ],
    "หมวดที่ 4 - สีน้ำตาล": [
        (139, 69, 19),    # น้ำตาล
        (160, 82, 45),    # น้ำตาลอ่อน
        (210, 180, 140),  # แทน
        (244, 164, 96),   # ส้มอ่อน
    ],
    "หมวดที่ 5 - สีเทา": [
        (192, 192, 192),  # เทาอ่อน
        (128, 128, 128),  # เทากลาง
        (64, 64, 64),     # เทาเข้ม
    ],
    "หมวดที่ 6 - สีพิเศษ": [
        (255, 165, 0),    # ส้ม
        (255, 20, 147),   # ชมพูเข้ม
        (75, 0, 130),     # คราม
        (238, 130, 238),  # ม่วงอ่อน
    ],
}

def color_distance(c1, c2):
    """Calculate Euclidean distance between two RGB colors"""
    return ((c1[0] - c2[0]) ** 2 + (c1[1] - c2[1]) ** 2 + (c1[2] - c2[2]) ** 2) ** 0.5

def find_closest_color(target_color):
    """Find the closest color in the game palette"""
    min_distance = float('inf')
    closest_color = None
    closest_category = None
    closest_index = None
    
    for category_name, colors in GAME_PALETTE.items():
        for i, palette_color in enumerate(colors):
            dist = color_distance(target_color, palette_color)
            if dist < min_distance:
                min_distance = dist
                closest_color = palette_color
                closest_category = category_name
                closest_index = i + 1
    
    return closest_color, closest_category, closest_index

class PixelArtDrawerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Pixel Art Drawer - Game Automation")
        self.root.geometry("1200x800")
        
        # Variables
        self.image_path = None
        self.original_image = None
        self.resized_image = None
        self.color_steps = []
        self.is_drawing = False
        
        # Configuration variables
        self.start_x = tk.IntVar(value=375)
        self.start_y = tk.IntVar(value=263)
        self.end_x = tk.IntVar(value=1501)
        self.end_y = tk.IntVar(value=896)
        self.pixel_size = tk.IntVar(value=7)
        self.target_width = tk.IntVar(value=152)
        self.target_height = tk.IntVar(value=78)
        self.scale_factor = tk.DoubleVar(value=1.0)
        
        # Bind ESC key to stop
        self.root.bind('<Escape>', lambda e: self.stop_drawing())
        # Bind Ctrl+Q to quit
        self.root.bind('<Control-q>', lambda e: self.root.quit())
        # Bind Ctrl+S to stop (alternative)
        self.root.bind('<Control-s>', lambda e: self.stop_drawing())
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # ===== LEFT PANEL: Configuration =====
        config_frame = ttk.LabelFrame(main_frame, text="⚙️ การตั้งค่า", padding="10")
        config_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N), padx=5, pady=5)
        
        # Image selection
        ttk.Label(config_frame, text="เลือกรูปภาพ:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Button(config_frame, text="📁 เลือกไฟล์", command=self.select_image).grid(row=0, column=1, pady=5)
        
        # Start position
        ttk.Label(config_frame, text="📍 จุดเริ่มต้น (X):").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(config_frame, textvariable=self.start_x, width=15).grid(row=1, column=1, pady=5)
        
        ttk.Label(config_frame, text="📍 จุดเริ่มต้น (Y):").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(config_frame, textvariable=self.start_y, width=15).grid(row=2, column=1, pady=5)
        
        # End position
        ttk.Label(config_frame, text="🏁 จุดจบ (X):").grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Entry(config_frame, textvariable=self.end_x, width=15).grid(row=3, column=1, pady=5)
        
        ttk.Label(config_frame, text="🏁 จุดจบ (Y):").grid(row=4, column=0, sticky=tk.W, pady=5)
        ttk.Entry(config_frame, textvariable=self.end_y, width=15).grid(row=4, column=1, pady=5)
        
        # Pixel size
        ttk.Label(config_frame, text="📏 ขนาด Pixel (px):").grid(row=5, column=0, sticky=tk.W, pady=5)
        ttk.Entry(config_frame, textvariable=self.pixel_size, width=15).grid(row=5, column=1, pady=5)
        
        # Calculate button
        ttk.Button(config_frame, text="🧮 คำนวณอัตโนมัติ", command=self.auto_calculate).grid(row=5, column=2, padx=5, pady=5)
        
        # Target size
        ttk.Label(config_frame, text="🎯 ขนาดเป้าหมาย (กว้าง):").grid(row=6, column=0, sticky=tk.W, pady=5)
        ttk.Entry(config_frame, textvariable=self.target_width, width=15).grid(row=6, column=1, pady=5)
        
        ttk.Label(config_frame, text="🎯 ขนาดเป้าหมาย (สูง):").grid(row=7, column=0, sticky=tk.W, pady=5)
        ttk.Entry(config_frame, textvariable=self.target_height, width=15).grid(row=7, column=1, pady=5)
        
        # Scale factor controls
        ttk.Separator(config_frame, orient='horizontal').grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        ttk.Label(config_frame, text="📐 ขนาดภาพ (Scale):", font=("Segoe UI", 9, "bold")).grid(row=9, column=0, sticky=tk.W, pady=5)
        
        scale_frame = ttk.Frame(config_frame)
        scale_frame.grid(row=10, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Quick scale buttons
        ttk.Button(scale_frame, text="0.5x", command=lambda: self.set_scale(0.5), width=6).pack(side=tk.LEFT, padx=2)
        ttk.Button(scale_frame, text="0.75x", command=lambda: self.set_scale(0.75), width=6).pack(side=tk.LEFT, padx=2)
        ttk.Button(scale_frame, text="1.0x", command=lambda: self.set_scale(1.0), width=6).pack(side=tk.LEFT, padx=2)
        ttk.Button(scale_frame, text="1.5x", command=lambda: self.set_scale(1.5), width=6).pack(side=tk.LEFT, padx=2)
        ttk.Button(scale_frame, text="2.0x", command=lambda: self.set_scale(2.0), width=6).pack(side=tk.LEFT, padx=2)
        ttk.Button(scale_frame, text="3.0x", command=lambda: self.set_scale(3.0), width=6).pack(side=tk.LEFT, padx=2)
        
        # Scale value display and custom input
        scale_input_frame = ttk.Frame(config_frame)
        scale_input_frame.grid(row=11, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(scale_input_frame, text="ค่า Scale:").pack(side=tk.LEFT, padx=5)
        self.scale_entry = ttk.Entry(scale_input_frame, textvariable=self.scale_factor, width=10)
        self.scale_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(scale_input_frame, text="✓ ใช้ค่านี้", command=self.apply_custom_scale).pack(side=tk.LEFT, padx=5)
        
        # Scale info label
        self.scale_info_label = ttk.Label(config_frame, text="ขนาดปัจจุบัน: - (โหลดรูปก่อน)", foreground="blue", font=("Segoe UI", 8))
        self.scale_info_label.grid(row=12, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        # Canvas usage label
        self.canvas_usage_label = ttk.Label(config_frame, text="การใช้พื้นที่กระดาษ: - (โหลดรูปก่อน)", foreground="green", font=("Segoe UI", 8, "bold"))
        self.canvas_usage_label.grid(row=13, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        # Preview and auto-fit buttons
        preview_frame = ttk.Frame(config_frame)
        preview_frame.grid(row=14, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(preview_frame, text="👁️ แสดงกรอบแดง", command=self.show_preview_rectangle).pack(side=tk.LEFT, padx=2, fill=tk.X, expand=True)
        ttk.Button(preview_frame, text="📐 ขยายเต็มพื้นที่", command=self.auto_fit_to_canvas).pack(side=tk.LEFT, padx=2, fill=tk.X, expand=True)
        
        ttk.Separator(config_frame, orient='horizontal').grid(row=15, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Process button
        ttk.Button(config_frame, text="🎨 ประมวลผล", command=self.process_image, style="Accent.TButton").grid(row=16, column=0, columnspan=3, pady=10, sticky=(tk.W, tk.E))
        
        # Helper button
        ttk.Button(config_frame, text="📍 หาตำแหน่งเมาส์", command=self.show_mouse_position).grid(row=17, column=0, columnspan=3, pady=5, sticky=(tk.W, tk.E))
        
        # ===== RIGHT PANEL: Image Preview =====
        preview_frame = ttk.LabelFrame(main_frame, text="🖼️ ตัวอย่างรูปภาพ", padding="10")
        preview_frame.grid(row=0, column=1, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Image containers
        image_container = ttk.Frame(preview_frame)
        image_container.pack(fill=tk.BOTH, expand=True)
        
        # Original image
        original_frame = ttk.LabelFrame(image_container, text="รูปต้นฉบับ")
        original_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.original_label = ttk.Label(original_frame, text="ยังไม่ได้เลือกรูป", anchor=tk.CENTER)
        self.original_label.pack(fill=tk.BOTH, expand=True)
        
        # Resized image
        resized_frame = ttk.LabelFrame(image_container, text="รูปหลังย่อขนาด (Pixel Art)")
        resized_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        self.resized_label = ttk.Label(resized_frame, text="รอการประมวลผล", anchor=tk.CENTER)
        self.resized_label.pack(fill=tk.BOTH, expand=True)
        
        # ===== BOTTOM PANEL: Drawing Steps =====
        steps_frame = ttk.LabelFrame(main_frame, text="🎯 ขั้นตอนการวาด", padding="10")
        steps_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Scrollable list with canvas for custom widgets
        list_container = ttk.Frame(steps_frame)
        list_container.pack(fill=tk.BOTH, expand=True)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(list_container, height=300)
        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        self.steps_inner_frame = ttk.Frame(canvas)
        
        self.steps_inner_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.steps_inner_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.canvas = canvas
        
        # Control buttons
        button_frame = ttk.Frame(steps_frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        self.draw_button = ttk.Button(button_frame, text="🖌️ เริ่มวาดอัตโนมัติทั้งหมด", command=self.start_drawing_all)
        self.draw_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="🛑 หยุดทันที (ESC)", command=self.stop_drawing, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        # Keyboard shortcuts info
        ttk.Label(button_frame, text="⌨️ คีย์ลัด: ESC=หยุด | Ctrl+Q=ออก", foreground="blue", font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=10)
        
        self.status_label = ttk.Label(button_frame, text="พร้อมใช้งาน", foreground="green")
        self.status_label.pack(side=tk.LEFT, padx=20)
    
    def select_image(self):
        """Open file dialog to select an image"""
        file_path = filedialog.askopenfilename(
            title="เลือกรูปภาพ",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.gif"), ("All files", "*.*")]
        )
        if file_path:
            self.image_path = file_path
            self.load_image()
    
    def load_image(self):
        """Load and display the original image"""
        try:
            self.original_image = Image.open(self.image_path)
            self.display_image(self.original_image, self.original_label, max_size=(300, 300))
            self.update_scale_info()
            messagebox.showinfo("สำเร็จ", f"โหลดรูปภาพสำเร็จ\nขนาดต้นฉบับ: {self.original_image.size[0]} x {self.original_image.size[1]} px")
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"ไม่สามารถโหลดรูปภาพได้: {str(e)}")
    
    def display_image(self, image, label, max_size=(300, 300)):
        """Display image in a label with size constraint"""
        img_copy = image.copy()
        img_copy.thumbnail(max_size, Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(img_copy)
        label.config(image=photo, text="")
        label.image = photo  # Keep a reference
    
    def set_scale(self, scale):
        """Set scale factor and update UI"""
        self.scale_factor.set(scale)
        self.apply_custom_scale()
    
    def apply_custom_scale(self):
        """Apply custom scale factor"""
        if not self.original_image:
            messagebox.showwarning("คำเตือน", "กรุณาเลือกรูปภาพก่อน")
            return
        
        try:
            scale = self.scale_factor.get()
            if scale <= 0:
                messagebox.showwarning("คำเตือน", "ค่า Scale ต้องมากกว่า 0")
                return
            
            # Calculate new target size based on scale
            orig_width, orig_height = self.original_image.size
            new_width = max(1, int(orig_width * scale))
            new_height = max(1, int(orig_height * scale))
            
            self.target_width.set(new_width)
            self.target_height.set(new_height)
            
            self.update_scale_info()
            
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"ไม่สามารถใช้ค่า Scale ได้: {str(e)}")
    
    def update_scale_info(self):
        """Update scale information display"""
        if not self.original_image:
            self.scale_info_label.config(text="ขนาดปัจจุบัน: - (โหลดรูปก่อน)")
            self.canvas_usage_label.config(text="การใช้พื้นที่กระดาษ: - (โหลดรูปก่อน)")
            return
        
        orig_width, orig_height = self.original_image.size
        target_width = self.target_width.get()
        target_height = self.target_height.get()
        current_scale = self.scale_factor.get()
        
        info_text = f"ขนาดต้นฉบับ: {orig_width}x{orig_height} → Scale {current_scale}x → ขนาดเป้าหมาย: {target_width}x{target_height}"
        self.scale_info_label.config(text=info_text)
        
        # Calculate canvas usage
        canvas_width = self.end_x.get() - self.start_x.get()
        canvas_height = self.end_y.get() - self.start_y.get()
        
        draw_width = target_width * self.pixel_size.get()
        draw_height = target_height * self.pixel_size.get()
        
        usage_percent_x = (draw_width / canvas_width * 100) if canvas_width > 0 else 0
        usage_percent_y = (draw_height / canvas_height * 100) if canvas_height > 0 else 0
        
        # Determine color based on usage
        color = "red" if usage_percent_x > 100 or usage_percent_y > 100 else "orange" if usage_percent_x > 90 or usage_percent_y > 90 else "green"
        
        usage_text = f"การใช้พื้นที่: {draw_width}x{draw_height}px / {canvas_width}x{canvas_height}px ({usage_percent_x:.1f}% x {usage_percent_y:.1f}%)"
        self.canvas_usage_label.config(text=usage_text, foreground=color)
    
    def process_image(self):
        """Process the image: resize, map colors, create steps"""
        if not self.original_image:
            messagebox.showwarning("คำเตือน", "กรุณาเลือกรูปภาพก่อน")
            return
        
        try:
            # Resize image
            target_size = (self.target_width.get(), self.target_height.get())
            self.resized_image = self.original_image.resize(target_size, Image.Resampling.LANCZOS)
            self.resized_image = self.resized_image.convert('RGB')
            
            # Display resized image (zoomed for visibility) with red border
            from PIL import ImageDraw
            display_image = self.resized_image.resize((target_size[0] * 5, target_size[1] * 5), Image.Resampling.NEAREST)
            
            # Draw red border to show actual drawing area
            draw = ImageDraw.Draw(display_image)
            border_width = 3
            width, height = display_image.size
            
            # Draw red rectangle border
            for i in range(border_width):
                draw.rectangle(
                    [i, i, width - 1 - i, height - 1 - i],
                    outline='red',
                    width=1
                )
            
            # Add corner markers for better visibility
            marker_size = 15
            marker_thickness = 3
            
            # Top-left corner
            draw.line([(0, 0), (marker_size, 0)], fill='red', width=marker_thickness)
            draw.line([(0, 0), (0, marker_size)], fill='red', width=marker_thickness)
            
            # Top-right corner
            draw.line([(width - marker_size, 0), (width, 0)], fill='red', width=marker_thickness)
            draw.line([(width - 1, 0), (width - 1, marker_size)], fill='red', width=marker_thickness)
            
            # Bottom-left corner
            draw.line([(0, height - 1), (marker_size, height - 1)], fill='red', width=marker_thickness)
            draw.line([(0, height - marker_size), (0, height)], fill='red', width=marker_thickness)
            
            # Bottom-right corner
            draw.line([(width - marker_size, height - 1), (width, height - 1)], fill='red', width=marker_thickness)
            draw.line([(width - 1, height - marker_size), (width - 1, height)], fill='red', width=marker_thickness)
            
            self.display_image(display_image, self.resized_label, max_size=(400, 400))
            
            # Process colors
            self.map_colors()
            
            messagebox.showinfo("สำเร็จ", f"ประมวลผลเสร็จสิ้น!\nพบ {len(self.color_steps)} สีที่ต้องวาด\n\nกรอบสีแดงแสดงพื้นที่ที่จะวาดจริง")
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"เกิดข้อผิดพลาดในการประมวลผล: {str(e)}")
    
    def map_colors(self):
        """Map image colors to game palette and create drawing steps"""
        if not self.resized_image:
            return
        
        width, height = self.resized_image.size
        color_map = {}
        
        # Group pixels by color
        for y in range(height):
            for x in range(width):
                pixel_color = self.resized_image.getpixel((x, y))
                
                # Find closest game color
                game_color, category, index = find_closest_color(pixel_color)
                
                if game_color not in color_map:
                    color_map[game_color] = {
                        'coords': [],
                        'category': category,
                        'index': index,
                        'original_color': pixel_color
                    }
                
                # Calculate screen position
                screen_x = self.start_x.get() + (x * self.pixel_size.get())
                screen_y = self.start_y.get() + (y * self.pixel_size.get())
                color_map[game_color]['coords'].append((screen_x, screen_y))
        
        # Create ordered steps
        self.color_steps = []
        for game_color, data in color_map.items():
            self.color_steps.append({
                'color': game_color,
                'category': data['category'],
                'index': data['index'],
                'coords': data['coords'],
                'completed': False
            })
        
        # Update UI
        self.update_steps_list()
    
    def update_steps_list(self):
        """Update the steps list with individual draw buttons"""
        # Clear existing widgets
        for widget in self.steps_inner_frame.winfo_children():
            widget.destroy()
        
        # Create a row for each color step
        for i, step in enumerate(self.color_steps, 1):
            r, g, b = step['color']
            
            # Create frame for this step
            step_frame = ttk.Frame(self.steps_inner_frame, relief=tk.RIDGE, borderwidth=1)
            step_frame.pack(fill=tk.X, padx=5, pady=2)
            
            # Color preview
            color_canvas = tk.Canvas(step_frame, width=30, height=30, bg=f'#{r:02x}{g:02x}{b:02x}', highlightthickness=1)
            color_canvas.pack(side=tk.LEFT, padx=5, pady=5)
            
            # Info label
            status = "✓" if step['completed'] else ""
            info_text = f"{status} ขั้นที่ {i}: [{step['category']} ลำดับที่ {step['index']}] RGB({r},{g},{b}) - {len(step['coords'])} จุด"
            info_label = ttk.Label(step_frame, text=info_text, font=("Segoe UI", 9))
            info_label.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
            
            # Draw button for this specific color
            if step['completed']:
                btn = ttk.Button(step_frame, text="✓ เสร็จแล้ว", state=tk.DISABLED)
            else:
                btn = ttk.Button(
                    step_frame,
                    text="▶ เริ่ม",
                    command=lambda idx=i-1: self.draw_single_step(idx),
                    width=10
                )
            btn.pack(side=tk.RIGHT, padx=5, pady=2)
    
    def auto_calculate(self):
        """Auto calculate pixel size from start and end positions"""
        try:
            width = self.target_width.get()
            height = self.target_height.get()
            
            if width <= 0 or height <= 0:
                messagebox.showwarning("คำเตือน", "กรุณากรอกขนาดเป้าหมาย (กว้าง × สูง) ก่อน")
                return
            
            # Calculate pixel size from the grid
            x_distance = self.end_x.get() - self.start_x.get()
            y_distance = self.end_y.get() - self.start_y.get()
            
            pixel_size_x = x_distance / (width - 1) if width > 1 else x_distance
            pixel_size_y = y_distance / (height - 1) if height > 1 else y_distance
            
            # Use the average or smaller value
            pixel_size = round((pixel_size_x + pixel_size_y) / 2, 2)
            
            self.pixel_size.set(int(pixel_size))
            
            messagebox.showinfo(
                "สำเร็จ",
                f"คำนวณเสร็จสิ้น!\n\n"
                f"พื้นที่: {x_distance} × {y_distance} px\n"
                f"ขนาด Pixel X: {pixel_size_x:.2f} px\n"
                f"ขนาด Pixel Y: {pixel_size_y:.2f} px\n"
                f"ค่าเฉลี่ย: {pixel_size:.2f} px\n\n"
                f"ตั้งค่า Pixel Size = {int(pixel_size)} px"
            )
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"ไม่สามารถคำนวณได้: {str(e)}")
    
    def show_mouse_position(self):
        """Show current mouse position helper"""
        def show_position():
            for i in range(5, 0, -1):
                self.status_label.config(text=f"จะแสดงตำแหน่งเมาส์ในอีก {i} วินาที...", foreground="orange")
                time.sleep(1)
            
            x, y = pyautogui.position()
            self.status_label.config(text="พร้อมใช้งาน", foreground="green")
            messagebox.showinfo("ตำแหน่งเมาส์", f"ตำแหน่งปัจจุบัน:\nX = {x}\nY = {y}")
        
        threading.Thread(target=show_position, daemon=True).start()
    
    def show_preview_rectangle(self):
        """Show red preview rectangle on screen"""
        if not self.original_image:
            messagebox.showwarning("คำเตือน", "กรุณาโหลดรูปภาพก่อน")
            return
        
        target_width = self.target_width.get()
        target_height = self.target_height.get()
        pixel_size = self.pixel_size.get()
        start_x = self.start_x.get()
        start_y = self.start_y.get()
        
        # Calculate drawing dimensions
        draw_width = target_width * pixel_size
        draw_height = target_height * pixel_size
        
        # Calculate canvas dimensions
        canvas_width = self.end_x.get() - start_x
        canvas_height = self.end_y.get() - start_y
        
        def show_rectangle():
            # Create transparent overlay
            preview_root = tk.Toplevel()
            preview_root.attributes('-alpha', 0.3)
            preview_root.attributes('-topmost', True)
            preview_root.overrideredirect(True)
            
            preview_root.geometry(f"{draw_width}x{draw_height}+{start_x}+{start_y}")
            preview_root.configure(bg='red')
            
            label = tk.Label(preview_root,
                           text=f"Preview: {target_width}x{target_height} pixels\n{draw_width}x{draw_height}px บนจอ\nScale: {self.scale_factor.get()}x",
                           bg='red', fg='white', font=('Arial', 12, 'bold'))
            label.pack(expand=True)
            
            # Auto close after 3 seconds
            preview_root.after(3000, preview_root.destroy)
        
        threading.Thread(target=show_rectangle, daemon=True).start()
        
        messagebox.showinfo(
            "กรอบแดง Preview",
            f"แสดงกรอบสีแดงแล้ว! (3 วินาที)\n\n"
            f"ขนาดภาพ: {target_width}x{target_height} pixels\n"
            f"ขนาดบนจอ: {draw_width}x{draw_height}px\n"
            f"พื้นที่กระดาษ: {canvas_width}x{canvas_height}px\n"
            f"การใช้พื้นที่: {draw_width/canvas_width*100:.1f}% x {draw_height/canvas_height*100:.1f}%"
        )
    
    def auto_fit_to_canvas(self):
        """Automatically calculate scale to fit canvas area"""
        if not self.original_image:
            messagebox.showwarning("คำเตือน", "กรุณาโหลดรูปภาพก่อน")
            return
        
        try:
            # Get canvas dimensions
            canvas_width = self.end_x.get() - self.start_x.get()
            canvas_height = self.end_y.get() - self.start_y.get()
            pixel_size = self.pixel_size.get()
            
            if pixel_size <= 0:
                messagebox.showwarning("คำเตือน", "กรุณากรอกขนาด Pixel ก่อน")
                return
            
            # Calculate max pixels that can fit
            max_pixels_x = canvas_width // pixel_size
            max_pixels_y = canvas_height // pixel_size
            
            # Get original image size
            orig_width, orig_height = self.original_image.size
            
            # Calculate scale factors for both dimensions
            scale_x = max_pixels_x / orig_width
            scale_y = max_pixels_y / orig_height
            
            # Use the smaller scale to ensure it fits
            optimal_scale = min(scale_x, scale_y) * 0.95  # 95% to leave some margin
            
            # Round to 2 decimal places
            optimal_scale = round(optimal_scale, 2)
            
            # Apply the scale
            self.scale_factor.set(optimal_scale)
            self.apply_custom_scale()
            
            messagebox.showinfo(
                "ขยายเต็มพื้นที่สำเร็จ",
                f"คำนวณ Scale อัตโนมัติแล้ว!\n\n"
                f"Scale ที่เหมาะสม: {optimal_scale}x\n"
                f"ขนาดเดิม: {orig_width}x{orig_height}\n"
                f"ขนาดใหม่: {self.target_width.get()}x{self.target_height.get()}\n\n"
                f"จะใช้พื้นที่กระดาษประมาณ 95%\n"
                f"กดปุ่ม 'แสดงกรอบแดง' เพื่อดูตัวอย่าง"
            )
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"ไม่สามารถคำนวณได้: {str(e)}")
    
    def draw_single_step(self, step_index):
        """Draw a single color step manually"""
        if step_index >= len(self.color_steps):
            return
        
        step = self.color_steps[step_index]
        r, g, b = step['color']
        
        result = messagebox.askyesno(
            "ยืนยันการวาด",
            f"กรุณาเปลี่ยนสีในเกมเป็น:\n\n"
            f"RGB: ({r}, {g}, {b})\n"
            f"{step['category']} ลำดับที่ {step['index']}\n\n"
            f"จำนวนจุดที่จะวาด: {len(step['coords'])} จุด\n\n"
            f"คุณพร้อมแล้วหรือไม่?"
        )
        
        if result:
            self.is_drawing = True
            self.draw_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            threading.Thread(target=self.draw_step_thread, args=(step_index,), daemon=True).start()
    
    def draw_step_thread(self, step_index):
        """Thread to draw a single step"""
        try:
            step = self.color_steps[step_index]
            r, g, b = step['color']
            
            # Countdown - ให้เวลาวางเมาส์
            for i in range(5, 0, -1):
                if not self.is_drawing:
                    return
                self.status_label.config(text=f"🕐 เตรียมตัว... เริ่มในอีก {i} วินาที (วางเมาส์ให้พร้อม)", foreground="orange")
                time.sleep(1)
            
            self.status_label.config(
                text=f"กำลังวาดสี RGB({r},{g},{b})...",
                foreground="blue"
            )
            
            # Draw all pixels of this color
            for coord in step['coords']:
                if not self.is_drawing:
                    break
                x, y = coord
                # Move to position first
                pyautogui.moveTo(x, y, duration=0.01)
                time.sleep(0.01)
                # Press and release mouse button explicitly
                pyautogui.mouseDown(button='left')
                time.sleep(0.01)
                pyautogui.mouseUp(button='left')
                time.sleep(0.01)
            
            # Mark as completed
            step['completed'] = True
            self.update_steps_list()
            
            self.status_label.config(text="วาดสีนี้เสร็จแล้ว!", foreground="green")
            
        except pyautogui.FailSafeException:
            messagebox.showwarning("หยุดฉุกเฉิน", "ตรวจพบการเลื่อนเมาส์ไปมุมจอ - หยุดการทำงาน")
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"เกิดข้อผิดพลาด: {str(e)}")
        finally:
            self.is_drawing = False
            self.draw_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
    
    def start_drawing_all(self):
        """Start the automated drawing process"""
        if not self.color_steps:
            messagebox.showwarning("คำเตือน", "กรุณาประมวลผลรูปภาพก่อน")
            return
        
        if messagebox.askyesno("ยืนยัน", "คุณต้องการเริ่มวาดอัตโนมัติหรือไม่?\n\n⚠️ คุณมีเวลา 5 วินาทีในการเตรียมตัว"):
            self.is_drawing = True
            self.draw_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            threading.Thread(target=self.drawing_thread, daemon=True).start()
    
    def drawing_thread(self):
        """Thread for automated drawing"""
        try:
            # Countdown - ให้เวลาวางเมาส์และเตรียมพร้อม
            for i in range(10, 0, -1):
                if not self.is_drawing:
                    return
                self.status_label.config(text=f"🕐 เตรียมตัว... เริ่มในอีก {i} วินาที (วางเมาส์ให้พร้อม)", foreground="orange")
                time.sleep(1)
            
            # Process each color
            for step_index, step in enumerate(self.color_steps):
                if not self.is_drawing:
                    break
                
                r, g, b = step['color']
                self.status_label.config(
                    text=f"กำลังวาดสี RGB({r},{g},{b}) - {step['category']} ลำดับที่ {step['index']}",
                    foreground="blue"
                )
                
                # Draw all pixels of this color
                for coord in step['coords']:
                    if not self.is_drawing:
                        break
                    x, y = coord
                    # Move to position first
                    pyautogui.moveTo(x, y, duration=0.01)
                    time.sleep(0.01)
                    # Press and release mouse button explicitly
                    pyautogui.mouseDown(button='left')
                    time.sleep(0.01)
                    pyautogui.mouseUp(button='left')
                    time.sleep(0.01)
                
                # Mark as completed
                step['completed'] = True
                self.update_steps_list()
                
                time.sleep(0.1)
            
            self.status_label.config(text="วาดเสร็จสิ้น!", foreground="green")
            messagebox.showinfo("สำเร็จ", "วาดรูปเสร็จสมบูรณ์!")
            
        except pyautogui.FailSafeException:
            messagebox.showwarning("หยุดฉุกเฉิน", "ตรวจพบการเลื่อนเมาส์ไปมุมจอ - หยุดการทำงาน")
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"เกิดข้อผิดพลาด: {str(e)}")
        finally:
            self.is_drawing = False
            self.draw_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
    
    def stop_drawing(self):
        """Stop the drawing process"""
        self.is_drawing = False
        self.status_label.config(text="หยุดแล้ว", foreground="red")

def main():
    # Enable failsafe
    pyautogui.FAILSAFE = True
    
    root = tk.Tk()
    app = PixelArtDrawerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
