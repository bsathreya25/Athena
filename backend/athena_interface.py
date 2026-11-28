
import json
import os
import re
import sys
import tempfile
import subprocess

from pathlib import Path


# ==========================================================
# ATHENA BACKEND INTERFACE
# Dashboard-friendly integration layer
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent
PIPELINE_FILE = BASE_DIR / "athena_pipeline.py"

REPORT_FILES = {
    "telemetry": "athena_analysis.json",
    "alerts": "alert_management_report.json",
    "health": "health_score_report.json",
    "trends": "trend_analysis_report.json",
    "master": "athena_master_report.json",
    "risk": "athena_risk_report.json",
}

SENSOR_NAMES = {
    "engine_temperature": "Engine Temperature",
    "engine_temperature_c": "Engine Temperature",
    "engine_rpm": "Engine RPM",
    "battery_voltage": "Battery Voltage",
    "battery_voltage_v": "Battery Voltage",
    "vehicle_speed": "Vehicle Speed",
    "vehicle_speed_kmh": "Vehicle Speed",
}

SENSOR_KEYWORDS = {
    "temperature": "engine_temperature",
    "engine temperature": "engine_temperature",
    "engine_temperature": "engine_temperature",
    "engine_temperature_c": "engine_temperature",

    "battery": "battery_voltage",
    "voltage": "battery_voltage",
    "battery_voltage": "battery_voltage",
    "battery_voltage_v": "battery_voltage",

    "rpm": "engine_rpm",
    "engine_rpm": "engine_rpm",

    "speed": "vehicle_speed",
    "vehicle_speed": "vehicle_speed",
    "vehicle_speed_kmh": "vehicle_speed",
}


# ==========================================================
# JSON UTILITIES
# ==========================================================

def load_json_file(filename):
    """Safely load a JSON report."""

    file_path = BASE_DIR / filename

    if not file_path.exists():
        return None

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return None


def save_json_atomic(filename, data):
    """Save JSON safely using a temporary file."""

    destination = BASE_DIR / filename
    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".tmp",
            prefix="athena_",
            dir=BASE_DIR,
            delete=False
        ) as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())
            temporary_path = Path(file.name)

        os.replace(temporary_path, destination)
        return True

    except (OSError, TypeError, ValueError):
        if temporary_path and temporary_path.exists():
            temporary_path.unlink(missing_ok=True)
        return False


def find_value(data, keys, default=None):
    """Find the first matching key in nested JSON data."""

    if isinstance(data, dict):

        for key in keys:
            if key in data and data[key] is not None:
                return data[key]

        for value in data.values():
            result = find_value(value, keys, default)

            if result is not default:
                return result

    elif isinstance(data, list):

        for item in data:
            result = find_value(item, keys, default)

            if result is not default:
                return result

    return default


def get_summary_value(report, keys, default=None):
    """Prefer a report's summary section before searching all fields."""

    if not isinstance(report, dict):
        return default

    summary = report.get("summary")

    if isinstance(summary, dict):
        result = find_value(summary, keys, default)

        if result is not default:
            return result

    return find_value(report, keys, default)


def count_value(value):
    """Convert alert/trend lists or numeric values into counts."""

    if isinstance(value, list):
        return len(value)

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value

    return 0


def load_reports():
    """Load all ATHENA reports."""

    return {
        report_name: load_json_file(filename)
        for report_name, filename in REPORT_FILES.items()
    }


# ==========================================================
# PIPELINE EXECUTION
# ==========================================================

def run_pipeline():
    """Execute the complete ATHENA backend pipeline."""

    if not PIPELINE_FILE.exists():
        return {
            "success": False,
            "return_code": -1,
            "output": "",
            "error": "athena_pipeline.py was not found."
        }

    try:
        result = subprocess.run(
            [sys.executable, str(PIPELINE_FILE)],
            cwd=str(BASE_DIR),
            capture_output=True,
            text=True,
            check=False
        )

        return {
            "success": result.returncode == 0,
            "return_code": result.returncode,
            "output": result.stdout,
            "error": result.stderr
        }

    except Exception as error:
        return {
            "success": False,
            "return_code": -1,
            "output": "",
            "error": str(error)
        }


# ==========================================================
# SENSOR NAME NORMALIZATION
# ==========================================================

def humanize_sensor_name(sensor_name):
    """Convert technical sensor identifiers into readable names."""

    if not isinstance(sensor_name, str):
        return str(sensor_name)

    normalized = sensor_name.lower().strip()

    if normalized in SENSOR_NAMES:
        return SENSOR_NAMES[normalized]

    normalized = normalized.replace("_", " ")
    normalized = re.sub(r"\s+c$", "", normalized)
    normalized = re.sub(r"\s+v$", "", normalized)
    normalized = re.sub(r"\s+kmh$", "", normalized)

    return normalized.title()


# ==========================================================
# SMART RECOMMENDATION MANAGEMENT
# ==========================================================

def extract_recommendation_text(recommendation):
    """Extract readable text from recommendation entries."""

    if isinstance(recommendation, str):
        return recommendation.strip()

    if isinstance(recommendation, dict):
        for key in ("recommendation", "message", "text", "description"):
            value = recommendation.get(key)

            if isinstance(value, str) and value.strip():
                return value.strip()

    return ""


def identify_recommendation_sensor(text):
    """Identify the sensor associated with a recommendation."""

    normalized = text.lower()

    for keyword, sensor_id in SENSOR_KEYWORDS.items():
        if keyword in normalized:
            return sensor_id

    return None


def normalize_recommendation(text):
    """Make technical sensor references readable."""

    if not isinstance(text, str):
        return ""

    result = text

    for sensor_id, display_name in SENSOR_NAMES.items():
        result = re.sub(
            re.escape(sensor_id),
            display_name,
            result,
            flags=re.IGNORECASE
        )

    return result.strip()


def build_recommendations(master_recommendations, risk_recommendations):
    """
    Merge recommendations intelligently.

    Master recommendations receive priority.
    Risk recommendations are included only when they
    add information about a sensor not already covered.
    """

    combined = []
    covered_sensors = set()
    seen_text = set()

    recommendation_sources = [
        master_recommendations,
        risk_recommendations
    ]

    for recommendation_list in recommendation_sources:

        if not isinstance(recommendation_list, list):
            continue

        for item in recommendation_list:

            text = extract_recommendation_text(item)

            if not text:
                continue

            sensor = identify_recommendation_sensor(text)

            normalized_text = normalize_recommendation(text)

            comparison_key = re.sub(
                r"[^a-z0-9]+",
                " ",
                normalized_text.lower()
            ).strip()

            if comparison_key in seen_text:
                continue

            if sensor and sensor in covered_sensors:
                continue

            combined.append(normalized_text)
            seen_text.add(comparison_key)

            if sensor:
                covered_sensors.add(sensor)

    return combined


# ==========================================================
# SYSTEM STATUS EXPLANATION
# ==========================================================

def explain_system_status(
    system_status,
    health_score,
    health_classification,
    current_alerts,
    trends_detected,
    risk_level
):
    """Explain why the system has its current status."""

    status = str(system_status).upper()

    if status == "ATTENTION":

        if current_alerts > 0 and trends_detected > 0:
            return (
                f"{current_alerts} active alert(s) and "
                f"{trends_detected} trend(s) require attention."
            )

        if current_alerts > 0:
            return (
                f"{current_alerts} active alert(s) require review."
            )

        if trends_detected > 0:
            return (
                f"No active alerts, but {trends_detected} "
                "sensor trend(s) require monitoring."
            )

        return "The system has flagged an item for review."

    if status == "NORMAL":
        return "No current system-level attention condition was reported."

    if status == "UNKNOWN":
        return "System status could not be determined from the reports."

    return (
        f"System status is {status}. "
        f"Health: {health_classification} ({health_score}/100). "
        f"Risk: {risk_level}."
    )


# ==========================================================
# DASHBOARD DATA PREPARATION
# ==========================================================

def get_dashboard_data():
    """Prepare a structured dashboard package from ATHENA reports."""

    reports = load_reports()

    telemetry = reports.get("telemetry") or {}
    alerts = reports.get("alerts") or {}
    health = reports.get("health") or {}
    trends = reports.get("trends") or {}
    master = reports.get("master") or {}
    risk = reports.get("risk") or {}

    # ------------------------------------------------------
    # Vehicle identification
    # ------------------------------------------------------

    vehicle_id = find_value(
        reports,
        ["vehicle_id"],
        "UNKNOWN"
    )

    # ------------------------------------------------------
    # Health information
    # ------------------------------------------------------

    health_score = get_summary_value(
        health,
        ["health_score", "score", "overall_score"],
        0
    )

    if isinstance(health_score, dict):
        health_score = find_value(
            health_score,
            ["value", "score", "total"],
            0
        )

    health_classification = get_summary_value(
        health,
        ["classification", "health_classification"],
        "UNKNOWN"
    )

    # ------------------------------------------------------
    # System status
    # ------------------------------------------------------

    system_status = get_summary_value(
        master,
        ["system_status", "overall_status"],
        "UNKNOWN"
    )

    # ------------------------------------------------------
    # Risk information
    # ------------------------------------------------------

    risk_score = get_summary_value(
        risk,
        ["risk_score"],
        0
    )

    risk_level = get_summary_value(
        risk,
        ["risk_level"],
        "UNKNOWN"
    )

    # ------------------------------------------------------
    # Alert information
    # ------------------------------------------------------

    current_alerts = count_value(
        get_summary_value(
            alerts,
            [
                "current_alert_count",
                "current_alerts",
                "active_alerts",
                "total_alerts",
                "alert_count"
            ],
            0
        )
    )

    critical_alerts = count_value(
        get_summary_value(
            alerts,
            [
                "critical_alert_count",
                "critical_alerts",
                "critical_count"
            ],
            0
        )
    )

    warning_alerts = count_value(
        get_summary_value(
            alerts,
            [
                "warning_alert_count",
                "warning_alerts",
                "warning_count"
            ],
            0
        )
    )

    # ------------------------------------------------------
    # Trend information
    # ------------------------------------------------------

    trends_detected = count_value(
        get_summary_value(
            trends,
            [
                "trends_detected",
                "trend_count",
                "detected_trends_count"
            ],
            0
        )
    )

    trend_results = find_value(
        trends,
        [
            "sensor_trends",
            "trend_results",
            "trends"
        ],
        []
    )

    # ------------------------------------------------------
    # Sensor information
    # ------------------------------------------------------

    sensor_results = find_value(
        telemetry,
        [
            "sensor_results",
            "sensor_analysis",
            "sensors"
        ],
        {}
    )

    # ------------------------------------------------------
    # Smart recommendation merging
    # ------------------------------------------------------

    master_recommendations = find_value(
        master,
        ["recommendations"],
        []
    )

    risk_recommendations = find_value(
        risk,
        ["recommendations"],
        []
    )

    combined_recommendations = build_recommendations(
        master_recommendations,
        risk_recommendations
    )

    # ------------------------------------------------------
    # Status explanation
    # ------------------------------------------------------

    status_message = explain_system_status(
        system_status,
        health_score,
        health_classification,
        current_alerts,
        trends_detected,
        risk_level
    )

    # ------------------------------------------------------
    # Final dashboard package
    # ------------------------------------------------------

    dashboard_data = {
        "vehicle_id": vehicle_id,

        "summary": {
            "system_status": system_status,
            "system_status_message": status_message,
            "health_score": health_score,
            "health_classification": health_classification,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "current_alerts": current_alerts,
            "critical_alerts": critical_alerts,
            "warning_alerts": warning_alerts,
            "trends_detected": trends_detected
        },

        "sensors": sensor_results,
        "trends": trend_results,
        "recommendations": combined_recommendations,
        "reports": reports
    }

    return dashboard_data


# ==========================================================
# INTERFACE TEST MODE
# ==========================================================

def main():

    print("=" * 65)
    print("             ATHENA BACKEND INTERFACE")
    print("=" * 65)

    data = get_dashboard_data()
    summary = data["summary"]

    print("\n--- DASHBOARD SUMMARY ---")

    print("Vehicle ID       :", data["vehicle_id"])
    print("System Status    :", summary["system_status"])
    print("Status Explanation:", summary["system_status_message"])
    print("Health Score     :", summary["health_score"])
    print("Health Class     :", summary["health_classification"])
    print("Risk Score       :", summary["risk_score"])
    print("Risk Level       :", summary["risk_level"])
    print("Current Alerts   :", summary["current_alerts"])
    print("Critical Alerts  :", summary["critical_alerts"])
    print("Warning Alerts   :", summary["warning_alerts"])
    print("Trends Detected  :", summary["trends_detected"])

    # ------------------------------------------------------
    # Report verification
    # ------------------------------------------------------

    print("\n--- REPORT STATUS ---")

    missing_reports = []

    for report_name, report_data in data["reports"].items():

        if report_data is not None:
            print(f"[OK] {report_name}")
        else:
            print(f"[MISSING] {report_name}")
            missing_reports.append(report_name)

    # ------------------------------------------------------
    # Recommendations
    # ------------------------------------------------------

    print("\n--- SMART RECOMMENDATIONS ---")

    if data["recommendations"]:

        for index, recommendation in enumerate(
            data["recommendations"],
            start=1
        ):
            print(f"{index}. {recommendation}")

    else:
        print("No additional recommendations at this time.")

    # ------------------------------------------------------
    # JSON export
    # ------------------------------------------------------

    export_success = save_json_atomic(
        "athena_dashboard_data.json",
        data
    )

    print("\n" + "=" * 65)

    if export_success:
        print("[PASS] Dashboard data exported successfully.")
        print("Saved to: athena_dashboard_data.json")
    else:
        print("[FAIL] Dashboard JSON export failed.")

    if missing_reports:
        print("[WARNING] One or more source reports are missing.")

    print("=" * 65)

    return export_success and not missing_reports


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
