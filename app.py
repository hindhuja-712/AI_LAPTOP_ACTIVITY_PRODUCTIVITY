import html
import sqlite3
from datetime import date

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Laptop Usage Monitor", page_icon="💻", layout="wide")

DB_PATH = "productivity.db"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap');
.stApp {background:#F3F5F8; color:#17202E;}
.stApp, .stApp h1, .stApp h2, .stApp p, .stApp label, .stApp input, .stApp button {font-family:'IBM Plex Sans',sans-serif;}
.block-container {max-width:1250px; padding-top:3rem;}
[data-testid="stHeader"] {background:transparent;}
.title {font-size:28px; font-weight:600; line-height:1.3;}
.muted {color:#525E72; font-size:14px;}
.card {background:#FFF; border:1px solid #DDE2EA; border-radius:12px; padding:24px; margin-bottom:8px; font-variant-numeric:tabular-nums;}
.card-title {font-size:18px; font-weight:600; margin-bottom:8px;}
.stats {display:flex; flex-wrap:wrap; gap:24px; margin-bottom:20px;}
.stat {flex:1 1 160px;}
.value {font-size:28px; font-weight:600; margin-top:6px;}
.dot {display:inline-block; width:10px; height:10px; border-radius:3px; margin-right:8px;}
.split {display:flex; gap:2px; height:14px; border-radius:7px; overflow:hidden; background:#EDF0F4;}
.between {display:flex; justify-content:space-between; gap:12px;}
.scroll {max-height:430px; overflow:auto;}
.row {display:grid; grid-template-columns:minmax(120px,190px) 1fr 100px 52px; gap:12px; align-items:center; min-width:470px; padding:11px 0; border-bottom:1px solid #EDF0F4; font-size:14px;}
.track {height:8px; border-radius:4px; background:#EDF0F4; overflow:hidden;}
.fill {height:8px; background:#1D5FD1;}
.right {text-align:right;}
.line {padding:10px 0; border-bottom:1px solid #EDF0F4; font-size:14px;}
.stButton > button {background:#17202E; color:#FFF; border:0; border-radius:8px; min-height:42px;}
.stButton > button:hover {background:#2B3A55; color:#FFF;}
.stButton > button p {color:#FFF;}
</style>
""", unsafe_allow_html=True)


def format_duration(seconds):
    seconds = max(0, int(seconds or 0))
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours} hr {minutes} min"
    if minutes:
        return f"{minutes} min {secs} sec"
    return f"{secs} sec"


def parse_time(value):
    parsed = pd.to_datetime(value, format="%d-%m-%Y %I:%M:%S %p", errors="coerce")
    if pd.isna(parsed):
        parsed = pd.to_datetime(value, errors="coerce", dayfirst=True)
    return parsed


def format_event_time(value):
    try:
        parsed = parse_time(value)
        return str(value) if pd.isna(parsed) else parsed.strftime("%I:%M:%S %p")
    except (ValueError, TypeError):
        return str(value)


def normalize_app_name(name):
    name = str(name).lower()
    known = {
        "chrome": "Google Chrome", "code.exe": "Visual Studio Code",
        "visual studio code": "Visual Studio Code", "explorer": "File Explorer",
        "cmd.exe": "Command Prompt", "powershell": "PowerShell",
        "hd-player": "BlueStacks", "avast": "Avast", "mmc.exe": "Management Console",
        "taskmgr": "Task Manager", "python": "Python", "notepad": "Notepad",
        "applicationframehost": "App Frame Host",
    }
    if name == "cmd":
        return "Command Prompt"
    for key, label in known.items():
        if key in name:
            return label
    return name.title()


def timeline(events):
    """Join restart pairs (within 2 minutes) and add sleep length."""
    rows, i = [], 0
    while i < len(events):
        name = str(events[i].get("Event", "")).upper()
        start = events[i].get("Time", "")
        label, note, step = name.title(), "", 1
        if i + 1 < len(events):
            following = str(events[i + 1].get("Event", "")).upper()
            gap = parse_time(events[i + 1].get("Time", "")) - parse_time(start)
            if pd.notna(gap):
                seconds = gap.total_seconds()
                if name == "SHUTDOWN" and following == "STARTUP" and 0 <= seconds <= 120:
                    label, note, step = "Restart", f"Back in {format_duration(seconds)}", 2
                elif name == "SLEEP" and following == "WAKE":
                    note = f"For {format_duration(seconds)}"
        rows.append((label, note, format_event_time(start)))
        i += step
    return rows


@st.cache_data(ttl=10)
def load_activity():
    connection = sqlite3.connect(DB_PATH)
    try:
        return pd.read_sql_query(
            "SELECT app_name, active_seconds, idle_seconds, recorded_at FROM activity",
            connection,
        )
    finally:
        connection.close()


try:
    activity_df = load_activity()
except Exception as error:
    st.error(f"Database error: {error}")
    st.stop()

if activity_df.empty:
    st.warning("No activity data has been recorded yet.")
    st.stop()

# Header and date filter
title_col, date_col, button_col = st.columns([3, 1.2, 0.8], vertical_alignment="bottom")
with date_col:
    selected_date = st.date_input("Select Date", value=date.today(), format="DD-MM-YYYY")
with button_col:
    if st.button("Refresh dashboard", width="stretch"):
        st.cache_data.clear()
        st.rerun()
with title_col:
    st.markdown(
        '<div class="title">Laptop Usage Monitor</div>'
        '<div class="muted">Your daily laptop activity, clearly organized.</div>'
        f'<div class="muted">{selected_date:%A, %d %B %Y}</div>',
        unsafe_allow_html=True,
    )

# Activity for the selected date
activity_df["recorded_at"] = pd.to_datetime(activity_df["recorded_at"], errors="coerce")
daily = activity_df[activity_df["recorded_at"].dt.date == selected_date]
idle_df = daily[daily["app_name"] == "IDLE"]
app_df = daily[daily["app_name"] != "IDLE"].copy()

total_idle = float(idle_df["idle_seconds"].fillna(0).sum())
total_active = float(app_df["active_seconds"].fillna(0).sum())
total_tracked = total_active + total_idle
active_share = total_active / total_tracked * 100 if total_tracked else 0
idle_share = total_idle / total_tracked * 100 if total_tracked else 0

# Power history
try:
    from power_tracker import get_daily_power_summary

    power_events, total_sleep = get_daily_power_summary(selected_date)
    power_df = pd.DataFrame(power_events)
except Exception as error:
    st.error(f"Unable to load power history: {error}")
    total_sleep, power_df = 0, pd.DataFrame()


def latest(event):
    if {"Event", "Time"}.issubset(power_df.columns):
        matches = power_df[power_df["Event"] == event]
        if not matches.empty:
            return format_event_time(matches.iloc[-1]["Time"])
    return "Not recorded"


# Application usage
usage = pd.Series(dtype="float64")
if not app_df.empty:
    app_df["Application"] = app_df["app_name"].apply(normalize_app_name)
    usage = app_df.groupby("Application")["active_seconds"].sum().sort_values(ascending=False)
    usage = usage[usage > 0]

top_app = usage.index[0] if not usage.empty else "No data"
top_time = format_duration(usage.iloc[0]) if not usage.empty else "0 sec"

# Daily overview and usage summary
stats = [
    ("Active time", total_active, "#1D5FD1"),
    ("Idle time", total_idle, "#E08A2B"),
    ("Sleep time", total_sleep, "#5B4BB7"),
    ("Total tracked", total_tracked, "#17202E"),
]
stat_html = "".join(
    f'<div class="stat"><div class="muted"><span class="dot" style="background:{color}"></span>{label}</div>'
    f'<div class="value">{format_duration(value)}</div></div>'
    for label, value, color in stats
)
st.markdown(
    f'<div class="card"><div class="stats">{stat_html}</div>'
    f'<div class="split"><div style="width:{active_share}%;background:#1D5FD1"></div>'
    f'<div style="width:{idle_share}%;background:#E08A2B"></div></div>'
    f'<div class="between muted" style="margin-top:8px"><span>Active {active_share:.1f}%</span>'
    f'<span>Idle {idle_share:.1f}%</span></div>'
    '<div class="muted" style="margin-top:12px">Active and idle time come from the activity database. '
    'Sleep time is calculated separately from Windows power events.</div></div>',
    unsafe_allow_html=True,
)
if not total_tracked:
    st.info("No active or idle time recorded for this date.")

apps_col, side_col = st.columns([2, 1])

with apps_col:
    if usage.empty:
        st.info("No application usage recorded for this date.")
    else:
        rows = ""
        for name, seconds in usage.items():
            share = seconds / total_active * 100 if total_active else 0
            rows += (
                f'<div class="row"><b>{html.escape(str(name))}</b>'
                f'<div class="track"><div class="fill" style="width:{share}%"></div></div>'
                f'<span class="right">{format_duration(seconds)}</span>'
                f'<span class="right muted">{share:.1f}%</span></div>'
            )
        st.markdown(
            '<div class="card"><div class="card-title">Applications</div>'
            f'<div class="muted">Most-used application: {html.escape(str(top_app))}, {top_time}</div>'
            '<div style="overflow-x:auto"><div class="row muted"><span>Application</span><span>Usage</span>'
            f'<span class="right">Time</span><span class="right">Share</span></div>{rows}</div></div>',
            unsafe_allow_html=True,
        )

with side_col:
    st.markdown(
        '<div class="card"><div class="card-title">Power</div>'
        f'<div class="between line"><span class="muted">Latest startup</span><b>{latest("STARTUP")}</b></div>'
        f'<div class="between line"><span class="muted">Latest shutdown</span><b>{latest("SHUTDOWN")}</b></div></div>',
        unsafe_allow_html=True,
    )
    if power_df.empty:
        st.info("No system events found for this date.")
    else:
        items = "".join(
            f'<div class="between line"><div><b>{html.escape(label)}</b><div class="muted">{note}</div></div>'
            f'<span>{html.escape(time)}</span></div>'
            for label, note, time in timeline(power_df.to_dict("records"))
        )
        st.markdown(
            '<div class="card"><div class="card-title">System event history</div>'
            f'<div class="scroll">{items}</div></div>',
            unsafe_allow_html=True,
        )

if not power_df.empty:
    with st.expander("All system events"):
        event_display = power_df.copy()
        if "Time" in event_display.columns:
            event_display["Time"] = event_display["Time"].apply(format_event_time)
        st.dataframe(event_display, hide_index=True, width="stretch")

st.markdown(
    '<hr><div class="muted" style="text-align:center">Laptop Usage Monitor<br>Python · SQLite · Streamlit<br><br>'
    'Sleep time is reported separately from idle time. '
    'Application usage represents foreground active time.</div>',
    unsafe_allow_html=True,
)
