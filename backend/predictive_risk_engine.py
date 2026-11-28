
import json
import math
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


# ==========================================================
# ATHENA PREDICTIVE RISK ENGINE
# Version 2.0
# Exact-schema validation + transparent demo risk estimation
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

MASTER_REPORT = BASE_DIR / "athena_master_report.json"
TREND_REPORT = BASE_DIR / "trend_analysis_report.json"
HEALTH_REPORT = BASE_DIR / "health_score_report.json"
ANALYSIS_REPORT = BASE_DIR / "athena_analysis.json"
ALERT_REPORT = BASE_DIR / "alert_management_report.json"

OUTPUT_FILE = BASE_DIR / "athena_risk_report.json"


# ==========================================================
# VALIDATION HELPERS
# ==========================================================

class RiskEngineError(Exception):
    """Raised when required input data is invalid."""


def load_json_file(file_path):
    """Load a required JSON report without silently using defaults."""

    if not file_path.exists():
        raise RiskEngineError(
            f"Required report is missing: {file_path.name}"
        )

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(
                file,
                parse_constant=lambda value: (_ for _ in ()).throw(
                    ValueError(f"Invalid JSON number: {value}")
                )
            )

    except (json.JSONDecodeError, UnicodeDecodeError, ValueError) as error:
        raise RiskEngineError(
            f"Invalid JSON in {file_path.name}: {error}"
        ) from error

    except OSError as error:
        raise RiskEngineError(
            f"Could not read {file_path.name}: {error}"
        ) from error

    if not isinstance(data, dict):
        raise RiskEngineError(
            f"{file_path.name} must contain a JSON object."
        )

    return data


def require_dict(data, key, report_name):
    """Return a required dictionary field."""

    value = data.get(key)

    if not isinstance(value, dict):
        raise RiskEngineError(
            f"{report_name}: '{key}' must be an object."
        )

    return value


def require_vehicle_id(report, report_name):
    """Validate and return a vehicle ID."""

    vehicle_id = report.get("vehicle_id")

    if (
        not isinstance(vehicle_id, str)
        or not vehicle_id.strip()
    ):
        raise RiskEngineError(
            f"{report_name}: missing or invalid vehicle_id."
        )

    return vehicle_id.strip()


def require_number(value, field_name, minimum=None, maximum=None):
    """Validate a finite numeric value."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise RiskEngineError(
            f"{field_name} must be a numeric value."
        )

    number = float(value)

    if not math.isfinite(number):
        raise RiskEngineError(
            f"{field_name} must be finite."
        )

    if minimum is not None and number < minimum:
        raise RiskEngineError(
            f"{field_name} cannot be below {minimum}."
        )

    if maximum is not None and number > maximum:
        raise RiskEngineError(
            f"{field_name} cannot exceed {maximum}."
        )

    return number


def require_nonnegative_integer(value, field_name):
    """Validate a nonnegative integer without accepting booleans."""

    if isinstance(value, bool) or not isinstance(value, int):
        raise RiskEngineError(
            f"{field_name} must be an integer."
        )

    if value < 0:
        raise RiskEngineError(
            f"{field_name} cannot be negative."
        )

    return value


def validate_vehicle_consistency(reports):
    """Ensure every report belongs to the same vehicle."""

    vehicle_ids = {}

    for report_name, report in reports.items():
        vehicle_ids[report_name] = require_vehicle_id(
            report,
            report_name
        )

    unique_ids = set(vehicle_ids.values())

    if len(unique_ids) != 1:
        details = ", ".join(
            f"{name}={vehicle_id}"
            for name, vehicle_id in vehicle_ids.items()
        )

        raise RiskEngineError(
            "Vehicle ID mismatch between reports: " + details
        )

    return next(iter(unique_ids))


# ==========================================================
# EXACT REPORT EXTRACTION
# ==========================================================

def extract_health_data(report):
    """Read the exact health scoring report structure."""

    health_score = require_number(
        report.get("health_score"),
        "health_score",
        minimum=0,
        maximum=100
    )

    classification = report.get("health_classification")

    if not isinstance(classification, str) or not classification.strip():
        raise RiskEngineError(
            "Health report has a missing health_classification."
        )

    return health_score, classification.strip().upper()


def extract_sensor_health(report):
    """Read the exact anomaly analysis report structure."""

    sensor_health = report.get("overall_health")

    if not isinstance(sensor_health, str):
        raise RiskEngineError(
            "Analysis report has an invalid overall_health."
        )

    sensor_health = sensor_health.strip().upper()

    allowed_statuses = {"NORMAL", "WARNING", "CRITICAL"}

    if sensor_health not in allowed_statuses:
        raise RiskEngineError(
            f"Unsupported overall_health status: {sensor_health}"
        )

    sensor_analysis = require_dict(
        report,
        "sensor_analysis",
        "Analysis report"
    )

    for sensor_name, details in sensor_analysis.items():

        if not isinstance(details, dict):
            raise RiskEngineError(
                f"Invalid sensor details for {sensor_name}."
            )

        status = details.get("status")

        if not isinstance(status, str) or not status.strip():
            raise RiskEngineError(
                f"Missing status for sensor {sensor_name}."
            )

    return sensor_health


def extract_alert_data(report):
    """Read the exact alert manager report structure."""

    summary = require_dict(
        report,
        "summary",
        "Alert report"
    )

    managed_alerts = report.get("managed_alerts")

    if not isinstance(managed_alerts, list):
        raise RiskEngineError(
            "Alert report: managed_alerts must be a list."
        )

    total = require_nonnegative_integer(
        summary.get("current_alert_count"),
        "current_alert_count"
    )

    critical = require_nonnegative_integer(
        summary.get("critical_alerts"),
        "critical_alerts"
    )

    warning = require_nonnegative_integer(
        summary.get("warning_alerts"),
        "warning_alerts"
    )

    info = require_nonnegative_integer(
        summary.get("info_alerts"),
        "info_alerts"
    )

    if len(managed_alerts) != total:
        raise RiskEngineError(
            "Alert report inconsistency: managed_alerts length "
            "does not match current_alert_count."
        )

    if critical + warning + info != total:
        raise RiskEngineError(
            "Alert report inconsistency: severity counts do not "
            "add up to current_alert_count."
        )

    return {
        "total": total,
        "critical": critical,
        "warning": warning,
        "info": info
    }


def extract_trend_data(report):
    """Read the exact trend analyzer report structure."""

    trend_results = require_dict(
        report,
        "trend_results",
        "Trend report"
    )

    reported_count = require_nonnegative_integer(
        report.get("trends_detected"),
        "trends_detected"
    )

    detected_trends = []

    for report_sensor_key, details in trend_results.items():

        if not isinstance(details, dict):
            raise RiskEngineError(
                f"Invalid trend details for {report_sensor_key}."
            )

        sensor = details.get("sensor")

        if not isinstance(sensor, str) or not sensor.strip():
            raise RiskEngineError(
                f"Missing sensor name in trend result: {report_sensor_key}."
            )

        trend_detected = details.get("trend_detected")

        if not isinstance(trend_detected, bool):
            raise RiskEngineError(
                f"Invalid trend_detected value for {sensor}."
            )

        direction = details.get("direction")

        if not isinstance(direction, str):
            raise RiskEngineError(
                f"Missing trend direction for {sensor}."
            )

        direction = direction.strip().upper()

        status = details.get("status")

        if not isinstance(status, str):
            raise RiskEngineError(
                f"Missing trend status for {sensor}."
            )

        status = status.strip().upper()

        if trend_detected:

            if direction not in {"RISING", "FALLING"}:
                raise RiskEngineError(
                    f"Detected trend for {sensor} has an "
                    f"unsupported direction: {direction}."
                )

            if status != "TREND_DETECTED":
                raise RiskEngineError(
                    f"Detected trend for {sensor} has an "
                    "inconsistent status."
                )

            net_change = require_number(
                details.get("net_change"),
                f"{sensor}.net_change"
            )

            message = details.get("message", "")
            recommendation = details.get("recommendation", "")

            if not isinstance(message, str):
                message = ""

            if not isinstance(recommendation, str):
                recommendation = ""

            detected_trends.append({
                "sensor": sensor.strip(),
                "direction": direction,
                "status": status,
                "change": net_change,
                "message": message,
                "recommendation": recommendation
            })

    if len(detected_trends) != reported_count:
        raise RiskEngineError(
            "Trend report inconsistency: trends_detected does not "
            "match the number of detected trend results."
        )

    return detected_trends


# ==========================================================
# RISK CALCULATION
# ==========================================================

def calculate_risk(
    health_score,
    sensor_health,
    alert_counts,
    trend_count
):
    """
    Calculate a transparent illustrative demo risk score.

    These weights are demonstration values only.
    They are not manufacturer specifications or validated
    vehicle diagnostic thresholds.
    """

    risk_score = 10
    reasons = []
    breakdown = {
        "base_points": 10,
        "health_points": 0,
        "sensor_points": 0,
        "critical_alert_points": 0,
        "warning_alert_points": 0,
        "trend_points": 0
    }

    # Health score contribution

    if health_score < 65:
        breakdown["health_points"] = 30
        reasons.append(
            "Vehicle health score is below 65."
        )

    elif health_score < 85:
        breakdown["health_points"] = 15
        reasons.append(
            "Vehicle health score is below 85."
        )

    else:
        reasons.append(
            "Vehicle health score is within the healthy range."
        )

    # Sensor health contribution

    if sensor_health == "CRITICAL":
        breakdown["sensor_points"] = 25
        reasons.append(
            "Critical sensor condition detected."
        )

    elif sensor_health == "WARNING":
        breakdown["sensor_points"] = 10
        reasons.append(
            "Sensor analysis detected a warning condition."
        )

    # Alert contribution

    breakdown["critical_alert_points"] = min(
        alert_counts["critical"] * 25,
        50
    )

    breakdown["warning_alert_points"] = min(
        alert_counts["warning"] * 10,
        30
    )

    if alert_counts["critical"] > 0:
        reasons.append(
            f'{alert_counts["critical"]} critical alert(s) are active.'
        )

    if alert_counts["warning"] > 0:
        reasons.append(
            f'{alert_counts["warning"]} warning alert(s) are active.'
        )

    if alert_counts["total"] == 0:
        reasons.append(
            "No current managed alerts are active."
        )

    # Trend contribution

    breakdown["trend_points"] = min(
        trend_count * 15,
        40
    )

    if trend_count > 0:
        reasons.append(
            f"{trend_count} historical trend(s) require monitoring."
        )

    else:
        reasons.append(
            "No significant historical trends were detected."
        )

    risk_score += sum(
        value
        for key, value in breakdown.items()
        if key != "base_points"
    )

    risk_score = max(0, min(100, risk_score))

    # Classification

    if risk_score >= 75:
        risk_level = "CRITICAL"
        description = (
            "Multiple significant risk indicators are present. "
            "Further assessment is recommended."
        )

    elif risk_score >= 50:
        risk_level = "HIGH"
        description = (
            "Several risk indicators are present. "
            "Continue closer monitoring of the available readings."
        )

    elif risk_score >= 30:
        risk_level = "MODERATE"
        description = (
            "Some indicators require attention. "
            "Continue monitoring vehicle telemetry."
        )

    else:
        risk_level = "LOW"
        description = (
            "Few risk indicators are present in the available data."
        )

    return risk_score, risk_level, description, reasons, breakdown


# ==========================================================
# RECOMMENDATIONS
# ==========================================================

def generate_recommendations(
    risk_level,
    trends,
    alert_counts,
    sensor_health
):
    """Generate recommendations from validated report data."""

    recommendations = []

    if alert_counts["critical"] > 0:
        recommendations.append(
            "Review the active critical alerts and their associated readings."
        )

    if alert_counts["warning"] > 0:
        recommendations.append(
            "Review warning alerts and monitor the affected readings."
        )

    if sensor_health == "WARNING":
        recommendations.append(
            "Review the sensor readings currently classified as warnings."
        )

    elif sensor_health == "CRITICAL":
        recommendations.append(
            "Prioritize review of the sensor condition classified as critical."
        )

    for trend in trends:

        sensor = trend["sensor"]
        direction = trend["direction"]

        if sensor == "engine_temperature" and direction == "RISING":
            recommendation = (
                "Review the engine temperature trend and operating conditions."
            )

        elif sensor == "battery_voltage" and direction == "FALLING":
            recommendation = (
                "Review the battery voltage trend and consider further assessment."
            )

        else:
            recommendation = (
                f"Continue monitoring the {sensor} trend ({direction.lower()})."
            )

        recommendations.append(recommendation)

    if risk_level in {"HIGH", "CRITICAL"}:
        recommendations.append(
            "Arrange further assessment by a qualified vehicle professional."
        )

    if not recommendations:
        recommendations.append(
            "Continue routine monitoring of vehicle telemetry."
        )

    # Remove duplicate recommendations while preserving order.

    return list(dict.fromkeys(recommendations))


# ==========================================================
# SAFE REPORT SAVING
# ==========================================================

def atomic_save_json(data, output_path):
    """Save JSON through a temporary file to avoid partial reports."""

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".tmp",
            prefix="athena_risk_",
            dir=output_path.parent,
            delete=False
        ) as temporary_file:

            temporary_path = Path(temporary_file.name)

            json.dump(
                data,
                temporary_file,
                indent=4,
                allow_nan=False
            )

            temporary_file.write("\n")
            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        os.replace(temporary_path, output_path)

    except Exception:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink(missing_ok=True)
        raise


# ==========================================================
# MAIN PIPELINE
# ==========================================================

def main():

    print("=" * 60)
    print("       ATHENA PREDICTIVE RISK ENGINE")
    print("                 VERSION 2.0")
    print("=" * 60)

    try:

        # Load required reports.

        master = load_json_file(MASTER_REPORT)
        trend_report = load_json_file(TREND_REPORT)
        health_report = load_json_file(HEALTH_REPORT)
        analysis_report = load_json_file(ANALYSIS_REPORT)
        alert_report = load_json_file(ALERT_REPORT)

        reports = {
            "Master report": master,
            "Trend report": trend_report,
            "Health report": health_report,
            "Analysis report": analysis_report,
            "Alert report": alert_report
        }

        # Validate that all reports belong to one vehicle.

        vehicle_id = validate_vehicle_consistency(reports)

        # Extract exact report fields.

        health_score, health_classification = extract_health_data(
            health_report
        )

        sensor_health = extract_sensor_health(
            analysis_report
        )

        alert_counts = extract_alert_data(
            alert_report
        )

        trends = extract_trend_data(
            trend_report
        )

        trend_count = len(trends)

        # Calculate risk.

        (
            risk_score,
            risk_level,
            risk_description,
            risk_reasons,
            risk_breakdown
        ) = calculate_risk(
            health_score,
            sensor_health,
            alert_counts,
            trend_count
        )

        recommendations = generate_recommendations(
            risk_level,
            trends,
            alert_counts,
            sensor_health
        )

        # Create timestamps.

        generated_at = datetime.now(
            timezone.utc
        ).isoformat()

        report_id = (
            "ATHENA-RISK-"
            + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        )

        # Preserve the existing report structure and add
        # a transparent risk breakdown.

        report = {

            "report_id": report_id,

            "generated_at": generated_at,

            "vehicle_id": vehicle_id,

            "risk_assessment": {

                "risk_score": risk_score,

                "risk_level": risk_level,

                "description": risk_description,

                "method": "RULE_BASED_DEMO_ESTIMATION",

                "is_validated_prediction": False,

                "risk_breakdown": risk_breakdown
            },

            "vehicle_summary": {

                "health_score": health_score,

                "health_classification": health_classification,

                "sensor_health": sensor_health,

                "current_alerts": alert_counts["total"],

                "critical_alerts": alert_counts["critical"],

                "warning_alerts": alert_counts["warning"],

                "info_alerts": alert_counts["info"],

                "trends_detected": trend_count
            },

            "risk_reasons": risk_reasons,

            "detected_trends": trends,

            "recommendations": recommendations,

            "data_quality": {

                "status": "VALIDATED",

                "reports_checked": len(reports),

                "vehicle_ids_consistent": True,

                "trend_count_consistent": True,

                "alert_counts_consistent": True
            },

            "disclaimer": (
                "This is an illustrative rule-based risk estimate "
                "generated from demo telemetry. It is not a validated "
                "prediction of vehicle failure and should not replace "
                "professional inspection or manufacturer guidance."
            )
        }

        # Save report safely.

        atomic_save_json(report, OUTPUT_FILE)

        # Display results.

        print("\n--- VEHICLE RISK ASSESSMENT ---")

        print(f"\nVehicle ID       : {vehicle_id}")
        print(f"Risk Score       : {risk_score}/100")
        print(f"Risk Level       : {risk_level}")
        print(f"Description      : {risk_description}")

        print("\n--- INPUT SUMMARY ---")

        print(f"Health Score     : {health_score}/100")
        print(f"Health Class     : {health_classification}")
        print(f"Sensor Health    : {sensor_health}")
        print(f"Current Alerts   : {alert_counts['total']}")
        print(f"Critical Alerts  : {alert_counts['critical']}")
        print(f"Warning Alerts   : {alert_counts['warning']}")
        print(f"Info Alerts      : {alert_counts['info']}")
        print(f"Trends Detected  : {trend_count}")

        print("\n--- RISK BREAKDOWN ---")

        for factor, points in risk_breakdown.items():
            print(f"{factor.replace('_', ' ').title():28}: +{points}")

        print("\n--- RISK REASONS ---")

        for index, reason in enumerate(risk_reasons, start=1):
            print(f"{index}. {reason}")

        print("\n--- DETECTED TRENDS ---")

        if trends:
            for trend in trends:
                print(
                    f"{trend['sensor']}: "
                    f"{trend['direction']} "
                    f"({trend['change']:+g})"
                )
        else:
            print("No significant trends detected.")

        print("\n--- RECOMMENDATIONS ---")

        for index, recommendation in enumerate(
            recommendations,
            start=1
        ):
            print(f"{index}. {recommendation}")

        print("\n--- DATA QUALITY ---")
        print("Reports checked    : 5")
        print("Vehicle IDs        : CONSISTENT")
        print("Input validation   : PASSED")

        print("\n" + "=" * 60)
        print("ATHENA RISK ASSESSMENT COMPLETED SUCCESSFULLY")
        print("=" * 60)

        print(f"\nReport saved to: {OUTPUT_FILE.name}")

        return True

    except RiskEngineError as error:

        print("\nRISK ENGINE VALIDATION FAILED")
        print(f"Reason: {error}")
        print("No new risk report was written.")

        return False

    except Exception as error:

        print("\nUNEXPECTED RISK ENGINE ERROR")
        print(f"{type(error).__name__}: {error}")
        print("No new risk report was written.")

        return False


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
