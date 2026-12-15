
import sqlite3

connection = sqlite3.connect("productivity.db")
cursor = connection.cursor()

print("\n===== DATABASE RECORD HISTORY =====")

cursor.execute("""
    SELECT
        COUNT(*),
        MIN(recorded_at),
        MAX(recorded_at)
    FROM activity
""")

count, first, last = cursor.fetchone()

print("Total records:", count)
print("First recorded:", first)
print("Last recorded:", last)

print("\n===== DAILY APPLICATION USAGE =====")

cursor.execute("""
    SELECT
        DATE(recorded_at),
        app_name,
        ROUND(SUM(active_seconds) / 60, 2)
    FROM activity
    GROUP BY DATE(recorded_at), app_name
    ORDER BY DATE(recorded_at) DESC
""")

for row in cursor.fetchall():
    print(row)

connection.close()
