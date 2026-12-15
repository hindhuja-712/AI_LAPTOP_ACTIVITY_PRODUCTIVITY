
import win32gui
import time

print("===== ACTIVE APPLICATION TRACKER =====")

try:
    while True:
        window = win32gui.GetForegroundWindow()
        title = win32gui.GetWindowText(window)

        if title:
            print("Currently Active:", title)

        time.sleep(3)

except KeyboardInterrupt:
    print("\nApplication tracking stopped.")
