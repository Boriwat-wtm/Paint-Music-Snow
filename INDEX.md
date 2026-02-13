# 📖 AutoHeart - สารบัญเอกสารทั้งหมด

> รวมลิงก์เอกสารทั้งหมดในที่เดียว เพื่อให้หาข้อมูลได้ง่ายขึ้น

---

## 🎯 เอกสารหลัก (ควรอ่านก่อน)

| เอกสาร | รายละเอียด | สำหรับใคร |
|--------|-----------|----------|
| [📖 README.md](README.md) | คู่มือโปรเจคหลัก - ภาพรวมทั้งหมด | ทุกคน ⭐ |
| [🚀 QUICKSTART.md](QUICKSTART.md) | เริ่มใช้งานด่วน 3 ขั้นตอน | มือใหม่ |
| [📂 FILE_STRUCTURE.md](FILE_STRUCTURE.md) | โครงสร้างไฟล์และโฟลเดอร์ทั้งหมด | Developer |
| [📑 INDEX.md](INDEX.md) | ไฟล์นี้ - สารบัญเอกสาร | ทุกคน |

---

## 🎨 Heartopia Painter

### เอกสารหลัก:
| เอกสาร | ภาษา | รายละเอียด |
|--------|------|-----------|
| [คู่มือการใช้งาน.md](heartopia_painter/คู่มือการใช้งาน.md) | 🇹🇭 ไทย | คู่มือฉบับเต็ม - แนะนำ! ⭐ |
| [README.md](heartopia_painter/README.md) | 🇬🇧 English | Full documentation |

### ไฟล์สำคัญ:
- `heartopia_painter.py` - โปรแกรมหลัก
- `core.py` - ระบบ core
- `gui_components.py` - GUI
- `config.py` - จัดการ config
- `utils.py` - ฟังก์ชันช่วยเหลือ

### Config Files:
| ไฟล์ | วัตถุประสงค์ |
|-----|-------------|
| `heartopia_config.json` | Config หลัก (ใช้บ่อยที่สุด) |
| `heartopia_config_16_9.json` | สำหรับ aspect ratio 16:9 |
| `heartopia_config_9_16.json` | สำหรับ aspect ratio 9:16 |
| `heartopia_pro_config.json` | โหมด Pro |
| `heartopia_smart_config.json` | โหมด Smart Drawing |
| `heartopia_index_config.json` | โหมด Index Pattern |

### Palette Files:
| ไฟล์ | วัตถุประสงค์ |
|-----|-------------|
| `heartopia_palette.json` | Palette หลัก |
| `heartopia_palette_16_9.json` | สำหรับ 16:9 |
| `heartopia_palette_9_16.json` | สำหรับ 9:16 |

---

## 🎵 Music Bot

### เอกสาร:
| เอกสาร | รายละเอียด |
|--------|-----------|
| [README_MUSIC_BOT.md](docs/README_MUSIC_BOT.md) | Music Bot แบบ CLI |
| [README_MUSIC_BOT_GUI.md](docs/README_MUSIC_BOT_GUI.md) | Music Bot แบบ GUI (แนะนำ) ⭐ |

### ไฟล์สำคัญ:
- `src/music_bot.py` - CLI version
- `src/music_bot_gui.py` - GUI version (แนะนำ)

### MIDI Files:
- โฟลเดอร์ `midi/` มี 21 ไฟล์เพลงพร้อมใช้

---

## ❄️ Snowflake Bot

### เอกสาร:
| เอกสาร | รายละเอียด |
|--------|-----------|
| [README_SNOWFLAKE_BOT.md](docs/README_SNOWFLAKE_BOT.md) | คู่มือ Snowflake Bot |

### ไฟล์สำคัญ:
- `src/snowflake_bot.py` - CLI version
- `src/snowflake_bot_gui.py` - GUI version (แนะนำ)

---

## 👆 Dual Click Bot

### ไฟล์สำคัญ:
- `src/dual_click_bot_gui.py` - Dual Click Bot

### เอกสาร:
- อ่าน comments ใน code
- ดู GUI tooltips

---

## 🎛️ Main Launcher

### ไฟล์สำคัญ:
- `src/main_launcher.py` - เมนูหลักเปิดทุก Bot
- `START_AUTOHEART.bat` - Batch file สำหรับรัน

---

## 📚 เอกสารเพิ่มเติม

### GUI Components:
| เอกสาร | รายละเอียด |
|--------|-----------|
| [README_GUI.md](docs/README_GUI.md) | คู่มือ GUI Components |

---

## 🗄️ Legacy Files (ไม่แนะนำ)

### เอกสารเก่า:
| เอกสาร | สถานะ |
|--------|-------|
| [legacy/README.md](legacy/README.md) | อธิบายไฟล์เก่า - ทำไมถูกแทนที่ |
| [legacy/README_PIXEL_ART_DRAWER.md](legacy/README_PIXEL_ART_DRAWER.md) | คู่มือ Pixel Art Drawer (เก่า) ⚠️ |

**หมายเหตุ:** ไฟล์เหล่านี้ถูกแทนที่ด้วย Heartopia Painter แล้ว

---

## 📦 Configuration & Dependencies

### Python:
| ไฟล์ | รายละเอียด |
|-----|-----------|
| `requirements.txt` | Python dependencies (หลัก) |
| `requirements_win32.txt` | Python dependencies (Windows) |

### Node.js:
| ไฟล์ | รายละเอียด |
|-----|-----------|
| `package.json` | Node.js dependencies |

---

## 🎯 แนะนำการอ่าน

### สำหรับมือใหม่:
1. [🚀 QUICKSTART.md](QUICKSTART.md) - เริ่มที่นี่!
2. [📖 README.md](README.md) - ภาพรวมโปรเจค
3. คู่มือเฉพาะ Bot ที่ต้องการใช้

### สำหรับผู้ใช้ทั่วไป:
1. [📖 README.md](README.md) - ภาพรวม
2. [คู่มือการใช้งาน Heartopia Painter](heartopia_painter/คู่มือการใช้งาน.md)
3. [README_MUSIC_BOT_GUI.md](docs/README_MUSIC_BOT_GUI.md)

### สำหรับ Developer:
1. [📂 FILE_STRUCTURE.md](FILE_STRUCTURE.md) - โครงสร้างโปรเจค
2. Source code ใน `src/` และ `heartopia_painter/`
3. Config files (JSON)

---

## 🔍 ค้นหาเอกสาร

### ต้องการ...
- **วาดภาพ?** → [คู่มือ Heartopia Painter](heartopia_painter/คู่มือการใช้งาน.md)
- **เล่นเพลง?** → [คู่มือ Music Bot](docs/README_MUSIC_BOT_GUI.md)
- **จับหิมะ?** → [คู่มือ Snowflake Bot](docs/README_SNOWFLAKE_BOT.md)
- **เริ่มใช้งานด่วน?** → [QUICKSTART.md](QUICKSTART.md)
- **ดูโครงสร้าง?** → [FILE_STRUCTURE.md](FILE_STRUCTURE.md)
- **Config ต่างๆ?** → ไฟล์ .json ในแต่ละโฟลเดอร์

---

## 📝 สรุป

### เอกสารสำคัญที่สุด 5 อันดับแรก:
1. ⭐ [README.md](README.md) - คู่มือหลัก
2. ⭐ [QUICKSTART.md](QUICKSTART.md) - เริ่มด่วน
3. ⭐ [คู่มือ Heartopia Painter](heartopia_painter/คู่มือการใช้งาน.md)
4. ⭐ [FILE_STRUCTURE.md](FILE_STRUCTURE.md) - โครงสร้าง
5. ⭐ [Music Bot GUI](docs/README_MUSIC_BOT_GUI.md)

---

**🎯 เริ่มต้นใช้งาน:** Double-click `START_AUTOHEART.bat`

**📖 อ่านเอกสาร:** เริ่มจาก [QUICKSTART.md](QUICKSTART.md)
