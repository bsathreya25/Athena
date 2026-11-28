
# pyright: reportMissingImports=false, reportMissingModuleSource=false

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import time
from datetime import datetime
from streamlit_autorefresh import st_autorefresh


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="VIGILANT | Fleet Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================================
# THEME
# ==========================================================

BG = "#080b10"
PANEL = "#111720"
BORDER = "#252f3c"
GREEN = "#b5ff38"
AMBER = "#ffbd4a"
RED = "#ff5b62"
BLUE = "#36c5f0"
PURPLE = "#a78bfa"
TEXT = "#e8edf5"
MUTED = "#8997a8"


st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background-color: #080b10;
    color: #e8edf5;
    font-family: 'Inter', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background-color: #0d1118;
    border-right: 1px solid #202a35;
}

[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem;
}

/* BRAND */

.brand {
    font-size: 27px;
    font-weight: 800;
    letter-spacing: 4px;
    color: #b5ff38;
}

.brand-sub {
    color: #697786;
    font-size: 10px;
    letter-spacing: 2.5px;
    margin-top: -4px;
}

.sidebar-label {
    color: #748291;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
}

/* HEADER */

.main-title {
    font-size: 30px;
    font-weight: 750;
    letter-spacing: -0.7px;
    color: #f1f5f9;
}

.main-subtitle {
    font-size: 13px;
    color: #8997a8;
    margin-top: 5px;
}

.live-indicator {
    color: #b5ff38;
    font-size: 12px;
    font-weight: 600;
}

/* KPI CARDS */

.kpi-card {
    background: linear-gradient(145deg, #151c25, #10151c);
    border: 1px solid #252f3c;
    border-radius: 14px;
    padding: 18px 20px;
    min-height: 122px;
}

.kpi-label {
    font-size: 11px;
    color: #8a98a8;
    letter-spacing: 1px;
    font-weight: 600;
}

.kpi-value {
    font-size: 28px;
    font-weight: 750;
    color: #f1f5f9;
    margin-top: 12px;
}

.kpi-description {
    font-size: 11px;
    color: #687786;
    margin-top: 5px;
}

/* PANELS */

.panel {
    background-color: #111720;
    border: 1px solid #252f3c;
    border-radius: 14px;
    padding: 18px 20px;
}

.panel-title {
    font-size: 15px;
    font-weight: 650;
    color: #e8edf5;
}

.panel-subtitle {
    font-size: 11px;
    color: #758496;
    margin-top: 5px;
}

/* STATUS */

.status-normal {
    color: #b5ff38;
}

.status-warning {
    color: #ffbd4a;
}

.status-critical {
    color: #ff5b62;
}

.status-offline {
    color: #8997a8;
}

/* DIVIDERS */

hr {
    border-color: #202a35 !important;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: #111720;
    border: 1px solid #252f3c;
    border-radius: 12px;
    padding: 14px;
}

div[data-testid="stMetricLabel"] {
    color: #8997a8;
}

div[data-testid="stMetricValue"] {
    color: #f1f5f9;
}

/* SELECT BOXES */

div[data-baseweb="select"] > div {
    background-color: #111720;
    border-color: #252f3c;
}

/* FOOTER */

.footer {
    color: #586574;
    font-size: 10px;
    text-align: center;
    letter-spacing: 1px;
    padding-top: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# SIDEBAR
# ==========================================================

with st.sidebar:

    st.markdown("""
        <div class="brand">VIGILANT</div>
        <div class="brand-sub">FLEET INTELLIGENCE SYSTEM</div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown(
        '<div class="sidebar-label">NAVIGATION</div>',
        unsafe_allow_html=True
    )

    selected_page = st.radio(
        "Navigation",
        [
            "Fleet Overview",
            "Vehicle Monitor",
            "Telemetry Analytics",
            "Alert Center",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")

    st.markdown(
        '<div class="sidebar-label">DEMO SETTINGS</div>',
        unsafe_allow_html=True
    )

    refresh_rate = st.slider(
        "Refresh interval",
        min_value=1,
        max_value=5,
        value=1,
        help="How frequently the simulated readings update.",
    )

    time_window = st.selectbox(
        "Chart time window",
        ["1 Minute", "5 Minutes", "15 Minutes"],
    )

    show_alerts = st.toggle(
        "Show system alerts",
        value=True,
    )

    st.markdown("---")

    st.markdown(
        '<div class="sidebar-label">CONNECTION STATUS</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div style="margin-top:12px;color:{GREEN};font-size:12px;">'
        '● Demo Simulation Active</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div style="color:#758496;font-size:11px;margin-top:5px;">'
        'Backend: Not Connected</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.caption("VIGILANT Prototype • v0.1.0")


# ==========================================================
# AUTO REFRESH
# ==========================================================

st_autorefresh(
    interval=refresh_rate * 1000,
    key="vigilant_refresh",
)


# ==========================================================
# SESSION STATE
# ==========================================================

if "telemetry_data" not in st.session_state:

    st.session_state.telemetry_data = pd.DataFrame(
        columns=[
            "Time",
            "Temperature",
            "RPM",
            "Voltage",
        ]
    )

if "start_time" not in st.session_state:

    st.session_state.start_time = time.time()


# ==========================================================
# SIMULATED TELEMETRY
# ==========================================================

elapsed = time.time() - st.session_state.start_time

temperature = (
    85
    + 5 * np.sin(elapsed / 15)
    + np.random.normal(0, 0.8)
)

rpm = (
    1000
    + 600 * np.sin(elapsed / 5)
    + np.random.normal(0, 100)
)

rpm = max(0, rpm)

voltage = (
    12.6
    + 0.15 * np.sin(elapsed / 10)
    + np.random.normal(0, 0.03)
)

current_time = datetime.now()


new_reading = pd.DataFrame([{
    "Time": current_time,
    "Temperature": temperature,
    "RPM": rpm,
    "Voltage": voltage,
}])


st.session_state.telemetry_data = pd.concat(
    [
        st.session_state.telemetry_data,
        new_reading,
    ],
    ignore_index=True,
)


# ==========================================================
# FILTER TIME WINDOW
# ==========================================================

data = st.session_state.telemetry_data.copy()

if time_window == "1 Minute":
    seconds = 60

elif time_window == "5 Minutes":
    seconds = 300

else:
    seconds = 900


cutoff = current_time.timestamp() - seconds

data = data[
    data["Time"].apply(
        lambda x: x.timestamp()
    ) >= cutoff
]

# Safety: Ensure data exists
if data.empty:
    data = st.session_state.telemetry_data.copy()

latest = data.iloc[-1]


# ==========================================================
# STATUS CALCULATIONS
# ==========================================================

if latest["Temperature"] >= 100:
    engine_status = "CRITICAL"

elif latest["Temperature"] >= 95:
    engine_status = "WARNING"

else:
    engine_status = "NORMAL"


if latest["Voltage"] < 12.0:
    voltage_status = "WARNING"

elif latest["Voltage"] > 14.8:
    voltage_status = "WARNING"

else:
    voltage_status = "NORMAL"


if engine_status == "CRITICAL":
    overall_status = "CRITICAL"

elif engine_status == "WARNING" or voltage_status == "WARNING":
    overall_status = "WARNING"

else:
    overall_status = "NORMAL"


# ==========================================================
# HEADER
# ==========================================================

st.markdown("""
    <div class="main-title">Fleet Intelligence</div>
    <div class="main-subtitle">
        Real-time telemetry • Vehicle health • Intelligent monitoring
    </div>
""", unsafe_allow_html=True)

st.markdown(
    f'<div class="live-indicator" style="margin-top:12px;">'
    f'● SIMULATION LIVE '
    f'<span style="color:#758496;">'
    f'| Last update: {current_time.strftime("%H:%M:%S")}'
    f'</span></div>',
    unsafe_allow_html=True
)

st.markdown("")


# ==========================================================
# KPI CARDS
# ==========================================================

def create_kpi(label, value, description):

    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-description">{description}</div>
    </div>
    """


col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(
        create_kpi(
            "ENGINE TEMPERATURE",
            f"{latest['Temperature']:.1f} °C",
            "Current sensor reading",
        ),
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        create_kpi(
            "ENGINE SPEED",
            f"{latest['RPM']:.0f} RPM",
            "Rotational speed",
        ),
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        create_kpi(
            "BATTERY VOLTAGE",
            f"{latest['Voltage']:.2f} V",
            "Electrical system",
        ),
        unsafe_allow_html=True,
    )

with col4:

    status_color = (
        GREEN if overall_status == "NORMAL"
        else AMBER if overall_status == "WARNING"
        else RED
    )

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">SYSTEM HEALTH</div>
            <div class="kpi-value" style="color:{status_color};">
                {overall_status}
            </div>
            <div class="kpi-description">
                Current calculated condition
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


st.markdown("")


# ==========================================================
# CHART CREATION
# ==========================================================

def create_chart(
    dataframe,
    column,
    title,
    color,
    unit,
):

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=dataframe["Time"],
            y=dataframe[column],
            mode="lines",
            name=title,
            line=dict(
                color=color,
                width=2.5,
            ),
            fill="tozeroy",
            fillcolor=color.replace(
                "rgb",
                "rgba",
            ).replace(
                ")",
                ", 0.08)",
            ) if color.startswith("rgb") else None,
        )
    )

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(
                size=14,
                color=TEXT,
            ),
        ),
        height=310,
        template="plotly_dark",
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(
            color=TEXT,
            family="Inter",
        ),
        xaxis_title="Time",
        yaxis_title=unit,
        hovermode="x unified",
        margin=dict(
            l=45,
            r=20,
            t=55,
            b=40,
        ),
        xaxis=dict(
            showgrid=False,
        ),
        yaxis=dict(
            gridcolor="#26313d",
        ),
        showlegend=False,
    )

    return fig


# ==========================================================
# FLEET OVERVIEW
# ==========================================================

if selected_page == "Fleet Overview":

    st.markdown("### Telemetry Overview")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:

        temperature_chart = create_chart(
            data,
            "Temperature",
            "Engine Temperature",
            "#ff7b54",
            "°C",
        )

        st.plotly_chart(
            temperature_chart,
            use_container_width=True,
        )

    with chart_col2:

        rpm_chart = create_chart(
            data,
            "RPM",
            "Engine Speed",
            "#36c5f0",
            "RPM",
        )

        st.plotly_chart(
            rpm_chart,
            use_container_width=True,
        )

    voltage_chart = create_chart(
        data,
        "Voltage",
        "Battery Voltage",
        "#a78bfa",
        "V",
    )

    st.plotly_chart(
        voltage_chart,
        use_container_width=True,
    )

    st.markdown("### Vehicle Monitor")

    vehicle_col1, vehicle_col2, vehicle_col3 = st.columns(3)

    with vehicle_col1:

        st.markdown(
            f"""
            <div class="panel">
                <div class="panel-title">VH-001</div>
                <div class="panel-subtitle">Demo Vehicle</div>
                <h3 style="color:{status_color};">
                    ● {overall_status}
                </h3>
                <hr>
                <div style="color:#8997a8;font-size:12px;">
                    Engine Temperature
                </div>
                <div style="font-size:23px;font-weight:700;">
                    {latest['Temperature']:.1f} °C
                </div>
                <br>
                <div style="color:#8997a8;font-size:12px;">
                    RPM
                </div>
                <div style="font-size:23px;font-weight:700;">
                    {latest['RPM']:.0f}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with vehicle_col2:

        st.markdown(
            f"""
            <div class="panel">
                <div class="panel-title">Electrical System</div>
                <div class="panel-subtitle">Battery monitoring</div>
                <h3 style="color:{GREEN};">
                    ● {voltage_status}
                </h3>
                <hr>
                <div style="color:#8997a8;font-size:12px;">
                    Battery Voltage
                </div>
                <div style="font-size:23px;font-weight:700;">
                    {latest['Voltage']:.2f} V
                </div>
                <br>
                <div style="color:#8997a8;font-size:12px;">
                    Vehicle ID
                </div>
                <div style="font-size:18px;font-weight:600;">
                    VH-001
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with vehicle_col3:

        st.markdown(
            """
            <div class="panel">
                <div class="panel-title">Connectivity</div>
                <div class="panel-subtitle">Telemetry connection</div>
                <h3 style="color:#b5ff38;">
                    ● ONLINE
                </h3>
                <hr>
                <div style="color:#8997a8;font-size:12px;">
                    Data Source
                </div>
                <div style="font-size:18px;font-weight:600;">
                    Simulator
                </div>
                <br>
                <div style="color:#8997a8;font-size:12px;">
                    Integration
                </div>
                <div style="font-size:18px;font-weight:600;">
                    Pending
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ==========================================================
# VEHICLE MONITOR PAGE
# ==========================================================

elif selected_page == "Vehicle Monitor":

    st.markdown("### Individual Vehicle Monitoring")

    st.info(
        "Currently displaying simulated vehicle VH-001. "
        "Multi-vehicle monitoring will be added in a later stage."
    )

    st.metric(
        "Vehicle ID",
        "VH-001",
    )

    st.metric(
        "Engine Temperature",
        f"{latest['Temperature']:.1f} °C",
    )

    st.metric(
        "Engine RPM",
        f"{latest['RPM']:.0f}",
    )

    st.metric(
        "Battery Voltage",
        f"{latest['Voltage']:.2f} V",
    )

    st.markdown("### Sensor Trends")

    st.plotly_chart(
        create_chart(
            data,
            "Temperature",
            "Temperature Trend",
            "#ff7b54",
            "°C",
        ),
        use_container_width=True,
    )


# ==========================================================
# TELEMETRY ANALYTICS PAGE
# ==========================================================

elif selected_page == "Telemetry Analytics":

    st.markdown("### Sensor Analytics")

    st.plotly_chart(
        create_chart(
            data,
            "Temperature",
            "Engine Temperature",
            "#ff7b54",
            "°C",
        ),
        use_container_width=True,
    )

    st.plotly_chart(
        create_chart(
            data,
            "RPM",
            "Engine RPM",
            "#36c5f0",
            "RPM",
        ),
        use_container_width=True,
    )

    st.plotly_chart(
        create_chart(
            data,
            "Voltage",
            "Battery Voltage",
            "#a78bfa",
            "V",
        ),
        use_container_width=True,
    )


# ==========================================================
# ALERT CENTER
# ==========================================================

elif selected_page == "Alert Center":

    st.markdown("### System Alert Center")

    if engine_status == "CRITICAL":

        st.error(
            f"CRITICAL: Engine temperature is "
            f"{latest['Temperature']:.1f} °C"
        )

    elif engine_status == "WARNING":

        st.warning(
            f"WARNING: Engine temperature is "
            f"{latest['Temperature']:.1f} °C"
        )

    else:

        st.success(
            "Engine temperature is within the demo range."
        )

    if voltage_status == "WARNING":

        st.warning(
            f"Battery voltage requires attention: "
            f"{latest['Voltage']:.2f} V"
        )

    else:

        st.success(
            "Battery voltage is within the demo range."
        )


# ==========================================================
# ALERTS SECTION
# ==========================================================

if show_alerts and selected_page == "Fleet Overview":

    st.markdown("### System Alerts")

    if engine_status == "CRITICAL":

        st.error(
            f"VH-001 | Critical Engine Temperature | "
            f"{latest['Temperature']:.1f} °C"
        )

    elif engine_status == "WARNING":

        st.warning(
            f"VH-001 | Elevated Engine Temperature | "
            f"{latest['Temperature']:.1f} °C"
        )

    else:

        st.success(
            "VH-001 | Engine temperature normal"
        )

    if voltage_status == "WARNING":

        st.warning(
            f"VH-001 | Battery Voltage Attention | "
            f"{latest['Voltage']:.2f} V"
        )

    else:

        st.success(
            "VH-001 | Battery voltage normal"
        )


# ==========================================================
# RAW SENSOR DATA
# ==========================================================

with st.expander("View Raw Sensor Data"):

    st.dataframe(
        data.tail(50).sort_values(
            "Time",
            ascending=False,
        ),
        use_container_width=True,
        hide_index=True,
    )


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.markdown("""
    <div class="footer">
        VIGILANT • INTELLIGENT MOBILITY MONITORING • DEMO MODE
    </div>
""", unsafe_allow_html=True)
