
import sqlite3

connection = sqlite3.connect("productivity.db")
cursor = connection.cursor()

# Get total active time for each application
cursor.execute("""
SELECT app_name, SUM(active_seconds)
FROM activity
WHERE app_name != 'IDLE'
GROUP BY app_name
ORDER BY SUM(active_seconds) DESC
""")

applications = cursor.fetchall()

# Get total idle time
cursor.execute("""
SELECT SUM(idle_seconds)
FROM activity
WHERE app_name = 'IDLE'
""")

result = cursor.fetchone()
idle_time = result[0] if result[0] else 0

connection.close()

# Calculate total active time
active_time = sum(row[1] for row in applications)

total_time = active_time + idle_time

# Calculate productivity percentage
if total_time > 0:
    productivity = (active_time / total_time) * 100
else:
    productivity = 0

print("\n===== AI PRODUCTIVITY REPORT =====")

print("\nAPPLICATION USAGE:")

for app, seconds in applications:
    print(app, ":", round(seconds, 2), "seconds")

print("\nTOTAL ACTIVE TIME:", round(active_time, 2), "seconds")
print("TOTAL IDLE TIME:", round(idle_time, 2), "seconds")

print("PRODUCTIVITY SCORE:", round(productivity, 2), "%")

if applications:
    print("MOST USED APPLICATION:", applications[0][0])
