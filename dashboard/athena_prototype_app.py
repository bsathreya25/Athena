
# pyright: reportMissingImports=false, reportMissingModuleSource=false

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import time

from datetime import datetime, timedelta
from streamlit_autorefresh import st_autorefresh


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="ATHENA | Fleet Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================================
# THEME COLORS
# ==========================================================

BG = "#080b10"
PANEL = "#111720"
BORDER = "#252f3c"

GREEN = "#b5ff38"
AMBER = "#ffbd4a"
RED = "#ff5b62"
BLUE = "#36c5f0"
PURPLE = "#a78bfa"
ORANGE = "#ff7b54"

TEXT = "#e8edf5"
MUTED = "#8997a8"


# ==========================================================
# CUSTOM CSS
# ==========================================================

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

/* Sidebar text contrast */

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] .stRadio p,
[data-testid="stSidebar"] .stSlider label,
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stToggle label {
    color: #d4dce7 !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #c2ccd8;
}

[data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
    color: #c2ccd8 !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    color: #d4dce7 !important;
    font-size: 13px;
}

[data-testid="stSidebar"] input {
    accent-color: #b5ff38;
}

/* BRAND */

.brand {
    font-size: 29px;
    font-weight: 800;
    letter-spacing: 5px;
    color: #b5ff38;
}

.brand-sub {
    color: #8997a8;
    font-size: 10px;
    letter-spacing: 2.5px;
    margin-top: -4px;
}

.sidebar-label {
    color: #8997a8;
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
    min-height: 125px;
    height: 125px;
    box-sizing: border-box;
}

.kpi-label {
    font-size: 11px;
    color: #9aa8b8;
    letter-spacing: 1px;
    font-weight: 600;
}

.kpi-value {
    font-size: 27px;
    font-weight: 750;
    color: #f1f5f9;
    margin-top: 12px;
    line-height: 1.2;
}

.kpi-description {
    font-size: 11px;
    color: #8997a8;
    margin-top: 7px;
}

/* PANELS */

.panel {
    background-color: #111720;
    border: 1px solid #252f3c;
    border-radius: 14px;
    padding: 18px 20px;
    min-height: 190px;
}

.panel-title {
    font-size: 15px;
    font-weight: 650;
    color: #e8edf5;
}

.panel-subtitle {
    font-size: 11px;
    color: #8997a8;
    margin-top: 5px;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: #111720;
    border: 1px solid #252f3c;
    border-radius: 12px;
    padding: 14px;
}

div[data-testid="stMetricLabel"] {
    color: #a4b0be;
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
    color: #8997a8;
    font-size: 10px;
    text-align: center;
    letter-spacing: 1px;
    padding-top: 12px;
}

/* DIVIDERS */

hr {
    border-color: #202a35 !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def create_kpi(label, value, description, value_color=TEXT):
    """Create a consistent KPI card."""

    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value" style="color:{value_color};">
            {value}
        </div>
        <div class="kpi-description">{description}</div>
    </div>
    """


def hex_to_rgba(hex_color, alpha=0.10):
    hex_color = hex_color.lstrip("#")

    red = int(hex_color[0:2], 16)
    green = int(hex_color[2:4], 16)
    blue = int(hex_color[4:6], 16)

    return f"rgba({red}, {green}, {blue}, {alpha})"


def create_chart(dataframe, column, title, color, unit):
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
                shape="spline",
            ),
            fill="tozeroy",
            fillcolor=hex_to_rgba(color, 0.10),
            hovertemplate=(
                "%{y:.2f} " + unit + "<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=14, color=TEXT),
        ),
        height=310,
        template="plotly_dark",
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(color=TEXT, family="Inter"),
        xaxis_title="Time",
        yaxis_title=unit,
        hovermode="x unified",
        margin=dict(l=45, r=20, t=55, b=40),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
        ),
        yaxis=dict(
            gridcolor="#26313d",
            zeroline=False,
        ),
        showlegend=False,
    )

    return fig


# ==========================================================
# SIDEBAR
# ==========================================================

with st.sidebar:

    st.markdown("""
        <div class="brand">ATHENA</div>
        <div class="brand-sub">FLEET INTELLIGENCE SYSTEM</div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown(
        '<div class="sidebar-label">NAVIGATION</div>',
        unsafe_allow_html=True,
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
        unsafe_allow_html=True,
    )

    refresh_rate = st.slider(
        "Refresh interval",
        min_value=1,
        max_value=5,
        value=1,
        help="How frequently simulated readings update.",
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
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div style="margin-top:12px;color:{GREEN};font-size:12px;">
            ● Simulation Active
        </div>
        <div style="color:#8997a8;font-size:11px;margin-top:5px;">
            Backend: Not Connected
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.caption("ATHENA Prototype • v0.3.0")


# ==========================================================
# AUTO REFRESH
# ==========================================================

st_autorefresh(
    interval=refresh_rate * 1000,
    key="athena_refresh",
)


# ==========================================================
# SESSION STATE
# ==========================================================

if "telemetry_data" not in st.session_state:
    st.session_state.telemetry_data = pd.DataFrame(
        columns=["Time", "Temperature", "RPM", "Voltage"]
    )

if "start_time" not in st.session_state:
    st.session_state.start_time = time.time()


# ==========================================================
# SIMULATED TELEMETRY GENERATOR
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


# ==========================================================
# STORE TELEMETRY
# ==========================================================

st.session_state.telemetry_data = pd.concat(
    [
        st.session_state.telemetry_data,
        new_reading,
    ],
    ignore_index=True,
)

history_cutoff = current_time - timedelta(minutes=20)

st.session_state.telemetry_data = (
    st.session_state.telemetry_data[
        st.session_state.telemetry_data["Time"] >= history_cutoff
    ].reset_index(drop=True)
)


# ==========================================================
# FILTER CHART TIME WINDOW
# ==========================================================

if time_window == "1 Minute":
    seconds = 60
elif time_window == "5 Minutes":
    seconds = 300
else:
    seconds = 900

cutoff = current_time - timedelta(seconds=seconds)

data = st.session_state.telemetry_data.copy()

data = data[
    data["Time"] >= cutoff
].reset_index(drop=True)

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


if latest["Voltage"] < 12.0 or latest["Voltage"] > 14.8:
    voltage_status = "WARNING"
else:
    voltage_status = "NORMAL"


if engine_status == "CRITICAL":
    overall_status = "CRITICAL"
elif engine_status == "WARNING" or voltage_status == "WARNING":
    overall_status = "WARNING"
else:
    overall_status = "NORMAL"


status_color = (
    GREEN if overall_status == "NORMAL"
    else AMBER if overall_status == "WARNING"
    else RED
)

voltage_color = (
    GREEN if voltage_status == "NORMAL"
    else AMBER
)


# ==========================================================
# HEADER
# ==========================================================

st.markdown("""
    <div class="main-title">Fleet Intelligence</div>
    <div class="main-subtitle">
        Vehicle telemetry • Performance analytics • Intelligent monitoring
    </div>
""", unsafe_allow_html=True)

st.markdown(
    f"""
    <div class="live-indicator" style="margin-top:12px;">
        ● SIMULATION LIVE
        <span style="color:#8997a8;">
            | Last update: {current_time.strftime("%H:%M:%S")}
        </span>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("")


# ==========================================================
# KPI CARDS
# All four cards now use the same helper function.
# ==========================================================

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
    st.markdown(
        create_kpi(
            "SYSTEM HEALTH",
            overall_status,
            "Current calculated condition",
            value_color=status_color,
        ),
        unsafe_allow_html=True,
    )

st.markdown("")


# ==========================================================
# FLEET OVERVIEW
# ==========================================================

if selected_page == "Fleet Overview":

    st.markdown("### Telemetry Overview")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.plotly_chart(
            create_chart(
                data, "Temperature",
                "Engine Temperature", ORANGE, "°C",
            ),
            use_container_width=True,
        )

    with chart_col2:
        st.plotly_chart(
            create_chart(
                data, "RPM",
                "Engine Speed", BLUE, "RPM",
            ),
            use_container_width=True,
        )

    st.plotly_chart(
        create_chart(
            data, "Voltage",
            "Battery Voltage", PURPLE, "V",
        ),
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

                <div style="color:#a4b0be;font-size:12px;">
                    Engine Temperature
                </div>
                <div style="font-size:23px;font-weight:700;color:#e8edf5;">
                    {latest['Temperature']:.1f} °C
                </div>

                <br>

                <div style="color:#a4b0be;font-size:12px;">
                    Engine RPM
                </div>
                <div style="font-size:23px;font-weight:700;color:#e8edf5;">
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

                <h3 style="color:{voltage_color};">
                    ● {voltage_status}
                </h3>

                <hr>

                <div style="color:#a4b0be;font-size:12px;">
                    Battery Voltage
                </div>
                <div style="font-size:23px;font-weight:700;color:#e8edf5;">
                    {latest['Voltage']:.2f} V
                </div>

                <br>

                <div style="color:#a4b0be;font-size:12px;">
                    Vehicle ID
                </div>
                <div style="font-size:18px;font-weight:600;color:#e8edf5;">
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
                    ● SIMULATOR ACTIVE
                </h3>

                <hr>

                <div style="color:#a4b0be;font-size:12px;">
                    Data Source
                </div>
                <div style="font-size:18px;font-weight:600;color:#e8edf5;">
                    Simulator
                </div>

                <br>

                <div style="color:#a4b0be;font-size:12px;">
                    Backend Integration
                </div>
                <div style="font-size:18px;font-weight:600;color:#e8edf5;">
                    Pending
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ==========================================================
# VEHICLE MONITOR
# ==========================================================

elif selected_page == "Vehicle Monitor":

    st.markdown("### Individual Vehicle Monitoring")

    st.info(
        "Displaying simulated vehicle VH-001. "
        "Real vehicle integration is not connected yet."
    )

    metric1, metric2, metric3, metric4 = st.columns(4)

    with metric1:
        st.metric("Vehicle ID", "VH-001")

    with metric2:
        st.metric(
            "Engine Temperature",
            f"{latest['Temperature']:.1f} °C",
        )

    with metric3:
        st.metric("Engine RPM", f"{latest['RPM']:.0f}")

    with metric4:
        st.metric(
            "Battery Voltage",
            f"{latest['Voltage']:.2f} V",
        )

    st.markdown("### Sensor Trends")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.plotly_chart(
            create_chart(
                data, "Temperature",
                "Temperature Trend", ORANGE, "°C",
            ),
            use_container_width=True,
        )

    with chart_col2:
        st.plotly_chart(
            create_chart(
                data, "RPM",
                "Engine RPM Trend", BLUE, "RPM",
            ),
            use_container_width=True,
        )

    st.plotly_chart(
        create_chart(
            data, "Voltage",
            "Battery Voltage Trend", PURPLE, "V",
        ),
        use_container_width=True,
    )

    st.markdown("### Vehicle Condition")

    st.markdown(
        f"""
        <div class="panel">
            <div class="panel-title">Current Vehicle Status</div>
            <h2 style="color:{status_color};">
                ● {overall_status}
            </h2>
            <div class="panel-subtitle">
                Status calculated from the latest simulated readings.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==========================================================
# TELEMETRY ANALYTICS
# ==========================================================

elif selected_page == "Telemetry Analytics":

    st.markdown("### Sensor Analytics")

    st.caption(
        f"Analysis window: {time_window} | "
        f"Readings available: {len(data)}"
    )

    avg_temperature = data["Temperature"].mean()
    avg_rpm = data["RPM"].mean()
    avg_voltage = data["Voltage"].mean()

    max_temperature = data["Temperature"].max()
    max_rpm = data["RPM"].max()
    min_voltage = data["Voltage"].min()

    analytics_col1, analytics_col2, analytics_col3 = st.columns(3)

    with analytics_col1:
        st.metric(
            "Average Temperature",
            f"{avg_temperature:.2f} °C",
        )

    with analytics_col2:
        st.metric(
            "Average RPM",
            f"{avg_rpm:.0f}",
        )

    with analytics_col3:
        st.metric(
            "Average Voltage",
            f"{avg_voltage:.2f} V",
        )

    st.markdown("### Performance Extremes")

    extreme_col1, extreme_col2, extreme_col3 = st.columns(3)

    with extreme_col1:
        st.metric(
            "Maximum Temperature",
            f"{max_temperature:.2f} °C",
        )

    with extreme_col2:
        st.metric(
            "Maximum RPM",
            f"{max_rpm:.0f}",
        )

    with extreme_col3:
        st.metric(
            "Minimum Voltage",
            f"{min_voltage:.2f} V",
        )

    st.markdown("### Temperature Analysis")

    st.plotly_chart(
        create_chart(
            data, "Temperature",
            "Engine Temperature", ORANGE, "°C",
        ),
        use_container_width=True,
    )

    st.markdown("### Engine Speed Analysis")

    st.plotly_chart(
        create_chart(
            data, "RPM",
            "Engine RPM", BLUE, "RPM",
        ),
        use_container_width=True,
    )

    st.markdown("### Electrical System Analysis")

    st.plotly_chart(
        create_chart(
            data, "Voltage",
            "Battery Voltage", PURPLE, "V",
        ),
        use_container_width=True,
    )

    st.caption(
        "Analytics are calculated from simulated telemetry readings. "
        "They are not actual vehicle performance measurements."
    )


# ==========================================================
# ALERT CENTER
# ==========================================================

elif selected_page == "Alert Center":

    st.markdown("### System Alert Center")

    st.caption(
        "Live status based on the latest simulated sensor readings."
    )

    alert_col1, alert_col2 = st.columns(2)

    with alert_col1:

        st.markdown("#### Engine Temperature")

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
                f"Engine temperature normal: "
                f"{latest['Temperature']:.1f} °C"
            )

    with alert_col2:

        st.markdown("#### Battery Voltage")

        if voltage_status == "WARNING":
            st.warning(
                f"Battery voltage requires attention: "
                f"{latest['Voltage']:.2f} V"
            )

        else:
            st.success(
                f"Battery voltage normal: "
                f"{latest['Voltage']:.2f} V"
            )

    st.markdown("---")
    st.markdown("### Alert Summary")

    summary_col1, summary_col2, summary_col3 = st.columns(3)

    with summary_col1:
        st.metric("Engine Status", engine_status)

    with summary_col2:
        st.metric("Voltage Status", voltage_status)

    with summary_col3:
        st.metric("Overall Health", overall_status)

    st.caption(
        "Demo thresholds are illustrative and must be validated "
        "against the vehicle manufacturer's specifications "
        "before real-world use."
    )


# ==========================================================
# SYSTEM ALERTS ON FLEET OVERVIEW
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
        st.success("VH-001 | Engine temperature normal")

    if voltage_status == "WARNING":
        st.warning(
            f"VH-001 | Battery Voltage Attention | "
            f"{latest['Voltage']:.2f} V"
        )

    else:
        st.success("VH-001 | Battery voltage normal")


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
        ATHENA • INTELLIGENT MOBILITY MONITORING • DEMO MODE
    </div>
""", unsafe_allow_html=True)
