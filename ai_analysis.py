
import os
import sqlite3
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Load API key
env_path = Path(__file__).with_name(".env")
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Gemini API key not found!")
    raise SystemExit

# Connect to SQLite database
connection = sqlite3.connect("productivity.db")
cursor = connection.cursor()

# Get application usage
cursor.execute("""
SELECT app_name, SUM(active_seconds)
FROM activity
WHERE app_name != 'IDLE'
GROUP BY app_name
ORDER BY SUM(active_seconds) DESC
""")

applications = cursor.fetchall()

# Get idle time
cursor.execute("""
SELECT SUM(idle_seconds)
FROM activity
WHERE app_name = 'IDLE'
""")

idle_result = cursor.fetchone()
idle_time = idle_result[0] or 0

connection.close()

# Prepare activity summary
active_time = sum(row[1] for row in applications)

summary = "Laptop Activity Summary:\n"

for app, seconds in applications:
    summary += f"{app}: {seconds:.2f} seconds\n"

summary += f"\nTotal active time: {active_time:.2f} seconds"
summary += f"\nTotal idle time: {idle_time:.2f} seconds"

# Connect to Gemini
client = genai.Client(api_key=api_key)

prompt = f"""
You are an AI productivity assistant.

Analyze this laptop activity data:

{summary}

Give:
1. Most used application.
2. Active versus idle time.
3. Three observations about usage.
4. Three practical suggestions to improve productivity.

Important: Application usage alone does not prove productivity.
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt
)

print("\n===== AI PRODUCTIVITY ANALYSIS =====")
print(response.text)
