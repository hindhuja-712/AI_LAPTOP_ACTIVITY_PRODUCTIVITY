@echo off
cd /d "%~dp0"

"C:\Users\USER\AppData\Local\Programs\Python\Python313\python.exe" -u save_activity.py >> tracker_log.txt 2>&1