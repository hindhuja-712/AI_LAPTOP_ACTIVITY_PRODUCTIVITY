import os
from datetime import datetime
from zoneinfo import ZoneInfo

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

# ---------------------------------
# DESIGN (styling only - no logic)
# ---------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    :root {
        --ink: #000000;
        --muted: #000000;
        --accent: #4F6BFF;
        --glass: rgba(255,255,255,.52);
        --glass-strong: rgba(255,255,255,.68);
        --glass-border: rgba(255,255,255,.75);
        --glass-shadow: 0 8px 32px rgba(31,45,110,.10);
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Inter', system-ui, sans-serif;
        font-size: 14px;
    }

    /* Background with soft colour orbs for the glass to blur */
    .stApp {
        background:
            radial-gradient(620px 420px at 8% 12%, rgba(99,126,255,.45), transparent 70%),
            radial-gradient(560px 460px at 92% 18%, rgba(168,120,255,.38), transparent 70%),
            radial-gradient(640px 480px at 70% 95%, rgba(56,189,248,.38), transparent 70%),
            linear-gradient(135deg, #EAF0FF 0%, #F4EFFF 50%, #E6F6FF 100%);
        background-attachment: fixed;
        color: var(--ink);
    }

    [data-testid="stHeader"] { background: transparent; }
    footer { visibility: hidden; }

    .block-container {
        padding-top: 1.6rem;
        padding-bottom: 2.5rem;
        max-width: 1240px;
    }

    /* Hero */
    .hero {
        background: var(--glass);
        backdrop-filter: blur(18px) saturate(160%);
        -webkit-backdrop-filter: blur(18px) saturate(160%);
        border: 1px solid var(--glass-border);
        box-shadow: var(--glass-shadow);
        border-radius: 18px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1.2rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        flex-wrap: wrap;
    }

    .hero h1 {
        color: var(--ink);
        font-size: 1.4rem;
        font-weight: 700;
        letter-spacing: -0.01em;
        margin: 0 0 .2rem 0;
        padding: 0;
    }

    .hero p {
        color: var(--muted);
        margin: 0;
        font-size: .85rem;
    }

    .hero .live {
        background: rgba(255,255,255,.6);
        border: 1px solid var(--glass-border);
        color: var(--ink);
        padding: .38rem .8rem;
        border-radius: 999px;
        font-size: .75rem;
        font-weight: 500;
        display: inline-flex;
        align-items: center;
        gap: .5rem;
        white-space: nowrap;
    }

    .hero .dot {
        width: 7px;
        height: 7px;
        background: #22C55E;
        border-radius: 50%;
        box-shadow: 0 0 0 0 rgba(34,197,94,.6);
        animation: pulse 2s infinite;
    }

    @keyframes pulse {
        70%  { box-shadow: 0 0 0 7px rgba(34,197,94,0); }
        100% { box-shadow: 0 0 0 0 rgba(34,197,94,0); }
    }

    @media (prefers-reduced-motion: reduce) {
        .hero .dot { animation: none; }
    }

    /* Section headings */
    [data-testid="stHeading"] h3 {
        color: var(--ink) !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
        letter-spacing: -0.005em;
        margin-top: 1.3rem;
        padding: 0 0 0 .7rem;
        border-left: 3px solid var(--accent);
        line-height: 1.2;
    }

    /* Metric cards (glass) */
    [data-testid="stMetric"] {
        background: var(--glass);
        backdrop-filter: blur(16px) saturate(160%);
        -webkit-backdrop-filter: blur(16px) saturate(160%);
        border: 1px solid var(--glass-border);
        border-radius: 14px;
        padding: .85rem 1rem;
        box-shadow: var(--glass-shadow);
    }

    [data-testid="stMetricLabel"] p {
        color: var(--muted) !important;
        font-weight: 500;
        font-size: .75rem !important;
    }

    [data-testid="stMetricValue"] {
        color: var(--ink) !important;
        font-weight: 650;
        font-size: 1.2rem !important;
        letter-spacing: -0.01em;
        line-height: 1.3;
    }

    [data-testid="stMetricValue"] > div {
        font-size: 1.2rem !important;
    }

    /* Date input */
    [data-testid="stDateInput"] label p {
        color: var(--muted) !important;
        font-weight: 500;
        font-size: .78rem !important;
    }

    [data-testid="stDateInput"] input {
        background: transparent !important;
        color: var(--ink) !important;
        font-size: .85rem;
        font-weight: 500;
    }

    [data-testid="stDateInput"] > div > div {
        background: var(--glass-strong) !important;
        backdrop-filter: blur(12px);
        border: 1px solid var(--glass-border) !important;
        border-radius: 10px;
    }

    /* Tables and charts (glass frames) */
    [data-testid="stDataFrame"],
    [data-testid="stArrowVegaLiteChart"] {
        background: var(--glass);
        backdrop-filter: blur(16px) saturate(160%);
        -webkit-backdrop-filter: blur(16px) saturate(160%);
        border: 1px solid var(--glass-border);
        border-radius: 14px;
        padding: .45rem;
        overflow: hidden;
        box-shadow: var(--glass-shadow);
    }

    /* Info / error boxes */
    [data-testid="stAlert"] {
        background: var(--glass);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid var(--glass-border);
        border-radius: 12px;
        color: var(--ink);
        font-size: .85rem;
    }

    /* White text throughout the existing interface */
    .stApp,
    .stApp p,
    .stApp span,
    .stApp label,
    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp h4,
    .stApp h5,
    .stApp h6,
    .stApp li,
    .stApp td,
    .stApp th,
    .stApp strong,
    .stApp small,
    .stApp [data-testid="stMetricLabel"],
    .stApp [data-testid="stMetricValue"],
    .stApp [data-testid="stCaptionContainer"] {
        color: #000000 !important;
    }

    /* Input text */
    .stApp input,
    .stApp textarea {
        color: #FFFFFF !important;
    }

    /* Captions and divider */
    [data-testid="stCaptionContainer"] p {
        color: #FFFFFF !important;
        font-size: .75rem !important;
    }

    hr {
        border-color: rgba(100,112,138,.2) !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ---------------------------------
# SUPABASE CONNECTION
# ---------------------------------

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


# ---------------------------------
# LOAD DATA FROM SUPABASE
# ---------------------------------

@st.cache_data(ttl=20)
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


# ---------------------------------
# DURATION FORMATTING
# ---------------------------------

def format_duration(seconds):

    seconds = max(0, int(seconds or 0))

    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    if hours:
        return f"{hours} hr {minutes} min"

    if minutes:
        return f"{minutes} min {seconds} sec"

    return f"{seconds} sec"


# ---------------------------------
# DASHBOARD HEADER
# ---------------------------------

st.markdown(
    """
    <div class="hero">
        <div>
            <h1>💻 Laptop Usage Monitor</h1>
            <p>Your laptop productivity dashboard — powered by Supabase</p>
        </div>
        <div class="live">
            <span class="dot"></span>
            Live · refreshes every 30 seconds
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# ---------------------------------
# AUTOMATIC DASHBOARD REFRESH
# ---------------------------------

@st.fragment(run_every="30s")
def automatic_dashboard():

    # Load latest cloud data

    try:

        activity_df = load_table("activity")
        sessions_df = load_table("sessions")
        power_df = load_table("power_events")

    except Exception as error:

        st.error(f"Unable to load cloud data: {error}")
        return

    # ---------------------------------
    # DATE SELECTION
    # ---------------------------------

    selected_date = st.date_input(
        "Select Date",
        value=datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).date(),
        format="DD-MM-YYYY"
    )

    # ---------------------------------
    # ACTIVITY DATA
    # ---------------------------------

    if not activity_df.empty:

        activity_df["recorded_at"] = pd.to_datetime(
            activity_df["recorded_at"],
            errors="coerce"
        )

        daily = activity_df[
            activity_df["recorded_at"].dt.date == selected_date
        ]

        idle_df = daily[
            daily["app_name"] == "IDLE"
        ]

        app_df = daily[
            daily["app_name"] != "IDLE"
        ]

        total_idle = idle_df["idle_seconds"].fillna(0).sum()

        total_active = app_df["active_seconds"].fillna(0).sum()

    else:

        daily = pd.DataFrame()
        app_df = pd.DataFrame()

        total_idle = 0
        total_active = 0

    # ---------------------------------
    # POWER EVENTS
    # ---------------------------------

    total_sleep = 0

    latest_startup = None
    latest_shutdown = None

    daily_power = pd.DataFrame()

    if not power_df.empty:

        power_df["parsed_time"] = pd.to_datetime(
            power_df["event_time"],
            format="%d-%m-%Y %I:%M:%S %p",
            errors="coerce"
        )

        power_df = (
            power_df.dropna(subset=["parsed_time"])
            .sort_values("parsed_time")
            .reset_index(drop=True)
        )

        # Calculate sleep duration

        sleep_start = None

        for _, event in power_df.iterrows():

            event_name = event["event"]
            event_time = event["parsed_time"]

            if event_name == "SLEEP":

                sleep_start = event_time

            elif event_name == "WAKE" and sleep_start is not None:

                duration = (
                    event_time - sleep_start
                ).total_seconds()

                if duration >= 0 and sleep_start.date() == selected_date:

                    total_sleep += duration

                sleep_start = None

        # Selected date events

        daily_power = power_df[
            power_df["parsed_time"].dt.date == selected_date
        ]

        # Latest startup

        startup = power_df[
            power_df["event"] == "STARTUP"
        ]

        if not startup.empty:

            latest_startup = startup.iloc[-1]["parsed_time"]

        # Latest shutdown

        shutdown = power_df[
            power_df["event"] == "SHUTDOWN"
        ]

        if not shutdown.empty:

            latest_shutdown = shutdown.iloc[-1]["parsed_time"]

    # ---------------------------------
    # PRODUCTIVITY SCORE
    # ---------------------------------

    total_tracked = total_active + total_idle

    if total_tracked > 0:

        productivity_score = (
            total_active / total_tracked
        ) * 100

    else:

        productivity_score = 0

    # ---------------------------------
    # DAILY OVERVIEW
    # ---------------------------------

    st.subheader(
        f"Daily Overview — {selected_date:%d %B %Y}"
    )

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Active Time",
        format_duration(total_active)
    )

    col2.metric(
        "Idle Time",
        format_duration(total_idle)
    )

    col3.metric(
        "Sleep Time",
        format_duration(total_sleep)
    )

    col4.metric(
        "Total Tracked",
        format_duration(total_tracked)
    )

    col5.metric(
        "Productivity Score",
        f"{productivity_score:.1f}/100"
    )

    # ---------------------------------
    # LAPTOP STATUS AND UPTIME
    # ---------------------------------

    st.subheader("Laptop Status & Uptime")

    now = datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).replace(tzinfo=None)

    if latest_startup is not None and (
        latest_shutdown is None
        or latest_startup > latest_shutdown
    ):

        laptop_status = "Powered On"

        elapsed_seconds = max(
            0,
            int((now - latest_startup).total_seconds())
        )

        days, remainder = divmod(elapsed_seconds, 86400)

        hours, remainder = divmod(remainder, 3600)

        minutes = remainder // 60

        uptime = (
            f"{days} days {hours} hr {minutes} min"
        )

    else:

        laptop_status = "Shut Down"
        uptime = "Not available"

    status_col, uptime_col = st.columns(2)

    status_col.metric(
        "Current Status",
        laptop_status
    )

    uptime_col.metric(
        "Time Since Startup",
        uptime
    )

    # ---------------------------------
    # APPLICATION USAGE
    # ---------------------------------

    st.subheader("Application Usage")

    if not app_df.empty:

        app_usage = (
            app_df.groupby("app_name")["active_seconds"]
            .sum()
            .sort_values(ascending=False)
        )

        app_usage = app_usage[app_usage > 0]

        if not app_usage.empty:

            chart_data = app_usage.rename(
                "Active Seconds"
            )

            st.bar_chart(chart_data, color="#4F6BFF")

            usage_table = app_usage.reset_index()

            usage_table.columns = [
                "Application",
                "Active Seconds"
            ]

            usage_table["Usage"] = usage_table[
                "Active Seconds"
            ].apply(format_duration)

            st.dataframe(
                usage_table[["Application", "Usage"]],
                hide_index=True,
                width="stretch"
            )

        else:

            st.info(
                "No application usage for this date."
            )

    else:

        st.info(
            "No activity records found for this date."
        )

    # ---------------------------------
    # SYSTEM EVENT HISTORY
    # ---------------------------------

    st.subheader("System Event History")

    p1, p2 = st.columns(2)

    p1.metric(
        "Latest Startup",
        latest_startup.strftime(
            "%d-%m-%Y %I:%M:%S %p"
        ) if latest_startup is not None
        else "Not recorded"
    )

    p2.metric(
        "Latest Shutdown",
        latest_shutdown.strftime(
            "%d-%m-%Y %I:%M:%S %p"
        ) if latest_shutdown is not None
        else "Not recorded"
    )

    # Selected date event history

    if not daily_power.empty:

        display_power = daily_power[
            ["event", "event_time"]
        ].copy()

        display_power.columns = [
            "Event",
            "Time"
        ]

        st.dataframe(
            display_power,
            hide_index=True,
            width="stretch"
        )

    else:

        st.info(
            "No power events found for this date."
        )

    # ---------------------------------
    # LAPTOP SESSIONS
    # ---------------------------------

    st.subheader("Laptop Sessions")

    if not sessions_df.empty:

        st.dataframe(
            sessions_df[
                ["login_time", "logout_time", "duration"]
            ],
            hide_index=True,
            width="stretch"
        )

    else:

        st.info(
            "No session records found."
        )

    # ---------------------------------
    # FOOTER
    # ---------------------------------

    st.divider()

    st.caption(
        "Python · Supabase · Streamlit"
    )

    st.caption(
        "Dashboard automatically displays the latest "
        "successfully synchronised laptop data."
    )


# ---------------------------------
# RUN AUTOMATIC DASHBOARD
# ---------------------------------

automatic_dashboard()