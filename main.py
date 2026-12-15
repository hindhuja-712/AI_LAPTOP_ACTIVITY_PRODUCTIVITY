
import datetime
import time
from database import save_session

login_time = datetime.datetime.now()

print("===== AI LAPTOP PRODUCTIVITY TRACKER =====")
print("Login Time:", login_time)

try:
    while True:
        time.sleep(5)

except KeyboardInterrupt:
    logout_time = datetime.datetime.now()

    duration = logout_time - login_time

    print("\n===== SESSION REPORT =====")
    print("Login Time:", login_time)
    print("Logout Time:", logout_time)
    print("Total Session:", duration)

    save_session(login_time, logout_time, duration)
