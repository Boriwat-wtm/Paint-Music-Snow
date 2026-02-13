"""
Snowflake Auto-Clicker Bot
โปรแกรมจับหน้าจอและกดปุ่มหิมะอัตโนมัติ
"""

import cv2
import numpy as np
import pyautogui
import time
from PIL import ImageGrab
import threading
import keyboard

class SnowflakeBot:
    def __init__(self):
        self.running = False
        self.paused = False
        self.clicks = 0
        self.detection_region = None  # จะกำหนดพื้นที่สแกนเอง
        
        # ตั้งค่าความเร็วในการคลิก
        pyautogui.FAILSAFE = True  # เลื่อนเมาส์ไปมุมซ้ายบนเพื่อหยุดฉุกเฉิน
        pyautogui.PAUSE = 0.01  # ลดดีเลย์ให้น้อยที่สุด
        
        print("🎮 Snowflake Auto-Clicker Bot เริ่มต้นแล้ว!")
        print("=" * 50)
        print("คำสั่ง:")
        print("  F6  - เริ่ม/หยุดการทำงาน")
        print("  F7  - หยุดชั่วคราว/ทำงานต่อ")
        print("  F8  - กำหนดพื้นที่สแกน")
        print("  ESC - ออกจากโปรแกรม")
        print("=" * 50)
    
    def set_detection_region(self):
        """กำหนดพื้นที่ที่ต้องการสแกนหาปุ่มหิมะ"""
        print("\n📍 กำหนดพื้นที่สแกน:")
        print("1. เลื่อนเมาส์ไปที่มุมซ้ายบนของพื้นที่เกม แล้วกด SPACE")
        
        keyboard.wait('space')
        x1, y1 = pyautogui.position()
        print(f"   ✓ มุมซ้ายบน: ({x1}, {y1})")
        
        print("2. เลื่อนเมาส์ไปที่มุมขวาล่างของพื้นที่เกม แล้วกด SPACE")
        keyboard.wait('space')
        x2, y2 = pyautogui.position()
        print(f"   ✓ มุมขวาล่าง: ({x2}, {y2})")
        
        self.detection_region = (min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))
        print(f"✅ กำหนดพื้นที่สแกนเรียบร้อย: {self.detection_region}")
        print("   กด F6 เพื่อเริ่มการทำงาน\n")
    
    def capture_screen(self):
        """จับภาพหน้าจอในพื้นที่ที่กำหนด"""
        if self.detection_region:
            x, y, w, h = self.detection_region
            screenshot = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        else:
            screenshot = ImageGrab.grab()
        
        # แปลงเป็น numpy array สำหรับ OpenCV
        return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    
    def detect_snowflake_buttons(self, img):
        """ตรวจจับปุ่มหิมะบนหน้าจอ"""
        # แปลงเป็น HSV เพื่อตรวจจับสีฟ้าของปุ่มหิมะ
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # ช่วงสีฟ้าของปุ่มหิมะ (ปรับตามรูปที่ให้มา)
        # สีฟ้าอ่อน/ขาวของปุ่มหิมะ
        lower_blue = np.array([80, 30, 180])
        upper_blue = np.array([110, 255, 255])
        
        # สร้าง mask
        mask = cv2.inRange(hsv, lower_blue, upper_blue)
        
        # ลด noise
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        # หา contours (รูปร่างของปุ่ม)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        buttons = []
        for contour in contours:
            area = cv2.contourArea(contour)
            # กรองเฉพาะปุ่มที่มีขนาดใหญ่พอ
            if area > 500:  # ปรับค่านี้ตามขนาดปุ่มจริง
                x, y, w, h = cv2.boundingRect(contour)
                # ตรวจสอบว่าเป็นรูปสี่เหลี่ยมจัตุรัสพอสมควร
                aspect_ratio = float(w) / h
                if 0.7 < aspect_ratio < 1.3:  # ใกล้เคียงสี่เหลี่ยมจัตุรัส
                    center_x = x + w // 2
                    center_y = y + h // 2
                    buttons.append((center_x, center_y, area))
        
        return buttons
    
    def click_buttons(self, buttons):
        """กดปุ่มทั้งหมดที่ตรวจพบ"""
        if not buttons:
            return
        
        # เรียงตามขนาด (area) จากใหญ่ไปเล็ก
        buttons.sort(key=lambda x: x[2], reverse=True)
        
        for x, y, area in buttons:
            if not self.running or self.paused:
                break
            
            # คำนวณตำแหน่งจริงบนหน้าจอ
            if self.detection_region:
                screen_x = self.detection_region[0] + x
                screen_y = self.detection_region[1] + y
            else:
                screen_x, screen_y = x, y
            
            # คลิก
            pyautogui.click(screen_x, screen_y)
            self.clicks += 1
    
    def run(self):
        """เริ่มการทำงานของ bot"""
        print("\n🚀 เริ่มการทำงาน! จับหิมะอัตโนมัติ...")
        print("   (กด F7 เพื่อหยุดชั่วคราว, F6 เพื่อหยุดสนิท)\n")
        
        self.running = True
        self.clicks = 0
        start_time = time.time()
        
        while self.running:
            if self.paused:
                time.sleep(0.1)
                continue
            
            try:
                # จับภาพหน้าจอ
                screen = self.capture_screen()
                
                # ตรวจจับปุ่มหิมะ
                buttons = self.detect_snowflake_buttons(screen)
                
                # กดปุ่มทั้งหมดที่พบ
                if buttons:
                    self.click_buttons(buttons)
                    
                    # แสดงสถานะ
                    elapsed = time.time() - start_time
                    clicks_per_sec = self.clicks / elapsed if elapsed > 0 else 0
                    print(f"\r⚡ คลิกแล้ว: {self.clicks} ครั้ง | ความเร็ว: {clicks_per_sec:.1f} คลิก/วินาที | พบปุ่ม: {len(buttons)}", end='')
                
            except Exception as e:
                print(f"\n❌ เกิดข้อผิดพลาด: {e}")
                continue
        
        print(f"\n\n✅ หยุดการทำงาน! คลิกทั้งหมด: {self.clicks} ครั้ง")
    
    def start(self):
        """เริ่ม bot thread"""
        if not self.detection_region:
            print("\n⚠️  กรุณากำหนดพื้นที่สแกนก่อน (กด F8)")
            return
        
        if not self.running:
            bot_thread = threading.Thread(target=self.run)
            bot_thread.daemon = True
            bot_thread.start()
    
    def stop(self):
        """หยุด bot"""
        if self.running:
            self.running = False
            print("\n\n⏹️  หยุดการทำงาน...")
    
    def toggle_pause(self):
        """สลับหยุดชั่วคราว/ทำงานต่อ"""
        if self.running:
            self.paused = not self.paused
            if self.paused:
                print("\n\n⏸️  หยุดชั่วคราว (กด F7 เพื่อทำงานต่อ)")
            else:
                print("\n\n▶️  ทำงานต่อ!\n")


def main():
    bot = SnowflakeBot()
    
    # ตั้งค่า hotkeys
    keyboard.add_hotkey('f6', lambda: bot.start() if not bot.running else bot.stop())
    keyboard.add_hotkey('f7', bot.toggle_pause)
    keyboard.add_hotkey('f8', bot.set_detection_region)
    
    print("\n💡 เริ่มต้นด้วยการกด F8 เพื่อกำหนดพื้นที่สแกน")
    print("   (กดที่ตำแหน่งมุมซ้ายบนและมุมขวาล่างของพื้นที่เกม)\n")
    
    # รอคำสั่งจากผู้ใช้
    keyboard.wait('esc')
    
    bot.stop()
    print("\n👋 ปิดโปรแกรม... ขอบคุณที่ใช้งาน!")


if __name__ == "__main__":
    main()
