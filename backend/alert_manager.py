
import json
import os
import tempfile

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4


# ============================================================
# ATHENA SMART ALERT MANAGEMENT SYSTEM
# Version: 2.0
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

ANALYSIS_FILE = BASE_DIR / "athena_analysis.json"
HISTORY_FILE = BASE_DIR / "alert_history.json"
REPORT_FILE = BASE_DIR / "alert_management_report.json"


SEVERITY_PRIORITY = {
    "CRITICAL": 1,
    "WARNING": 2,
    "INFO": 3
}

VALID_SEVERITIES = set(SEVERITY_PRIORITY)

RECOMMENDATIONS = {
    "engine_temperature": {
        "WARNING": "Monitor the temperature trend and have the condition reviewed.",
        "CRITICAL": "Flag this condition for immediate attention by a qualified operator."
    },
    "battery_voltage": {
        "WARNING": "Flag the voltage reading for further inspection.",
        "CRITICAL": "Flag the voltage condition for prompt operator review."
    },
    "engine_rpm": {
        "WARNING": "Review the RPM reading and operating conditions.",
        "CRITICAL": "Flag the RPM condition for prompt operator review."
    }
}


# ============================================================
# GENERAL HELPERS
# ============================================================

def utc_now():
    return datetime.now(timezone.utc).isoformat()


def get_recommendation(sensor, severity):

    return RECOMMENDATIONS.get(sensor, {}).get(
        severity,
        "Review the sensor reading and investigate if necessary."
    )


def validate_nonempty_string(value, field_name):

    if not isinstance(value, str) or not value.strip():
        raise ValueError(
            f"{field_name} must be a non-empty string."
        )

    return value.strip()


# ============================================================
# SAFE JSON FILE HANDLING
# ============================================================

def load_json_file(path, default=None):

    path = Path(path)

    if not path.exists():
        return default

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"{path.name} contains invalid JSON: {error}"
        ) from error

    except OSError as error:
        raise OSError(
            f"Unable to read {path.name}: {error}"
        ) from error


def atomic_save_json(path, data):

    """
    Save JSON through a temporary file.
    The destination is replaced only after successful writing.
    """

    path = Path(path)
    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=BASE_DIR,
            delete=False,
            suffix=".tmp"
        ) as temporary_file:

            json.dump(
                data,
                temporary_file,
                indent=4,
                allow_nan=False
            )

            temporary_file.flush()
            os.fsync(temporary_file.fileno())

            temporary_path = Path(temporary_file.name)

        os.replace(temporary_path, path)

    except Exception:

        if temporary_path and temporary_path.exists():

            try:
                temporary_path.unlink()
            except OSError:
                pass

        raise


def load_analysis():

    analysis = load_json_file(ANALYSIS_FILE)

    if not isinstance(analysis, dict):
        raise ValueError(
            "Analysis report must contain a JSON object."
        )

    if not isinstance(analysis.get("alerts", []), list):
        raise ValueError(
            "Analysis alerts must be a list."
        )

    validate_nonempty_string(
        analysis.get("vehicle_id"),
        "Analysis vehicle ID"
    )

    return analysis


def load_history():

    history = load_json_file(
        HISTORY_FILE,
        default=[]
    )

    if not isinstance(history, list):
        raise ValueError(
            "Alert history must contain a JSON list."
        )

    for index, record in enumerate(history):

        if not isinstance(record, dict):
            raise ValueError(
                f"Alert history record {index} must be a JSON object."
            )

    return history


# ============================================================
# ALERT NORMALIZATION AND VALIDATION
# ============================================================

def normalize_alerts(analysis):

    if not isinstance(analysis, dict):
        raise ValueError(
            "Analysis input must be a JSON object."
        )

    vehicle_id = validate_nonempty_string(
        analysis.get("vehicle_id"),
        "Vehicle ID"
    )

    timestamp = analysis.get(
        "analysis_timestamp",
        utc_now()
    )

    timestamp = validate_nonempty_string(
        timestamp,
        "Analysis timestamp"
    )

    source_alerts = analysis.get("alerts", [])

    if not isinstance(source_alerts, list):
        raise ValueError(
            "Analysis alerts must be a list."
        )

    normalized = {}

    for index, alert in enumerate(source_alerts):

        if not isinstance(alert, dict):
            raise ValueError(
                f"Alert at index {index} must be a JSON object."
            )

        sensor = validate_nonempty_string(
            alert.get("sensor"),
            f"Alert sensor at index {index}"
        )

        severity = alert.get("severity")

        if not isinstance(severity, str):
            raise ValueError(
                f"Alert severity at index {index} must be a string."
            )

        severity = severity.strip().upper()

        if severity not in VALID_SEVERITIES:
            raise ValueError(
                f"Invalid alert severity '{severity}' at index {index}."
            )

        alert_vehicle = alert.get(
            "vehicle_id",
            vehicle_id
        )

        alert_vehicle = validate_nonempty_string(
            alert_vehicle,
            f"Alert vehicle ID at index {index}"
        )

        if alert_vehicle != vehicle_id:
            raise ValueError(
                f"Alert vehicle ID mismatch at index {index}: "
                f"{alert_vehicle} != {vehicle_id}"
            )

        message = alert.get(
            "message",
            "No message provided."
        )

        if not isinstance(message, str):
            raise ValueError(
                f"Alert message at index {index} must be a string."
            )

        candidate = {
            "vehicle_id": alert_vehicle,
            "sensor": sensor,
            "severity": severity,
            "priority": SEVERITY_PRIORITY[severity],
            "message": message,
            "recommendation": get_recommendation(
                sensor,
                severity
            ),
            "timestamp": timestamp,
            "source": "ATHENA_ALERT_MANAGER"
        }

        key = (alert_vehicle, sensor)

        if key not in normalized:

            normalized[key] = candidate

        elif (
            candidate["priority"]
            < normalized[key]["priority"]
        ):

            normalized[key] = candidate

    return list(normalized.values())


# ============================================================
# ALERT HISTORY HELPERS
# ============================================================

def add_event(alert, event_type, timestamp, details=None):

    if (
        "events" not in alert
        or not isinstance(alert["events"], list)
    ):
        alert["events"] = []

    event = {
        "event": event_type,
        "timestamp": timestamp
    }

    if details:
        event["details"] = details

    alert["events"].append(event)


def find_active_alert(history, vehicle_id, sensor):

    for alert in reversed(history):

        if (
            alert.get("vehicle_id") == vehicle_id
            and alert.get("sensor") == sensor
            and alert.get("status") in {"OPEN", "ACTIVE"}
        ):
            return alert

    return None


def create_alert(alert_data):

    now = utc_now()

    managed_alert = {
        "alert_id": str(uuid4())[:8].upper(),
        **alert_data,
        "status": "OPEN",
        "lifecycle_state": "NEW",
        "first_seen": now,
        "last_seen": alert_data.get("timestamp", now),
        "resolved_at": None,
        "occurrence_count": 1,
        "events": []
    }

    add_event(
        managed_alert,
        "CREATED",
        now
    )

    return managed_alert


# ============================================================
# MAIN ALERT LIFECYCLE ENGINE
# ============================================================

def process_alerts(analysis, history):

    if not isinstance(history, list):
        raise ValueError(
            "Alert history must be a list."
        )

    for index, record in enumerate(history):

        if not isinstance(record, dict):
            raise ValueError(
                f"Invalid history record at index {index}."
            )

    current_conditions = normalize_alerts(analysis)

    active_alerts = []
    seen_keys = set()

    now = utc_now()

    # --------------------------------------------------------
    # PROCESS CURRENT ALERT CONDITIONS
    # --------------------------------------------------------

    for condition in current_conditions:

        vehicle_id = condition["vehicle_id"]
        sensor = condition["sensor"]

        key = (vehicle_id, sensor)
        seen_keys.add(key)

        existing = find_active_alert(
            history,
            vehicle_id,
            sensor
        )

        if existing:

            previous_severity = existing.get(
                "severity",
                "INFO"
            )

            new_severity = condition["severity"]

            existing["last_seen"] = condition["timestamp"]

            existing["occurrence_count"] = (
                existing.get("occurrence_count", 0) + 1
            )

            existing["message"] = condition["message"]
            existing["recommendation"] = condition["recommendation"]
            existing["priority"] = condition["priority"]
            existing["severity"] = new_severity

            existing["status"] = "OPEN"

            if previous_severity != new_severity:

                add_event(
                    existing,
                    "SEVERITY_CHANGED",
                    now,
                    {
                        "previous_severity": previous_severity,
                        "new_severity": new_severity
                    }
                )

                existing["lifecycle_state"] = "UPDATED"

            else:

                existing["lifecycle_state"] = "ACTIVE"

            active_alerts.append(existing)

        else:

            previously_resolved = any(
                record.get("vehicle_id") == vehicle_id
                and record.get("sensor") == sensor
                and record.get("status") == "RESOLVED"
                for record in history
            )

            new_alert = create_alert(condition)

            if previously_resolved:

                new_alert["lifecycle_state"] = "REACTIVATED"

                add_event(
                    new_alert,
                    "REACTIVATED",
                    now
                )

            history.append(new_alert)

            active_alerts.append(new_alert)

    # --------------------------------------------------------
    # RESOLVE ALERTS THAT ARE NO LONGER PRESENT
    # --------------------------------------------------------

    for old_alert in history:

        if old_alert.get("status") not in {"OPEN", "ACTIVE"}:
            continue

        key = (
            old_alert.get("vehicle_id"),
            old_alert.get("sensor")
        )

        if key not in seen_keys:

            old_alert["status"] = "RESOLVED"
            old_alert["lifecycle_state"] = "RESOLVED"
            old_alert["resolved_at"] = now

            add_event(
                old_alert,
                "RESOLVED",
                now
            )

    # --------------------------------------------------------
    # SORT BY SEVERITY PRIORITY
    # --------------------------------------------------------

    active_alerts.sort(
        key=lambda alert: alert.get("priority", 99)
    )

    return active_alerts, history


# ============================================================
# SUMMARY GENERATION
# ============================================================

def generate_summary(alerts, history):

    critical_count = sum(
        1 for alert in alerts
        if alert.get("severity") == "CRITICAL"
    )

    warning_count = sum(
        1 for alert in alerts
        if alert.get("severity") == "WARNING"
    )

    info_count = sum(
        1 for alert in alerts
        if alert.get("severity") == "INFO"
    )

    resolved_count = sum(
        1 for alert in history
        if alert.get("status") == "RESOLVED"
    )

    return {
        "report_timestamp": utc_now(),
        "current_alert_count": len(alerts),
        "critical_alerts": critical_count,
        "warning_alerts": warning_count,
        "info_alerts": info_count,
        "open_alerts": len(alerts),
        "resolved_alerts": resolved_count,
        "total_alerts_in_history": len(history),
        "alert_manager_status": "OPERATIONAL"
    }


# ============================================================
# DISPLAY
# ============================================================

def display_alerts(alerts):

    print("\n--- MANAGED ALERTS ---")

    if not alerts:
        print("No active alerts.")
        return

    for alert in alerts:

        print("\n--------------------------------------")
        print(f"Alert ID       : {alert['alert_id']}")
        print(f"Vehicle        : {alert['vehicle_id']}")
        print(f"Sensor         : {alert['sensor']}")
        print(f"Severity       : {alert['severity']}")
        print(f"Priority       : {alert['priority']}")
        print(f"Status         : {alert['status']}")
        print(f"Lifecycle      : {alert['lifecycle_state']}")
        print(f"Occurrences    : {alert['occurrence_count']}")
        print(f"Message        : {alert['message']}")
        print(f"Recommendation : {alert['recommendation']}")
        print(f"First Seen     : {alert['first_seen']}")
        print(f"Last Seen      : {alert['last_seen']}")


# ============================================================
# MAIN EXECUTION
# ============================================================

def main():

    print("=" * 55)
    print("       ATHENA SMART ALERT MANAGEMENT SYSTEM")
    print("=" * 55)

    try:

        analysis = load_analysis()

        history = load_history()

        managed_alerts, history = process_alerts(
            analysis,
            history
        )

        # Save history first.
        atomic_save_json(
            HISTORY_FILE,
            history
        )

        summary = generate_summary(
            managed_alerts,
            history
        )

        report = {
            "vehicle_id": analysis["vehicle_id"],
            "overall_health": analysis.get(
                "overall_health",
                "UNKNOWN"
            ),
            "summary": summary,
            "managed_alerts": managed_alerts,
            "alert_history": history
        }

        atomic_save_json(
            REPORT_FILE,
            report
        )

        display_alerts(managed_alerts)

        print("\n--- ALERT SUMMARY ---")
        print(f"Current Alerts : {summary['current_alert_count']}")
        print(f"Critical       : {summary['critical_alerts']}")
        print(f"Warnings       : {summary['warning_alerts']}")
        print(f"Info           : {summary['info_alerts']}")
        print(f"Resolved       : {summary['resolved_alerts']}")
        print(f"History Total  : {summary['total_alerts_in_history']}")

        print("\n" + "=" * 55)
        print("SMART ALERT MANAGEMENT COMPLETED SUCCESSFULLY")
        print("=" * 55)

        print(f"\nHistory saved to: {HISTORY_FILE.name}")
        print(f"Report saved to : {REPORT_FILE.name}")

        return 0

    except FileNotFoundError as error:

        print(f"\nERROR: {error}")

    except json.JSONDecodeError:

        print("\nERROR: A JSON file contains invalid JSON.")

    except ValueError as error:

        print(f"\nVALIDATION ERROR: {error}")

    except OSError as error:

        print(f"\nFILE ERROR: {error}")

    except Exception as error:

        print(f"\nUNEXPECTED ERROR: {error}")

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
