
import json
import math
import os
from pathlib import Path
from datetime import datetime, timezone


# ==========================================================
# ATHENA INTELLIGENCE ENGINE
# Version: 1.2
# Purpose: Vehicle health analysis and anomaly detection
# ==========================================================


# DEMO THRESHOLDS
# Prototype values only. These are not manufacturer specifications.

THRESHOLDS = {
    "temperature_warning": 95.0,
    "temperature_critical": 100.0,
    "voltage_low": 12.0,
    "voltage_high": 14.8,
}


def validate_numeric_field(telemetry, field, required=True):
    """Validate a numeric telemetry field."""

    if field not in telemetry:
        if required:
            raise ValueError(f"Missing telemetry field: {field}")
        return None

    value = telemetry[field]

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a number.")

    if not math.isfinite(value):
        raise ValueError(f"{field} must be a finite number.")

    return value


def validate_telemetry(data):
    """Validate telemetry structure and sensor readings."""

    if not isinstance(data, dict):
        raise ValueError("Telemetry must be a JSON object.")

    vehicle_id = data.get("vehicle_id")

    if not isinstance(vehicle_id, str) or not vehicle_id.strip():
        raise ValueError("vehicle_id must be a non-empty string.")

    telemetry = data.get("telemetry")

    if not isinstance(telemetry, dict):
        raise ValueError("Missing or invalid telemetry object.")

    temperature = validate_numeric_field(
        telemetry, "engine_temperature_c"
    )

    rpm = validate_numeric_field(
        telemetry, "engine_rpm"
    )

    voltage = validate_numeric_field(
        telemetry, "battery_voltage_v"
    )

    # Vehicle speed is optional, but must be valid when supplied.
    speed = validate_numeric_field(
        telemetry, "vehicle_speed_kmh", required=False
    )

    if temperature < -50:
        raise ValueError(
            "Engine temperature is outside the accepted input range."
        )

    if rpm < 0:
        raise ValueError("Engine RPM cannot be negative.")

    if voltage < 0:
        raise ValueError("Battery voltage cannot be negative.")

    if speed is not None and speed < 0:
        raise ValueError("Vehicle speed cannot be negative.")

    return True


def analyze_temperature(value):
    """Classify engine temperature using prototype thresholds."""

    if value >= THRESHOLDS["temperature_critical"]:
        return {
            "status": "CRITICAL",
            "message": "Engine temperature is critically high.",
        }

    if value >= THRESHOLDS["temperature_warning"]:
        return {
            "status": "WARNING",
            "message": "Engine temperature is elevated.",
        }

    return {
        "status": "NORMAL",
        "message": "Engine temperature is within demo limits.",
    }


def analyze_voltage(value):
    """Classify battery voltage using prototype thresholds."""

    if (
        value < THRESHOLDS["voltage_low"]
        or value > THRESHOLDS["voltage_high"]
    ):
        return {
            "status": "WARNING",
            "message": "Battery voltage is outside demo limits.",
        }

    return {
        "status": "NORMAL",
        "message": "Battery voltage is within demo limits.",
    }


def analyze_rpm(value):
    """Record RPM without applying an unverified threshold."""

    return {
        "status": "MONITORED",
        "message": "RPM reading received successfully.",
    }


def analyze_telemetry(data):
    """Analyze vehicle readings and generate anomaly alerts."""

    validate_telemetry(data)

    telemetry = data["telemetry"]

    temperature_result = analyze_temperature(
        telemetry["engine_temperature_c"]
    )

    voltage_result = analyze_voltage(
        telemetry["battery_voltage_v"]
    )

    rpm_result = analyze_rpm(
        telemetry["engine_rpm"]
    )

    results = {
        "engine_temperature": temperature_result,
        "engine_rpm": rpm_result,
        "battery_voltage": voltage_result,
    }

    statuses = [
        temperature_result["status"],
        voltage_result["status"],
    ]

    if "CRITICAL" in statuses:
        overall_status = "CRITICAL"
    elif "WARNING" in statuses:
        overall_status = "WARNING"
    else:
        overall_status = "NORMAL"

    alerts = []

    for sensor, result in results.items():
        if result["status"] in ("WARNING", "CRITICAL"):
            alerts.append({
                "vehicle_id": data["vehicle_id"],
                "sensor": sensor,
                "severity": result["status"],
                "message": result["message"],
            })

    return {
        "vehicle_id": data["vehicle_id"],
        "analysis_timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "overall_health": overall_status,
        "sensor_analysis": results,
        "alerts": alerts,
        "source": "ATHENA_INTELLIGENCE_ENGINE",
    }


def save_json_safely(data, output_file):
    """Write JSON to a temporary file before replacing the output."""

    temporary_file = output_file.with_suffix(
        output_file.suffix + ".tmp"
    )

    try:
        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                indent=4,
                allow_nan=False,
            )

        os.replace(temporary_file, output_file)

    finally:
        if temporary_file.exists():
            temporary_file.unlink()


def main():

    project_folder = Path(__file__).resolve().parent

    input_file = project_folder / "sample_telemetry.json"
    output_file = project_folder / "athena_analysis.json"

    print("\n======================================")
    print("       ATHENA INTELLIGENCE ENGINE")
    print("======================================")

    if not input_file.exists():
        print(f"\nERROR: Input file not found: {input_file}")
        raise SystemExit(1)

    try:
        with input_file.open("r", encoding="utf-8") as file:
            telemetry_data = json.load(file)

        result = analyze_telemetry(telemetry_data)

        save_json_safely(result, output_file)

        print(f"\nVehicle ID: {result['vehicle_id']}")
        print(f"Overall Health: {result['overall_health']}")

        print("\n--- SENSOR ANALYSIS ---")

        for sensor, details in result["sensor_analysis"].items():
            print(f"\n{sensor}")
            print(f"Status: {details['status']}")
            print(f"Message: {details['message']}")

        print("\n--- ALERTS ---")

        if result["alerts"]:
            for alert in result["alerts"]:
                print(
                    f"[{alert['severity']}] "
                    f"{alert['sensor']}: {alert['message']}"
                )
        else:
            print("No active alerts.")

        print("\n--------------------------------------")
        print(f"Analysis saved to: {output_file.name}")
        print("--------------------------------------")

    except (ValueError, json.JSONDecodeError, OSError) as error:
        print(f"\nANALYSIS ERROR: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
