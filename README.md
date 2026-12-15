AI Laptop Productivity Tracker

An automated laptop activity and productivity monitoring system built with Python, Streamlit, and Supabase.

Monitor application usage, track active and idle time, analyze laptop power events, and gain insights into daily productivity through an interactive dashboard.

Overview

AI Laptop Productivity Tracker is a Windows-based monitoring system designed to provide visibility into laptop usage patterns. It collects application activity and system events, processes usage data, and presents meaningful productivity statistics through a dashboard.

Features

- Application Monitoring – Tracks time spent on individual applications.
- Productivity Analysis – Monitors active usage and provides daily productivity insights.
- Idle Detection – Identifies inactivity and calculates total idle time.
- Power Monitoring – Records startup, shutdown, sleep, and wake events.
- Interactive Dashboard – Visualizes application usage, active time, idle time, and sleep duration.
- Background Tracking – Automatically collects activity using Windows Task Scheduler.
- Cloud Database – Uses Supabase for cloud data storage.

Tech Stack

Component| Technology
Language| Python
Dashboard| Streamlit
Local Database| SQLite
Cloud Database| Supabase
Data Processing| Pandas
System Monitoring| PyWin32
Version Control| Git, GitHub

Architecture

Windows Laptop
      |
      v
Python Activity Tracker
      |
      +---- Application Monitoring
      |
      +---- Idle Time Detection
      |
      +---- Power Event Monitoring
      |
      v
Local SQLite Database
      |
      v
Supabase Cloud Database
      |
      v
Streamlit Dashboard
      |
      v
Productivity Insights

Getting Started

Prerequisites

- Windows 10 / 11
- Python 3.10+
- Git

Installation

1. Clone the repository

git clone https://github.com/hindhuja-712/AI_LAPTOP_ACTIVITY_PRODUCTIVITY.git

2. Navigate to the project directory

cd AI_LAPTOP_ACTIVITY_PRODUCTIVITY

3. Install dependencies

pip install -r requirements.txt

4. Start the tracker

python save_activity.py

5. Launch the dashboard

streamlit run app.py

Access the local dashboard at "http://localhost:8501".

Configuration

Configure required credentials using environment variables or a local ".env" file.

Never commit API keys, database credentials, or personal activity records to GitHub.

Future Improvements

- Live cloud dashboard deployment.
- Advanced productivity insights.
- Weekly and monthly reports.
- Personalized productivity recommendations.

Author

Hindhuja G

GitHub: "@hindhuja-712" (https://github.com/hindhuja-712)

---

<p align="center">
  <b>AI Laptop Productivity Tracker</b><br/>
  <i>Track Smarter. Understand Better. Work Better.</i>
</p>