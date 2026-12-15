
import os
from datetime import date

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

st.set_page_config(
    page_title="Laptop Usage Monitor",
    page_icon="💻",
    layout="wide"
)


# Read credentials from Streamlit Cloud Secrets or local .env
def get_secret(key):
    try:
        return st.secrets[key]
    except Exception:
        return os.getenv(key)


SUPABASE_URL = get_secret("SUPABASE_URL")
SUPABASE_KEY = get_secret("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("Supabase credentials are missing.")
    st.stop()

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


# Retrieve all records in batches of 1000
@st.cache_data(ttl=30)
def load_table(table_name):
    records = []
    offset = 0
    batch_size = 1000

    while True:
        response = (
            supabase.table(table_name)
            .select("*")
            .range(offset, offset + batch_size - 1)
            .execute()
        )

        batch = response.data or []
        records.extend(batch)

        if len(batch) < batch_size:
            break

        offset += batch_size

    return pd.DataFrame(records)


st.title("💻 Laptop Usage Monitor")
st.caption("Your laptop productivity dashboard — powered by Supabase")


try:
    activity_df = load_table("activity")
    sessions_df = load_table("sessions")
    power_df = load_table("power_events")

except Exception as error:
    st.error(f"Unable to load cloud data: {error}")
    st.stop()


# Date selection
selected_date = st.date_input(
    "Select Date",
    value=date.today(),
    format="DD-MM-YYYY"
)

st.button(
    "Refresh dashboard",
    on_click=st.cache_data.clear
)


# Prepare activity data
if not activity_df.empty:
    activity_df["recorded_at"] = pd.to_datetime(
        activity_df["recorded_at"],
        errors="coerce"
    )

    daily = activity_df[
        activity_df["recorded_at"].dt.date == selected_date
    ]

    idle_df = daily[daily["app_name"] == "IDLE"]
    app_df = daily[daily["app_name"] != "IDLE"]

    total_idle = idle_df["idle_seconds"].fillna(0).sum()
    total_active = app_df["active_seconds"].fillna(0).sum()

else:
    daily = pd.DataFrame()
    app_df = pd.DataFrame()
    total_idle = 0
    total_active = 0


# Calculate sleep duration from cloud power events
total_sleep = 0

if not power_df.empty:
    power_df["parsed_time"] = pd.to_datetime(
        power_df["event_time"],
        format="%d-%m-%Y %I:%M:%S %p",
        errors="coerce"
    )

    power_df = power_df.sort_values("parsed_time")

    sleep_start = None

    for _, event in power_df.iterrows():
        event_name = event["event"]
        event_time = event["parsed_time"]

        if pd.isna(event_time):
            continue

        if event_name == "SLEEP":
            sleep_start = event_time

        elif event_name == "WAKE" and sleep_start is not None:
            duration = (event_time - sleep_start).total_seconds()

            if duration >= 0 and sleep_start.date() == selected_date:
                total_sleep += duration

            sleep_start = None

    daily_power = power_df[
        power_df["parsed_time"].dt.date == selected_date
    ]

else:
    daily_power = pd.DataFrame()


# Duration formatting
def format_duration(seconds):
    seconds = max(0, int(seconds or 0))
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    if hours:
        return f"{hours} hr {minutes} min"

    if minutes:
        return f"{minutes} min {seconds} sec"

    return f"{seconds} sec"


total_tracked = total_active + total_idle
# Productivity Score
if total_tracked > 0:
    productivity_score = (total_active / total_tracked) * 100
else:
    productivity_score = 0

# Main statistics
st.subheader(f"Daily Overview — {selected_date:%d %B %Y}")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Active Time", format_duration(total_active))
col2.metric("Idle Time", format_duration(total_idle))
col3.metric("Sleep Time", format_duration(total_sleep))
col4.metric("Total Tracked", format_duration(total_tracked))
col5.metric("Productivity Score", f"{productivity_score:.1f}/100")


# Application usage
st.subheader("Application Usage")

if not app_df.empty:
    app_usage = (
        app_df.groupby("app_name")["active_seconds"]
        .sum()
        .sort_values(ascending=False)
    )

    app_usage = app_usage[app_usage > 0]

    if not app_usage.empty:
        chart_data = app_usage.rename("Active Seconds")
        st.bar_chart(chart_data)

        usage_table = app_usage.reset_index()
        usage_table.columns = ["Application", "Active Seconds"]

        usage_table["Usage"] = usage_table["Active Seconds"].apply(
            format_duration
        )

        st.dataframe(
            usage_table[["Application", "Usage"]],
            hide_index=True,
            use_container_width=True
        )
    else:
        st.info("No application usage for this date.")

else:
    st.info("No activity records found for this date.")


# Power events
st.subheader("System Event History")

if not daily_power.empty:
    display_power = daily_power[
        ["event", "event_time"]
    ].copy()

    display_power.columns = ["Event", "Time"]

    st.dataframe(
        display_power,
        hide_index=True,
        use_container_width=True
    )

    startup = daily_power[daily_power["event"] == "STARTUP"]
    shutdown = daily_power[daily_power["event"] == "SHUTDOWN"]

    p1, p2 = st.columns(2)

    p1.metric(
        "Latest Startup",
        " ".join(startup.iloc[-1]["event_time"].split(" ")[-2:])
        if not startup.empty else "Not recorded"
    )

    p2.metric(
        "Latest Shutdown",
        " ".join(shutdown.iloc[-1]["event_time"].split(" ")[-2:])
        if not shutdown.empty else "Not recorded"
    )

else:
    st.info("No power events found for this date.")


# Session records
st.subheader("Laptop Sessions")

if not sessions_df.empty:
    st.dataframe(
        sessions_df[
            ["login_time", "logout_time", "duration"]
        ],
        hide_index=True,
        use_container_width=True
    )
else:
    st.info("No session records found.")


st.divider()
st.caption("Python · Supabase · Streamlit")
st.caption(
    "Cloud dashboard data reflects the latest successful laptop synchronisation."
)
