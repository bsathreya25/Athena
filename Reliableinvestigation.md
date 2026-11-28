# ATHENA Reliability Monitoring

## Monitoring Checks

| Check | What it verifies | Reported issue when check fails |
| --- | --- | --- |
| Vehicle ID | The message belongs to one of the expected vehicles: V001–V005. | Unknown vehicle detected |
| Required fields | The message contains `vehicle_id`, `timestamp`, `speed`, and `temperature`. | Invalid message from the vehicle |
| Duplicate message | The message has not already been received. | Duplicate message for the vehicle |
| Telemetry delay | The timestamp is parseable and no more than 10 seconds old. | Invalid timestamp or delayed telemetry |
| Sensor values | Speed and temperature are not negative. | Invalid sensor values |
| Vehicle representation | Every expected vehicle has at least one received message. | Missing vehicle data |
| Alert repetition | No vehicle has more than five alerts in its alert history. | Repeated alert activity |
| Database consistency | The telemetry row count matches the number of received messages. | Dashboard and database record counts differ, or database verification failed |

## Reliability Report

| Report section | Contents |
| --- | --- |
| Date | Time the report is generated. |
| Total valid messages | Number of messages accepted into the received-message list. |
| Vehicle representation | Whether each expected vehicle is present or missing. |
| Observed issues | The issues detected during the checks, or “No issues detected.” |
| Total issues | Number of recorded issues. |
| Output file | Issues and report timestamp are written to `reliability_report.txt`. |

## Example Run

| Step | Action |
| ---: | --- |
| 1 | Create a sample telemetry message for V001. |
| 2 | Investigate the sample message. |
| 3 | Check representation for all expected vehicles. |
| 4 | Compare the database telemetry count with received messages. |
| 5 | Generate the reliability report and close the database connection. |

