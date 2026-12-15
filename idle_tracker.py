
import win32api
import win32con
import time

def get_idle_time():
    last_input = win32api.GetLastInputInfo()
    current_tick = win32api.GetTickCount()

    idle_ms = current_tick - last_input

    return idle_ms / 1000

print("===== IDLE TIME TRACKER =====")

try:
    while True:
        idle_seconds = get_idle_time()

        print("Idle Time:", round(idle_seconds, 1), "seconds")

        time.sleep(2)

except KeyboardInterrupt:
    print("\nIdle tracking stopped.")
