# 🎨 AutoHeart - ชุดเครื่องมือ Bot อัตโนมัติ

> ชุดเครื่องมือ Bot สำหรับเล่นเพลง วาดภาพ และทำงานอัตโนมัติครบครัน

## 📑 สารบัญ

- [🌟 คุณสมบัติหลัก](#-คุณสมบัติหลัก)
- [📂 โครงสร้างโปรเจค](#-โครงสร้างโปรเจค)
- [🚀 เริ่มต้นใช้งาน](#-เริ่มต้นใช้งาน)
- [🎨 เครื่องมือแต่ละตัว](#-เครื่องมือแต่ละตัว)
- [📚 เอกสารเพิ่มเติม](#-เอกสารเพิ่มเติม)

---

## 🌟 คุณสมบัติหลัก

| เครื่องมือ | รายละเอียด | ไอคอน |
|----------|-----------|------|
| **Heartopia Painter** | วาดภาพในเกม Heartopia อัตโนมัติ รองรับหลายโหมด | 🎨 |
| **Music Bot** | เล่นเพลง MIDI อัตโนมัติ พร้อม GUI | 🎵 |
| **Snowflake Bot** | จับหน้าจอและกดปุ่มหิมะอัตโนมัติ | ❄️ |
| **Dual Click Bot** | คลิกสองจุดอย่างรวดเร็ว | 👆 |

---

## 📂 โครงสร้างโปรเจค

```
AutoHeart/
│
├── 🎨 heartopia_painter/      # เครื่องมือวาดภาพ Heartopia
│   ├── heartopia_painter.py    # โปรแกรมหลัก
│   ├── core.py                 # ระบบ core
│   ├── gui_components.py       # ส่วนประกอบ GUI
│   ├── config.py               # การจัดการ config
│   ├── utils.py                # ฟังก์ชันช่วยเหลือ
│   ├── calibration_pattern.py  # ระบบ calibration
│   ├── heartopia_config*.json  # ไฟล์ config ต่างๆ
│   ├── heartopia_palette*.json # ไฟล์ palette สี
│   ├── README.md               # คู่มือภาษาอังกฤษ
│   └── คู่มือการใช้งาน.md       # คู่มือภาษาไทย
│
├── 🤖 src/                     # Bot อื่นๆ
│   ├── main_launcher.py        # หน้าเมนูหลัก
│   ├── music_bot.py            # Bot เล่นเพลง (CLI)
│   ├── music_bot_gui.py        # Bot เล่นเพลง (GUI)
│   ├── snowflake_bot.py        # Bot หิมะ (CLI)
│   ├── snowflake_bot_gui.py    # Bot หิมะ (GUI)
│   └── dual_click_bot_gui.py   # Bot คลิกคู่
│
├── 📚 docs/                    # เอกสารคู่มือ
│   ├── README_MUSIC_BOT.md
│   ├── README_MUSIC_BOT_GUI.md
│   ├── README_SNOWFLAKE_BOT.md
│   └── README_GUI.md
│
├── ⚡ scripts/                 # Scripts สำหรับรันโปรแกรม
│   ├── RUN_MUSIC_BOT.bat
│   └── QUICK_START.txt
│
├── 🎵 midi/                    # ไฟล์เพลง MIDI (21 ไฟล์)
│   ├── 7years.mid
│   ├── A Thousand Years.mid
│   ├── Beautiful Things.mid
│   └── ... (และอื่นๆ อีก 18 ไฟล์)
│
├── 🗄️ legacy/                  # ไฟล์เก่าที่ไม่ใช้แล้ว
│   ├── pixel_art_drawer.py
│   ├── pixel_art_drawer_gui.py
│   └── README_PIXEL_ART_DRAWER.md
│
├── 📦 Node Modules & Dependencies
│   ├── node_modules/
│   ├── package.json
│   ├── requirements.txt
│   └── requirements_win32.txt
│
└── 🚀 Entry Points
    ├── START_AUTOHEART.bat     # ⭐ เริ่มต้นใช้งานที่นี่!
    └── README.md               # ไฟล์นี้
```

---

## 🚀 เริ่มต้นใช้งาน

### ขั้นตอนที่ 1: ติดตั้ง Dependencies

```bash
# ติดตั้ง Python packages
pip install -r requirements.txt

# สำหรับ Windows (ถ้าจำเป็น)
pip install -r requirements_win32.txt
```

### ขั้นตอนที่ 2: เปิดโปรแกรม (แนะนำ)

**วิธีที่ 1: ใช้ Batch File (ง่ายที่สุด)**
```
📁 Double-click ที่: START_AUTOHEART.bat
```
จะเปิดหน้าเมนูหลักที่มีปุ่มเลือก Bot ต่างๆ

**วิธีที่ 2: ใช้ Command Line**
```bash
# เปิดเมนูหลัก
python src/main_launcher.py

# หรือเปิดแต่ละ Bot โดยตรง
python heartopia_painter/heartopia_painter.py
python src/music_bot_gui.py
python src/snowflake_bot_gui.py
python src/dual_click_bot_gui.py
```

---

## 🎨 เครื่องมือแต่ละตัว

### 1. 🎨 **Heartopia Painter** (แนะนำ!)

เครื่องมือวาดภาพอัตโนมัติสำหรับเกม Heartopia

**คุณสมบัติ:**
- ✅ วาดจาก Template รูปภาพ (PNG, JPG)
- ✅ วาดจาก Index Pattern (ระบบ grid)
- ✅ รองรับหลาย Aspect Ratio (16:9, 9:16)
- ✅ ระบบ Calibration อัตโนมัติ
- ✅ Color Palette ที่ตรงกับเกม
- ✅ โหมด Smart Drawing (ข้ามพิกเซลที่ซ้ำ)
- ✅ GUI ที่ใช้งานง่าย

**วิธีเปิด:**
```bash
python heartopia_painter/heartopia_painter.py
```

**เอกสารเพิ่มเติม:**
- [README.md](heartopia_painter/README.md) - คู่มือภาษาอังกฤษ
- [คู่มือการใช้งาน.md](heartopia_painter/คู่มือการใช้งาน.md) - คู่มือภาษาไทย

---

### 2. 🎵 **Music Bot**

เล่นเพลง MIDI อัตโนมัติ

**คุณสมบัติ:**
- ✅ เล่นไฟล์ MIDI
- ✅ GUI สำหรับเลือกเพลง
- ✅ ควบคุม tempo และ transpose
- ✅ แสดง visualizer

**วิธีเปิด:**
```bash
# แบบ GUI (แนะนำ)
python src/music_bot_gui.py

# แบบ CLI
python src/music_bot.py
```

**เอกสาร:** [docs/README_MUSIC_BOT_GUI.md](docs/README_MUSIC_BOT_GUI.md)

---

### 3. ❄️ **Snowflake Bot**

จับหน้าจอและกดปุ่มหิมะอัตโนมัติ

**คุณสมบัติ:**
- ✅ จับภาพหน้าจอ
- ✅ ตรวจจับหิมะอัตโนมัติ
- ✅ กดปุ่มตามตำแหน่ง

**วิธีเปิด:**
```bash
python src/snowflake_bot_gui.py
```

**เอกสาร:** [docs/README_SNOWFLAKE_BOT.md](docs/README_SNOWFLAKE_BOT.md)

---

### 4. 👆 **Dual Click Bot**

คลิกสองจุดอย่างรวดเร็ว

**คุณสมบัติ:**
- ✅ กำหนดจุดคลิก 2 จุด
- ✅ ปรับความเร็ว
- ✅ เริ่ม/หยุดด้วย Hotkey

**วิธีเปิด:**
```bash
python src/dual_click_bot_gui.py
```

---

## 📚 เอกสารเพิ่มเติม

### Heartopia Painter
- [📖 คู่มือภาษาไทย](heartopia_painter/คู่มือการใช้งาน.md)
- [📖 English Guide](heartopia_painter/README.md)

### Music Bot
- [📖 Music Bot CLI](docs/README_MUSIC_BOT.md)
- [📖 Music Bot GUI](docs/README_MUSIC_BOT_GUI.md)

### Other Bots
- [📖 Snowflake Bot](docs/README_SNOWFLAKE_BOT.md)
- [📖 GUI Components](docs/README_GUI.md)

---

## 🎵 ไฟล์ MIDI

โฟลเดอร์ `midi/` มีเพลงพร้อมใช้ **21 ไฟล์**:

<details>
<summary>📂 ดูรายชื่อเพลงทั้งหมด</summary>

- 7years.mid
- A Thousand Years.mid
- adele-set-fire-to-the-rain.mid
- Beautiful Things.mid
- Before You Go.mid
- Blue.mid
- Can't Help Falling In Love - Elvis Presley.mid
- Dandelions.mid
- Enchanted.mid
- Golden hour.mid
- I Love You So.mid
- Love In The Dark.mid
- Nandemonaiya.mid
- Rewrite The Stars.mid
- Sparkle Your Name.mid
- Tattoo Colour.mid
- Time Flows Ever Onward.mid
- Until I Found You.mid
- กลัวว่าฉันจะไม่เสียใจ.mid
- กาลครั้งหนึ่งบนโลก Guitar.mid
- กาลครั้งหนึ่งบนโลก.mid
- บุพเพสันนิวาส.mid
- เพลงรัก.mid
- เพลงรักเพลงแรก.mid
- รักแรกพบ.mid

</details>

---

## ⚙️ ความต้องการของระบบ

### Python Packages
```
pyautogui
Pillow
mido
keyboard
numpy
opencv-python
tkinter (มักมาพร้อม Python)
```

### ระบบปฏิบัติการ
- ✅ Windows 10/11
- ✅ Python 3.7+

---

## 🔧 การแก้ปัญหา

### ปัญหา: ไม่สามารถติดตั้ง dependencies
```bash
# ลองใช้คำสั่งนี้
python -m pip install --upgrade pip
pip install -r requirements.txt --user
```

### ปัญหา: Bot ไม่ทำงาน
1. ตรวจสอบว่าติดตั้ง Python แล้ว
2. ตรวจสอบว่าอยู่ในโฟลเดอร์ที่ถูกต้อง
3. ลองรันด้วย `python -m [module_name]`

---

## 📝 License

ดูรายละเอียดใน [heartopia_painter/LICENSE](heartopia_painter/LICENSE)

---

## 👥 Credits

Made with ❤️ by AutoHeart Team

---

## 🔄 Version History

### Version 2.0 (Current)
- ✨ เพิ่ม Heartopia Painter (แทน Pixel Art Drawer)
- 📁 จัดโครงสร้างโปรเจคใหม่
- 📚 ปรับปรุงเอกสารคู่มือ
- 🎨 ปรับปรุง GUI ของทุก Bot

### Version 1.0
- 🎵 Music Bot
- ❄️ Snowflake Bot
- 👆 Dual Click Bot
- 🎨 Pixel Art Drawer (เก่า - ย้ายไป legacy/)

---

## 💡 Tips

- 💡 แต่ละ Bot สามารถเปิดพร้อมกันได้
- 💡 ใช้ Failsafe (เลื่อนเมาส์ไปมุมซ้ายบนเพื่อหยุด)
- 💡 ปรับ config ได้ในไฟล์ .json
- 💡 อ่านคู่มือแต่ละ Bot ก่อนใช้งาน

---

**🎯 เริ่มต้นเลย:** Double-click `START_AUTOHEART.bat`
