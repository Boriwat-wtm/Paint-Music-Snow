# 📂 AutoHeart - แนะนำไฟล์และโฟลเดอร์

> คู่มือนำทางโครงสร้างโปรเจค AutoHeart ทั้งหมด

---

## 🎯 Quick Start - เริ่มใช้งานเลย!

**ง่ายที่สุด:** Double-click ที่ไฟล์นี้
```
📁 START_AUTOHEART.bat
```

---

## 📂 โครงสร้างทั้งหมดแบบละเอียด

### 🎨 **Heartopia Painter** (แนะนำ!)
```
heartopia_painter/
├── 🚀 heartopia_painter.py          # โปรแกรมหลัก - เริ่มที่นี่!
├── ⚙️ core.py                        # ระบบ core ของการวาด
├── 🖼️ gui_components.py             # ส่วนประกอบ GUI
├── 📝 config.py                      # จัดการ configuration
├── 🛠️ utils.py                       # ฟังก์ชันช่วยเหลือ
├── 📐 calibration_pattern.py        # ระบบ calibration
│
├── 📋 Config Files (JSON):
│   ├── heartopia_config.json         # Config หลัก
│   ├── heartopia_config_16_9.json    # Config สำหรับ 16:9
│   ├── heartopia_config_9_16.json    # Config สำหรับ 9:16
│   ├── heartopia_pro_config.json     # Config สำหรับ Pro mode
│   ├── heartopia_smart_config.json   # Config สำหรับ Smart mode
│   └── heartopia_index_config.json   # Config สำหรับ Index mode
│
├── 🎨 Palette Files (JSON):
│   ├── heartopia_palette.json        # Palette หลัก
│   ├── heartopia_palette_16_9.json   # Palette สำหรับ 16:9
│   └── heartopia_palette_9_16.json   # Palette สำหรับ 9:16
│
└── 📚 Documentation:
    ├── README.md                     # คู่มือภาษาอังกฤษ
    └── คู่มือการใช้งาน.md             # คู่มือภาษาไทย
```

**วิธีเปิด:**
```bash
python heartopia_painter/heartopia_painter.py
```

---

### 🤖 **Bots Collection**
```
src/
├── 🎛️ main_launcher.py              # หน้าเมนูหลัก - LaunchPad
│
├── 🎵 Music Bots:
│   ├── music_bot.py                  # Music Bot (CLI)
│   └── music_bot_gui.py              # Music Bot (GUI) - แนะนำ
│
├── ❄️ Snowflake Bots:
│   ├── snowflake_bot.py              # Snowflake Bot (CLI)
│   └── snowflake_bot_gui.py          # Snowflake Bot (GUI) - แนะนำ
│
└── 👆 Click Bot:
    └── dual_click_bot_gui.py         # Dual Click Bot
```

**วิธีเปิด:**
```bash
# เมนูหลัก (เปิดได้ทุก Bot)
python src/main_launcher.py

# หรือเปิดแต่ละตัวโดยตรง
python src/music_bot_gui.py
python src/snowflake_bot_gui.py
python src/dual_click_bot_gui.py
```

---

### 📚 **Documentation**
```
docs/
├── README_MUSIC_BOT.md               # คู่มือ Music Bot (CLI)
├── README_MUSIC_BOT_GUI.md           # คู่มือ Music Bot (GUI)
├── README_SNOWFLAKE_BOT.md           # คู่มือ Snowflake Bot
└── README_GUI.md                     # คู่มือ GUI Components
```

**คำแนะนำ:** อ่านเอกสารก่อนใช้งานแต่ละ Bot เพื่อความเข้าใจที่ดีขึ้น

---

### ⚡ **Scripts** (สำหรับรันโปรแกรม)
```
scripts/
├── RUN_MUSIC_BOT.bat                 # รัน Music Bot แบบ Batch
└── QUICK_START.txt                   # คู่มือเริ่มต้นด่วน
```

**วิธีใช้:** Double-click ไฟล์ .bat เพื่อรันโปรแกรม

---

### 🎵 **MIDI Files** (21 ไฟล์)
```
midi/
├── 7years.mid
├── A Thousand Years.mid
├── Beautiful Things.mid
├── Before You Go.mid
├── Blue.mid
├── Can't Help Falling In Love.mid
├── Dandelions.mid
├── Enchanted.mid
├── Golden hour.mid
├── I Love You So.mid
├── Love In The Dark.mid
├── Nandemonaiya.mid
├── Rewrite The Stars.mid
├── Sparkle Your Name.mid
├── Time Flows Ever Onward.mid
├── Until I Found You.mid
├── และเพลงไทยอีก 5 เพลง...
│
└── ทั้งหมด 21 ไฟล์ MIDI พร้อมใช้งาน
```

**วิธีใช้:** เลือกเพลงผ่าน Music Bot GUI

---

### 🗄️ **Legacy** (ไฟล์เก่า - ไม่แนะนำให้ใช้)
```
legacy/
├── pixel_art_drawer.py               # ⚠️ เก่า - ใช้ Heartopia Painter แทน
├── pixel_art_drawer_gui.py           # ⚠️ เก่า - ใช้ Heartopia Painter แทน
├── README_PIXEL_ART_DRAWER.md        # คู่มือเก่า
└── README.md                         # อธิบายว่าทำไมไฟล์เก่าถูกแทนที่
```

**หมายเหตุ:** ไฟล์เหล่านี้ถูกแทนที่ด้วย Heartopia Painter แล้ว

---

### 📦 **Dependencies & Config**
```
📁 Root/
├── 📦 Node.js:
│   ├── package.json                  # Node.js dependencies
│   ├── package-lock.json
│   └── node_modules/                 # Node.js packages
│
├── 🐍 Python:
│   ├── requirements.txt              # Python dependencies (หลัก)
│   ├── requirements_win32.txt        # Python dependencies (Windows)
│   └── .venv/                        # Virtual environment (ถ้ามี)
│
└── 🗑️ Cache:
    └── __pycache__/                  # Python cache files
```

---

## 🎯 แนะนำการใช้งาน

### สำหรับมือใหม่:
1. ติดตั้ง dependencies: `pip install -r requirements.txt`
2. Double-click `START_AUTOHEART.bat`
3. เลือก Bot ที่ต้องการใช้งาน
4. อ่านคู่มือใน `docs/` ก่อนใช้งาน

### สำหรับผู้ใช้ขั้นสูง:
- แก้ไข config ได้ในไฟล์ .json
- รัน Bot โดยตรงผ่าน command line
- ปรับแต่ง palette และ settings ตามต้องการ

---

## 🎨 แผนผังภาพรวม

```
AutoHeart/
│
├── 🎨 Heartopia Painter/     ← เครื่องมือวาดภาพหลัก
├── 🤖 src/                   ← Bot อื่นๆ
├── 📚 docs/                  ← เอกสารคู่มือ
├── ⚡ scripts/               ← Scripts สำหรับรัน
├── 🎵 midi/                  ← ไฟล์เพลง
├── 🗄️ legacy/                ← ไฟล์เก่า
├── 📦 Dependencies/          ← Packages
│
└── 🚀 START_AUTOHEART.bat    ← เริ่มต้นที่นี่!
```

---

## 📝 ไฟล์สำคัญในโฟลเดอร์หลัก

| ไฟล์ | รายละเอียด |
|------|-----------|
| `START_AUTOHEART.bat` | 🚀 เริ่มโปรแกรม (แนะนำ) |
| `README.md` | 📖 คู่มือหลักของโปรเจค |
| `README_NEW.md` | 📖 คู่มือใหม่ (ฉบับปรับปรุง) |
| `FILE_STRUCTURE.md` | 📂 ไฟล์นี้ - คู่มือนำทาง |
| `requirements.txt` | 📦 Python dependencies |
| `package.json` | 📦 Node.js dependencies |

---

## 💡 Tips การใช้งาน

### การหาไฟล์:
- **ต้องการวาดภาพ?** → `heartopia_painter/`
- **ต้องการเล่นเพลง?** → `src/music_bot_gui.py`
- **ต้องการอ่านคู่มือ?** → `docs/`
- **ต้องการไฟล์เพลง?** → `midi/`
- **ต้องการเริ่มโปรแกรม?** → `START_AUTOHEART.bat`

### การแก้ไข Config:
- **Heartopia Painter:** แก้ไขไฟล์ในโฟลเดอร์ `heartopia_painter/*.json`
- **Bot อื่นๆ:** แก้ไขได้ใน code ของแต่ละ Bot

---

## 🔍 สรุป - ไฟล์ไหนทำอะไร?

### ไฟล์ที่ใช้งานบ่อย:
1. ⭐ `START_AUTOHEART.bat` - เริ่มโปรแกรม
2. 🎨 `heartopia_painter/heartopia_painter.py` - วาดภาพ
3. 🎵 `src/music_bot_gui.py` - เล่นเพลง
4. ❄️ `src/snowflake_bot_gui.py` - Bot หิมะ

### ไฟล์ที่อ่านบ่อย:
1. 📖 `README.md` - คู่มือหลัก
2. 📖 `docs/README_MUSIC_BOT_GUI.md` - คู่มือ Music Bot
3. 📖 `heartopia_painter/คู่มือการใช้งาน.md` - คู่มือ Painter

---

**🎯 Ready to start?** Double-click `START_AUTOHEART.bat` แล้วเริ่มใช้งานเลย!
