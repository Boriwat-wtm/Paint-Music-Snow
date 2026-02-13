# 🗺️ AutoHeart - แผนที่นำทางโปรเจค

> แผนที่แบบ Visual เพื่อนำทางในโปรเจค AutoHeart

---

## 🎯 เริ่มต้นที่นี่

```
┌─────────────────────────────────────────┐
│    🚀 START_AUTOHEART.bat               │
│    📁 Double-click เพื่อเริ่มโปรแกรม    │
└─────────────────────────────────────────┘
```

---

## 📖 แผนที่เอกสาร

```
📚 Documentation Hub
│
├── 📖 README.md ⭐
│   └── คู่มือหลักฉบับสมบูรณ์
│       ├── ภาพรวมโปรเจค
│       ├── คุณสมบัติทั้งหมด
│       ├── วิธีติดตั้ง
│       └── คู่มือแต่ละเครื่องมือ
│
├── 🚀 QUICKSTART.md ⭐
│   └── เริ่มใช้งานด่วน 3 ขั้นตอน
│       ├── ติดตั้ง Dependencies
│       ├── เปิดโปรแกรม
│       └── เลือก Bot
│
├── 📂 FILE_STRUCTURE.md
│   └── โครงสร้างไฟล์แบบละเอียด
│       ├── แต่ละโฟลเดอร์
│       ├── แต่ละไฟล์
│       └── วัตถุประสงค์
│
├── 📑 INDEX.md
│   └── สารบัญเอกสารทั้งหมด
│       ├── เอกสารหลัก
│       ├── คู่มือ Bot
│       └── Config Files
│
├── 📋 CHANGELOG.md
│   └── บันทึกการเปลี่ยนแปลง
│       ├── Version 2.0
│       └── Version 1.0
│
├── ✅ SUMMARY.md
│   └── สรุปการจัดระเบียบ
│       ├── สิ่งที่ทำ
│       ├── ผลลัพธ์
│       └── Checklist
│
└── 🗺️ DIRECTORY_MAP.md (ไฟล์นี้)
    └── แผนที่นำทาง Visual
```

---

## 🎨 แผนที่ Heartopia Painter

```
📁 heartopia_painter/
│
├── 🚀 ENTRY POINT
│   └── heartopia_painter.py ⭐
│       └── เริ่มโปรแกรมที่นี่!
│
├── ⚙️ CORE COMPONENTS
│   ├── core.py
│   │   └── ระบบวาดหลัก
│   ├── gui_components.py
│   │   └── ส่วนประกอบ GUI
│   ├── config.py
│   │   └── จัดการ configuration
│   └── utils.py
│       └── ฟังก์ชันช่วยเหลือ
│
├── 🛠️ TOOLS
│   └── calibration_pattern.py
│       └── ระบบ Calibration
│
├── 📋 CONFIG FILES
│   ├── heartopia_config.json ⭐ (หลัก)
│   ├── heartopia_config_16_9.json
│   ├── heartopia_config_9_16.json
│   ├── heartopia_pro_config.json
│   ├── heartopia_smart_config.json
│   └── heartopia_index_config.json
│
├── 🎨 PALETTE FILES
│   ├── heartopia_palette.json ⭐ (หลัก)
│   ├── heartopia_palette_16_9.json
│   └── heartopia_palette_9_16.json
│
└── 📚 DOCUMENTATION
    ├── README.md (English)
    └── คู่มือการใช้งาน.md ⭐ (ไทย)
```

**🎯 เริ่มใช้งาน:**
```bash
python heartopia_painter/heartopia_painter.py
```

---

## 🤖 แผนที่ Bots

```
📁 src/
│
├── 🎛️ MAIN LAUNCHER
│   └── main_launcher.py ⭐
│       └── เมนูหลัก - เปิดได้ทุก Bot
│           ├── 🎨 Heartopia Painter
│           ├── 🎵 Music Bot
│           ├── ❄️ Snowflake Bot
│           └── 👆 Dual Click Bot
│
├── 🎵 MUSIC BOTS
│   ├── music_bot.py
│   │   └── CLI Version
│   └── music_bot_gui.py ⭐
│       └── GUI Version (แนะนำ)
│
├── ❄️ SNOWFLAKE BOTS
│   ├── snowflake_bot.py
│   │   └── CLI Version
│   └── snowflake_bot_gui.py ⭐
│       └── GUI Version (แนะนำ)
│
└── 👆 DUAL CLICK BOT
    └── dual_click_bot_gui.py
        └── Dual Click Bot
```

**🎯 เปิดเมนูหลัก:**
```bash
python src/main_launcher.py
```

---

## 📚 แผนที่เอกสารเพิ่มเติม

```
📁 docs/
│
├── 🎵 Music Bot
│   ├── README_MUSIC_BOT.md
│   │   └── CLI Version
│   └── README_MUSIC_BOT_GUI.md ⭐
│       └── GUI Version (แนะนำ)
│
├── ❄️ Snowflake Bot
│   └── README_SNOWFLAKE_BOT.md
│       └── คู่มือ Snowflake Bot
│
└── 🎨 GUI Components
    └── README_GUI.md
        └── คู่มือ GUI Components
```

---

## 🎵 แผนที่ MIDI Files

```
📁 midi/ (21 ไฟล์)
│
├── 🌍 สากล (16 ไฟล์)
│   ├── 7years.mid
│   ├── A Thousand Years.mid
│   ├── Beautiful Things.mid
│   ├── Before You Go.mid
│   ├── Blue.mid
│   ├── Can't Help Falling In Love.mid
│   ├── Dandelions.mid
│   ├── Enchanted.mid
│   ├── Golden hour.mid
│   ├── I Love You So.mid
│   ├── Love In The Dark.mid
│   ├── Nandemonaiya.mid
│   ├── Rewrite The Stars.mid
│   ├── Sparkle Your Name.mid
│   ├── Time Flows Ever Onward.mid
│   └── Until I Found You.mid
│
└── 🇹🇭 ไทย (5 ไฟล์)
    ├── กลัวว่าฉันจะไม่เสียใจ.mid
    ├── กาลครั้งหนึ่งบนโลก.mid
    ├── กาลครั้งหนึ่งบนโลก Guitar.mid
    ├── บุพเพสันนิวาส.mid
    ├── เพลงรัก.mid
    ├── เพลงรักเพลงแรก.mid
    └── รักแรกพบ.mid
```

**💡 Tip:** ใช้ผ่าน Music Bot GUI

---

## ⚡ แผนที่ Scripts

```
📁 scripts/
│
├── RUN_MUSIC_BOT.bat
│   └── รัน Music Bot โดยตรง
│
└── QUICK_START.txt
    └── คู่มือเริ่มต้นด่วน (Text)
```

---

## 🗄️ แผนที่ Legacy (ไฟล์เก่า)

```
📁 legacy/ (⚠️ ไม่แนะนำให้ใช้)
│
├── ⚠️ DEPRECATED FILES
│   ├── pixel_art_drawer.py
│   │   └── เก่า - ใช้ Heartopia Painter แทน
│   ├── pixel_art_drawer_gui.py
│   │   └── เก่า - ใช้ Heartopia Painter แทน
│   └── README_PIXEL_ART_DRAWER.md
│       └── คู่มือเก่า
│
└── 📚 DOCUMENTATION
    ├── README.md
    │   └── อธิบายว่าทำไมไฟล์เหล่านี้ถูกแทนที่
    └── README_OLD.md
        └── Backup README เดิมของโปรเจค
```

---

## 📦 แผนที่ Dependencies

```
📦 Root/
│
├── 🐍 Python Dependencies
│   ├── requirements.txt ⭐ (หลัก)
│   │   └── pip install -r requirements.txt
│   └── requirements_win32.txt
│       └── สำหรับ Windows เฉพาะ
│
├── 📦 Node.js Dependencies
│   ├── package.json
│   └── package-lock.json
│
└── 📁 Installed Packages
    ├── node_modules/
    │   └── Node.js packages
    └── .venv/ (ถ้ามี)
        └── Python virtual environment
```

---

## 🎯 Quick Navigation Map

```
┌───────────────────────────────────────────────────────────┐
│                     AutoHeart                             │
│                   Quick Navigation                        │
└───────────────────────────────────────────────────────────┘

🚀 START HERE
├─→ START_AUTOHEART.bat          # เปิดโปรแกรม
└─→ QUICKSTART.md                # อ่านคู่มือเริ่มด่วน

🎨 DRAWING
├─→ heartopia_painter/           # โฟลเดอร์หลัก
│   ├─→ heartopia_painter.py     # โปรแกรม
│   └─→ คู่มือการใช้งาน.md        # คู่มือ
└─→ Main Launcher → Heartopia Painter

🎵 MUSIC
├─→ src/music_bot_gui.py         # โปรแกรม
├─→ midi/                        # เพลง (21 ไฟล์)
└─→ docs/README_MUSIC_BOT_GUI.md # คู่มือ

❄️ SNOWFLAKE
├─→ src/snowflake_bot_gui.py     # โปรแกรม
└─→ docs/README_SNOWFLAKE_BOT.md # คู่มือ

📖 DOCUMENTATION
├─→ README.md                    # คู่มือหลัก
├─→ QUICKSTART.md                # เริ่มด่วน
├─→ FILE_STRUCTURE.md            # โครงสร้าง
├─→ INDEX.md                     # สารบัญ
├─→ CHANGELOG.md                 # บันทึกการเปลี่ยนแปลง
└─→ SUMMARY.md                   # สรุป

⚙️ CONFIG
└─→ heartopia_painter/*.json     # Config files

🗄️ OLD FILES
└─→ legacy/                      # ไฟล์เก่า (ไม่แนะนำ)
```

---

## 🧭 Navigation by Task

### ต้องการวาดภาพ:
```
START_AUTOHEART.bat
└─→ เลือก "🎨 Heartopia Painter"
    └─→ หรือ: python heartopia_painter/heartopia_painter.py
        └─→ อ่านคู่มือ: heartopia_painter/คู่มือการใช้งาน.md
```

### ต้องการเล่นเพลง:
```
START_AUTOHEART.bat
└─→ เลือก "🎵 Music Bot"
    └─→ หรือ: python src/music_bot_gui.py
        └─→ อ่านคู่มือ: docs/README_MUSIC_BOT_GUI.md
```

### ต้องการหาคู่มือ:
```
INDEX.md → สารบัญเอกสารทั้งหมด
├─→ QUICKSTART.md (มือใหม่)
├─→ README.md (ทั่วไป)
├─→ FILE_STRUCTURE.md (developer)
└─→ คู่มือเฉพาะใน docs/ และ heartopia_painter/
```

### ต้องการดูโครงสร้าง:
```
FILE_STRUCTURE.md → โครงสร้างละเอียด
└─→ DIRECTORY_MAP.md (ไฟล์นี้) → แผนที่ visual
```

---

## 🎯 Path Shortcuts

### บ่อยที่สุด:
- 🚀 `START_AUTOHEART.bat` - เริ่มโปรแกรม
- 🎨 `heartopia_painter/heartopia_painter.py` - วาดภาพ
- 🎵 `src/music_bot_gui.py` - เล่นเพลง
- 📖 `README.md` - คู่มือหลัก
- 🚀 `QUICKSTART.md` - เริ่มด่วน

### Config:
- ⚙️ `heartopia_painter/heartopia_config.json` - Config หลัก
- 🎨 `heartopia_painter/heartopia_palette.json` - Palette หลัก

### Documentation:
- 📑 `INDEX.md` - สารบัญ
- 📂 `FILE_STRUCTURE.md` - โครงสร้าง
- 📋 `CHANGELOG.md` - บันทึก

---

## 💡 Tips การนำทาง

### หาไฟล์เร็ว:
1. ดูที่ **Quick Navigation Map** ด้านบน
2. ใช้ `INDEX.md` สำหรับเอกสาร
3. ใช้ `FILE_STRUCTURE.md` สำหรับโครงสร้าง

### ไม่รู้จะเริ่มที่ไหน:
```
1. อ่าน QUICKSTART.md
2. ลอง START_AUTOHEART.bat
3. เลือก Bot ที่สนใจ
4. อ่านคู่มือของ Bot นั้น
```

### หาข้อมูลเฉพาะ:
- **Heartopia Painter:** `heartopia_painter/คู่มือการใช้งาน.md`
- **Music Bot:** `docs/README_MUSIC_BOT_GUI.md`
- **Config Files:** `heartopia_painter/*.json`

---

## 🗺️ สรุป - ไปไหนดี?

| ต้องการ... | ไปที่... |
|------------|---------|
| เริ่มโปรแกรม | `START_AUTOHEART.bat` |
| วาดภาพ | `heartopia_painter/` |
| เล่นเพลง | `src/music_bot_gui.py` |
| อ่านคู่มือ | `README.md` หรือ `QUICKSTART.md` |
| หาเอกสาร | `INDEX.md` |
| ดูโครงสร้าง | `FILE_STRUCTURE.md` |
| แก้ config | `heartopia_painter/*.json` |
| หา MIDI | `midi/` |
| ดูไฟล์เก่า | `legacy/` (ไม่แนะนำ) |

---

**🎯 พร้อมแล้ว?** เริ่มจาก `START_AUTOHEART.bat` เลย! 🚀
