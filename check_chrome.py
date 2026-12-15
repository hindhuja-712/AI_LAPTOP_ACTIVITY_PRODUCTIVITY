import sqlite3

connection = sqlite3.connect("productivity.db")
cursor = connection.cursor()

cursor.execute("""
    SELECT
        app_name,
        ROUND(SUM(active_seconds), 2)
    FROM activity
    WHERE app_name LIKE '%Chrome%'
      AND DATE(recorded_at) = DATE('now', 'localtime')
    GROUP BY app_name
""")

for row in cursor.fetchall():
    print(row)

connection.close()