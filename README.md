# ATHENA — Intelligent Vehicle Health Monitoring

ATHENA is a vehicle health monitoring project developed for the Configure 2026 Mobility Hackathon by Condense and Bosch MPS.

The project processes vehicle telemetry and generates diagnostic insights, health scores, alerts, trend analysis, and risk summaries.

## Project Architecture

```text
Athena/
|-- backend/
|   |-- consumer.py
|   |-- health_engine.py
|   |-- history.py
|   |-- anomaly_engine.py
|   |-- alert_manager.py
|   |-- health_score.py
|   |-- trend_analyzer.py
|   |-- predictive_risk_engine.py
|   |-- athena_master_report.py
|   |-- athena_interface.py
|   |-- athena_quality_check.py
|   |-- athena_pipeline.py
|   |-- sample_telemetry.json
|   |-- telemetry_history.json
|   |-- test_athena.py
|   |-- test_anomaly_failures.py
|   |-- test_alert_failures.py
|   `-- test_alert_lifecycle.py
|-- dashboard/
|   |-- app.py
|   |-- athena_prototype_app.py
|   `-- athena_prototype_backup.py
|-- demo_reports/
|-- docs/
|   |-- ATHENA_BACKEND_GUIDE.md
|   `-- README_ORIGINAL_TEAM.md
|-- requirements.txt
`-- README.md
```

## Backend Capabilities

- Telemetry validation and anomaly detection.
- Alert creation, updating, resolution, and history tracking.
- Vehicle health score calculation.
- Historical trend analysis.
- Illustrative predictive risk estimation.
- Consolidated vehicle health reporting.
- Dashboard data export.
- Automated quality and integrity checks.

## Requirements

- Python 3.12 recommended.
- pip.
- Git.

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Backend Pipeline

From the repository root:

```bash
cd backend
python athena_pipeline.py
```

## Running the Tests

Run from the backend directory:

```bash
python test_athena.py
python test_anomaly_failures.py
python test_alert_failures.py
python test_alert_lifecycle.py
```

## Demo Reports

The `demo_reports/` directory contains sample snapshots for anomaly analysis, alert management, health scoring, trend analysis, risk estimation, dashboard data, consolidated reports, and quality verification.

These are demonstration outputs, not a substitute for live vehicle data.

## Dashboard

The existing team dashboard is retained in `dashboard/app.py`.

Additional dashboard prototypes are preserved separately and do not replace the original dashboard.

## Documentation

See `docs/ATHENA_BACKEND_GUIDE.md` for backend implementation details.

The original team README is preserved at `docs/README_ORIGINAL_TEAM.md`.

## Important Notes

- Sample telemetry is used for demonstration and testing.
- Risk calculations and thresholds are illustrative and require validation against manufacturer specifications and real-world data before operational use.
- The project should not be treated as a certified vehicle diagnostic or safety system.
- Generated runtime reports are excluded from Git; curated demonstration snapshots are maintained in `demo_reports/`.

## Project Status

The backend pipeline and its test suites have been executed successfully in the development environment. See the backend documentation and test results for implementation details.
