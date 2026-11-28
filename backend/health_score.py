
import json
import math
import os
from pathlib import Path
from datetime import datetime, timezone


# ==========================================================
# ATHENA VEHICLE HEALTH SCORING ENGINE
# Version: 1.1
# Purpose: Validated vehicle health scoring
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "athena_analysis.json"
OUTPUT_FILE = BASE_DIR / "health_score_report.json"


# DEMONSTRATION SCORING RULES
# These are prototype values, not manufacturer specifications.

SCORE_DEDUCTIONS = {
    "engine_temperature": {
        "WARNING": 20,
        "CRITICAL": 50,
    },

    "battery_voltage": {
        "WARNING": 15,
        "CRITICAL": 40,
    },
}


VALID_SCORING_STATUSES = {
    "NORMAL",
    "WARNING",
    "CRITICAL",
}


HEALTH_LEVELS = {
    "HEALTHY": {
        "minimum_score": 85,
        "description": "Scored readings are within demo limits.",
    },

    "CAUTION": {
        "minimum_score": 65,
        "description": "Some scored readings require attention.",
    },

    "POOR": {
        "minimum_score": 0,
        "description": "Significant abnormal readings detected.",
    },
}


def load_analysis():
    """Load and validate the anomaly analysis report."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "athena_analysis.json not found. "
            "Run anomaly_engine.py first."
        )

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        analysis = json.load(file)

    if not isinstance(analysis, dict):
        raise ValueError("Analysis report must be a JSON object.")

    return analysis


def validate_analysis(analysis):
    """Validate the structure required for health scoring."""

    if not isinstance(analysis, dict):
        raise ValueError("Analysis must be a dictionary.")

    vehicle_id = analysis.get("vehicle_id")

    if not isinstance(vehicle_id, str) or not vehicle_id.strip():
        raise ValueError("Analysis contains an invalid vehicle_id.")

    sensor_analysis = analysis.get("sensor_analysis")

    if not isinstance(sensor_analysis, dict):
        raise ValueError(
            "Analysis must contain a valid sensor_analysis object."
        )

    for sensor, result in sensor_analysis.items():

        if not isinstance(sensor, str) or not sensor.strip():
            raise ValueError("Invalid sensor name in analysis.")

        if not isinstance(result, dict):
            raise ValueError(
                f"Invalid analysis result for sensor: {sensor}"
            )

        status = result.get("status", "UNKNOWN")

        if not isinstance(status, str):
            raise ValueError(
                f"Invalid status value for sensor: {sensor}"
            )

    return True


def calculate_score(sensor_analysis):
    """Calculate a demonstration health score."""

    if not isinstance(sensor_analysis, dict):
        raise ValueError("sensor_analysis must be a dictionary.")

    score = 100

    deductions = []
    scored_sensors = []
    unscored_sensors = []

    for sensor, result in sensor_analysis.items():

        if not isinstance(result, dict):
            raise ValueError(
                f"Invalid result object for sensor: {sensor}"
            )

        status = result.get("status", "UNKNOWN")

        if not isinstance(status, str):
            raise ValueError(
                f"Invalid status for sensor: {sensor}"
            )

        status = status.strip().upper()

        sensor_rules = SCORE_DEDUCTIONS.get(sensor)

        # Sensors without scoring rules remain unscored.
        if sensor_rules is None:
            unscored_sensors.append(sensor)
            continue

        # Unknown diagnostic classifications remain unscored.
        if status not in VALID_SCORING_STATUSES:
            unscored_sensors.append(sensor)
            continue

        scored_sensors.append(sensor)

        deduction = sensor_rules.get(status, 0)

        if deduction > 0:

            score -= deduction

            message = result.get(
                "message",
                "Abnormal sensor reading detected."
            )

            if not isinstance(message, str):
                message = "Abnormal sensor reading detected."

            deductions.append({
                "sensor": sensor,
                "status": status,
                "deduction": deduction,
                "reason": message,
            })

    score = max(0, min(100, score))

    return (
        score,
        deductions,
        scored_sensors,
        unscored_sensors,
    )


def classify_health(score):
    """Classify the calculated health score."""

    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("Health score must be numeric.")

    if not math.isfinite(score) or not 0 <= score <= 100:
        raise ValueError("Health score must be between 0 and 100.")

    if score >= 85:
        return "HEALTHY"

    if score >= 65:
        return "CAUTION"

    return "POOR"


def generate_report(analysis):
    """Generate the complete health scoring report."""

    validate_analysis(analysis)

    sensor_analysis = analysis["sensor_analysis"]

    (
        score,
        deductions,
        scored_sensors,
        unscored_sensors,
    ) = calculate_score(sensor_analysis)

    health_level = classify_health(score)

    report = {
        "vehicle_id": analysis["vehicle_id"],

        "report_timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "health_score": score,

        "maximum_score": 100,

        "health_classification": health_level,

        "health_description": HEALTH_LEVELS[
            health_level
        ]["description"],

        "scored_sensor_count": len(scored_sensors),

        "scored_sensors": scored_sensors,

        "unscored_sensor_count": len(unscored_sensors),

        "unscored_sensors": unscored_sensors,

        "score_deductions": deductions,

        "sensor_statuses": sensor_analysis,

        "source": "ATHENA_HEALTH_SCORING_ENGINE",
    }

    return report


def save_report_safely(report):
    """Save the report using an atomic file replacement."""

    temporary_file = OUTPUT_FILE.with_suffix(
        OUTPUT_FILE.suffix + ".tmp"
    )

    try:

        with temporary_file.open("w", encoding="utf-8") as file:

            json.dump(
                report,
                file,
                indent=4,
                allow_nan=False,
            )

        os.replace(temporary_file, OUTPUT_FILE)

    finally:

        if temporary_file.exists():
            temporary_file.unlink()


def display_report(report):

    print("\n--- VEHICLE HEALTH SCORE ---")

    print(f"\nVehicle ID          : {report['vehicle_id']}")
    print(f"Health Score        : {report['health_score']}/100")
    print(f"Classification      : {report['health_classification']}")
    print(f"Description         : {report['health_description']}")
    print(f"Scored Sensors      : {report['scored_sensor_count']}")
    print(f"Unscored Sensors    : {report['unscored_sensor_count']}")

    print("\n--- SCORE DEDUCTIONS ---")

    if not report["score_deductions"]:

        print("No deductions. All scored readings are normal.")

    else:

        for item in report["score_deductions"]:

            print(
                f"{item['sensor']} | "
                f"{item['status']} | "
                f"-{item['deduction']} points"
            )

            print(f"Reason: {item['reason']}")

    print("\n--- SENSOR STATUS ---")

    for sensor, result in report["sensor_statuses"].items():

        print(
            f"{sensor}: "
            f"{result.get('status', 'UNKNOWN')}"
        )

    print("\n--- SCORING COVERAGE ---")

    print(
        "Scored sensors: "
        + (
            ", ".join(report["scored_sensors"])
            if report["scored_sensors"]
            else "None"
        )
    )

    print(
        "Not scored: "
        + (
            ", ".join(report["unscored_sensors"])
            if report["unscored_sensors"]
            else "None"
        )
    )


def main():

    print("=" * 50)
    print("     ATHENA VEHICLE HEALTH SCORING")
    print("=" * 50)

    try:

        analysis = load_analysis()

        report = generate_report(analysis)

        save_report_safely(report)

        display_report(report)

        print("\n" + "=" * 50)
        print("HEALTH SCORING COMPLETED SUCCESSFULLY")
        print("=" * 50)

        print(f"\nReport saved to: {OUTPUT_FILE.name}")

    except FileNotFoundError as error:

        print(f"\nERROR: {error}")
        raise SystemExit(1)

    except json.JSONDecodeError:

        print("\nERROR: Intelligence report contains invalid JSON.")
        raise SystemExit(1)

    except (ValueError, OSError) as error:

        print(f"\nHEALTH SCORING ERROR: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
