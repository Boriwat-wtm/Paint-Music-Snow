# 📂 Source Code Directory

ไฟล์ Python Bot ทั้งหมดอยู่ที่นี่

## 📋 รายการไฟล์

### 🎯 Main Launcher
- **main_launcher.py** - เมนูหลักที่รวมทุก Bot ไว้ในที่เดียว (เปิดตัวนี้ก่อน!)

### 🎵 Music Bots
- **music_bot.py** - Music Bot แบบ Command Line
- **music_bot_gui.py** - Music Bot แบบ GUI (แนะนำ)

### ❄️ Snowflake Bot
- **snowflake_bot.py** - Snowflake Bot แบบ Command Line
- **snowflake_bot_gui.py** - Snowflake Bot แบบ GUI (แนะนำ)

### 👆 Dual Click Bot
- **dual_click_bot_gui.py** - Dual Click Bot (GUI เท่านั้น)

## 🚀 วิธีใช้

### แบบง่าย (แนะนำ)
```bash
python main_launcher.py
```

### แบบเปิดแต่ละ Bot
```bash
python music_bot_gui.py
python snowflake_bot_gui.py
python dual_click_bot_gui.py
```

## 📦 Dependencies

ต้องติดตั้ง Python packages ก่อน:
```bash
pip install -r ../requirements.txt
```

Required packages:
- mido
- pyautogui
- keyboard
- opencv-python (cv2)
- pillow (PIL)
- pywin32 (win32api, win32con)
- tkinter (มีมากับ Python แล้ว)

---

Made with ❤️ by AutoHeart Team
