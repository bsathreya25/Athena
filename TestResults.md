### VIGILANT test results

| Case | Temperature | Voltage | Result |
|---|---:|---:|---|
| TC01 — Normal | 28 | 5.0 | NORMAL |
| TC02 — Normal | 32 | 4.8 | NORMAL |
| TC03 — High temperature | 42 | 5.0 | HIGH TEMPERATURE WARNING |
| TC04 — Critical temperature | 65 | 5.0 | CRITICAL ALERT |
| TC05 — Low voltage | 30 | 2.5 | LOW VOLTAGE WARNING |
| TC06 — High temperature and low voltage | 45 | 2.5 | HIGH TEMPERATURE WARNING |
| TC07 — Missing temperature | Missing | 5.0 | ERROR: DATA MISSING |
| TC08 — Missing voltage | 30 | Missing | ERROR: DATA MISSING |
| TC09 — Invalid temperature | −200 | 5.0 | ERROR: INVALID SENSOR VALUE |
| TC10 — Invalid voltage | 30 | −5.0 | ERROR: INVALID SENSOR VALUE |
| TC11 — Empty input | Missing | Missing | ERROR: DATA MISSING |
| TC12 — Extreme temperature | 100 | 5.0 | CRITICAL ALERT |

### VIGILANT Telemetry Inspection Report

| Vehicle ID | Timestamp (UTC) | Temperature | Voltage | Inspection Result |
|---|---|---:|---:|---|
| VH001 | 2026-11-28 10:00 | 28 | 5.0 V | VALID DATA |
| VH002 | 2026-11-28 10:01 | 42 | 4.8 V | VALID DATA |
| VH003 | 2026-11-28 10:02 | 70 | 5.0 V | VALID DATA |
| VH004 | 2026-11-28 10:03 | 30 | 2.5 V | VALID DATA |
| VH005 | 2026-11-28 10:04 | Missing | 5.0 V | Missing temperature |
| VH006 | 2026-11-28 10:05 | −200 | 5.0 V | Unusual temperature |

VH004 is marked valid because the inspection checks whether voltage is below 0 or above 10; it doesn’t flag low-but-positive voltage.
