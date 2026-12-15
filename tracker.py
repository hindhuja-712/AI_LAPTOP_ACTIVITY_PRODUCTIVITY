
import win32evtlog

server = 'localhost'
log_type = 'Security'

print("===== WINDOWS LOGIN EVENT SEARCH =====")

try:
    handle = win32evtlog.OpenEventLog(server, log_type)

    flags = (
        win32evtlog.EVENTLOG_BACKWARDS_READ |
        win32evtlog.EVENTLOG_SEQUENTIAL_READ
    )

    found = 0
    checked = 0

    while checked < 5000:

        events = win32evtlog.ReadEventLog(handle, flags, 0)

        if not events:
            break

        for event in events:
            checked += 1

            event_id = event.EventID & 0xFFFF

            if event_id in [4624, 4634, 4647]:

                print("\nEvent ID:", event_id)
                print("Time:", event.TimeGenerated)

                if event_id == 4624:
                    print("Type: Login")

                elif event_id in [4634, 4647]:
                    print("Type: Logout")

                found += 1

            if checked >= 5000:
                break

    print("\nTotal checked:", checked)
    print("Matching events:", found)

    win32evtlog.CloseEventLog(handle)

except Exception as e:
    print("Error:", e)
