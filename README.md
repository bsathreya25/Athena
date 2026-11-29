# ATHENA — Intelligent Vehicle Health Monitoring

ATHENA is a vehicle health monitoring project developed for the Configure 2026 Mobility Hackathon by Condense and Bosch MPS.

The project processes vehicle telemetry and generates diagnostic insights, health scores, alerts, trend analysis, and risk summaries.

## Problem Statement

Fleet operators need a reliable way to monitor vehicle conditions and identify potential issues using vehicle data.

## Proposed Solution

ATHENA processes simulated vehicle telemetry through a Condense/Kafka pipeline. Its Python backend evaluates sensor readings, calculates vehicle health scores, records readings and alert events in SQLite, and exposes the information through a REST API consumed by a React dashboard.

## Key Features

- Real-time vehicle telemetry monitoring
- Vehicle condition monitoring and health scoring
- Abnormal sensor reading detection
- Alert generation and lifecycle tracking
- Sensor data validation
- Fleet overview and individual vehicle exploration
- Historical telemetry visualisation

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

Ask User
Completed with input: {
  "message": "Do you mean improve the formatting of the tables I’ve written here, or implement a visual redesign for tables in the ATHENA dashboard?",
  "requestedSchema": {
    "properties": {
      "target": {
        "type": "string",
        "title": "Table target",
        "oneOf": [
          {
            "const": "chat",
            "title": "Polish the tables in this conversation"
          },
          {
            "const": "dashboard",
            "title": "Implement the redesign in the ATHENA dashboard"
          }
        ]
      }
    }
  }
}

Here’s a cleaner, consistent layout for the tables in this conversation.

### ATHENA generator

| Component | Purpose | Details |
|---|---|---|
| Module | Simulates vehicle telemetry | Generates CAN-like and GPS data for fleet testing and demonstrations. |
| Fleet hubs | Provides sample GPS locations | Bengaluru, Mumbai, Delhi, Hyderabad, and Pune. |
| Scenarios | Simulates operating conditions | Normal, high temperature, critical overheating, low voltage, missing data, invalid values, and mixed. |
| Timestamp helper | Creates event timestamps | Uses the current time in UTC and ISO 8601 format. |

### ATHENA telemetry schema

| Field | Required? | Accepted values |
|---|---:|---|
| Vehicle ID | Yes | Text identifier |
| Timestamp | Yes | ISO 8601 text |
| Engine temperature | Yes | −40°C to 200°C |
| Vehicle speed | Yes | 0 to 260 km/h |
| Battery voltage | Yes | 0 to 36 V |
| Fuel level | Yes | 0% to 100% |
| RPM | Yes | Numeric; the provided excerpt doesn’t show its range or unit. |

### ATHENA inspector

| Step | What it does |
|---|---|
| Read input | Loads a JSON or JSON Lines file. |
| Handle empty files | Returns an empty list when the file has no content. |
| Parse JSON Lines | Treats each non-empty line as a separate record. |
| Parse JSON | Uses each array item as a record, or wraps a single object as one record. |
| Inspect records | Classifies each record and counts severity levels and issue types. |
| Excerpt limit | The provided code ends before showing the final summary or flagged-record handling. |

### ATHENA unit tests

| Test | Verification |
|---|---|
| Sample payloads | Each sample receives its expected severity. |
| Normal generation | Five vehicles over three rounds produce 15 valid records, all classified as normal. |
| Critical overheating | Every record generated for three vehicles over two rounds is classified as critical. |
| Mixed batch | A mixed batch for 10 vehicles over five rounds is inspected; the excerpt doesn’t show the assertions. |

### ATHENA sample payloads

| Case | Scenario | Key values | Expected severity |
|---|---|---|---|
| TC-01 | Normal operation | 85°C; 54.5 km/h; 13.6 V; 72% fuel; 2,150 RPM; no diagnostic codes | NORMAL |
| TC-02 | High engine temperature | 99.5°C; 48 km/h; 13.4 V; 65% fuel; 2,900 RPM; no diagnostic codes | WARNING |
| TC-03 | Critical temperature and cooling stress | 112°C; 12 km/h; 13.1 V; 58% fuel. Remaining fields aren’t shown in the excerpt. | CRITICAL |


## System Architecture

```text
Simulated Vehicle Telemetry
          |
          v
   Condense / Kafka
          |
          v
   Python Kafka Consumer
          |
          v
     Health Engine
          |
          v
      SQLite DB
          |
          v
      FastAPI REST API
          |
          v
    React Dashboard
```

## Technologies Used

- Python
- FastAPI
- Apache Kafka / Condense
- SQLite
- React
- TypeScript
- Vite
- Git and GitHub

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Athena
```

### 2. Set up the Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

### 3. Configure Kafka credentials

Create your local environment file:

```bash
cp .env.example .env
```

Add your Kafka bootstrap server, username, and password to `.env`.

Never commit this file or share its credentials.

### 4. Install frontend dependencies

```bash
cd frontend
npm ci
cp .env.example .env.local
```

The frontend environment template uses:

```text
VITE_ATHENA_API_BASE_URL=http://127.0.0.1:8000
```

Return to the project root when required:

```bash
cd ..
```

## Running the Application

Run the following components in separate terminal windows.

### Terminal 1: Start the backend API

```bash
cd ~/Athena
source .venv/bin/activate
./.venv/bin/python backend/api.py
```

The API runs at `http://127.0.0.1:8000`.

API documentation is available at `http://127.0.0.1:8000/docs`.

### Terminal 2: Start the Kafka consumer

```bash
cd ~/Athena
source .venv/bin/activate
./.venv/bin/python backend/consumer.py
```

Ensure the Condense/Kafka telemetry source is configured and running.

### Terminal 3: Start the frontend

```bash
cd ~/Athena/frontend
npm run dev
```

Open the local URL displayed by Vite, normally `http://localhost:3000`.

## Testing and Validation

Run the automated backend tests:

```bash
cd ~/Athena
./.venv/bin/python -m pytest -q
```

**Verified result during project validation:** 18 tests passed.

Frontend TypeScript validation:

```bash
cd ~/Athena/frontend
npm run lint
```

Production frontend build:

```bash
npm run build
```

## Known Limitations

- Vehicle telemetry is simulated rather than collected from a real vehicle fleet.
- Vehicle health scoring uses predefined rule-based thresholds; it is not a validated machine-learning prediction model.
- Health scores indicate detected conditions and should not be interpreted as guaranteed predictions of vehicle failure.
- The system depends on the availability of the configured Kafka/Condense telemetry pipeline.

## Future Improvements

- Improved telemetry validation
- More advanced alert handling
- Integration with real vehicle sensor systems
- Additional monitoring and analytics capabilities

## Team Contributions
1. BS Athreya : Architecture, Condense & Integration
2. Tapasya M : Dashboard, Visualisation & Backend
3. Amrutalaxmi SG : Telemetry, Testing & Documentation 


