
import win32gui
import win32api
import time

IDLE_LIMIT = 60  # 60 seconds

print("===== AI ACTIVITY TRACKER =====")

try:
    while True:
        # Get active window
        window = win32gui.GetForegroundWindow()
        app_name = win32gui.GetWindowText(window)

        # Calculate idle time
        last_input = win32api.GetLastInputInfo()
        current_tick = win32api.GetTickCount()

        idle_seconds = (current_tick - last_input) / 1000

        if idle_seconds >= IDLE_LIMIT:
            print("Status: IDLE")
            print("Idle Time:", round(idle_seconds), "seconds")

        else:
            print("Status: ACTIVE")
            print("Application:", app_name)

        time.sleep(5)

except KeyboardInterrupt:
    print("\nActivity tracking stopped.")
