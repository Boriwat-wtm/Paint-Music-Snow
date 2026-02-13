import threading
import pydirectinput

# --- GLOBAL SETTINGS ---
PALETTE_FILE = "heartopia_palette_9_16.json"
DEBUG_IMG_FILE = "debug_last_scan.png"
CURRENT_CONFIG_FILE = "heartopia_config_9_16.json"

pydirectinput.PAUSE = 0.0005
c_stop_event = threading.Event()
global_state = {"paused": False, "click_speed": 0.0}