
import win32evtlog
from datetime import datetime, date

def get_power_history(limit=1000):

    handle = win32evtlog.OpenEventLog(None, "System")

    flags = (
        win32evtlog.EVENTLOG_BACKWARDS_READ |
        win32evtlog.EVENTLOG_SEQUENTIAL_READ
    )

    power_events = []

    try:
        while len(power_events) < limit:

            events = win32evtlog.ReadEventLog(
                handle, flags, 0
            )

            if not events:
                break

            for event in events:

                event_id = event.EventID & 0xFFFF
                provider = event.SourceName
                event_name = None

                if provider == "Microsoft-Windows-Kernel-General" and event_id == 12:
                    event_name = "STARTUP"

                elif provider == "Microsoft-Windows-Kernel-General" and event_id == 13:
                    event_name = "SHUTDOWN"

                elif provider == "Microsoft-Windows-Kernel-Power" and event_id == 42:
                    event_name = "SLEEP"

                elif provider == "Microsoft-Windows-Power-Troubleshooter" and event_id == 1:
                    event_name = "WAKE"

                if event_name:

                    power_events.append({
                        "Event": event_name,
                        "Time": event.TimeGenerated.strftime(
                            "%d-%m-%Y %I:%M:%S %p"
                        )
                    })

                    if len(power_events) >= limit:
                        break

    finally:
        win32evtlog.CloseEventLog(handle)

    return power_events


def get_daily_power_summary(selected_date):

    events = get_power_history(limit=1000)

    # Convert events into chronological order
    events.sort(
        key=lambda x: datetime.strptime(
            x["Time"], "%d-%m-%Y %I:%M:%S %p"
        )
    )

    sleep_start = None
    total_sleep_seconds = 0

    daily_events = []

    for event in events:

        event_time = datetime.strptime(
            event["Time"], "%d-%m-%Y %I:%M:%S %p"
        )

        if event["Event"] == "SLEEP":
            sleep_start = event_time

        elif event["Event"] == "WAKE" and sleep_start:

            duration = (event_time - sleep_start).total_seconds()

            if duration >= 0 and sleep_start.date() == selected_date:
                total_sleep_seconds += duration

            sleep_start = None

        if event_time.date() == selected_date:
            daily_events.append(event)

    return daily_events, total_sleep_seconds
