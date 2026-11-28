"""
ATHENA Intelligence Adapter
Version: 1.1

Bridges persisted live telemetry and historical readings
to ATHENA intelligence modules.

Only verified sensor mappings are used.
Missing sensor values are never fabricated.
Trend execution remains disabled until all required
sensor contracts are verified.
"""

import json
import math

from datetime import datetime, timezone

from history import (
    get_connection,
    generate_reading_id,
    load_vehicle_history,
)


ADAPTER_VERSION = "1.1"
HISTORY_LIMIT = 100
MINIMUM_TREND_READINGS = 3

SUPPORTED_SENSOR_MAPPING = {
    "engine_temperature_c": ("engine", "engine_temp_c"),
    "battery_voltage_v": ("electrical", "battery_voltage"),
}

REQUIRED_TREND_SENSORS = {
    "engine_temperature_c",
    "battery_voltage_v",
    "engine_rpm",
}


def validate_input(data, health_result):

    if not isinstance(data, dict):
        raise ValueError("Telemetry input must be a dictionary.")

    if not isinstance(health_result, dict):
        raise ValueError("Health result must be a dictionary.")

    asset_id = data.get("asset_id")

    if not isinstance(asset_id, str) or not asset_id.strip():
        raise ValueError("Telemetry contains an invalid asset_id.")

    if health_result.get("asset_id") != asset_id:
        raise ValueError(
            "Telemetry and health result asset IDs do not match."
        )

    return asset_id.strip()


def is_valid_number(value):

    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(value)
    )


def load_persisted_reading(data, asset_id):

    reading_id = generate_reading_id(data)

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT asset_id, timestamp, telemetry_json
            FROM vehicle_readings
            WHERE idempotency_key = ?
              AND asset_id = ?
            LIMIT 1
        """, (reading_id, asset_id))

        row = cursor.fetchone()

    if row is None:
        return None

    try:
        stored_telemetry = json.loads(row[2])

    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError(
            "Persisted telemetry JSON is invalid."
        ) from exc

    if not isinstance(stored_telemetry, dict):
        raise ValueError(
            "Persisted telemetry must be a JSON object."
        )

    return {
        "asset_id": row[0],
        "timestamp": row[1],
        "telemetry": stored_telemetry,
        "idempotency_key": reading_id,
    }


def map_verified_sensors(telemetry):

    if not isinstance(telemetry, dict):
        raise ValueError("Telemetry must be a dictionary.")

    mapped = {}
    unavailable = []

    for target_field, source_path in SUPPORTED_SENSOR_MAPPING.items():

        section_name, source_field = source_path
        section = telemetry.get(section_name)

        if not isinstance(section, dict):
            unavailable.append(target_field)
            continue

        value = section.get(source_field)

        if not is_valid_number(value):
            unavailable.append(target_field)
            continue

        mapped[target_field] = float(value)

    return {
        "mapped_sensors": mapped,
        "unavailable_sensors": unavailable,
    }


def parse_utc_timestamp(timestamp):

    if not isinstance(timestamp, str) or not timestamp.strip():
        raise ValueError("Historical timestamp is missing.")

    parsed = datetime.fromisoformat(
        timestamp.strip().replace("Z", "+00:00")
    )

    if parsed.tzinfo is None:
        raise ValueError(
            "Historical timestamp must include timezone information."
        )

    return parsed.astimezone(timezone.utc)


def map_historical_readings(readings):

    if not isinstance(readings, list):
        raise ValueError("Historical readings must be a list.")

    mapped_readings = []
    unavailable_counts = {
        sensor: 0 for sensor in REQUIRED_TREND_SENSORS
    }

    seen_timestamps = set()
    duplicate_timestamps = 0
    previous_timestamp = None

    for reading in readings:

        if not isinstance(reading, dict):
            continue

        telemetry = reading.get("telemetry")

        if not isinstance(telemetry, dict):
            continue

        timestamp = reading.get("timestamp")

        try:
            parsed_timestamp = parse_utc_timestamp(timestamp)

        except (TypeError, ValueError, OverflowError):
            continue

        if (
            previous_timestamp is not None
            and parsed_timestamp < previous_timestamp
        ):
            raise ValueError(
                "Historical readings are not chronologically ordered."
            )

        previous_timestamp = parsed_timestamp

        if parsed_timestamp in seen_timestamps:
            duplicate_timestamps += 1
        else:
            seen_timestamps.add(parsed_timestamp)

        mapping = map_verified_sensors(telemetry)

        mapped = {
            "timestamp": timestamp,
            **mapping["mapped_sensors"],
        }

        for sensor in mapping["unavailable_sensors"]:
            unavailable_counts[sensor] += 1

        # RPM is deliberately not mapped without a verified
        # producer field and unit.
        if "engine_rpm" not in mapped:
            unavailable_counts["engine_rpm"] += 1

        mapped_readings.append(mapped)

    complete_reading_count = sum(
        1
        for reading in mapped_readings
        if REQUIRED_TREND_SENSORS.issubset(reading.keys())
    )

    missing_sensors = sorted(
        sensor
        for sensor, count in unavailable_counts.items()
        if count > 0
    )

    trend_ready = (
        len(mapped_readings) >= MINIMUM_TREND_READINGS
        and complete_reading_count >= MINIMUM_TREND_READINGS
        and duplicate_timestamps == 0
        and not missing_sensors
    )

    return {
        "mapped_readings": mapped_readings,
        "historical_reading_count": len(mapped_readings),
        "complete_reading_count": complete_reading_count,
        "required_readings": MINIMUM_TREND_READINGS,
        "missing_sensors": missing_sensors,
        "unavailable_sensor_counts": unavailable_counts,
        "duplicate_timestamp_count": duplicate_timestamps,
        "trend_ready": trend_ready,
    }


def build_module_status(status, reason):

    return {
        "status": status,
        "reason": reason,
    }


def process_persisted_reading(data, health_result):

    """
    Verify persistence, retrieve vehicle history, and map
    verified sensors.

    This version does not execute intelligence modules.
    Trend readiness is reported separately.
    """

    asset_id = validate_input(data, health_result)

    persisted = load_persisted_reading(data, asset_id)

    if persisted is None:

        return {
            "adapter_version": ADAPTER_VERSION,
            "vehicle_id": asset_id,
            "status": "FAILED",
            "persisted": False,
            "error": "Reading could not be confirmed in SQLite.",
            "modules": {},
        }

    vehicle_id = persisted["asset_id"]

    mapping = map_verified_sensors(
        persisted["telemetry"]
    )

    historical_readings = load_vehicle_history(
        vehicle_id,
        limit=HISTORY_LIMIT,
    )

    historical_analysis = map_historical_readings(
        historical_readings
    )

    if health_result.get("status") == "DATA_INVALID":

        anomaly_status = "SKIPPED"
        anomaly_reason = (
            "Original health engine marked telemetry DATA_INVALID."
        )

    else:

        anomaly_status = "UNAVAILABLE"
        anomaly_reason = (
            "Intelligence execution is deferred pending "
            "verified live sensor contracts."
        )

    trend_ready = historical_analysis["trend_ready"]

    if trend_ready:

        trend_status = "READY"
        trend_reason = (
            "Historical sensor requirements are satisfied. "
            "Trend execution remains disabled pending integration approval."
        )

    else:

        trend_status = "UNAVAILABLE"
        trend_reason = (
            "Trend requirements are not satisfied. "
            "Missing sensors: "
            + ", ".join(
                historical_analysis["missing_sensors"]
            )
        )

        if (
            historical_analysis["complete_reading_count"]
            < MINIMUM_TREND_READINGS
        ):
            trend_reason += (
                ". At least three complete readings are required."
            )

        if historical_analysis["duplicate_timestamp_count"]:
            trend_reason += (
                " Duplicate timestamps were detected."
            )

    modules = {

        "anomaly_detection": build_module_status(
            anomaly_status,
            anomaly_reason,
        ),

        "health_scoring": build_module_status(
            "SKIPPED",
            "Anomaly analysis is not available.",
        ),

        "alert_management": build_module_status(
            "SKIPPED",
            "Safe vehicle-scoped alert lifecycle integration is pending.",
        ),

        "trend_analysis": build_module_status(
            trend_status,
            trend_reason,
        ),

        "master_report": build_module_status(
            "SKIPPED",
            "Required intelligence reports are unavailable.",
        ),

        "predictive_risk": build_module_status(
            "SKIPPED",
            "Required intelligence reports are unavailable.",
        ),
    }

    return {

        "adapter_version": ADAPTER_VERSION,

        "vehicle_id": vehicle_id,

        "timestamp": persisted["timestamp"],

        "status": "PARTIAL",

        "persisted": True,

        "idempotency_key": persisted["idempotency_key"],

        "original_health_status": health_result.get("status"),

        "sensor_mapping": mapping,

        "historical_analysis": historical_analysis,

        "modules": modules,

        "errors": [],
    }
