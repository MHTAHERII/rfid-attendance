import sqlite3

db = sqlite3.connect("study_room.db")
cursor = db.cursor()
# جدول دانش آموزان
cursor.execute("""CREATE TABLE IF NOT EXISTS students
                  (
                      id
                      INTEGER
                      PRIMARY
                      KEY
                      AUTOINCREMENT,
                      name
                      TEXT,
                      rfid_uid
                      TEXT
                      UNIQUE,
                      phone_student
                      TEXT,
                      phone_parent
                      TEXT
                  )
               """)

# جدول ورود و خروج
cursor.execute("""CREATE TABLE IF NOT EXISTS attendance
(
    id
    INTEGER
    PRIMARY
    KEY
    AUTOINCREMENT,
    student_id
    INTEGER,
    time_stamp
    DATETIME,
    status
    TEXT,
    FOREIGN
    KEY
                  (
    student_id
                  ) REFERENCES students
                  (
                      id
                  ))
               """)

cursor.execute("""CREATE TABLE IF NOT EXISTS outbox (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    sent INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    sent_at TEXT
);
""")

db.commit()
db.close()
print("successfully created database")

