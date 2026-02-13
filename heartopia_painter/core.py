import threading
import random
import keyboard
import time
import os
import math
import colorsys
import pyautogui
import pydirectinput
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from functools import lru_cache

import config
from utils import load_json, save_json, colors_match, robust_click, human_drag, paint_drag_step, check_pause, drag_segment

def start_watchdog():
    def check():
        while not config.c_stop_event.is_set():
            if keyboard.is_pressed('f8'):
                config.global_state["paused"] = not config.global_state["paused"]
                time.sleep(0.5)
            if keyboard.is_pressed('esc'):
                config.c_stop_event.set()
            time.sleep(0.05)
    threading.Thread(target=check, daemon=True).start()

def scan_palette_page(region, swatch_gap_y):
    screenshot = pyautogui.screenshot(region=region)
    w, h = screenshot.size
    found = []
    col_x_offsets = [w * 0.25, w * 0.75]
    current_y = swatch_gap_y / 2
    whites = []

    while current_y < h:
        for x_off in col_x_offsets:
            try:
                r, g, b = screenshot.getpixel((int(x_off), int(current_y)))
                found.append({'rgb': (r,g,b), 'loc': (region[0]+x_off, region[1]+current_y)})
                if r > 240 and g > 240 and b > 240:
                    whites.append((len(found)-1, x_off))
            except: pass
        current_y += swatch_gap_y

    if len(whites) > 1:
        whites.sort(key=lambda x: x[1])
        indices_to_remove = sorted([w[0] for w in whites[1:]], reverse=True)
        for idx in indices_to_remove:
            del found[idx]
            
    return found

def apply_dithering(image, palette_colors, progress_callback):
    width, height = image.size
    pixels = image.load()
    
    # แปลง palette ทั้งหมดเป็น LAB color space ล่วงหน้า
    def rgb_to_lab(r, g, b):
        # แปลง RGB (0-255) เป็น XYZ แล้วเป็น LAB
        r, g, b = r / 255.0, g / 255.0, b / 255.0
        r = ((r + 0.055) / 1.055) ** 2.4 if r > 0.04045 else r / 12.92
        g = ((g + 0.055) / 1.055) ** 2.4 if g > 0.04045 else g / 12.92
        b = ((b + 0.055) / 1.055) ** 2.4 if b > 0.04045 else b / 12.92
        x = r * 0.4124564 + g * 0.3575761 + b * 0.1804375
        y = r * 0.2126729 + g * 0.7151522 + b * 0.0721750
        z = r * 0.0193339 + g * 0.1191920 + b * 0.9503041
        x, y, z = x / 0.95047, y / 1.00000, z / 1.08883
        x = x ** (1/3) if x > 0.008856 else (7.787 * x) + (16 / 116)
        y = y ** (1/3) if y > 0.008856 else (7.787 * y) + (16 / 116)
        z = z ** (1/3) if z > 0.008856 else (7.787 * z) + (16 / 116)
        return (116 * y) - 16, 500 * (x - y), 200 * (y - z)
    
    palette_lab = [(rgb_to_lab(c[0], c[1], c[2]), c) for c in palette_colors]
    
    @lru_cache(maxsize=None)
    def get_closest(pixel_rgb):
        r, g, b = pixel_rgb
        pixel_lab = rgb_to_lab(r, g, b)
        h, s, v = colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)
        
        best_dist = float('inf')
        best_c = (255, 255, 255)
        
        for lab, c in palette_lab:
            # คำนวณ Delta E (CIE76) ใน LAB space
            delta_e = math.sqrt((pixel_lab[0] - lab[0])**2 + (pixel_lab[1] - lab[1])**2 + (pixel_lab[2] - lab[2])**2)
            
            # เพิ่ม penalty สำหรับสีขาว/สีอ่อนมากๆ
            cr, cg, cb = c
            is_very_bright = (cr > 250 and cg > 250 and cb > 250)
            
            if is_very_bright:
                # ถ้าสีใน palette เป็นสีขาว ให้ penalty เว้นแต่สีต้นฉบับจะสว่างและจืดมากด้วย
                if not (v > 0.9 and s < 0.15):  # ถ้าสีต้นฉบับไม่ใช่สีขาว/เทาอ่อนจริงๆ
                    delta_e += 35  # penalty สูง
            
            if delta_e < best_dist:
                best_dist = delta_e
                best_c = c
        
        return best_c
    
    for y in range(height):
        if y % 10 == 0: progress_callback((y / height, "Processing Image..."))
        for x in range(width):
            old_rgb = pixels[x, y]
            new_rgb = get_closest(old_rgb)
            pixels[x, y] = tuple(new_rgb)
            err_r = old_rgb[0] - new_rgb[0]; err_g = old_rgb[1] - new_rgb[1]; err_b = old_rgb[2] - new_rgb[2]
            neighbors = [(x+1,y,7/16.0), (x-1,y+1,3/16.0), (x,y+1,5/16.0), (x+1,y+1,1/16.0)]
            for nx, ny, w in neighbors:
                if 0 <= nx < width and 0 <= ny < height:
                    nr, ng, nb = pixels[nx, ny]
                    pixels[nx, ny] = (int(max(0, min(255, nr + err_r * w))), int(max(0, min(255, ng + err_g * w))), int(max(0, min(255, nb + err_b * w))))
    return image

def run_test_alignment(log_callback):
    cfg = load_json(config.CURRENT_CONFIG_FILE)
    if not cfg: log_callback("Error: Calibrate first!"); return
    log_callback("TESTING ALIGNMENT...")
    log_callback("Moving mouse to where I think Page 1, Color 1 is...")
    tl = cfg['palette_tl']; br = cfg['palette_br']
    w = br[0] - tl[0]; h = br[1] - tl[1]
    swatch_gap = h / 5; first_col_x = w * 0.25; first_col_y = swatch_gap / 2
    target_x = tl[0] + first_col_x; target_y = tl[1] + first_col_y
    pydirectinput.moveTo(int(target_x), int(target_y))
    time.sleep(0.5)
    rgb = pyautogui.pixel(int(target_x), int(target_y))
    log_callback(f"Scanner sees Color: RGB{rgb}")
    log_callback("If this is not the color under the cursor, adjust 'Palette Box TL/BR' in Editor.")

def run_indexing(log_callback, app_instance, max_pages):
    start_watchdog()
    cfg = load_json(config.CURRENT_CONFIG_FILE)
    if not cfg: log_callback("Error: Calibrate first!"); return
    if 'end_rgb' not in cfg: log_callback("ERROR: 'End Color' is missing!"); return

    log_callback(f"Starting Scan (Max {max_pages} pages)...")
    robust_click(cfg['canvas_tl'][0], cfg['canvas_tl'][1])
    robust_click(cfg['open_btn'][0], cfg['open_btn'][1])
    time.sleep(1)
    sx, sy = cfg['swipe_start']; ex, ey = cfg['swipe_end']
    for _ in range(10): human_drag(sx, sy, sx+(sx-ex), sy, 0.1)

    full_index = []
    reg = (cfg['palette_tl'][0], cfg['palette_tl'][1], cfg['palette_br'][0] - cfg['palette_tl'][0], cfg['palette_br'][1] - cfg['palette_tl'][1])
    swatch_gap = reg[3] / 5

    for page in range(max_pages):
        if config.c_stop_event.is_set(): return
        log_callback(f"Scanning Page {page+1}...")
        robust_click(sx, sy); time.sleep(0.3)
        scanned_colors = scan_palette_page(reg, swatch_gap)
        
        # ถ้าเป็น Page 0 ให้ลบสีครีมอ่อน [246, 242, 233] แต่เก็บสีขาวจริง [254, 255, 255]
        if page == 0:
            filtered = []
            for c in scanned_colors:
                r, g, b = c['rgb']
                # กรองสีครีมอ่อน: R=240-250, G=240-250, B=230-245 
                # แต่ไม่รวมสีขาวจริง (R>253, G>253, B>253)
                is_cream = (240 <= r <= 250 and 240 <= g <= 250 and 230 <= b <= 245)
                is_pure_white = (r > 253 and g > 253 and b > 253)
                
                if not is_cream or is_pure_white:
                    filtered.append(c)
                else:
                    log_callback(f"  → Removed cream color RGB{c['rgb']} from Page 0")
            scanned_colors = filtered
        
        full_index.append({'page': page, 'colors': scanned_colors})
        chk_x, chk_y = cfg['tab_end_spot']
        if colors_match(pyautogui.pixel(int(chk_x), int(chk_y)), cfg['end_rgb']):
            log_callback("End of Palette detected.")
            break
        human_drag(sx, sy, ex, ey, 0.2); time.sleep(0.3)

    save_json(full_index, config.PALETTE_FILE)
    log_callback(f"Scan Complete! Saved {len(full_index)} pages.")

def run_auto_tune_grid(log_callback, app_instance):
    start_watchdog()
    cfg = load_json(config.CURRENT_CONFIG_FILE)
    palette_index = load_json(config.PALETTE_FILE)
    if not cfg or not palette_index: log_callback("Error: Calibrate & Scan First!"); return

    log_callback("--- ROBUST AUTO-TUNE (FULL FILL) ---")
    log_callback("Searching for DARKEST color...")

    darkest = None; min_v = 1.0; best_loc = None; best_page = 0
    for page_data in palette_index:
        for col_data in page_data['colors']:
            r,g,b = col_data['rgb']
            h,s,v = colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)
            if v < min_v: min_v = v; darkest = (r,g,b); best_loc = col_data['loc']; best_page = page_data['page']

    if not darkest: log_callback("Error: No colors found."); return
    log_callback(f"Using Dark Color (RGB{darkest}) on Page {best_page}")

    sx, sy = cfg['swipe_start']; ex, ey = cfg['swipe_end']
    robust_click(cfg['open_btn'][0], cfg['open_btn'][1]); time.sleep(1)
    for _ in range(10): human_drag(sx, sy, sx+(sx-ex), sy, 0.1)
    for _ in range(best_page): human_drag(sx, sy, ex, ey, 0.2); time.sleep(0.3)
    robust_click(best_loc[0], best_loc[1]); time.sleep(0.5)

    log_callback("Painting FULL Grid (This may take 1 min)...")
    tl = cfg['canvas_tl']; br = cfg['canvas_br']
    cw = br[0] - tl[0]; ch = br[1] - tl[1]

    w_count = app_instance.canvas_width; h_count = app_instance.canvas_height
    step_x = cw / (w_count - 1); step_y = ch / (h_count - 1)

    log_callback("Filling Every Pixel (Randomized)...")
    points = [(x, y) for x in range(w_count) for y in range(h_count)]
    random.shuffle(points)
    total_pts = len(points)
    for i, (gx, gy) in enumerate(points):
        if config.c_stop_event.is_set(): return
        # ใช้ int() เพื่อให้ตรงกับ grid overlay
        px = int(tl[0] + (gx * step_x))
        py = int(tl[1] + (gy * step_y))
        robust_click(px, py)
        if i % 500 == 0: log_callback(f"Pixel {i}/{total_pts}")

    pydirectinput.moveTo(10, 10); time.sleep(1.0)
    log_callback("Analyzing Full Canvas...")
    ss = pyautogui.screenshot(region=(int(tl[0]), int(tl[1]), int(cw), int(ch)))
    def is_paint(rgb): return colors_match(rgb, darkest)

    mid_y = int(ch / 2); gaps_x = 0
    for x in range(int(cw)):
        if not is_paint(ss.getpixel((x, mid_y))):
            if not is_paint(ss.getpixel((x, int(ch*0.2)))) and not is_paint(ss.getpixel((x, int(ch*0.8)))): gaps_x += 1

    mid_x = int(cw / 2); gaps_y = 0
    for y in range(int(ch)):
        if not is_paint(ss.getpixel((mid_x, y))):
            if not is_paint(ss.getpixel((int(cw*0.2), y))) and not is_paint(ss.getpixel((int(cw*0.8), y))): gaps_y += 1

    log_callback(f"Detected Missing Pixels -> Width Gap: {gaps_x}px, Height Gap: {gaps_y}px")
    if gaps_y > 2 or gaps_x > 2:
        new_br_x = br[0] - gaps_x; new_br_y = br[1] - gaps_y
        cfg['canvas_br'] = [new_br_x, new_br_y]
        save_json(cfg, config.CURRENT_CONFIG_FILE)
        log_callback(f"FIX APPLIED! Shrunk Bounds by X:-{gaps_x}, Y:-{gaps_y}")
        log_callback(f"New BR: {cfg['canvas_br']}")
        log_callback("Grid should now be solid. Clear and retry!")
    else: log_callback("Result looks solid! No major gaps found.")

def run_painting_process(img_path, width, height, click_speed, use_dithering, paint_white, contrast, saturation, flat_mode, hole_fill, skip_verify, disable_drag, force_square, nearest_neighbor, log_callback, progress_callback, color_debug_callback, path_callback=None):
    start_watchdog()
    # เซต click_speed ใน global state เพื่อให้ utils functions ใช้ได้
    config.global_state["click_speed"] = click_speed
    cfg = load_json(config.CURRENT_CONFIG_FILE)
    palette_index = load_json(config.PALETTE_FILE)
    if not cfg or not palette_index: log_callback("Error: Setup Missing!"); return
    try: img = Image.open(img_path).convert('RGB').resize((width, height))
    except: log_callback("Image Error"); return
    if contrast != 1.0: img = ImageEnhance.Contrast(img).enhance(contrast)
    if saturation != 1.0: img = ImageEnhance.Color(img).enhance(saturation)
    if flat_mode: img = img.filter(ImageFilter.MedianFilter(3)); img = ImageOps.posterize(img, 2)
    if hole_fill: img = img.filter(ImageFilter.MinFilter(3))
    if use_dithering:
        flat_p = [c['rgb'] for p in palette_index for c in p['colors']]
        img = apply_dithering(img, flat_p, progress_callback)

    tasks = {}
    cw = cfg['canvas_br'][0] - cfg['canvas_tl'][0]; ch = cfg['canvas_br'][1] - cfg['canvas_tl'][1]
    step_x = cw / (width - 1); step_y = ch / (height - 1)
    log_callback(f"Grid Steps: X={step_x:.2f}, Y={step_y:.2f}")

    @lru_cache(maxsize=None)
    def find_match(r, g, b):
        best_dist = float('inf'); best_match = None
        bg_r, bg_g, bg_b = cfg['end_rgb']
        for p_data in palette_index:
            for c_data in p_data['colors']:
                c_rgb = c_data['rgb']
                if math.sqrt((c_rgb[0]-bg_r)**2 + (c_rgb[1]-bg_g)**2 + (c_rgb[2]-bg_b)**2) < 5: continue
                dist = (r-c_rgb[0])**2 + (g-c_rgb[1])**2 + (b-c_rgb[2])**2
                if dist < best_dist: best_dist = dist; best_match = (p_data['page'], c_data['loc'], c_data['rgb'])
        return best_match

    log_callback("Generating Tasks...")
    total_px = 0
    for y in range(height):
        start_x = 0
        while start_x < width:
            r, g, b = img.getpixel((start_x, y))
            if not paint_white and r > 240 and g > 240 and b > 240: start_x += 1; continue
            end_x = start_x + 1
            while end_x < width:
                if img.getpixel((end_x, y)) != (r, g, b): break
                end_x += 1
            pidx, sloc, m_rgb = find_match(r, g, b)
            if pidx not in tasks: tasks[pidx] = {}
            if tuple(sloc) not in tasks[pidx]: tasks[pidx][tuple(sloc)] = {'segments': [], 'rgb': m_rgb}
            # ใช้การปัดเศษ int() ที่สอดคล้องกันเพื่อให้ตรงกับ grid overlay
            sy_scr = int(cfg['canvas_tl'][1] + (y * step_y))
            sx_start = int(cfg['canvas_tl'][0] + (start_x * step_x))
            sx_end = int(cfg['canvas_tl'][0] + ((end_x - 1) * step_x))
            tasks[pidx][tuple(sloc)]['segments'].append((sy_scr, sx_start, sx_end, end_x - start_x))
            total_px += (end_x - start_x); start_x = end_x

    sx, sy = cfg['swipe_start']; ex, ey = cfg['swipe_end']
    robust_click(*cfg['canvas_tl']); robust_click(*cfg['open_btn']); time.sleep(1)
    for _ in range(10): human_drag(sx, sy, sx+(sx-ex), sy, 0.1)

    px_done = 0
    current_physical_page = 0

    def process_task_queue(queue_tasks):
        nonlocal current_physical_page, px_done

        def paint_sequence(seq, update_prog=True):
            nonlocal px_done
            if path_callback:
                vis_points = []
                mx, my = pyautogui.position(); vis_points.extend([mx, my])
                for seg_y, x_start, x_end, count in seq:
                    # ปัดเศษตำแหน่งเพื่อให้ตรงกับจุด pixel ที่ใช้วาดจริง
                    target_end_x = int(x_end + (step_x * 0.5))
                    vis_points.extend([x_start, seg_y, target_end_x, seg_y])
                path_callback(vis_points)
                if vis_points: time.sleep(0.5)

            is_dragging = False
            last_x, last_y = 0, 0

            for seg_y, x_start, x_end, count in seq:
                if config.c_stop_event.is_set(): 
                    if is_dragging: pydirectinput.mouseUp()
                    progress_callback((0, "Stopped")); return
                
                if disable_drag:
                    width_px = x_end - x_start
                    if count > 1:
                        px_step = width_px / (count - 1)
                        for i in range(count): 
                            robust_click(int(x_start + (i*px_step)), seg_y)
                    else: robust_click(x_start, seg_y)
                else:
                    p_left = x_start
                    # ปัดเศษตำแหน่งขวาให้ตรงกับจุด pixel ที่ถูกต้อง
                    p_right = int(x_end + (step_x * 0.5))
                    
                    start_at_right = False
                    if is_dragging or last_x != 0:
                        if abs(last_x - p_right) < abs(last_x - p_left):
                            start_at_right = True

                    if start_at_right: drag_start, drag_end = p_right, p_left
                    else: drag_start, drag_end = p_left, p_right

                    should_connect = False
                    if is_dragging:
                        dist = math.hypot(drag_start - last_x, seg_y - last_y)
                        if dist < (step_x * 1.5): should_connect = True

                    if should_connect:
                        drag_segment(last_x, last_y, drag_start, seg_y, step_size_px=8)
                    else:
                        if is_dragging: pydirectinput.mouseUp(); time.sleep(0.005 + click_speed)
                        pydirectinput.moveTo(int(drag_start), int(seg_y))
                        pydirectinput.mouseDown(); time.sleep(0.015 + click_speed)
                        is_dragging = True

                    drag_segment(drag_start, seg_y, drag_end, seg_y, step_size_px=8)
                    last_x, last_y = drag_end, seg_y

                if update_prog:
                    px_done += count
                    progress_callback((px_done / total_px, f"{px_done}/{total_px}"))
            
            if path_callback: path_callback([])
            if is_dragging: pydirectinput.mouseUp(); time.sleep(0.01 + click_speed)

        for pg in sorted(queue_tasks.keys()):
            if config.c_stop_event.is_set(): progress_callback((0, "Stopped")); return
            needed_swipes = pg - current_physical_page
            if needed_swipes > 0:
                for _ in range(needed_swipes): human_drag(sx, sy, ex, ey, 0.2); time.sleep(0.3)
            elif needed_swipes < 0:
                for _ in range(10): human_drag(sx, sy, sx+(sx-ex), sy, 0.1)
                for _ in range(pg): human_drag(sx, sy, ex, ey, 0.2); time.sleep(0.3)
            current_physical_page = pg
            robust_click(sx, sy); time.sleep(0.2 + click_speed)
            swatches = [{'loc': k, 'data': v} for k, v in queue_tasks[pg].items()]

            while swatches:
                mx, my = pyautogui.position()
                best = min(swatches, key=lambda s: math.hypot(s['loc'][0]-mx, s['loc'][1]-my))
                swatches.remove(best); sloc = best['loc']; data = best['data']
                if config.c_stop_event.is_set(): progress_callback((0, "Stopped")); return

                curr_rgb = data['rgb']
                color_debug_callback(curr_rgb, f"Targeting: RGB{curr_rgb} @ Page {pg}")
                robust_click(sloc[0], sloc[1]); time.sleep(0.15 + click_speed)  # เพิ่มเวลาหลังเลือกสี
                segs = sorted(data['segments'], key=lambda s: (s[0], s[1]))
                final_segs = []

                if nearest_neighbor:
                    pending = sorted(segs, key=lambda s: (s[0], s[1]))
                    curr_x, curr_y = pyautogui.position()
                    while pending:
                        s0 = pending[0]
                        if (s0[1] - curr_x)**2 + (s0[0] - curr_y)**2 < 2500:
                            s = pending.pop(0)
                        else:
                            best_idx = min(range(len(pending)), key=lambda i: (pending[i][1]-curr_x)**2 + (pending[i][0]-curr_y)**2)
                            s = pending.pop(best_idx)
                        final_segs.append(s)
                        curr_x, curr_y = s[2], s[0]
                else:
                    grouped = {}
                    for s in segs: grouped.setdefault(s[0], []).append(s)
                    for i, y in enumerate(sorted(grouped.keys())):
                        row = grouped[y];
                        if i % 2 == 1: row.reverse()
                        final_segs.extend(row)

                paint_sequence(final_segs, update_prog=True)

                if not skip_verify:
                    # Store every single location we think we placed a color
                    all_target_points = []
                    for seg_y, x_start, x_end, count in final_segs:
                        width_px = x_end - x_start
                        px_step = width_px / (count - 1) if count > 1 else 0
                        for i in range(count):
                            all_target_points.append((x_start + (i * px_step), seg_y))

                    verify_attempts = 0
                    while True:
                        if config.c_stop_event.is_set(): break
                        pydirectinput.moveTo(10, 10); time.sleep(0.3)
                        tl = cfg['canvas_tl']; br = cfg['canvas_br']
                        cw = (br[0] - tl[0]) + 15; ch = (br[1] - tl[1]) + 15
                        ss = pyautogui.screenshot(region=(int(tl[0]), int(tl[1]), int(cw), int(ch)))
                        missed = []

                        scan_off_x = max(0, int(step_x * 0.35))  # เพิ่มขนาดพื้นที่ scan
                        scan_off_y = max(0, int(step_y * 0.35))

                        for px, py in all_target_points:
                            scr_x = int(round(px - tl[0])); scr_y = int(round(py - tl[1]))
                            
                            # เพิ่มจุด scan แนวทแยง
                            points = [(0,0)]
                            if scan_off_x > 0: points.extend([(-scan_off_x, 0), (scan_off_x, 0)])
                            if scan_off_y > 0: points.extend([(0, -scan_off_y), (0, scan_off_y)])
                            if scan_off_x > 0 and scan_off_y > 0:
                                points.extend([(-scan_off_x, -scan_off_y), (scan_off_x, -scan_off_y),
                                             (-scan_off_x, scan_off_y), (scan_off_x, scan_off_y)])
                            
                            failures = 0
                            for ox, oy in points:
                                scan_x = scr_x + ox; scan_y = scr_y + oy
                                if 0 <= scan_x < cw and 0 <= scan_y < ch:
                                    if not colors_match(ss.getpixel((scan_x, scan_y)), curr_rgb):
                                        failures += 1
                            
                            if failures > 0:
                                missed.append((py, px, px, 1))
                        
                        if not missed: break
                        verify_attempts += 1
                        if verify_attempts > 15:
                            log_callback(f"  -> Giving up on {len(missed)} pixels.")
                            break
                        
                        log_callback(f"  -> Verify Pass {verify_attempts}: Fixing {len(missed)} pixels...")
                        paint_sequence(missed, update_prog=False)

    process_task_queue(tasks)

    progress_callback((1.0, "DONE"))