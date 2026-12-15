
import sqlite3

connection = sqlite3.connect("productivity.db")
cursor = connection.cursor()

cursor.execute("SELECT * FROM activity")

records = cursor.fetchall()

print("===== APPLICATION ACTIVITY REPORT =====")

for record in records:
    print(record)

connection.close()

