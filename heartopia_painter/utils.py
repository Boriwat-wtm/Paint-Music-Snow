import json
import math
import time
import colorsys
import pydirectinput
import config

def load_json(filename):
    try:
        with open(filename, 'r') as f: return json.load(f)
    except Exception as e:
        print(f"Error loading {filename}: {e}")
        return {}

def save_json(data, filename):
    with open(filename, 'w') as f: json.dump(data, f)

def check_pause():
    while config.global_state["paused"]: time.sleep(0.1)

def get_hsv(r, g, b): return colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)

def colors_match(rgb1, rgb2):
    h1, s1, v1 = get_hsv(*rgb1)
    h2, s2, v2 = get_hsv(*rgb2)
    if v1 < 0.18 and v2 < 0.18: return True
    if s1 < 0.15 or s2 < 0.15:
        if abs(s1 - s2) > 0.3: return False
        return abs(v1 - v2) < 0.3
    diff_h = abs(h1 - h2)
    if diff_h > 0.5: diff_h = 1.0 - diff_h
    if diff_h > 0.08: return False
    if abs(s1 - s2) > 0.4: return False
    if abs(v1 - v2) > 0.4: return False
    return True

def robust_click(x, y):
    if config.c_stop_event.is_set(): return
    check_pause()
    speed = config.global_state.get("click_speed", 0.0)
    pydirectinput.moveTo(int(x), int(y), duration=0.0)
    pydirectinput.mouseDown(); time.sleep(0.005 + speed); pydirectinput.mouseUp()
    time.sleep(0.002 + speed)  # ให้เวลาเกมประมวลผล

def human_drag(start_x, start_y, end_x, end_y, duration=0.2):
    check_pause()
    pydirectinput.moveTo(int(start_x), int(start_y))
    pydirectinput.mouseDown()
    steps = 4
    dx = (end_x - start_x) / steps; dy = (end_y - start_y) / steps
    for i in range(steps):
        pydirectinput.moveTo(int(start_x + dx*(i+1)), int(start_y + dy*(i+1)))
        time.sleep(duration / steps)
    pydirectinput.mouseUp(); time.sleep(0.1)

def paint_drag_step(start_x, start_y, end_x, end_y, step_size_px=2):
    if config.c_stop_event.is_set(): return
    check_pause()
    pydirectinput.moveTo(int(start_x), int(start_y))
    pydirectinput.mouseDown()
    time.sleep(0.002)
    drag_segment(start_x, start_y, end_x, end_y, step_size_px)
    pydirectinput.mouseUp(); time.sleep(0.005)

def drag_segment(start_x, start_y, end_x, end_y, step_size_px=2):
    if config.c_stop_event.is_set(): return
    # Ensure we start from the correct position (in case of drift)
    pydirectinput.moveTo(int(start_x), int(start_y))
    
    dx = end_x - start_x; dy = end_y - start_y
    dist = math.hypot(dx, dy)
    if dist > step_size_px:
        steps = int(dist / step_size_px)
        for i in range(1, steps + 1):
            if config.c_stop_event.is_set(): break
            cx = start_x + (dx * (i / steps)); cy = start_y + (dy * (i / steps))
            pydirectinput.moveTo(int(cx), int(cy)); time.sleep(0.001)
    pydirectinput.moveTo(int(end_x), int(end_y)); time.sleep(0.002)