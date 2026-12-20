
import win32gui
import win32process
import win32api
import psutil
import sqlite3
import time
import datetime
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "productivity.db")

IDLE_LIMIT = 60
CHECK_INTERVAL = 1
REPORT_INTERVAL = 10

APP_NAMES = {
    "chrome.exe": "Google Chrome",
    "code.exe": "Visual Studio Code",
    "explorer.exe": "File Explorer",
    "cmd.exe": "Command Prompt",
    "powershell.exe": "PowerShell",
    "hd-player.exe": "BlueStacks",
    "avastui.exe": "Avast"
}

active_times = {}
idle_seconds = 0

last_check = time.monotonic()
last_report = time.monotonic()


def save_data():
    global idle_seconds

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    recorded_at = str(datetime.datetime.now())

    for app, seconds in active_times.items():
        cursor.execute("""
            INSERT INTO activity
            (app_name, active_seconds, idle_seconds, recorded_at)
            VALUES (?, ?, ?, ?)
        """, (app, seconds, 0, recorded_at))

    if idle_seconds > 0:
        cursor.execute("""
            INSERT INTO activity
            (app_name, active_seconds, idle_seconds, recorded_at)
            VALUES (?, ?, ?, ?)
        """, ("IDLE", 0, idle_seconds, recorded_at))

    connection.commit()
    connection.close()

    active_times.clear()
    idle_seconds = 0

    print("Activity data saved!")


print("===== ACTIVITY DATA COLLECTION STARTED =====")

try:
    while True:

        current_time = time.monotonic()
        elapsed = current_time - last_check
        last_check = current_time

        try:
            window = win32gui.GetForegroundWindow()

            _, process_id = win32process.GetWindowThreadProcessId(window)

            idle_ms = (
                win32api.GetTickCount()
                - win32api.GetLastInputInfo()
            )

            idle_time = idle_ms / 1000

            if idle_time >= IDLE_LIMIT:
                idle_seconds += elapsed
                print("Status: IDLE")

            else:
                try:
                    if process_id > 0:
                        raw_name = psutil.Process(process_id).name()

                        app_name = APP_NAMES.get(
                            raw_name.lower(), raw_name
                        )

                        active_times[app_name] = (
                            active_times.get(app_name, 0) + elapsed
                        )

                        print("ACTIVE:", app_name)

                    else:
                        print("Skipped invalid process ID")

                except (
                    psutil.NoSuchProcess,
                    psutil.AccessDenied,
                    psutil.ZombieProcess,
                    ValueError
                ):
                    print("Skipped invalid or unavailable process")

        except Exception as error:
            print("Tracking warning:", error)

        if current_time - last_report >= REPORT_INTERVAL:
            save_data()
            last_report = current_time

        time.sleep(CHECK_INTERVAL)

except KeyboardInterrupt:
    save_data()
    print("===== ACTIVITY TRACKING STOPPED =====")
