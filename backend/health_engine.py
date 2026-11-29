import math


# Number of consecutive valid readings without a DTC
# required before its alert is resolved.
DTC_RECOVERY_READINGS = 3


def evaluate_vehicle(data, previous_state=None):
    """
    Evaluate vehicle telemetry.

    Returns:
        result: Health score, status, active alerts and data quality.
        current_state: Complete state retained for the next reading.
    """

    previous_state = previous_state or {}
    asset_id = data.get("asset_id", "UNKNOWN")

    previous_issues = previous_state.get("issues", {})
    previous_dtc_active = set(
        previous_state.get("dtc_active_issues", [])
    )
    previous_missing_counts = previous_state.get(
        "dtc_missing_counts", {}
    )

    def number(value):
        try:
            result = float(value) if value is not None else None
            return (
                result
                if result is not None and math.isfinite(result)
                else None
            )
        except (TypeError, ValueError):
            return None

    engine = data.get("engine")
    electrical = data.get("electrical")
    cooling = data.get("cooling")

    temperature = (
        number(engine.get("engine_temp_c"))
        if isinstance(engine, dict) else None
    )

    oil_pressure = (
        number(engine.get("oil_pressure_psi"))
        if isinstance(engine, dict) else None
    )

    battery_voltage = (
        number(electrical.get("battery_voltage"))
        if isinstance(electrical, dict) else None
    )

    coolant_level = (
        number(cooling.get("coolant_level_pct"))
        if isinstance(cooling, dict) else None
    )

    # Validate the minimum telemetry contract.
    data_quality_issues = []

    required_readings = {
        "engine_temp_c": temperature,
        "oil_pressure_psi": oil_pressure,
        "battery_voltage": battery_voltage,
        "coolant_level_pct": coolant_level
    }

    for sensor, value in required_readings.items():
        if value is None:
            data_quality_issues.append(
                f"Missing or invalid sensor: {sensor}"
            )

    # Invalid telemetry must not resolve alerts or advance
    # DTC recovery counters.
    if data_quality_issues:

        result = {
            "asset_id": asset_id,
            "health_score": None,
            "status": "DATA_INVALID",
            "active_issues": previous_issues,
            "new_alerts": {},
            "ongoing_alerts": previous_issues,
            "resolved_alerts": {},
            "data_quality_issues": data_quality_issues
        }

        current_state = {
            "issues": previous_issues,
            "dtc_active_issues": sorted(previous_dtc_active),
            "dtc_missing_counts": previous_missing_counts
        }

        return result, current_state

    diagnostics = data.get("diagnostic_trouble_codes") or []

    if not isinstance(diagnostics, list):
        diagnostics = []

    diagnostics = [
        code for code in diagnostics
        if isinstance(code, str) and code.strip()
    ]

    # Build sensor-backed issues independently from DTC issues.
    sensor_issues = {}

    def add_sensor_issue(issue_id, severity, message):
        sensor_issues[issue_id] = {
            "severity": severity,
            "message": message
        }

    # 1. Engine overheating
    if temperature > 110:
        add_sensor_issue(
            "engine_overheat",
            "CRITICAL",
            f"Engine overheating: {temperature} C"
        )

    # 2. Low engine oil pressure
    if oil_pressure < 10:
        add_sensor_issue(
            "low_oil_pressure",
            "CRITICAL",
            f"Low oil pressure: {oil_pressure} PSI"
        )

    # 3. Low battery voltage
    if battery_voltage < 11.5:
        add_sensor_issue(
            "low_battery_voltage",
            "WARNING",
            f"Low battery voltage: {battery_voltage} V"
        )

    # 4. Low coolant level
    if coolant_level < 20:
        add_sensor_issue(
            "low_coolant",
            "WARNING",
            f"Low coolant level: {coolant_level}%"
        )

    code_mapping = {
        "P0217": "engine_overheat",
        "P0524": "low_oil_pressure",
        "P0562": "low_battery_voltage"
    }

    descriptions = {
        "P0217": (
            "CRITICAL",
            "Engine over-temperature (P0217)"
        ),
        "P0524": (
            "CRITICAL",
            "Low engine oil pressure (P0524)"
        ),
        "P0562": (
            "WARNING",
            "System voltage too low (P0562)"
        )
    }

    # Build the set of DTC issues currently reported.
    current_dtc_issues = {}

    for code in diagnostics:

        issue_id = code_mapping.get(code)

        if issue_id:
            severity, message = descriptions[code]
        else:
            issue_id = f"unknown_dtc_{code}"
            severity = "WARNING"
            message = f"Unclassified diagnostic code: {code}"

        current_dtc_issues[issue_id] = {
            "severity": severity,
            "message": message
        }

    # Sensor faults always take priority and activate immediately.
    issues = dict(sensor_issues)

    # DTC-reported issues activate immediately too.
    for issue_id, issue in current_dtc_issues.items():

        if issue_id not in issues:
            issues[issue_id] = issue

    next_dtc_active = set(current_dtc_issues)
    next_missing_counts = {}

    # Process DTCs that were active previously but are now absent.
    for issue_id in previous_dtc_active:

        # If the sensor independently detects the same fault,
        # retain DTC tracking and reset its missing streak.
        # Once the sensor recovers, DTC debounce still applies.
        if issue_id in sensor_issues:
            next_dtc_active.add(issue_id)
            next_missing_counts[issue_id] = 0
            continue

        # A currently reported DTC has already reset its counter.
        if issue_id in current_dtc_issues:
            continue

        missing_count = (
            previous_missing_counts.get(issue_id, 0) + 1
        )

        if missing_count < DTC_RECOVERY_READINGS:

            previous_issue = previous_issues.get(issue_id)

            if previous_issue:
                issues[issue_id] = previous_issue

            next_dtc_active.add(issue_id)
            next_missing_counts[issue_id] = missing_count

        # Otherwise, the third consecutive missing reading
        # allows the DTC-backed alert to resolve.

    new_alerts = {
        key: value
        for key, value in issues.items()
        if key not in previous_issues
    }

    ongoing_alerts = {
        key: value
        for key, value in issues.items()
        if key in previous_issues
    }

    resolved_alerts = {
        key: value
        for key, value in previous_issues.items()
        if key not in issues
    }

    deductions = sum(
        40 if issue["severity"] == "CRITICAL" else 20
        for issue in issues.values()
    )

    health_score = max(0, 100 - deductions)

    if any(
        issue["severity"] == "CRITICAL"
        for issue in issues.values()
    ):
        status = "CRITICAL"
    elif issues:
        status = "WARNING"
    else:
        status = "HEALTHY"

    result = {
        "asset_id": asset_id,
        "health_score": health_score,
        "status": status,
        "active_issues": issues,
        "new_alerts": new_alerts,
        "ongoing_alerts": ongoing_alerts,
        "resolved_alerts": resolved_alerts,
        "data_quality_issues": []
    }

    current_state = {
        "issues": issues,
        "dtc_active_issues": sorted(next_dtc_active),
        "dtc_missing_counts": next_missing_counts
    }

    return result, current_state
