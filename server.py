from flask import Flask, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

DB_NAME = r"F:\hozorqiab\study_room.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME,timeout=20)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "ok",
        "message": "Attendance server is running"
    })


@app.route("/scan", methods=["POST"])
def scan():
    data = request.get_json(silent=True) or {}
    uid = str(data.get("uid", "")).strip()

    if not uid:
        return jsonify({
            "status": "error",
            "message": "uid is required"
        }), 400

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # پیدا کردن دانش‌آموز با UID کارت
        cur.execute(
            "SELECT id, name FROM students WHERE LOWER(rfid_uid) = LOWER(?)",
            (uid,)
        )
        student = cur.fetchone()

        if not student:
            return jsonify({
                "status": "error",
                "message": "Unknown Card",
                "uid": uid
            }), 404

        student_id = student["id"]
        name = student["name"]

        # بررسی آخرین وضعیت برای تشخیص ورود/خروج
        cur.execute("""
            SELECT status FROM attendance
            WHERE student_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, (student_id,))
        last = cur.fetchone()

        if last and last["status"] == "ENTRY":
            status = "EXIT"
        else:
            status = "ENTRY"

        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        current_time = datetime.now().strftime("%H:%M")

        # ثبت تردد
        cur.execute("""
            INSERT INTO attendance (student_id, status, time_stamp)
            VALUES (?, ?, ?)
        """, (student_id, status, ts))

        if status == "ENTRY":
            msg = f" 🟢 {name} در ساعت {current_time} وارد پانسیون شد."
        else:
            msg = f" 🔴 {name} در ساعت {current_time} از پانسیون خارج شد."

        cur.execute("""
            INSERT INTO outbox (text, sent, created_at)
            VALUES (?, 0, ?)
        """, (msg, ts))

        conn.commit()

        return jsonify({
            "status": "success",
            "student_id": student_id,
            "name": name,
            "status": status,
            "timestamp": ts
        })

    except sqlite3.OperationalError as e:
        conn.rollback()
        return jsonify({
            "status": "error",
            "message": "DB error",
            "detail": str(e)
        }), 500

    except Exception as e:
        conn.rollback()
        return jsonify({
            "status": "error",
            "message": "Server error",
            "detail": str(e)
        }), 500

    finally:
        conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
