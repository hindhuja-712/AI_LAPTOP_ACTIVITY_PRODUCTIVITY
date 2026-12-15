
import streamlit as st
import sqlite3
import pandas as pd
from power_tracker import get_power_history
# ==================================
# 1. PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="AI Laptop Productivity",
    page_icon="💻",
    layout="wide"
)

st.title("💻 AI Laptop Productivity Dashboard")
st.write("Monitor your laptop sessions and daily application activity.")

# ==================================
# 2. DATABASE CONNECTION
# ==================================

connection = sqlite3.connect("productivity.db")

# Read application activity
activity_df = pd.read_sql_query("""
SELECT
    app_name,
    active_seconds,
    idle_seconds,
    recorded_at
FROM activity
ORDER BY recorded_at DESC
""", connection)

# Read login and logout sessions
sessions_df = pd.read_sql_query("""
SELECT
    login_time,
    logout_time,
    duration
FROM sessions
ORDER BY id DESC
""", connection)

connection.close()

# ==================================
# 3. LOGIN AND LOGOUT DETAILS
# ==================================

st.header("🔐 Login & Logout Details")

if not sessions_df.empty:

    st.dataframe(
        sessions_df,
        hide_index=True,
        width="stretch"
    )

    st.metric(
        "Total Recorded Sessions",
        len(sessions_df)
    )

else:
    st.info("No login/logout session records found.")

st.divider()

# ==================================
# 4. APPLICATION ACTIVITY
# ==================================

st.header("📊 Application Usage")

if not activity_df.empty:

    # Separate active and idle records
    app_df = activity_df[
        activity_df["app_name"] != "IDLE"
    ].copy()

    idle_df = activity_df[
        activity_df["app_name"] == "IDLE"
    ].copy()

    # Calculate total active and idle time
    total_active = app_df["active_seconds"].sum()
    total_idle = idle_df["idle_seconds"].sum()

    total_time = total_active + total_idle

    if total_time > 0:
        activity_ratio = (
            total_active / total_time
        ) * 100
    else:
        activity_ratio = 0

    # ==================================
    # 5. DISPLAY METRICS
    # ==================================

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Active Time",
        f"{total_active:.1f} sec"
    )

    col2.metric(
        "Total Idle Time",
        f"{total_idle:.1f} sec"
    )

    col3.metric(
        "Activity Ratio",
        f"{activity_ratio:.1f}%"
    )

    st.divider()

    # ==================================
    # 6. APPLICATION USAGE CHART
    # ==================================

    st.subheader("📈 Application Usage Chart")

    if not app_df.empty:

        usage_df = (
            app_df.groupby("app_name")["active_seconds"]
            .sum()
            .sort_values(ascending=False)
        )

        st.bar_chart(usage_df)

    else:
        st.info("No application usage data available.")

    # ==================================
    # 7. APPLICATION DETAILS
    # ==================================

    st.subheader("📋 Application Details")

    if not app_df.empty:

        display_df = (
            app_df.groupby("app_name", as_index=False)
            ["active_seconds"].sum()
        )

        display_df["active_seconds"] = (
            display_df["active_seconds"].round(2)
        )

        display_df = display_df.sort_values(
            by="active_seconds",
            ascending=False
        )

        st.dataframe(
            display_df,
            hide_index=True,
            use_container_width=True
        )

        # ==================================
        # 8. MOST USED APPLICATION
        # ==================================

        most_used = display_df.iloc[0]["app_name"]

        st.subheader("🏆 Most Used Application")

        st.success(most_used)

    # ==================================
    # 9. IDLE TIME
    # ==================================

    st.subheader("⏱️ Idle Time")

    st.write(
        f"Total idle time: {total_idle:.2f} seconds"
    )

else:

    st.info("No application activity records found.")

# ==================================
# 10. FOOTER
# ==================================

st.divider()

st.caption(
    "AI Laptop Productivity System | "
    "Activity ratio is an estimate of screen activity, "
    "not actual work quality."
)

# ==================================
# LAPTOP POWER HISTORY
# ==================================

st.divider()

st.header("🔌 Laptop Power History")

try:
    power_history = get_power_history(limit=30)

    if power_history:

        power_df = pd.DataFrame(power_history)

        st.dataframe(
            power_df,
            hide_index=True,
            width="stretch"
        )

    else:
        st.info("No power history records found.")

except Exception as e:
    st.error(f"Unable to read Windows power history: {e}")

st.caption(
    "Source: Windows System Event Log. "
    "Startup and shutdown records may be incomplete."
)
