import sqlite3

connection = sqlite3.connect("productivity.db")
cursor = connection.cursor()

cursor.execute("""
    SELECT app_name, ROUND(SUM(active_seconds) / 60, 2)
    FROM activity
    WHERE app_name != 'IDLE TIME'
    GROUP BY app_name
    ORDER BY SUM(active_seconds) DESC
""")

print("\n===== APPLICATION USAGE =====")

for app, minutes in cursor.fetchall():
    print(f"{app}: {minutes} minutes")

connection.close()