import sqlite3
import asyncio
import threading
import os
from dotenv import load_dotenv
from balethon import Client
from balethon.objects import ReplyKeyboard
from balethon.conditions import private, equals
from datetime import datetime

# بارگذاری متغیرهای محیطی از فایل .env
load_dotenv()

# ----------------- تنظیمات اصلی -----------------
# این مقادیر از فایل .env خوانده می‌شوند (فایل .env در گیتهاب آپلود نمی‌شود)
TOKEN = os.getenv("TOKEN")
ADMIN_IDS = {int(uid.strip()) for uid in os.getenv("ADMIN_IDS", "").split(",") if uid.strip()}
GROUP_CHAT_ID = int(os.getenv("GROUP_CHAT_ID"))
DB_NAME = os.getenv("DB_NAME", "study_room.db")

bot = Client(TOKEN)
user_states = {}


# ----------------- منوی اصلی ربات -----------------
def main_menu():
    return ReplyKeyboard(
        ["➕ افزودن دانش‌آموز"],
        ["❌ حذف دانش‌آموز"],
        ["📋 لیست دانش‌آموزان"]
    )


# ----------------- تابع بررسی ادمین بودن -----------------
def is_admin(chat_id):
    return chat_id in ADMIN_IDS


# ----------------- ارسال خودکار ترددها به گروه بله -----------------
# async def check_outbox_loop():
#     """این تابع هر ۳ ثانیه اوت‌باکس را چک کرده و پیام‌ها را به گروه می‌فرستد"""
#     while True:
#         try:
#             # استفاده از timeout برای جلوگیری از قفل شدن دیتابیس
#             conn = sqlite3.connect(DB_NAME, timeout=20)
#             cursor = conn.cursor()
#
#             # پیدا کردن پیام‌های ارسال نشده
#             cursor.execute("SELECT id, text FROM outbox WHERE sent = 0 ORDER BY id ASC")
#             messages = cursor.fetchall()
#
#             for msg_id, text in messages:
#                 try:
#                     # ارسال به گروه پانسیون
#                     await bot.send_message(GROUP_CHAT_ID, text)
#
#                     # آپدیت وضعیت در دیتابیس
#                     ts_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if 'datetime' in globals() else ""
#                     cursor.execute("UPDATE outbox SET sent = 1, sent_at = ? WHERE id = ?", (ts_now, msg_id))
#                     conn.commit()
#                 except Exception as send_error:
#                     print(f"خطا در ارسال پیام به گروه بله: {send_error}")
#
#             conn.close()
#         except Exception as db_error:
#             print(f"خطا در خواندن دیتابیس: {db_error}")
#
#         await asyncio.sleep(3)
async def check_outbox_loop():
    """این تابع هر ۳ ثانیه اوت‌باکس را چک کرده و پیام‌ها را به گروه می‌فرستد"""
    print("🔍 [LOG] لوپ بررسی اوت‌باکس رسماً استارت خورد و داره اجرا میشه...")

    while True:
        try:
            print(f"📅 [LOG] در حال اتصال به دیتابیس در مسیر: {DB_NAME}")
            conn = sqlite3.connect(DB_NAME, timeout=20)
            cursor = conn.cursor()

            # پیدا کردن پیام‌های ارسال نشده
            cursor.execute("SELECT id, text FROM outbox WHERE sent = 0 ORDER BY id ASC")
            messages = cursor.fetchall()

            print(f"📊 [LOG] تعداد پیام‌های منتظر ارسال در صف: {len(messages)}")

            for msg_id, text in messages:
                print(f"✉️ [LOG] تلاش برای ارسال پیام شناسه {msg_id} با متن: {text}")
                print(f"👥 [LOG] هدف ارسال (GROUP_CHAT_ID): {GROUP_CHAT_ID}")

                try:
                    # ارسال به گروه پانسیون
                    await bot.send_message(GROUP_CHAT_ID, text)
                    print(f"🚀 [LOG] پیام {msg_id} با موفقیت به بله شلیک شد!")

                    # آپدیت وضعیت در دیتابیس
                    ts_now = datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S") if 'datetime' in globals() else "2026-07-03 15:00:00"
                    cursor.execute("UPDATE outbox SET sent = 1, sent_at = ? WHERE id = ?", (ts_now, msg_id))
                    conn.commit()
                    print(f"💾 [LOG] وضعیت پیام {msg_id} در دیتابیس به sent=1 تغییر یافت.")

                except Exception as send_error:
                    print(f"❌ [ERROR] خطا در ارسال پیام به گروه بله: {send_error}")

            conn.close()
            print("🔒 [LOG] اتصال دیتابیس موقتاً بسته شد. ۳ ثانیه استراحت...")

        except Exception as db_error:
            print(f"❌ [ERROR] خطا در خواندن یا پردازش دیتابیس: {db_error}")

        await asyncio.sleep(3)

# ----------------- هندلرهای دکمه‌های اصلی -----------------

@bot.on_command(private, name="start")
async def start(*, message):
    if not is_admin(message.chat.id):
        await message.reply("❌ شما دسترسی به این پنل را ندارید.")
        return
    await message.reply("به پنل مدیریت خوش اومدی \n یکی از گزینه هارو انتخاب کن ", main_menu())


@bot.on_message(private & equals("➕ افزودن دانش‌آموز"))
async def add_student(message):
    if not is_admin(message.chat.id): return
    await message.reply("نام و نام خانوادگی دانش‌آموز را وارد کنید:")
    user_states[message.chat.id] = "wait_name"


@bot.on_message(private & equals("❌ حذف دانش‌آموز"))
async def delete_student(message):
    if not is_admin(message.chat.id): return
    user_states[message.chat.id] = "wait_delete_id"
    # اصلاح متن راهنما: چون بر اساس UID حذف می‌کنید
    await message.reply("کد UID کارت دانش‌آموز مورد نظر را برای حذف بفرستید:")


@bot.on_message(private & equals("📋 لیست دانش‌آموزان"))
async def list_students(message):
    if not is_admin(message.chat.id): return

    conn = sqlite3.connect(DB_NAME, timeout=20)
    cursor = conn.cursor()
    cursor.execute("SELECT name, rfid_uid FROM students")
    students = cursor.fetchall()
    conn.close()

    if not students:
        await message.reply("هیچ دانش‌آموزی ثبت نشده است.")
    else:
        text = "📋 لیست دانش‌آموزان:\n\n"
        for s in students:
            text += f"• {s[0]} | کد کارت: {s[1]}\n"
        await message.reply(text)


# ----------------- هندلر مدیریت وضعیت‌ها (FSM) -----------------
# این هندلر طبق اصول بالهتون حتماً باید پایین دکمه‌های بالا باشد
@bot.on_message(private)
async def on_message(message):
    user_id = message.chat.id
    if not is_admin(user_id): return

    state = user_states.get(user_id)
    if not state:
        await message.reply("یکی از گزینه‌ها را انتخاب کن:", main_menu())
        return

    conn = sqlite3.connect(DB_NAME, timeout=20)
    cursor = conn.cursor()

    # مرحله اول افزودن: دریافت نام
    if state == "wait_name":
        student_name = message.text.strip()
        user_states[user_id] = {
            "state": "wait_rfid",
            "name": student_name
        }
        await message.reply(f"نام «{student_name}» موقتاً ثبت شد.\nحالا کد UID کارت را بفرستید:")
        conn.close()
        return

    # مرحله دوم افزودن: دریافت UID و ذخیره نهایی
    if isinstance(state, dict) and state["state"] == "wait_rfid":
        student_uid = message.text.strip().upper()
        student_name = state["name"]

        # بررسی تکراری نبودن کارت
        cursor.execute("SELECT id FROM students WHERE rfid_uid = ?", (student_uid,))
        if cursor.fetchone():
            await message.reply("❌ این کد کارت (UID) قبلاً برای دانش‌آموز دیگری ثبت شده است.", main_menu())
            user_states.pop(user_id, None)
            conn.close()
            return

        # درج در دیتابیس (شماره تلفن‌ها فعلاً خالی یا NULL می‌مانند)
        cursor.execute(
            "INSERT INTO students (name, rfid_uid, phone_student, phone_parent) VALUES (?, ?, NULL, NULL)",
            (student_name, student_uid)
        )
        conn.commit()
        user_states.pop(user_id, None)
        await message.reply(f"✅ دانش‌آموز «{student_name}» با موفقیت ثبت شد.", main_menu())
        conn.close()
        return

    # فرآیند حذف دانش‌آموز
    if state == "wait_delete_id":
        student_uid = message.text.strip().upper()
        cursor.execute("SELECT name FROM students WHERE rfid_uid = ?", (student_uid,))
        student = cursor.fetchone()

        if not student:
            user_states.pop(user_id, None)
            await message.reply("❌ دانش‌آموزی با این کد کارت پیدا نشد.", main_menu())
            conn.close()
            return

        cursor.execute("DELETE FROM students WHERE rfid_uid = ?", (student_uid,))
        conn.commit()
        user_states.pop(user_id, None)
        await message.reply(f"❌ دانش‌آموز «{student[0]}» با موفقیت از سیستم حذف شد.", main_menu())
        conn.close()
        return


# # ----------------- راه‌اندازی همزمان ربات و لوپ ارسال -----------------
def start_outbox_thread():
    """ایجاد یک لوپ ناهمزمان مجزا برای اجرای تابع بررسی اوت‌باکس"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(check_outbox_loop())

if __name__ == '__main__':
    print("🤖 [SYSTEM] در حال راه‌اندازی سیستم...")

    # ۱. اجرای لوپ دیتابیس در یک ترد کاملاً مستقل (بدون وابستگی به اتصال ربات)
    outbox_thread = threading.Thread(target=start_outbox_thread, daemon=True)
    outbox_thread.start()
    print("🧵 [SYSTEM] ترد بررسی دیتابیس با موفقیت در پس‌زمینه روشن شد.")

    # ۲. روشن کردن خود ربات بله
    print("🔌 [SYSTEM] در حال تلاش برای اتصال ربات به بله (bot.run)...")
    bot.run()