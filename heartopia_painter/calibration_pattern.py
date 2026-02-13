"""
Auto-Calibration ด้วย Pattern Detection
วาดลายจุดสีบนแคนวาส แล้วใช้ computer vision หาตำแหน่งที่แม่นยำ
"""

import pyautogui
import pydirectinput
import time
import cv2
import numpy as np
from PIL import Image
import config
from utils import load_json, save_json, robust_click

def draw_calibration_pattern(log_callback, app_instance):
    """วาดลาย calibration pattern บนแคนวาส"""
    cfg = load_json(config.CURRENT_CONFIG_FILE)
    if not cfg:
        log_callback("Error: Load config first!")
        return False
    
    log_callback("=" * 50)
    log_callback("🎨 DRAWING CALIBRATION PATTERN")
    log_callback("=" * 50)
    
    # ดึง canvas bounds
    tl = cfg['canvas_tl']
    br = cfg['canvas_br']
    cw = br[0] - tl[0]
    ch = br[1] - tl[1]
    
    log_callback(f"Canvas Bounds: {cw}x{ch} px")
    
    # กำหนดระยะห่างระหว่างจุด (เป็น screen pixels)
    PIXEL_SPACING = 15  # ระยะห่างระหว่างจุด pattern แต่ละจุด
    
    # คำนวณจำนวนจุดที่วาดได้
    w_count = (cw // PIXEL_SPACING) + 1
    h_count = (ch // PIXEL_SPACING) + 1
    
    # คำนวณระยะห่างจริง (เพื่อให้กระจายสม่ำเสมอ)
    step_x = cw / (w_count - 1) if w_count > 1 else cw
    step_y = ch / (h_count - 1) if h_count > 1 else ch
    
    log_callback(f"📐 Pattern Grid: {w_count}x{h_count} dots")
    log_callback(f"Spacing: {PIXEL_SPACING}px → Step: X={step_x:.1f}, Y={step_y:.1f}")
    log_callback("")
    log_callback("เตรียมพาเลทสี...")
    
    # เปิดพาเลท
    robust_click(*cfg['open_btn'])
    time.sleep(1)
    
    # หาสี: ฟ้า, ดำ, ขาว (ต้องมีในพาเลท)
    palette_index = load_json(config.PALETTE_FILE)
    if not palette_index:
        log_callback("Error: Scan colors first!")
        return False
    
    # หาสีที่ใกล้เคียง
    def find_closest_color(target_rgb):
        best_dist = float('inf')
        best_match = None
        for p_data in palette_index:
            for c_data in p_data['colors']:
                c_rgb = c_data['rgb']
                dist = sum((c_rgb[i] - target_rgb[i])**2 for i in range(3))
                if dist < best_dist:
                    best_dist = dist
                    best_match = (p_data['page'], c_data['loc'])
        return best_match
    
    # หาสี: ฟ้า, ดำ, ขาว
    cyan_color = find_closest_color((0, 255, 255))  # ฟ้า
    black_color = find_closest_color((0, 0, 0))
    white_color = find_closest_color((255, 255, 255))
    
    if not all([cyan_color, black_color, white_color]):
        log_callback("Error: Cannot find required colors!")
        return False
    
    log_callback("✓ Found: Cyan, Black, White")
    log_callback("")
    
    # ฟังก์ชันเลือกสี
    sx, sy = cfg['swipe_start']
    ex, ey = cfg['swipe_end']
    
    def select_color(page, loc):
        # เลื่อนไปหน้าที่ต้องการ
        for _ in range(10):  # Reset
            pydirectinput.moveTo(int(sx), int(sy))
            time.sleep(0.01)
        for _ in range(page):
            pydirectinput.moveTo(int(sx), int(sy))
            pydirectinput.mouseDown()
            pydirectinput.moveTo(int(ex), int(ey), duration=0.1)
            pydirectinput.mouseUp()
            time.sleep(0.2)
        # คลิกเลือกสี
        robust_click(loc[0], loc[1])
        time.sleep(0.1)
    
    # วาดลาย Pattern
    log_callback("กำลังวาดลาย Calibration Pattern...")
    log_callback("1. วาดมุม 4 จุด (สีฟ้า)")
    
    # 1. วาด 4 มุมสีฟ้า
    select_color(*cyan_color)
    corners = [
        (0, 0),                    # บนซ้าย
        (w_count-1, 0),            # บนขวา
        (0, h_count-1),            # ล่างซ้าย
        (w_count-1, h_count-1)     # ล่างขวา
    ]
    
    for gx, gy in corners:
        px = int(tl[0] + (gx * step_x))
        py = int(tl[1] + (gy * step_y))
        robust_click(px, py)
        time.sleep(0.02)
    
    log_callback("✓ วาดมุมเสร็จ")
    log_callback("2. วาดขอบ (ดำสลับขาว)")
    
    # 2. วาดขอบ - สลับดำขาว
    edge_points = []
    
    # ขอบบน
    for gx in range(1, w_count-1):
        edge_points.append((gx, 0, gx % 2 == 0))
    
    # ขอบล่าง
    for gx in range(1, w_count-1):
        edge_points.append((gx, h_count-1, gx % 2 == 0))
    
    # ขอบซ้าย
    for gy in range(1, h_count-1):
        edge_points.append((0, gy, gy % 2 == 0))
    
    # ขอบขวา
    for gy in range(1, h_count-1):
        edge_points.append((w_count-1, gy, gy % 2 == 0))
    
    # วาดจุดดำ
    select_color(*black_color)
    black_points = [(gx, gy) for gx, gy, is_black in edge_points if is_black]
    for gx, gy in black_points:
        px = int(tl[0] + (gx * step_x))
        py = int(tl[1] + (gy * step_y))
        robust_click(px, py)
        if config.c_stop_event.is_set():
            return False
    
    log_callback(f"✓ วาดจุดดำ {len(black_points)} จุด")
    
    # วาดจุดขาว
    select_color(*white_color)
    white_points = [(gx, gy) for gx, gy, is_black in edge_points if not is_black]
    for gx, gy in white_points:
        px = int(tl[0] + (gx * step_x))
        py = int(tl[1] + (gy * step_y))
        robust_click(px, py)
        if config.c_stop_event.is_set():
            return False
    
    log_callback(f"✓ วาดจุดขาว {len(white_points)} จุด")
    log_callback("")
    log_callback("=" * 50)
    log_callback("✅ PATTERN COMPLETE!")
    log_callback("=" * 50)
    log_callback("พร้อมสำหรับจับภาพและวิเคราะห์")
    
    return True


def capture_and_analyze_pattern(log_callback, app_instance):
    """ถ่ายภาพและวิเคราะห์ pattern เพื่อหา canvas bounds ที่แม่นยำ"""
    cfg = load_json(config.CURRENT_CONFIG_FILE)
    if not cfg:
        log_callback("Error: Load config first!")
        return False
    
    log_callback("=" * 50)
    log_callback("📷 CAPTURING & ANALYZING PATTERN")
    log_callback("=" * 50)
    
    # ย้ายเมาส์ออกจากแคนวาส
    pydirectinput.moveTo(10, 10)
    time.sleep(0.5)
    
    # ถ่ายภาพแคนวาส (ขยายขอบเขตออกไปหน่อย)
    tl = cfg['canvas_tl']
    br = cfg['canvas_br']
    margin = 50
    
    capture_region = (
        max(0, tl[0] - margin),
        max(0, tl[1] - margin),
        (br[0] - tl[0]) + (margin * 2),
        (br[1] - tl[1]) + (margin * 2)
    )
    
    log_callback("กำลังถ่ายภาพหน้าจอ...")
    screenshot = pyautogui.screenshot(region=capture_region)
    
    # แปลงเป็น OpenCV format
    img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    img_hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
    
    log_callback("✓ ถ่ายภาพเสร็จ")
    log_callback("กำลังหาจุดแดง (มุม)...")
    
    # หาจุดสีแดง (มุม 4 จุด)
    # แดง: Hue 0-10 หรือ 170-180
    lower_red1 = np.array([0, 100, 100])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 100, 100])
    upper_red2 = np.array([180, 255, 255])
    
    mask_red1 = cv2.inRange(img_hsv, lower_red1, upper_red1)
    mask_red2 = cv2.inRange(img_hsv, lower_red2, upper_red2)
    mask_red = cv2.bitwise_or(mask_red1, mask_red2)
    
    # หาจุดศูนย์กลางของจุดแดง
    contours, _ = cv2.findContours(mask_red, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    red_points = []
    for cnt in contours:
        M = cv2.moments(cnt)
        if M['m00'] > 0:
            cx = int(M['m10'] / M['m00'])
            cy = int(M['m01'] / M['m00'])
            red_points.append((cx, cy))
    
    if len(red_points) != 4:
        log_callback(f"❌ Error: พบจุดแดง {len(red_points)} จุด (ต้องการ 4 จุด)")
        log_callback("วาด pattern ใหม่อีกครั้ง หรือตรวจสอบว่า:")
        log_callback("  - แสงในเกมเหมาะสม")
        log_callback("  - สีแดงชัดเจน")
        return False
    
    log_callback(f"✓ พบจุดแดง 4 จุด")
    
    # เรียงจุดแดงเป็น: TL, TR, BL, BR
    red_points.sort(key=lambda p: (p[1], p[0]))  # เรียงตาม Y แล้ว X
    
    if len(red_points) == 4:
        top_two = sorted(red_points[:2], key=lambda p: p[0])
        bottom_two = sorted(red_points[2:], key=lambda p: p[0])
        corners = {
            'TL': top_two[0],
            'TR': top_two[1],
            'BL': bottom_two[0],
            'BR': bottom_two[1]
        }
    else:
        log_callback("❌ Error: ไม่สามารถระบุตำแหน่งมุมได้")
        return False
    
    log_callback(f"  TL (บนซ้าย): {corners['TL']}")
    log_callback(f"  TR (บนขวา): {corners['TR']}")
    log_callback(f"  BL (ล่างซ้าย): {corners['BL']}")
    log_callback(f"  BR (ล่างขวา): {corners['BR']}")
    log_callback("")
    
    # คำนวณ canvas bounds ที่แม่นยำ
    # เนื่องจากจุดแดงอยู่ที่มุม pixel grid พอดี
    # เราต้องหา pixel center ของแต่ละจุด
    
    # แปลงกลับเป็นพิกัดหน้าจอ (เพิ่ม offset)
    screen_corners = {
        key: (
            capture_region[0] + val[0],
            capture_region[1] + val[1]
        )
        for key, val in corners.items()
    }
    
    # คำนวณ canvas bounds
    # TL = มุมบนซ้าย, BR = มุมล่างขวา
    new_tl = screen_corners['TL']
    new_br = screen_corners['BR']
    
    # คำนวณขนาด
    canvas_width_pixels = new_br[0] - new_tl[0]
    canvas_height_pixels = new_br[1] - new_tl[1]
    
    expected_width = app_instance.canvas_width - 1  # grid count
    expected_height = app_instance.canvas_height - 1
    
    actual_step_x = canvas_width_pixels / expected_width
    actual_step_y = canvas_height_pixels / expected_height
    
    log_callback("📊 การวิเคราะห์:")
    log_callback(f"  Canvas pixels: {canvas_width_pixels} x {canvas_height_pixels}")
    log_callback(f"  Grid count: {app_instance.canvas_width} x {app_instance.canvas_height}")
    log_callback(f"  Step size: X={actual_step_x:.3f}px, Y={actual_step_y:.3f}px")
    log_callback("")
    
    # อัพเดท config
    cfg['canvas_tl'] = [int(new_tl[0]), int(new_tl[1])]
    cfg['canvas_br'] = [int(new_br[0]), int(new_br[1])]
    
    save_json(cfg, config.CURRENT_CONFIG_FILE)
    
    log_callback("=" * 50)
    log_callback("✅ AUTO-CALIBRATION SUCCESS!")
    log_callback("=" * 50)
    log_callback(f"New Canvas TL: {cfg['canvas_tl']}")
    log_callback(f"New Canvas BR: {cfg['canvas_br']}")
    log_callback("")
    log_callback("กรุณาทดสอบด้วย 'Test Alignment' หรือ 'View Bounds'")
    
    return True
