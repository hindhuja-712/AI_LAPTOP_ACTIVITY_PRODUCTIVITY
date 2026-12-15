
import sqlite3
import os
import datetime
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

# Today's date
today = datetime.date.today().isoformat()

# Connect to database
connection = sqlite3.connect("productivity.db")
cursor = connection.cursor()

# Get today's application usage
cursor.execute("""
SELECT app_name, SUM(active_seconds)
FROM activity
WHERE DATE(recorded_at) = ?
AND app_name != 'IDLE'
GROUP BY app_name
ORDER BY SUM(active_seconds) DESC
""", (today,))

applications = cursor.fetchall()

# Get today's idle time
cursor.execute("""
SELECT SUM(idle_seconds)
FROM activity
WHERE DATE(recorded_at) = ?
AND app_name = 'IDLE'
""", (today,))

idle_result = cursor.fetchone()
idle_time = idle_result[0] or 0

connection.close()

# Calculate active time
active_time = sum(row[1] for row in applications)

# Prepare summary
summary = f"Date: {today}\n"
summary += f"Total active time: {active_time:.2f} seconds\n"
summary += f"Total idle time: {idle_time:.2f} seconds\n"

for app, seconds in applications:
    summary += f"{app}: {seconds:.2f} seconds\n"

# Generate AI analysis
client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=f"""
    You are an AI productivity assistant.

    Analyze this daily laptop activity:

    {summary}

    Provide:
    1. Most used application.
    2. Total active and idle time.
    3. Three observations.
    4. Three suggestions for tomorrow.

    Do not assume application usage proves productivity.
    """
)

# Display report
print("\n===== DAILY PRODUCTIVITY REPORT =====")
print(response.text)

# Save report
report_file = Path(__file__).with_name("daily_report.txt")

with open(report_file, "w", encoding="utf-8") as file:
    file.write("DAILY PRODUCTIVITY REPORT\n")
    file.write("=========================\n\n")
    file.write(summary)
    file.write("\nAI ANALYSIS:\n")
    file.write(response.text)

print("\nReport saved successfully!")
