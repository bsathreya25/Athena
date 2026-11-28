# ATHENA Test Plan

## Planned Test Scenarios

| No. | Test Scenario | Expected Result |
| ---: | --- | --- |
| 1 | Normal vehicle operation | Validate normal data and generate no fault alert or state advancement. |
| 2 | High engine temperature | Identify high temperature and generate the appropriate warning alert. |
| 3 | Critical engine temperature | Identify critical temperature and generate the appropriate critical alert. |
| 4 | Low voltage | Identify low voltage and generate the appropriate alert. |
| 5 | Low oil pressure | Identify low oil pressure and generate the appropriate fault alert. |
| 6 | Missing sensor data | Reject or flag missing data without advancing vehicle state. |
| 7 | Invalid sensor values | Reject invalid values and generate validation errors. |
| 8 | Multiple simultaneous faults | Detect all active faults and generate appropriate combined alerts. |
| 9 | Duplicate telemetry messages | Avoid duplicate processing and unintended state changes. |
| 10 | Database failure | Report or handle the failure without corrupting vehicle state. |
| 11 | Vehicle state persistence | Preserve the correct vehicle state across restarts or processing cycles. |
| 12 | DTC lifecycle testing | Create, update, clear, and remove diagnostic codes correctly. |

