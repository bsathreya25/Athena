
# ATHENA — Vehicle Intelligence Backend

## Project Overview

ATHENA is a vehicle intelligence prototype designed to process telemetry data, monitor sensor conditions, identify abnormal readings, analyse historical trends, manage alerts, calculate a vehicle health score, and generate a rule-based risk assessment.

The backend is built using Python and produces structured JSON reports that can be integrated into a dashboard.

---

## System Architecture

Telemetry Input
      |
      v
Anomaly Detection Engine
      |
      +----> Alert Management
      |
      +----> Health Scoring
      |
Historical Data
      |
      v
Trend Analysis
      |
      v
Unified Master Report
      |
      v
Predictive Risk Engine
      |
      v
Backend Interface
      |
      v
Dashboard Integration

---

## Backend Modules

### 1. anomaly_engine.py

Purpose:
- Reads vehicle telemetry.
- Analyses sensor readings.
- Identifies abnormal conditions using demo thresholds.
- Generates sensor status.
- Creates anomaly analysis report.

Output:
- athena_analysis.json

### 2. alert_manager.py

Purpose:
- Manages generated alerts.
- Assigns severity.
- Maintains alert history.
- Generates alert summaries.

Outputs:
- alert_history.json
- alert_management_report.json

### 3. health_score.py

Purpose:
- Calculates a vehicle health score.
- Applies deductions based on configured sensor conditions.
- Classifies health.

Output:
- health_score_report.json

### 4. trend_analyzer.py

Purpose:
- Analyses historical telemetry.
- Detects rising, falling and fluctuating patterns.
- Generates trend recommendations.

Output:
- trend_analysis_report.json

### 5. athena_master_report.py

Purpose:
- Combines reports from the other intelligence modules.
- Generates overall system status.
- Summarises findings and recommendations.

Output:
- athena_master_report.json

### 6. predictive_risk_engine.py

Purpose:
- Combines health, alerts and trends.
- Calculates an illustrative rule-based risk score.
- Classifies risk as LOW, MODERATE, HIGH or CRITICAL.

Output:
- athena_risk_report.json

IMPORTANT:
This is a rule-based demonstration risk estimate.
It is not a trained machine-learning model or a validated prediction of vehicle failure.

### 7. athena_pipeline.py

Purpose:
- Runs all backend modules in the correct order.
- Stops if a module fails.
- Verifies the expected output reports.

This is the main backend execution file.

### 8. athena_interface.py

Purpose:
- Provides a simple interface for dashboard integration.
- Loads the generated JSON reports.
- Organises the data into a single dictionary.
- Provides functions for running the pipeline and accessing dashboard data.

Main functions:

run_pipeline()
    Executes the complete backend pipeline.

load_reports()
    Loads the generated JSON reports.

get_dashboard_data()
    Returns the organised dashboard data package.

---

## Project Files

### Input Files

sample_telemetry.json
    Current vehicle telemetry.

telemetry_history.json
    Historical telemetry used for trend analysis.

### Python Modules

anomaly_engine.py
alert_manager.py
health_score.py
trend_analyzer.py
athena_master_report.py
predictive_risk_engine.py
athena_pipeline.py
athena_interface.py

### Generated Reports

athena_analysis.json
alert_history.json
alert_management_report.json
health_score_report.json
trend_analysis_report.json
athena_master_report.json
athena_risk_report.json
athena_dashboard_data.json

---

## Requirements

Python 3.12

The backend currently uses Python standard library modules for its intelligence logic.

The dashboard may use additional libraries such as:

- Streamlit
- Plotly
- Pandas

---

## How to Run

Open the ATHENA project folder in VS Code.

Activate the project's virtual environment.

Run the complete backend:

    python athena_pipeline.py

The pipeline executes:

1. Anomaly Detection
2. Alert Management
3. Health Scoring
4. Trend Analysis
5. Unified Master Report
6. Predictive Risk Engine

After execution, all generated JSON reports are available in the project folder.

---

## Dashboard Integration

Import the backend interface:

    from athena_interface import get_dashboard_data

Load the dashboard package:

    data = get_dashboard_data()

Access the vehicle ID:

    vehicle_id = data["vehicle_id"]

Access summary data:

    summary = data["summary"]

Health score:

    health_score = summary["health_score"]

Health classification:

    health_classification = summary["health_classification"]

System status:

    system_status = summary["system_status"]

Risk score:

    risk_score = summary["risk_score"]

Risk level:

    risk_level = summary["risk_level"]

Current alerts:

    current_alerts = summary["current_alerts"]

Trend count:

    trends_detected = summary["trends_detected"]

Sensor data:

    sensors = data["sensors"]

Trend information:

    trends = data["trends"]

Recommendations:

    recommendations = data["recommendations"]

All reports:

    reports = data["reports"]

---

## Example Dashboard Data Structure

The interface provides a structure similar to:

    {
        "vehicle_id": "VH-001",

        "summary": {
            "system_status": "ATTENTION",
            "health_score": 100,
            "health_classification": "HEALTHY",
            "risk_score": 40,
            "risk_level": "MODERATE",
            "current_alerts": 0,
            "critical_alerts": 0,
            "warning_alerts": 0,
            "trends_detected": 2
        },

        "sensors": {},

        "trends": {},

        "recommendations": [],

        "reports": {}
    }

The actual sensor and trend structures are populated from the generated reports.

---

## Integration Workflow

The dashboard should follow this workflow:

1. Call the backend pipeline when a refresh is requested.
2. Check whether the pipeline completed successfully.
3. Load the generated reports.
4. Call get_dashboard_data().
5. Display vehicle information.
6. Display health score.
7. Display risk level.
8. Display active alerts.
9. Display sensor trends.
10. Display recommendations.

---

## Current Demo Vehicle

Vehicle ID:
VH-001

Current simulated telemetry:

Engine Temperature:
88.5 °C

Engine RPM:
1450 RPM

Battery Voltage:
12.6 V

Vehicle Speed:
62 km/h

---

## Current Demo Results

Health Score:
100/100

Health Classification:
HEALTHY

Sensor Health:
NORMAL

Current Alerts:
0

Detected Historical Trends:
2

Risk Score:
40/100

Risk Level:
MODERATE

System Status:
ATTENTION

The ATTENTION status is generated because historical simulated trends are detected, despite the current sensor health being normal.

---

## Important Limitations

ATHENA currently uses simulated telemetry.

The system is a hackathon prototype and has not been validated against manufacturer diagnostic specifications.

The demo thresholds and scoring weights are illustrative.

The risk score is a rule-based estimation and must not be interpreted as an actual probability of vehicle failure.

RPM is monitored but is not currently included in health scoring.

The backend is not currently connected directly to a real vehicle or physical sensor network.

---

## Future Development

- Real-time telemetry ingestion
- Vehicle sensor integration
- Live dashboard updates
- More robust alert resolution and deduplication
- More sensor analysis rules
- Improved risk estimation
- Historical database storage
- Machine-learning-based predictive maintenance after appropriate data collection and validation
- Automated testing of all backend modules
- Cloud deployment

---

## Team Integration

The ATHENA backend is designed to operate independently from the dashboard.

The dashboard developer can use:

    athena_interface.py

to retrieve the backend's organised data.

The backend produces JSON reports so the dashboard can display vehicle intelligence without needing to implement the analysis logic itself.

---

## Project Name

ATHENA

Automotive Telemetry Health & Enhanced Network Analytics

Prototype developed for a mobility hackathon.
