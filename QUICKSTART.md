# 🚀 Quick Start Guide - AutoHeart

> เริ่มใช้งาน AutoHeart ในไม่กี่นาที!

---

## ⚡ เริ่มด่วน 3 ขั้นตอน

### 1️⃣ ติดตั้ง Dependencies
```bash
pip install -r requirements.txt
```

### 2️⃣ เปิดโปรแกรม
**วิธีที่ง่ายที่สุด:**
```
📁 Double-click: START_AUTOHEART.bat
```

### 3️⃣ เลือก Bot ที่ต้องการ
- 🎨 Heartopia Painter - วาดภาพในเกม
- 🎵 Music Bot - เล่นเพลง MIDI
- ❄️ Snowflake Bot - Bot หิมะ
- 👆 Dual Click Bot - คลิกรวดเร็ว

---

## 🎨 เริ่มใช้งาน Heartopia Painter

### ขั้นตอน 1: เตรียมรูปภาพ
- รองรับไฟล์ PNG, JPG
- ขนาดแนะนำ: ไม่เกิน 100x100 พิกเซล
- สีที่ชัดเจน

### ขั้นตอน 2: Calibrate
1. เปิด Heartopia Painter
2. คลิก "Calibrate"
3. ทำตามคำแนะนำ

### ขั้นตอน 3: โหลดรูปและวาด!
1. คลิก "Load Image"
2. เลือกรูปภาพ
3. คลิก "Start Draw"
4. รอให้วาดเสร็จ ✨

**💡 Tip:** อ่านคู่มือฉบับเต็มที่ [heartopia_painter/คู่มือการใช้งาน.md](heartopia_painter/คู่มือการใช้งาน.md)

---

## 🎵 เริ่มใช้งาน Music Bot

### ขั้นตอน 1: เตรียมไฟล์ MIDI
- มีไฟล์เพลงตัวอย่างใน `midi/` (21 ไฟล์)
- หรือเพิ่มไฟล์ MIDI ของคุณเอง

### ขั้นตอน 2: เปิด Music Bot
```bash
python src/music_bot_gui.py
```

### ขั้นตอน 3: เล่นเพลง
1. คลิก "Browse MIDI"
2. เลือกเพลง
3. ปรับ Tempo/Transpose (ถ้าต้องการ)
4. คลิก "Start"

**💡 Tip:** อ่านคู่มือที่ [docs/README_MUSIC_BOT_GUI.md](docs/README_MUSIC_BOT_GUI.md)

---

## ❄️ เริ่มใช้งาน Snowflake Bot

### ขั้นตอน 1: เปิด Bot
```bash
python src/snowflake_bot_gui.py
```

### ขั้นตอน 2: ตั้งค่า
1. กำหนดพื้นที่จับภาพ
2. ปรับ threshold
3. กำหนดตำแหน่งปุ่ม

### ขั้นตอน 3: เริ่มทำงาน
1. คลิก "Start"
2. Bot จะจับหน้าจออัตโนมัติ

**💡 Tip:** อ่านคู่มือที่ [docs/README_SNOWFLAKE_BOT.md](docs/README_SNOWFLAKE_BOT.md)

---

## 👆 เริ่มใช้งาน Dual Click Bot

### ขั้นตอน 1: เปิด Bot
```bash
python src/dual_click_bot_gui.py
```

### ขั้นตอน 2: กำหนดจุดคลิก
1. กดปุ่ม "Set Point 1"
2. คลิกที่จุดแรก
3. กดปุ่ม "Set Point 2"
4. คลิกที่จุดที่สอง

### ขั้นตอน 3: เริ่มคลิก
1. กด "Start" (หรือใช้ Hotkey)
2. Bot จะคลิกสลับกันเร็วๆ

---

## 🔧 แก้ปัญหาเบื้องต้น

### ปัญหา: ติดตั้ง dependencies ไม่ได้
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt --user
```

### ปัญหา: โปรแกรมไม่เปิด
1. ตรวจสอบว่าติดตั้ง Python 3.7+ แล้ว
2. ลองรันด้วย command line เพื่อดู error
3. ตรวจสอบว่าอยู่ในโฟลเดอร์ที่ถูกต้อง

### ปัญหา: Bot ทำงานช้า
1. ปิดโปรแกรมอื่นที่ไม่จำเป็น
2. ปรับ settings ในไฟล์ config
3. ลด delay time

### ปัญหา: สีไม่ตรง (Heartopia Painter)
1. ลอง Calibrate ใหม่
2. ตรวจสอบ brightness/contrast ของจอ
3. แก้ไข palette ในไฟล์ config

---

## 📚 เอกสารเพิ่มเติม

### คู่มือหลัก:
- [📖 README.md](README.md) - คู่มือโปรเจคฉบับเต็ม
- [📂 FILE_STRUCTURE.md](FILE_STRUCTURE.md) - โครงสร้างไฟล์ทั้งหมด

### คู่มือ Heartopia Painter:
- [📖 คู่มือภาษาไทย](heartopia_painter/คู่มือการใช้งาน.md)
- [📖 English Guide](heartopia_painter/README.md)

### คู่มือ Bot อื่นๆ:
- [📖 Music Bot GUI](docs/README_MUSIC_BOT_GUI.md)
- [📖 Snowflake Bot](docs/README_SNOWFLAKE_BOT.md)
- [📖 GUI Components](docs/README_GUI.md)

---

## ⌨️ Keyboard Shortcuts

### ทั่วไป:
- `Ctrl + C` - หยุดโปรแกรมทันที
- เลื่อนเมาส์ไปมุมซ้ายบน - Emergency Stop (Failsafe)

### Heartopia Painter:
- ดูใน GUI ของโปรแกรม

### Music Bot:
- `Space` - Pause/Resume (บางโหมด)

---

## 💡 Tips & Tricks

### Heartopia Painter:
- ✨ ใช้โหมด Smart Drawing เพื่อข้ามพิกเซลซ้ำ
- ✨ ปรับ delay ให้น้อยลงถ้าเน็ตดี
- ✨ Save config หลังจาก Calibrate
- ✨ ใช้รูปที่มีสีไม่เกิน 50 สี

### Music Bot:
- 🎵 เริ่มด้วย Tempo 1.0 ก่อนปรับ
- 🎵 ใช้ Transpose เพื่อเปลี่ยน key
- 🎵 ทดสอบ MIDI file ก่อนเล่นจริง

### ทั่วไป:
- 💡 เปิดแต่ละ Bot ในหน้าต่างแยกได้
- 💡 Save settings ก่อนปิดโปรแกรม
- 💡 อ่านคู่มือก่อนใช้งานครั้งแรก

---

## 🎯 เป้าหมายถัดไป

### หลังจากทำขั้นตอนพื้นฐานแล้ว:
1. ✅ ลองปรับแต่ง config files
2. ✅ สำรวจฟีเจอร์ขั้นสูง
3. ✅ สร้าง template รูปของคุณเอง
4. ✅ เพิ่มเพลง MIDI ใหม่ๆ

---

## 🆘 ต้องการความช่วยเหลือ?

### อ่านเอกสารเหล่านี้:
1. [README.md](README.md) - คู่มือหลัก
2. [FILE_STRUCTURE.md](FILE_STRUCTURE.md) - โครงสร้างไฟล์
3. คู่มือเฉพาะใน `docs/`

### ไม่เจอคำตอบ?
- ตรวจสอบ error message
- อ่าน comments ใน code
- ลองค้นหาใน GitHub Issues

---

**🎯 พร้อมแล้ว?** กลับไปที่ขั้นตอนที่ 1 และเริ่มเลย! 🚀
