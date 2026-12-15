
# 💻 AI Laptop Productivity Tracker

An automated laptop activity monitoring and productivity analysis system built using Python, Streamlit, SQLite, and Supabase.

The system monitors application usage, active time, idle time, laptop sessions, and power events. It stores activity data locally, synchronizes it with Supabase, and presents meaningful productivity insights through an interactive cloud dashboard.

---

## 🚀 Project Overview

The AI Laptop Productivity Tracker helps users understand how they spend their time on their laptops.

It automatically tracks:
- Applications currently being used.
- Active and idle time.
- Laptop login and logout sessions.
- System startup and shutdown events.
- Sleep and wake events.

The collected information is stored in a local SQLite database and synchronized with Supabase for cloud storage and visualization.

The Streamlit dashboard provides a centralized view of laptop usage and productivity statistics.

---

## ✨ Features

### 1. Application Usage Tracking
- Detects the currently active application.
- Records application usage duration.
- Tracks applications such as Google Chrome and Visual Studio Code.
- Stores application activity in SQLite.

### 2. Active and Idle Time Monitoring
- Monitors user activity.
- Identifies idle periods.
- Calculates total active and idle time.
- Provides daily usage statistics.

### 3. Laptop Session Tracking
- Records laptop login time.
- Records logout time.
- Calculates session duration.

### 4. System Power Event Tracking
Detects important Windows power events:

| Event | Description |
|---|---|
| STARTUP | Laptop starts |
| SHUTDOWN | Laptop shuts down |
| SLEEP | Laptop enters sleep mode |
| WAKE | Laptop resumes from sleep |

### 5. Productivity Analysis
Calculates a productivity score based on active and idle time.

**Productivity Score Formula:**

Productivity Score = (Active Time / Total Tracked Time) × 100

Where:

Total Tracked Time = Active Time + Idle Time

### 6. Laptop Status and Uptime
- Displays current laptop status.
- Shows the latest startup time.
- Shows the latest shutdown time.
- Calculates time elapsed since startup.
- Refreshes the uptime display automatically every minute.

Note: Time since startup includes sleep time.

### 7. Cloud Synchronization
- Stores collected data locally using SQLite.
- Synchronizes activity, session, and power event records with Supabase.
- Uses unique local IDs to prevent duplicate records during synchronization.
- Runs cloud synchronization automatically using Windows Task Scheduler.

### 8. Interactive Cloud Dashboard
Built using Streamlit.

Dashboard includes:
- Active Time
- Idle Time
- Sleep Time
- Total Tracked Time
- Productivity Score
- Application Usage Charts
- System Event History
- Laptop Sessions
- Current Laptop Status
- Time Since Startup

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| SQLite | Local database storage |
| Supabase | Cloud database |
| Streamlit | Interactive dashboard |
| Pandas | Data processing and analysis |
| PyWin32 | Windows application and event monitoring |
| Psutil | System process information |
| Python-dotenv | Environment variable management |
| Git & GitHub | Version control and project hosting |
| Streamlit Community Cloud | Dashboard deployment |

---

## 🏗️ System Architecture

```text
          WINDOWS LAPTOP
                |
                v
       Activity Monitoring
                |
       +--------+--------+
       |                 |
       v                 v
 Application Usage   Power Events
       |                 |
       +--------+--------+
                |
                v
          SQLite Database
         productivity.db
                |
                v
          Cloud Sync Script
           cloud_sync.py
                |
                v
          SUPABASE CLOUD
                |
                v
         Streamlit Dashboard
                |
                v
       Productivity Insights
```

---

## 📂 Project Structure

```text
AI_Laptop_Productivity/
│
├── app.py
├── cloud_app.py
├── cloud_sync.py
├── database.py
├── main.py
├── tracker.py
├── activity_tracker.py
├── app_tracker.py
├── save_activity.py
├── power_tracker.py
├── check_records.py
├── test_supabase.py
│
├── productivity.db
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

Note: `productivity.db` and `.env` are local runtime/configuration files and should not be committed to GitHub.

---

## ⚙️ Installation and Setup

### Prerequisites

- Windows 10 or Windows 11
- Python 3.10 or later
- Git
- Supabase account

### Step 1: Clone the Repository

```bash
git clone https://github.com/hindhuja-712/AI_LAPTOP_ACTIVITY_PRODUCTIVITY.git
```

Navigate into the project directory:

```bash
cd AI_Laptop_Productivity
```

Use the actual cloned folder name if it differs.

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project directory.

Add your Supabase credentials:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_or_publishable_key
```

Use your project's appropriate Supabase client key. Never upload `.env` or expose secret keys on GitHub.

### Step 5: Configure Supabase

Create a Supabase project and configure the following tables.

**activity**

| Column | Type |
|---|---|
| id | bigint |
| local_id | text |
| app_name | text |
| active_seconds | float8 |
| idle_seconds | float8 |
| recorded_at | text |

**sessions**

| Column | Type |
|---|---|
| id | bigint |
| local_id | text |
| login_time | text |
| logout_time | text |
| duration | text |

**power_events**

| Column | Type |
|---|---|
| id | bigint |
| local_id | text |
| event | text |
| event_time | text |

Configure unique indexes on `local_id` for each table to support safe upserts.

Configure appropriate Row Level Security (RLS) policies for your application. Do not expose privileged service-role keys in a public repository or client-side application.

### Step 6: Initialize the Local Database

```bash
python database.py
```

This creates the required SQLite tables.

---

## ▶️ Running the Application

### Start Activity Tracking

```bash
python save_activity.py
```

The tracker monitors application activity and saves records into the local SQLite database.

Press `Ctrl + C` to stop manual tracking.

### Start the Local Dashboard

```bash
python -m streamlit run app.py
```

### Start the Cloud Dashboard

```bash
python -m streamlit run cloud_app.py
```

### Synchronize Data with Supabase

```bash
python cloud_sync.py
```

This uploads local activity, session, and power event records to Supabase.

---

## ⏰ Automatic Tracking and Synchronization

Windows Task Scheduler is used to automate background execution.

Two scheduled tasks can be configured:

| Task | Purpose |
|---|---|
| Laptop Activity Tracker | Starts activity tracking automatically at user login |
| Laptop Cloud Sync | Synchronizes local records with Supabase periodically |

The activity tracker is configured to run when the user logs in.

The cloud synchronization task is configured to run every 15 minutes.

This allows activity collection and cloud synchronization without manually executing the scripts each time.

---

## ☁️ Streamlit Cloud Deployment

The cloud dashboard can be deployed using Streamlit Community Cloud.

1. Push the project to GitHub.
2. Open Streamlit Community Cloud.
3. Connect your GitHub account.
4. Select the project repository.
5. Choose `cloud_app.py` as the main application file.
6. Add the required Supabase credentials under Streamlit Secrets.
7. Deploy the application.

Example Streamlit Secrets configuration:

```toml
SUPABASE_URL = "your_supabase_project_url"
SUPABASE_KEY = "your_supabase_anon_or_publishable_key"
```

Once deployed, the dashboard can be accessed through its Streamlit URL.

---

## 📊 Expected Dashboard Output

The dashboard provides:

- Daily activity statistics.
- Application-wise usage analysis.
- Active and idle time comparison.
- Productivity score.
- Sleep duration.
- Latest startup and shutdown timestamps.
- Current laptop status.
- Time elapsed since startup.
- Laptop session history.

---

## 🔐 Privacy and Security

- Activity data is stored locally before synchronization.
- Supabase is used for cloud storage.
- Environment variables are used for credential management.
- `.env` and local database files should be excluded from Git.
- Supabase Row Level Security policies should restrict unauthorized access.
- Users should only collect activity data on devices they own or are authorized to monitor.

---

## ⚠️ Limitations

- Designed primarily for Windows laptops.
- Application monitoring depends on Windows foreground-window information.
- Power event tracking depends on Windows event logs.
- Cloud dashboard updates depend on successful synchronization.
- Productivity score represents active time relative to tracked active and idle time; it is not a direct measure of work quality.
- The cloud dashboard can only display data that has been successfully synchronized.

---

## 🔮 Future Enhancements

- AI-based productivity pattern analysis.
- Daily and weekly productivity reports.
- Smart application categorization.
- Productivity trend prediction.
- Personalized productivity recommendations.
- Notification alerts for excessive idle time.
- Advanced visual analytics.
- Exportable productivity reports.

---


## 👩‍💻 Project Developer

**Hindhuja G**  
*Aspiring Software Developer | Python & Cloud Technology Enthusiast*

Passionate about building practical technology solutions that combine automation, data analytics, and cloud computing to solve real-world problems.

**Project:** AI Laptop Productivity Tracker

⭐ *Turning everyday laptop activity into meaningful productivity insights.*

## ⭐ Acknowledgements

Built with Python, Streamlit, SQLite, Supabase, and open-source technologies.

If you find this project useful, consider giving the repository a ⭐.
