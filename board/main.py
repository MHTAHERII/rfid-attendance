from machine import Pin, SPI
import time
import urequests
from mfrc522 import MFRC522

# ----------- تنظیمات سرور Flask -----------
SERVER_URL = "http://192.168.181.48:5000/scan"  # آی‌پی سرور Flask را اینجا ست کن

# ----------- تنظیم پایه‌های LED -----------
green = Pin(25, Pin.OUT)
red   = Pin(26, Pin.OUT)

def blink(pin, n=1, on=0.12, off=0.12):
    for _ in range(n):
        pin.value(1)
        time.sleep(on)
        pin.value(0)
        time.sleep(off)

# ----------- راه‌اندازی RFID با متد قدیمی و تست شده شما -----------
spi = SPI(2, baudrate=2_500_000, polarity=0, phase=0,
          sck=Pin(18), mosi=Pin(23), miso=Pin(19))
rdr = MFRC522(spi, gpioRst=22, gpioCs=5)

def uid_hex(raw_uid):
    return "0x%02x%02x%02x%02x" % (raw_uid[0], raw_uid[1], raw_uid[2], raw_uid[3])

print("سیستم حضور و غیاب نیو لایف هلدینگ آماده است...")
green.value(0)
red.value(0)

last_uid = None
last_ms = 0

# ----------- حلقه اصلی برنامه -----------
while True:
    # بررسی حضور کارت
    stat, _ = rdr.request(rdr.REQIDL)
    if stat != rdr.OK:
        time.sleep(0.05)
        continue

    # خواندن کد کارت (UID)
    stat, raw_uid = rdr.anticoll()
    if stat != rdr.OK:
        time.sleep(0.05)
        continue

    uid = uid_hex(raw_uid)
    now = time.ticks_ms()

    # جلوگیری از تکرار سریع (آنتی‌بانس ۱.۵ ثانیه‌ای)
    if uid == last_uid and time.ticks_diff(now, last_ms) < 1500:
        time.sleep(0.05)
        continue
    last_uid, last_ms = uid, now

    print("Card Detected! UID:", uid)

    # ارسال کد کارت به بک‌اند Flask
    try:
        payload = {"uid": uid}
        response = urequests.post(SERVER_URL, json=payload)
        
        if response.status_code == 200:
            response.close()
            blink(green, n=2) # دو چشمک سبز: ثبت موفقیت‌آمیز در دیتابیس و ارسال بات
            print("Server Success: OK")
        else:
            response.close()
            blink(red, n=3) # سه چشمک قرمز: ارور کدهای HTTP (مثلا ۴۰۴ یا ۵۰۰ سرور)
            print("Server HTTP Error:", response.status_code)
            
    except Exception as e:
        print("Network/Server disconnected:", e)
        blink(red, n=3) # سه چشمک قرمز: شبکه قطع است یا سرور Flask روشن نیست

    time.sleep(0.2)
