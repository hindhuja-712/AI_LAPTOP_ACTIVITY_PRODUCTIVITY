
import sqlite3

connection = sqlite3.connect("productivity.db")
cursor = connection.cursor()

query = """
SELECT
    app_name,
    ROUND(SUM(active_seconds), 2),
    ROUND(SUM(idle_seconds), 2)
FROM activity
GROUP BY app_name
ORDER BY SUM(active_seconds) DESC
"""

results = cursor.execute(query).fetchall()

print("\n===== APPLICATION USAGE REPORT =====\n")

for app, active, idle in results:

    if app == "IDLE":
        print(
            f"IDLE TIME: {idle / 60:.2f} minutes "
            f"({idle:.2f} seconds)"
        )
    else:
        print(
            f"{app}: {active / 60:.2f} minutes "
            f"({active:.2f} seconds)"
        )

connection.close()
