
import sqlite3

connection = sqlite3.connect("productivity.db")
cursor = connection.cursor()

cursor.execute("SELECT * FROM sessions")

records = cursor.fetchall()

print("===== STORED SESSION DETAILS =====")

for record in records:
    print(record)

connection.close()
