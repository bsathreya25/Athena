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

### VIGILANT — Sample Test Case Sheet

| Test ID | Test Scenario | Temperature | Voltage | Expected Behaviour |
|---|---|---:|---:|---|
| TC01 | Normal Temperature | 28°C | 5.0 V | NORMAL |
| TC02 | Normal Temperature | 32°C | 4.8 V | NORMAL |
| TC03 | High Temperature | 45°C | 5.0 V | HIGH TEMPERATURE WARNING |
| TC04 | Critical Temperature | 70°C | 5.0 V | CRITICAL ALERT |
| TC05 | Low Voltage | 30°C | 2.5 V | LOW VOLTAGE WARNING |
| TC06 | Missing Temperature | Missing | 5.0 V | MISSING DATA ERROR |
| TC07 | Missing Voltage | 30°C | Missing | MISSING DATA ERROR |
| TC08 | Invalid Temperature | −200°C | 5.0 V | INVALID VALUE ERROR |
| TC09 | Invalid Voltage | 30°C | −5.0 V | INVALID VALUE ERROR |
| TC10 | Missing All Data | Missing | Missing | DATA UNAVAILABLE |
| TC11 | High Temp + Low Voltage | 45°C | 2.5 V | MULTIPLE WARNINGS |
| TC12 | Extreme Temperature | 100°C | 5.0 V | CRITICAL ALERT |
