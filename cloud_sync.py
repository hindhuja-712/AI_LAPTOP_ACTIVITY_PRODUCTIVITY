
import sqlite3
import os
import hashlib
import pathlib

BASE_DIR = pathlib.Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "productivity.db"
ENV_PATH = BASE_DIR / ".env"

from dotenv import load_dotenv
from supabase import create_client
from power_tracker import get_power_history

load_dotenv(ENV_PATH)
LOG_PATH = BASE_DIR / "cloud_sync.log"

import logging

logging.basicConfig(
    filename=str(LOG_PATH),
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8",
    force=True
)
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase credentials missing from .env")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def sync_activity(cursor):
    cursor.execute("""
        SELECT id, app_name, active_seconds,
               idle_seconds, recorded_at
        FROM activity
    """)

    records = [
        {
            "local_id": row["id"],
            "app_name": row["app_name"],
            "active_seconds": row["active_seconds"],
            "idle_seconds": row["idle_seconds"],
            "recorded_at": row["recorded_at"]
        }
        for row in cursor.fetchall()
    ]

    if records:
        supabase.table("activity").upsert(
            records, on_conflict="local_id"
        ).execute()

    print(f"Activity records synced: {len(records)}")


def sync_sessions(cursor):
    cursor.execute("""
        SELECT id, login_time, logout_time, duration
        FROM sessions
    """)

    records = [
        {
            "local_id": row["id"],
            "login_time": row["login_time"],
            "logout_time": row["logout_time"],
            "duration": row["duration"]
        }
        for row in cursor.fetchall()
    ]

    if records:
        supabase.table("sessions").upsert(
            records, on_conflict="local_id"
        ).execute()

    print(f"Session records synced: {len(records)}")


def sync_power_events():
    events = get_power_history(limit=1000)

    records = []

    for event in events:
        event_name = event["Event"]
        event_time = event["Time"]

        # Generate a stable ID for each event
        unique_value = f"{event_name}|{event_time}"

        local_id = int(
            hashlib.sha256(
                unique_value.encode("utf-8")
            ).hexdigest()[:15],
            16
        )

        records.append({
            "local_id": local_id,
            "event": event_name,
            "event_time": event_time
        })

    if records:
        supabase.table("power_events").upsert(
            records, on_conflict="local_id"
        ).execute()

    print(f"Power events synced: {len(records)}")


def sync_all():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        sync_activity(cursor)
        sync_sessions(cursor)
        sync_power_events()

        print("Cloud synchronisation completed!")

    finally:
        connection.close()


if __name__ == "__main__":
    try:
        logging.info("===== CLOUD SYNC STARTED =====")
        sync_all()
        logging.info("===== CLOUD SYNC COMPLETED SUCCESSFULLY =====")

    except Exception:
        logging.exception("===== CLOUD SYNC FAILED =====")
        raise
