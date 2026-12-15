
import psutil

print("===== RUNNING APPLICATIONS =====")

for process in psutil.process_iter(['pid', 'name']):
    try:
        name = process.info['name']

        if name:
            print("Application:", name)

    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
