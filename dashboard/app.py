import html
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# =========================================================
# CONFIGURATION
# =========================================================

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "athena.db"

BG = "#F5F7FA"
CARD = "#FFFFFF"
BORDER = "#E8EDF3"
TEXT = "#172333"
MUTED = "#738196"
NAVY = "#172B4D"
BLUE = "#356AE6"
TEAL = "#139B82"
RED = "#D94C55"
AMBER = "#D99325"
PURPLE = "#8064C8"

STATUS_COLORS = {
    "HEALTHY": TEAL,
    "WARNING": AMBER,
    "CRITICAL": RED,
}

st.set_page_config(
    page_title="Athena | Fleet Intelligence",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# GLOBAL DESIGN SYSTEM
# =========================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: #F5F7FA;
        --card: #FFFFFF;
        --border: #E8EDF3;
        --text: #172333;
        --muted: #738196;
        --blue: #356AE6;
        --navy: #172B4D;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background: var(--bg);
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: rgba(245,247,250,0.92);
    }

    .block-container {
        max-width: 1540px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--muted);
    }

    [data-testid="stSidebar"] hr {
        border-color: var(--border);
        margin: 1.3rem 0;
    }

    h1, h2, h3 {
        color: var(--text) !important;
        font-family: 'Manrope', sans-serif !important;
        letter-spacing: -0.035em;
    }

    h1 {
        font-size: 2.05rem !important;
        font-weight: 800 !important;
    }

    h2 {
        font-size: 1.35rem !important;
        font-weight: 750 !important;
    }

    h3 {
        font-size: 1.02rem !important;
        font-weight: 750 !important;
    }

    p, label, .stCaption {
        color: var(--muted);
    }

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 1.05rem 1.15rem;
        box-shadow: 0 2px 8px rgba(23,43,77,0.025);
        min-height: 118px;
    }

    [data-testid="stMetricLabel"] {
        color: #718096 !important;
        font-size: 0.72rem !important;
        font-weight: 750 !important;
        letter-spacing: 0.055em;
        text-transform: uppercase;
    }

    [data-testid="stMetricValue"] {
        color: #172B4D !important;
        font-family: 'Manrope', sans-serif;
        font-size: 1.8rem !important;
        font-weight: 800 !important;
    }

    [data-testid="stMetricDelta"] {
        font-size: 0.75rem !important;
    }

    [data-testid="stPlotlyChart"] {
        background: #FFFFFF;
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 0.5rem;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 13px;
        overflow: hidden;
        background: white;
    }

    [data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid var(--border);
        border-radius: 12px;
    }

    .stButton > button {
        border-radius: 10px;
        border: 1px solid #DCE5F0;
        background: #FFFFFF;
        color: #263A58;
        font-weight: 700;
        min-height: 2.65rem;
        transition: all 0.15s ease;
    }

    .stButton > button:hover {
        border-color: var(--blue);
        color: var(--blue);
        background: #F5F8FF;
    }

    .stSelectbox > div > div {
        border-radius: 10px;
        border-color: #DCE5F0;
        background: #FFFFFF;
    }

    [data-testid="stRadio"] label {
        font-weight: 650;
        color: #46566D;
    }

    .athena-logo {
        font-family: 'Manrope', sans-serif;
        color: #172B4D;
        font-size: 1.55rem;
        font-weight: 900;
        letter-spacing: 0.12em;
    }

    .athena-logo span {
        color: #356AE6;
    }

    .athena-subtitle {
        font-size: 0.72rem;
        color: #8A97A9;
        letter-spacing: 0.07em;
        margin-top: 0.15rem;
        font-weight: 650;
    }

    .sidebar-section {
        color: #9AA6B5;
        font-size: 0.66rem;
        font-weight: 800;
        letter-spacing: 0.13em;
        margin: 0.5rem 0 0.6rem 0;
    }

    .sidebar-foot {
        color: #A0AABA;
        font-size: 0.65rem;
        letter-spacing: 0.08em;
        line-height: 1.7;
        padding-top: 1rem;
    }

    .eyebrow {
        color: #7E8CA1;
        font-size: 0.68rem;
        font-weight: 800;
        letter-spacing: 0.14em;
        margin-bottom: 0.5rem;
    }

    .page-description {
        color: #77869A;
        font-size: 0.94rem;
        margin-top: -0.65rem;
        margin-bottom: 1.2rem;
    }

    .top-status {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.65rem;
        color: #738196;
        font-size: 0.76rem;
        padding: 0.7rem 0;
    }

    .status-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        margin-right: 0.35rem;
    }

    .status-pill {
        display: inline-block;
        border-radius: 100px;
        padding: 0.32rem 0.65rem;
        font-size: 0.68rem;
        font-weight: 800;
        letter-spacing: 0.045em;
    }

    .section-kicker {
        color: #8290A3;
        font-size: 0.67rem;
        font-weight: 800;
        letter-spacing: 0.12em;
        margin-bottom: 0.35rem;
    }

    .section-note {
        color: #8995A6;
        font-size: 0.78rem;
        margin-top: -0.35rem;
        margin-bottom: 0.8rem;
    }

    .profile-card {
        background: white;
        border: 1px solid #E6ECF3;
        border-radius: 17px;
        padding: 1.3rem 1.5rem;
        margin: 0.35rem 0 1.1rem 0;
        box-shadow: 0 3px 12px rgba(23,43,77,0.035);
    }

    .profile-label {
        color: #8491A4;
        font-size: 0.67rem;
        letter-spacing: 0.11em;
        font-weight: 800;
    }

    .profile-name {
        color: #172B4D;
        font-family: 'Manrope', sans-serif;
        font-size: 1.55rem;
        font-weight: 850;
        margin-top: 0.25rem;
    }

    .profile-meta {
        color: #8290A3;
        font-size: 0.78rem;
        margin-top: 0.35rem;
    }

    .event-card {
        background: #FFFFFF;
        border: 1px solid #E7ECF2;
        border-left: 4px solid #D94C55;
        border-radius: 12px;
        padding: 0.95rem 1.05rem;
        margin-bottom: 0.7rem;
        box-shadow: 0 2px 8px rgba(23,43,77,0.025);
    }

    .event-title {
        color: #253750;
        font-size: 0.88rem;
        font-weight: 800;
    }

    .event-detail {
        color: #78869A;
        font-size: 0.79rem;
        margin-top: 0.4rem;
    }

    .event-time {
        color: #9AA5B4;
        font-family: monospace;
        font-size: 0.68rem;
        margin-top: 0.5rem;
    }

    .footer {
        display: flex;
        justify-content: space-between;
        gap: 0.5rem;
        flex-wrap: wrap;
        color: #9AA5B4;
        font-size: 0.66rem;
        letter-spacing: 0.08em;
        padding-top: 0.5rem;
    }

    div[data-testid="stTabs"] button {
        font-weight: 700;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# DATA HELPERS
# =========================================================

def safe_json(value):
    if isinstance(value, dict):
        return value

    if isinstance(value, list):
        return value

    if not value:
        return {}

    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, (dict, list)) else {}
    except (TypeError, ValueError, json.JSONDecodeError):
        return {}


def load_data():
    """Read the existing Athena database without modifying it."""

    with sqlite3.connect(
        f"file:{DB}?mode=ro",
        uri=True,
        timeout=10,
    ) as connection:

        vehicles = pd.read_sql_query(
            """
            SELECT
                vr.asset_id,
                vr.timestamp,
                vr.health_score,
                vr.status,
                vr.active_issues_json,
                vr.telemetry_json
            FROM vehicle_readings AS vr
            INNER JOIN (
                SELECT asset_id, MAX(id) AS latest_id
                FROM vehicle_readings
                GROUP BY asset_id
            ) AS latest
            ON vr.id = latest.latest_id
            ORDER BY vr.asset_id
            """,
            connection,
        )

        alerts = pd.read_sql_query(
            """
            SELECT
                timestamp,
                asset_id,
                issue_id,
                event_type,
                severity,
                message
            FROM alert_history
            ORDER BY id DESC
            LIMIT 500
            """,
            connection,
        )

        trend = pd.read_sql_query(
            """
            SELECT asset_id, timestamp, telemetry_json
            FROM (
                SELECT
                    asset_id,
                    timestamp,
                    telemetry_json,
                    ROW_NUMBER() OVER (
                        PARTITION BY asset_id
                        ORDER BY id DESC
                    ) AS row_num
                FROM vehicle_readings
            )
            WHERE row_num <= 500
            ORDER BY timestamp
            """,
            connection,
        )

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

    return vehicles, alerts, trend, integrity


def telemetry_age(timestamp):
    if timestamp is None:
        return None

    now = datetime.now(timezone.utc)

    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    return max(0, (now - timestamp).total_seconds())


def format_age(seconds):
    if seconds is None:
        return "Unavailable"

    if seconds < 60:
        return f"{seconds:.0f} seconds ago"

    if seconds < 3600:
        return f"{seconds / 60:.0f} minutes ago"

    return f"{seconds / 3600:.1f} hours ago"


def status_color(status):
    return STATUS_COLORS.get(str(status).upper(), MUTED)


def number_or_na(value, suffix=""):
    try:
        if value is None:
            return "N/A"

        number = float(value)

        if pd.isna(number):
            return "N/A"

        return f"{number:,.1f}{suffix}"
    except (TypeError, ValueError):
        return "N/A"


def make_empty_chart(message):
    fig = go.Figure()

    fig.add_annotation(
        text=message,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(color=MUTED, size=13),
    )

    fig.update_layout(
        height=280,
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        margin=dict(l=15, r=15, t=15, b=15),
    )

    return fig


def style_plot(fig, height=320):
    fig.update_layout(
        height=height,
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font=dict(
            family="DM Sans, sans-serif",
            color="#64748B",
            size=11,
        ),
        margin=dict(l=18, r=18, t=25, b=18),
        hoverlabel=dict(
            bgcolor="#172B4D",
            font_color="#FFFFFF",
            bordercolor="#172B4D",
        ),
        legend=dict(
            bgcolor="rgba(255,255,255,0)",
            font=dict(color="#718096", size=10),
        ),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            linecolor="#E8EDF3",
            tickfont=dict(color="#8290A3"),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#EDF1F5",
            zeroline=False,
            linecolor="#E8EDF3",
            tickfont=dict(color="#8290A3"),
        ),
    )

    return fig


def extract_sensor_history(history_df, asset_id):
    """Extract selected nested sensor values from stored telemetry JSON."""

    selected = history_df[
        history_df["asset_id"] == asset_id
    ].copy()

    if selected.empty:
        return pd.DataFrame()

    rows = []

    for _, record in selected.iterrows():
        telemetry = safe_json(record.get("telemetry_json"))

        engine = telemetry.get("engine") or {}
        electrical = telemetry.get("electrical") or {}
        cooling = telemetry.get("cooling") or {}

        rows.append({
            "timestamp": record.get("timestamp"),
            "engine_temp_c": engine.get("engine_temp_c"),
            "oil_pressure_psi": engine.get("oil_pressure_psi"),
            "battery_voltage": electrical.get("battery_voltage"),
            "coolant_level_pct": cooling.get("coolant_level_pct"),
            "engine_rpm": engine.get("engine_rpm"),
        })

    result = pd.DataFrame(rows)

    result["timestamp"] = pd.to_datetime(
        result["timestamp"],
        errors="coerce",
        utc=True,
    )

    result = result.dropna(subset=["timestamp"])
    result = result.sort_values("timestamp")

    for column in [
        "engine_temp_c",
        "oil_pressure_psi",
        "battery_voltage",
        "coolant_level_pct",
        "engine_rpm",
    ]:
        result[column] = pd.to_numeric(
            result[column],
            errors="coerce",
        )

    return result


def section_heading(title, note=None):
    st.markdown(
        f'<div class="section-kicker">{html.escape(title.upper())}</div>',
        unsafe_allow_html=True,
    )

    if note:
        st.markdown(
            f'<div class="section-note">{html.escape(note)}</div>',
            unsafe_allow_html=True,
        )


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:
    st.markdown(
        """
        <div class="athena-logo">ATHENA<span>.</span></div>
        <div class="athena-subtitle">FLEET INTELLIGENCE SYSTEM</div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-section">WORKSPACE</div>',
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigation",
        [
            "Fleet Overview",
            "Vehicle Explorer",
            "Alert Center",
        ],
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-section">SYSTEM STATUS</div>',
        unsafe_allow_html=True,
    )

    if DB.exists():
        st.markdown(
            """
            <div style="font-size:0.8rem;font-weight:750;color:#139B82">
                <span class="status-dot" style="background:#139B82"></span>
                DATABASE FILE FOUND
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div style="font-size:0.8rem;font-weight:750;color:#D94C55">
                <span class="status-dot" style="background:#D94C55"></span>
                DATABASE NOT FOUND
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.caption("Local SQLite telemetry store")

    st.divider()

    if st.button("↻  Refresh telemetry", use_container_width=True):
        st.rerun()

    st.markdown(
        """
        <div class="sidebar-foot">
            ATHENA / CONFIGURE 2026<br>
            VEHICLE HEALTH MONITORING
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# LOAD DATA
# =========================================================

if not DB.exists():
    st.error("Athena database file was not found.")
    st.caption(f"Expected location: {DB}")
    st.stop()

try:
    vehicles, alerts, trend, db_integrity = load_data()
except (sqlite3.Error, pd.errors.DatabaseError) as error:
    st.error("Could not read the Athena database.")
    st.code(str(error))
    st.stop()

if vehicles.empty:
    st.warning("Waiting for vehicle telemetry...")
    st.caption("The dashboard will display fleet data when readings arrive.")
    st.stop()

vehicles["issues"] = vehicles["active_issues_json"].apply(safe_json)
vehicles["telemetry"] = vehicles["telemetry_json"].apply(safe_json)

trend["timestamp"] = pd.to_datetime(
    trend["timestamp"],
    errors="coerce",
    utc=True,
)
trend = trend.dropna(subset=["timestamp"])

alerts["timestamp"] = pd.to_datetime(
    alerts["timestamp"],
    errors="coerce",
    utc=True,
)

total = len(vehicles)
healthy = int((vehicles["status"] == "HEALTHY").sum())
warning = int((vehicles["status"] == "WARNING").sum())
critical = int((vehicles["status"] == "CRITICAL").sum())

avg_health = pd.to_numeric(
    vehicles["health_score"],
    errors="coerce",
).mean()

latest_timestamp = None

if "timestamp" in vehicles.columns:
    valid_timestamps = pd.to_datetime(
        vehicles["timestamp"],
        errors="coerce",
        utc=True,
    ).dropna()

    if not valid_timestamps.empty:
        latest_timestamp = valid_timestamps.max().to_pydatetime()

age_seconds = telemetry_age(latest_timestamp) if latest_timestamp else None

if age_seconds is None:
    freshness_label = "UNKNOWN"
    freshness_color = MUTED
elif age_seconds <= 30:
    freshness_label = "LIVE"
    freshness_color = TEAL
elif age_seconds <= 120:
    freshness_label = "DELAYED"
    freshness_color = AMBER
else:
    freshness_label = "STALE"
    freshness_color = RED


# =========================================================
# PAGE HEADER
# =========================================================

descriptions = {
    "Fleet Overview": (
        "Monitor fleet-wide vehicle health, operational status and active faults."
    ),
    "Vehicle Explorer": (
        "Inspect individual vehicle systems, telemetry and historical sensor behaviour."
    ),
    "Alert Center": (
        "Track fault activations, severity and resolution events across the fleet."
    ),
}

st.markdown(
    '<div class="eyebrow">ATHENA  /  OPERATIONS  /  LIVE MONITORING</div>',
    unsafe_allow_html=True,
)

st.title(page)

st.markdown(
    f'<div class="page-description">{descriptions[page]}</div>',
    unsafe_allow_html=True,
)

status_left, status_right = st.columns([3, 1])

with status_left:
    st.markdown(
        f"""
        <div class="top-status">
            <span>
                <span class="status-dot" style="background:{freshness_color}"></span>
                <strong style="color:{freshness_color}">TELEMETRY {freshness_label}</strong>
            </span>
            <span>·</span>
            <span>Latest reading {format_age(age_seconds)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

with status_right:
    integrity_color = TEAL if str(db_integrity).lower() == "ok" else RED

    st.markdown(
        f"""
        <div style="text-align:right;padding-top:0.7rem;font-size:0.72rem;color:#8290A3">
            DATABASE INTEGRITY
            <strong style="color:{integrity_color}">
                {html.escape(str(db_integrity).upper())}
            </strong>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()


# =========================================================
# FLEET OVERVIEW
# =========================================================

if page == "Fleet Overview":

    section_heading(
        "Fleet performance",
        "A snapshot of the latest recorded condition of every vehicle.",
    )

    # KPI row
    k1, k2, k3, k4 = st.columns(4)

    k1.metric("TOTAL VEHICLES", f"{total:02d}")
    k2.metric("HEALTHY", f"{healthy:02d}")
    k3.metric("WARNING", f"{warning:02d}")
    k4.metric("CRITICAL", f"{critical:02d}")

    st.write("")

    # Main visualisation area
    left, right = st.columns([0.85, 1.65], gap="large")

    with left:
        section_heading("Fleet condition", "Distribution by current health status")

        status_df = pd.DataFrame({
            "Status": ["HEALTHY", "WARNING", "CRITICAL"],
            "Count": [healthy, warning, critical],
        })

        status_df = status_df[status_df["Count"] > 0]

        if status_df.empty:
            st.plotly_chart(
                make_empty_chart("No fleet status data"),
                use_container_width=True,
            )
        else:
            fig = px.pie(
                status_df,
                names="Status",
                values="Count",
                hole=0.72,
                color="Status",
                color_discrete_map=STATUS_COLORS,
            )

            fig.update_traces(
                textinfo="none",
                marker=dict(
                    line=dict(color="#FFFFFF", width=5),
                ),
                hovertemplate="%{label}: %{value} vehicles<extra></extra>",
            )

            fig.update_layout(
                height=285,
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.12,
                    xanchor="center",
                    x=0.5,
                ),
                annotations=[
                    dict(
                        text=f"<b>{total}</b><br><span style='font-size:11px'>Vehicles</span>",
                        x=0.5,
                        y=0.5,
                        showarrow=False,
                        font=dict(size=23, color=NAVY),
                    )
                ],
            )

            st.plotly_chart(
                style_plot(fig, 300),
                use_container_width=True,
            )

        st.metric(
            "AVERAGE FLEET HEALTH",
            f"{avg_health:.1f} / 100" if pd.notna(avg_health) else "N/A",
        )

    with right:
        section_heading(
            "Vehicle health ranking",
            "Latest health score by vehicle. Lower scores indicate greater concern.",
        )

        chart_data = vehicles.copy()

        chart_data["health_score"] = pd.to_numeric(
            chart_data["health_score"],
            errors="coerce",
        )

        chart_data = chart_data.dropna(subset=["health_score"])
        chart_data = chart_data.sort_values("health_score")

        if chart_data.empty:
            st.plotly_chart(
                make_empty_chart("No health score data"),
                use_container_width=True,
            )
        else:
            fig = px.bar(
                chart_data,
                x="asset_id",
                y="health_score",
                color="status",
                color_discrete_map=STATUS_COLORS,
                category_orders={
                    "status": ["HEALTHY", "WARNING", "CRITICAL"]
                },
            )

            fig.update_traces(
                marker_line_width=0,
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Health score: %{y}/100"
                    "<extra></extra>"
                ),
            )

            fig.update_layout(
                height=350,
                yaxis=dict(
                    range=[0, 100],
                    title="Health score",
                    dtick=20,
                ),
                xaxis_title=None,
                bargap=0.42,
                showlegend=True,
            )

            st.plotly_chart(
                style_plot(fig, 350),
                use_container_width=True,
            )

    st.divider()

    # Fleet registry
    section_heading(
        "Fleet registry",
        "Most recent stored reading for each vehicle.",
    )

    fleet = vehicles[
        ["asset_id", "health_score", "status", "timestamp"]
    ].copy()

    fleet.columns = [
        "VEHICLE",
        "HEALTH SCORE",
        "STATUS",
        "LAST TELEMETRY",
    ]

    fleet["HEALTH SCORE"] = fleet["HEALTH SCORE"].apply(
        lambda value: (
            f"{float(value):.0f}/100"
            if pd.notna(value)
            else "N/A"
        )
    )

    st.dataframe(
        fleet,
        hide_index=True,
        use_container_width=True,
    )

    st.divider()

    # Active fault register
    section_heading(
        "Active fault register",
        "Faults currently active in the latest vehicle states.",
    )

    fault_rows = []

    for _, vehicle in vehicles.iterrows():
        issues = vehicle["issues"]

        if not isinstance(issues, dict):
            continue

        for issue_id, issue in issues.items():
            if isinstance(issue, dict):
                fault_rows.append({
                    "VEHICLE": vehicle["asset_id"],
                    "FAULT": issue_id.replace("_", " ").upper(),
                    "SEVERITY": issue.get("severity", "UNKNOWN"),
                    "DETAIL": issue.get("message", ""),
                })
            else:
                fault_rows.append({
                    "VEHICLE": vehicle["asset_id"],
                    "FAULT": issue_id.replace("_", " ").upper(),
                    "SEVERITY": "UNKNOWN",
                    "DETAIL": str(issue),
                })

    if fault_rows:
        st.dataframe(
            pd.DataFrame(fault_rows),
            hide_index=True,
            use_container_width=True,
        )
    else:
        st.success("No active faults across the fleet.")


# =========================================================
# VEHICLE EXPLORER
# =========================================================

elif page == "Vehicle Explorer":

    section_heading(
        "Vehicle selection",
        "Choose a vehicle to inspect its latest telemetry and history.",
    )

    selected = st.selectbox(
        "SELECT VEHICLE",
        vehicles["asset_id"].tolist(),
    )

    vehicle = vehicles[
        vehicles["asset_id"] == selected
    ].iloc[0]

    telemetry = vehicle["telemetry"]

    engine = telemetry.get("engine") or {}
    electrical = telemetry.get("electrical") or {}
    cooling = telemetry.get("cooling") or {}
    brakes = telemetry.get("brakes") or {}
    tyres = telemetry.get("tyres") or {}
    vibration = telemetry.get("vibration") or {}
    transmission = telemetry.get("transmission") or {}

    current_status = str(vehicle["status"]).upper()
    current_color = status_color(current_status)

    st.markdown(
        f"""
        <div class="profile-card" style="border-left:5px solid {current_color}">
            <div class="profile-label">SELECTED VEHICLE</div>
            <div class="profile-name">{html.escape(str(selected))}</div>
            <div class="profile-meta">
                <span class="status-pill"
                    style="background:{current_color}18;color:{current_color}">
                    {html.escape(current_status)}
                </span>
                &nbsp;&nbsp;Latest reading: {html.escape(str(vehicle["timestamp"]))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    section_heading("Vehicle health", "Primary engine and operating indicators")

    a, b, c, d = st.columns(4)

    a.metric(
        "HEALTH SCORE",
        f"{vehicle['health_score']}/100"
        if pd.notna(vehicle["health_score"])
        else "N/A",
    )

    b.metric("ENGINE RPM", number_or_na(engine.get("engine_rpm")))
    c.metric(
        "ENGINE TEMPERATURE",
        number_or_na(engine.get("engine_temp_c"), " °C"),
    )
    d.metric(
        "ENGINE LOAD",
        number_or_na(engine.get("engine_load_pct"), "%"),
    )

    st.divider()

    section_heading(
        "Powertrain and electrical",
        "Current sensor values from the selected vehicle.",
    )

    p1, p2, p3, p4 = st.columns(4)

    p1.metric(
        "OIL PRESSURE",
        number_or_na(engine.get("oil_pressure_psi"), " PSI"),
    )

    p2.metric(
        "OIL TEMPERATURE",
        number_or_na(engine.get("oil_temp_c"), " °C"),
    )

    p3.metric(
        "BATTERY VOLTAGE",
        number_or_na(electrical.get("battery_voltage"), " V"),
    )

    p4.metric(
        "COOLANT LEVEL",
        number_or_na(cooling.get("coolant_level_pct"), "%"),
    )

    st.write("")

    section_heading("Additional telemetry", "Other available vehicle sensors")

    q1, q2, q3, q4 = st.columns(4)

    q1.metric(
        "COOLANT TEMPERATURE",
        number_or_na(engine.get("coolant_temp_c"), " °C"),
    )

    q2.metric(
        "TRANSMISSION TEMP",
        number_or_na(transmission.get("transmission_temp_c"), " °C"),
    )

    q3.metric(
        "ODOMETER",
        number_or_na(telemetry.get("odometer_km"), " km"),
    )

    q4.metric(
        "FRONT BRAKE TEMP",
        number_or_na(brakes.get("brake_temp_front_c"), " °C"),
    )

    with st.expander("Brake, tyre, vibration and diagnostic details"):
        detail_left, detail_right = st.columns(2)

        with detail_left:
            st.markdown("**Brake system**")
            st.json(brakes)

            st.markdown("**Tyre pressure**")
            st.json(tyres)

        with detail_right:
            st.markdown("**Vibration**")
            st.json(vibration)

            st.markdown("**Diagnostic trouble codes**")
            st.json(
                telemetry.get("diagnostic_trouble_codes", [])
            )

    st.divider()

    section_heading(
        "Sensor history",
        "Recent stored readings for the selected vehicle.",
    )

    sensor_history = extract_sensor_history(
        trend,
        selected,
    )

    if sensor_history.empty:
        st.info("No historical sensor readings available.")
    else:
        tab_temp, tab_oil, tab_battery, tab_coolant, tab_rpm = st.tabs(
            [
                "Engine temperature",
                "Oil pressure",
                "Battery voltage",
                "Coolant level",
                "Engine RPM",
            ]
        )

        sensor_tabs = [
            (
                tab_temp,
                "engine_temp_c",
                "Engine temperature",
                "°C",
                RED,
            ),
            (
                tab_oil,
                "oil_pressure_psi",
                "Oil pressure",
                "PSI",
                AMBER,
            ),
            (
                tab_battery,
                "battery_voltage",
                "Battery voltage",
                "V",
                BLUE,
            ),
            (
                tab_coolant,
                "coolant_level_pct",
                "Coolant level",
                "%",
                TEAL,
            ),
            (
                tab_rpm,
                "engine_rpm",
                "Engine RPM",
                "RPM",
                PURPLE,
            ),
        ]

        for tab, column, label, unit, color in sensor_tabs:
            with tab:
                chart_data = sensor_history[
                    ["timestamp", column]
                ].dropna()

                if chart_data.empty:
                    st.info(f"No {label.lower()} history available.")
                else:
                    fig = px.line(
                        chart_data,
                        x="timestamp",
                        y=column,
                    )

                    fig.update_traces(
                        line=dict(
                            color=color,
                            width=2.5,
                        ),
                        hovertemplate=(
                            "%{x}<br>"
                            f"{label}: %{{y:.2f}} {unit}"
                            "<extra></extra>"
                        ),
                    )

                    fig.update_layout(
                        height=310,
                        xaxis_title=None,
                        yaxis_title=unit,
                        showlegend=False,
                    )

                    st.plotly_chart(
                        style_plot(fig, 310),
                        use_container_width=True,
                    )

    st.divider()

    section_heading(
        "Current fault status",
        "Active issues recorded in the latest vehicle state.",
    )

    issues = vehicle["issues"]

    if isinstance(issues, dict) and issues:
        for issue_id, issue in issues.items():
            if isinstance(issue, dict):
                severity = str(
                    issue.get("severity", "UNKNOWN")
                ).upper()
                message = issue.get("message", "")
            else:
                severity = "UNKNOWN"
                message = str(issue)

            issue_text = (
                f"{issue_id.replace('_', ' ').title()} — {message}"
            )

            if severity == "CRITICAL":
                st.error(f"CRITICAL · {issue_text}")
            elif severity == "WARNING":
                st.warning(f"WARNING · {issue_text}")
            else:
                st.info(f"{severity} · {issue_text}")
    else:
        st.success("No active faults detected for this vehicle.")


# =========================================================
# ALERT CENTER
# =========================================================

elif page == "Alert Center":

    section_heading(
        "Alert operations",
        "Recorded fault activations and resolutions from the alert history.",
    )

    if alerts.empty:
        st.info("No alert history is available.")
    else:
        new_count = int(
            (alerts["event_type"] == "NEW").sum()
        )

        resolved_count = int(
            (alerts["event_type"] == "RESOLVED").sum()
        )

        critical_events = int(
            (alerts["severity"] == "CRITICAL").sum()
        )

        s1, s2, s3, s4 = st.columns(4)

        s1.metric("EVENTS LOADED", f"{len(alerts):02d}")
        s2.metric("NEW EVENTS", f"{new_count:02d}")
        s3.metric("RESOLVED EVENTS", f"{resolved_count:02d}")
        s4.metric("CRITICAL EVENTS", f"{critical_events:02d}")

        st.write("")

        section_heading(
            "Filter event stream",
            "Narrow the event history using event type, severity and vehicle.",
        )

        f1, f2, f3 = st.columns(3)

        with f1:
            event_filter = st.selectbox(
                "EVENT TYPE",
                ["ALL", "NEW", "RESOLVED"],
            )

        with f2:
            severity_filter = st.selectbox(
                "SEVERITY",
                ["ALL", "CRITICAL", "WARNING"],
            )

        with f3:
            vehicle_filter = st.selectbox(
                "VEHICLE",
                ["ALL"] + vehicles["asset_id"].tolist(),
            )

        filtered = alerts.copy()

        if event_filter != "ALL":
            filtered = filtered[
                filtered["event_type"] == event_filter
            ]

        if severity_filter != "ALL":
            filtered = filtered[
                filtered["severity"] == severity_filter
            ]

        if vehicle_filter != "ALL":
            filtered = filtered[
                filtered["asset_id"] == vehicle_filter
            ]

        st.divider()

        result_left, result_right = st.columns([3, 1])

        with result_left:
            section_heading("Event stream")

        with result_right:
            st.markdown(
                f"""
                <div style="
                    text-align:right;
                    color:#8290A3;
                    font-size:0.75rem;
                    font-weight:800;
                    padding-top:0.25rem;
                ">
                    {len(filtered)} EVENTS
                </div>
                """,
                unsafe_allow_html=True,
            )

        if filtered.empty:
            st.info("No events match the selected filters.")
        else:
            display = filtered[
                [
                    "timestamp",
                    "asset_id",
                    "issue_id",
                    "event_type",
                    "severity",
                    "message",
                ]
            ].copy()

            display.columns = [
                "TIMESTAMP",
                "VEHICLE",
                "FAULT",
                "EVENT",
                "SEVERITY",
                "DETAIL",
            ]

            st.dataframe(
                display,
                hide_index=True,
                use_container_width=True,
            )

        st.divider()

        section_heading(
            "Latest alert activity",
            "The most recent matching events.",
        )

        latest_events = filtered.head(8)

        if latest_events.empty:
            st.caption("No recent events to display.")
        else:
            for _, event in latest_events.iterrows():
                severity = str(
                    event.get("severity", "UNKNOWN")
                ).upper()

                event_type = str(
                    event.get("event_type", "UNKNOWN")
                ).upper()

                color = status_color(severity)

                timestamp = event.get("timestamp")

                timestamp_text = (
                    timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")
                    if pd.notna(timestamp)
                    else "Unknown timestamp"
                )

                asset = html.escape(str(event.get("asset_id", "Unknown vehicle")))
                issue = html.escape(
                    str(event.get("issue_id", "")).replace("_", " ").upper()
                )
                message = html.escape(str(event.get("message", "")))

                st.markdown(
                    f"""
                    <div class="event-card" style="border-left-color:{color}">
                        <div style="
                            display:flex;
                            justify-content:space-between;
                            gap:1rem;
                            flex-wrap:wrap;
                        ">
                            <span class="event-title">
                                {asset} · {issue}
                            </span>
                            <span style="
                                color:{color};
                                font-size:0.69rem;
                                font-weight:850;
                                letter-spacing:0.06em;
                            ">
                                {html.escape(event_type)} / {html.escape(severity)}
                            </span>
                        </div>
                        <div class="event-detail">{message}</div>
                        <div class="event-time">{html.escape(timestamp_text)}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div class="footer">
        <span>ATHENA / FLEET INTELLIGENCE SYSTEM</span>
        <span>CONFIGURE 2026 · LIVE VEHICLE MONITORING</span>
    </div>
    """,
    unsafe_allow_html=True,
)
