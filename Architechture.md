# ATHENA Architecture

## Main Components

| No. | Component | Role |
| ---: | --- | --- |
| 1 | Vehicle Telemetry Generator | Produces vehicle telemetry data. |
| 2 | Condense / Kafka message broker | Transport for telemetry messages. |
| 3 | Python Consumer | Receives and processes telemetry messages. |
| 4 | Health Engine | Validates data and identifies vehicle faults. |
| 5 | SQLite Database | Stores vehicle state and related records. |
| 6 | Streamlit Dashboard | Displays vehicle health and telemetry information. |

## Data Flow

| Step | Source | Destination | Purpose |
| ---: | --- | --- | --- |
| 1 | Vehicle Telemetry Generator | Condense / Kafka message broker | Publish telemetry events. |
| 2 | Condense / Kafka message broker | Python Consumer | Deliver telemetry events. |
| 3 | Python Consumer | Health Engine | Process and evaluate telemetry data. |
| 4 | Health Engine | SQLite Database | Store results and vehicle state. |
| 5 | SQLite Database | Streamlit Dashboard | Provide data for display. |


