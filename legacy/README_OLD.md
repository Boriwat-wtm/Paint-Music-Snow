# 🎹 AutoHeart Bot Collection

ชุดเครื่องมือ Bot สำหรับเล่นเพลงและทำงานอัตโนมัติ

## 📂 โครงสร้างโปรเจค

```
AutoHeart/
├── 📁 src/              # ไฟล์ Python Bot ทั้งหมด
│   ├── music_bot.py
│   ├── music_bot_gui.py
│   ├── snowflake_bot.py
│   ├── snowflake_bot_gui.py
│   └── dual_click_bot_gui.py
│
├── 📚 docs/             # เอกสารคู่มือการใช้งาน
│   ├── README_MUSIC_BOT.md
│   ├── README_MUSIC_BOT_GUI.md
│   ├── README_SNOWFLAKE_BOT.md
│   └── README_GUI.md
│
├── ⚡ scripts/          # Scripts และไฟล์ Batch สำหรับรันโปรแกรม
│   ├── RUN_MUSIC_BOT.bat
│   └── QUICK_START.txt
│
├── 🎵 midi/             # ไฟล์ MIDI สำหรับเล่นเพลง (21 ไฟล์)
│
└── 📄 Config Files      # ไฟล์ config (requirements.txt, package.json)
```

## 🚀 วิธีใช้งานเร็ว

### ติดตั้ง Dependencies
```bash
pip install -r requirements.txt
```

### เปิดโปรแกรม (แนะนำ)
**Double-click ที่ไฟล์:**
```
START_AUTOHEART.bat
```

จะเปิดหน้าเมนูหลักที่มีปุ่มเลือก Bot ต่างๆ:
- 🎵 **Music Bot** - เล่นเพลง MIDI อัตโนมัติ
- ❄️ **Snowflake Bot** - จับหน้าจอและกดปุ่มหิมะ
- 👆 **Dual Click Bot** - คลิกสองจุดรวดเร็ว

### เปิดแบบ Command Line (สำหรับขั้นสูง)
```bash
# Main Launcher
python src/main_launcher.py

# หรือเปิดแต่ละ Bot โดยตรง
python src/music_bot.py
python src/music_bot_gui.py
python src/snowflake_bot_gui.py
python src/dual_click_bot_gui.py
```

## 📖 เอกสารเพิ่มเติม

ดูรายละเอียดเพิ่มเติมในโฟลเดอร์ `docs/`:
- **Music Bot**: [docs/README_MUSIC_BOT.md](docs/README_MUSIC_BOT.md)
- **Music Bot GUI**: [docs/README_MUSIC_BOT_GUI.md](docs/README_MUSIC_BOT_GUI.md)
- **Snowflake Bot**: [docs/README_SNOWFLAKE_BOT.md](docs/README_SNOWFLAKE_BOT.md)

## 🎵 MIDI Files

โฟลเดอร์ `midi/` มีไฟล์เพลง MIDI 21 ไฟล์พร้อมใช้งาน

---

Made with ❤️ by AutoHeart Team
