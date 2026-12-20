# 💻 AI Laptop Activity & Productivity Tracker

An automated Windows application that monitors laptop usage and helps users understand their productivity patterns.

## ✨ Features

- **Application Tracking:** Monitors active applications and their usage time.
- **Idle Time Tracking:** Records active and idle periods.
- **Power Monitoring:** Tracks startup, shutdown, sleep, and wake events.
- **Local Storage:** Stores activity data using SQLite.
- **Cloud Sync:** Synchronizes data with Supabase.
- **Dashboard:** Displays usage statistics and insights using Streamlit.
- **Automation:** Uses Windows Task Scheduler for automatic tracking and synchronization.

## 🛠️ Tech Stack

- Python
- SQLite
- Supabase
- Streamlit
- Pandas
- PyWin32
- Psutil

## 🏗️ Architecture

```text
Windows Laptop
      ↓
Activity & Power Monitoring
      ↓
SQLite Database
      ↓
Supabase Cloud Sync
      ↓
Streamlit Dashboard
      ↓
Productivity Insights
```

## ⚙️ Run Locally

**1. Clone the repository**

```bash
git clone https://github.com/hindhuja-712/AI_LAPTOP_ACTIVITY_PRODUCTIVITY.git
cd AI_LAPTOP_ACTIVITY_PRODUCTIVITY
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Configure Supabase**

Create a `.env` file with:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
```

**4. Start the application**

```bash
python save_activity.py
python -m streamlit run cloud_app.py
```

## 🚀 Future Enhancements

- AI-based productivity analysis.
- Smart usage recommendations.
- Daily productivity reports.

## 👩‍💻 Author

**Hindhuja G**

B.E. Electronics and Communication Engineering  
Bannari Amman Institute of Technology

[GitHub Profile](https://github.com/hindhuja-712)

---

⭐ *Built to make laptop usage smarter and productivity tracking easier.*
