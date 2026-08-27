# 📡 RFID Attendance Bot

A smart attendance tracking system built with an **RFID card reader**, a **Flask REST API**, and a **[Bale](https://bale.ai) messenger bot** for real-time notifications.

> Designed for schools, dormitories, and study rooms — students tap their RFID card to log entry/exit, and the admin gets instant Bale notifications.

---

## 🏗️ Architecture

```
┌─────────────────┐        HTTP POST /scan        ┌──────────────────┐
│   RFID Reader   │ ─────────────────────────────▶│   Flask Server   │
│  (ESP8266/etc.) │                               │   (server.py)    │
└─────────────────┘                               └────────┬─────────┘
                                                           │
                                                    SQLite DB (outbox)
                                                           │
                                                  ┌────────▼─────────┐
                                                  │   Bale Bot       │
                                                  │   (main.py)      │
                                                  │  polls outbox    │
                                                  │  every 3 sec     │
                                                  └────────┬─────────┘
                                                           │
                                                  ┌────────▼─────────┐
                                                  │  Admin / Group   │
                                                  │  (Bale Chat)     │
                                                  └──────────────────┘
```

---

## ✨ Features

- 🔖 **RFID-based check-in/out** — smart toggle: first scan = ENTRY, next = EXIT
- 📲 **Real-time Bale notifications** sent to admin group on every scan
- 🤖 **Admin bot** to add/remove students and view lists via chat
- 🔒 **Admin-only access** — only whitelisted user IDs can manage the system
- 🗃️ **SQLite database** with three tables: `students`, `attendance`, `outbox`
- ⚙️ **Environment variables** via `.env` — no secrets in the codebase
- 🧵 **Multi-threaded** — bot and outbox poller run in separate async loops

---

## 🗂️ Project Structure

```
rfid-attendance-bot/
│
├── server.py          # Flask REST API — receives RFID scans from hardware
├── main.py            # Bale bot — admin panel + outbox message dispatcher
├── db_setup.py        # One-time DB initialization script
│
├── .env               # 🔒 Secret config (NOT committed to git)
├── .env.example       # Template for environment variables
├── .gitignore
└── requirements.txt
```

---

## 🗄️ Database Schema

### `students`
| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment |
| `name` | TEXT | Full name |
| `rfid_uid` | TEXT UNIQUE | Card UID |
| `phone_student` | TEXT | Student phone (optional) |
| `phone_parent` | TEXT | Parent phone (optional) |

### `attendance`
| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment |
| `student_id` | INTEGER FK | References `students.id` |
| `status` | TEXT | `ENTRY` or `EXIT` |
| `time_stamp` | DATETIME | Scan timestamp |

### `outbox`
| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment |
| `text` | TEXT | Message to send to Bale group |
| `sent` | INTEGER | `0` = pending, `1` = delivered |
| `created_at` | TEXT | Creation time |
| `sent_at` | TEXT | Delivery time |

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/MHTAHERII/rfid-attendance-bot.git
cd rfid-attendance-bot
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` with your actual values:

```env
TOKEN=your_bale_bot_token
ADMIN_IDS=123456789
GROUP_CHAT_ID=your_group_chat_id
DB_NAME=study_room.db
```

### 5. Initialize the database

```bash
python db_setup.py
```

### 6. Run the system

Open **two terminals**:

```bash
# Terminal 1 — Flask API (receives RFID scans from hardware)
python server.py

# Terminal 2 — Bale bot (admin panel + message dispatcher)
python main.py
```

---

## 🌐 API Reference

### `GET /`
Health check.

**Response:**
```json
{ "status": "ok", "message": "Attendance server is running" }
```

---

### `POST /scan`
Called by the RFID hardware when a card is tapped.

**Request body:**
```json
{ "uid": "A1B2C3D4" }
```

**Response — known card:**
```json
{
  "status": "success",
  "name": "Ali Rezaei",
  "student_id": 3,
  "timestamp": "2026-08-27 14:30:00"
}
```

**Response — unknown card:**
```json
{ "status": "error", "message": "Unknown Card", "uid": "A1B2C3D4" }
```

---

## 🤖 Bot Commands

| Action | Description |
|--------|-------------|
| `/start` | Open admin panel |
| ➕ افزودن دانش‌آموز | Add a new student (name + RFID UID) |
| ❌ حذف دانش‌آموز | Remove a student by RFID UID |
| 📋 لیست دانش‌آموزان | View all registered students |

---

## 🔧 Hardware Integration

The Flask server listens on port `5000`. Any Wi-Fi-enabled microcontroller can send scan events. Example with ESP8266/ESP32:

```cpp
HTTPClient http;
http.begin("http://<server-ip>:5000/scan");
http.addHeader("Content-Type", "application/json");

String payload = "{\"uid\": \"" + cardUID + "\"}";
int httpCode = http.POST(payload);
```

Compatible hardware:
- **ESP8266 / ESP32** (recommended)
- **Raspberry Pi**
- Any device with HTTP client support

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Bot framework | [Balethon](https://github.com/balethon/balethon) |
| Web framework | Flask |
| Database | SQLite3 |
| Concurrency | `threading` + `asyncio` |
| Config management | `python-dotenv` |

---

## 📄 License

MIT License — free to use and modify.
