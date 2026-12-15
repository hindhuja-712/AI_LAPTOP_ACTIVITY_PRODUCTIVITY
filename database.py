
import sqlite3

connection = sqlite3.connect("productivity.db")
cursor = connection.cursor()

# Store laptop sessions
cursor.execute("""
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    login_time TEXT,
    logout_time TEXT,
    duration TEXT
)
""")

# Store application activity
cursor.execute("""
CREATE TABLE IF NOT EXISTS activity (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    app_name TEXT,
    active_seconds REAL,
    idle_seconds REAL,
    recorded_at TEXT
)
""")

connection.commit()
connection.close()

print("Database tables created successfully!")
