
import win32gui
import win32process
import psutil
import time

print("===== APPLICATION NAME DETECTOR =====")

try:
    while True:
        window = win32gui.GetForegroundWindow()

        _, process_id = win32process.GetWindowThreadProcessId(window)

        try:
            process = psutil.Process(process_id)
            app_name = process.name()

            print("Active Application:", app_name)

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            print("Application unavailable")

        time.sleep(3)

except KeyboardInterrupt:
    print("\nTracking stopped.")
