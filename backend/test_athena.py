
import math
from copy import deepcopy

from anomaly_engine import analyze_telemetry


BASE_DATA = {
    "vehicle_id": "VH-001",
    "timestamp": "2026-11-28T16:00:00Z",
    "source": "ATHENA_TESTING",
    "telemetry": {
        "engine_temperature_c": 88.5,
        "engine_rpm": 1450,
        "battery_voltage_v": 12.6,
        "vehicle_speed_kmh": 62,
    },
}

passed = 0
failed = 0


def record_result(name, success, details=""):
    global passed, failed

    if success:
        passed += 1
        print(f"[PASS] {name}")
    else:
        failed += 1
        print(f"[FAIL] {name}")

    if details:
        print(f"       {details}")


def run_valid_test(name, modifications, expected_health, expected_alerts):
    data = deepcopy(BASE_DATA)
    data["telemetry"].update(modifications)

    try:
        result = analyze_telemetry(data)

        success = (
            result["overall_health"] == expected_health
            and len(result["alerts"]) == expected_alerts
        )

        record_result(
            name,
            success,
            f"Expected: {expected_health}/{expected_alerts} alerts | "
            f"Actual: {result['overall_health']}/{len(result['alerts'])} alerts",
        )

    except Exception as error:
        record_result(
            name,
            False,
            f"Unexpected error: {type(error).__name__}: {error}",
        )


def run_invalid_test(name, data):
    try:
        analyze_telemetry(data)
        record_result(name, False, "Invalid input was accepted.")

    except ValueError:
        record_result(name, True, "Invalid input correctly rejected.")

    except Exception as error:
        record_result(
            name,
            False,
            f"Unexpected exception: {type(error).__name__}: {error}",
        )


def run_output_test():
    try:
        result = analyze_telemetry(deepcopy(BASE_DATA))

        required_keys = {
            "vehicle_id",
            "analysis_timestamp",
            "overall_health",
            "sensor_analysis",
            "alerts",
            "source",
        }

        success = (
            isinstance(result, dict)
            and required_keys.issubset(result)
            and isinstance(result["sensor_analysis"], dict)
            and isinstance(result["alerts"], list)
            and result["vehicle_id"] == "VH-001"
            and result["overall_health"] == "NORMAL"
        )

        record_result(
            "Analysis output structure and consistency",
            success,
        )

    except Exception as error:
        record_result(
            "Analysis output structure and consistency",
            False,
            f"{type(error).__name__}: {error}",
        )


def main():
    global passed, failed

    passed = 0
    failed = 0

    print("=" * 65)
    print("          ATHENA ANOMALY ENGINE TEST SUITE")
    print("=" * 65)

    print("\n--- 1. NORMAL AND ABNORMAL SCENARIOS ---")

    valid_scenarios = [
        ("Normal vehicle readings", {}, "NORMAL", 0),
        ("Temperature warning", {"engine_temperature_c": 97}, "WARNING", 1),
        ("Critical temperature", {"engine_temperature_c": 102}, "CRITICAL", 1),
        ("Low battery voltage", {"battery_voltage_v": 11.7}, "WARNING", 1),
        ("High battery voltage", {"battery_voltage_v": 15.0}, "WARNING", 1),
        (
            "Multiple simultaneous abnormalities",
            {"engine_temperature_c": 102, "battery_voltage_v": 11.7},
            "CRITICAL", 2,
        ),
        (
            "Warning temperature with normal voltage",
            {"engine_temperature_c": 97, "battery_voltage_v": 12.6},
            "WARNING", 1,
        ),
        (
            "Critical temperature with high voltage",
            {"engine_temperature_c": 102, "battery_voltage_v": 15.0},
            "CRITICAL", 2,
        ),
    ]

    for scenario in valid_scenarios:
        run_valid_test(*scenario)

    print("\n--- 2. THRESHOLD BOUNDARY TESTS ---")

    boundary_scenarios = [
        ("Temperature below warning threshold", {"engine_temperature_c": 94.99}, "NORMAL", 0),
        ("Temperature exactly at warning threshold", {"engine_temperature_c": 95.0}, "WARNING", 1),
        ("Temperature just above warning threshold", {"engine_temperature_c": 95.01}, "WARNING", 1),
        ("Temperature just below critical threshold", {"engine_temperature_c": 99.99}, "WARNING", 1),
        ("Temperature exactly at critical threshold", {"engine_temperature_c": 100.0}, "CRITICAL", 1),
        ("Temperature above critical threshold", {"engine_temperature_c": 100.01}, "CRITICAL", 1),
        ("Voltage exactly at lower threshold", {"battery_voltage_v": 12.0}, "NORMAL", 0),
        ("Voltage exactly at upper threshold", {"battery_voltage_v": 14.8}, "NORMAL", 0),
        ("Voltage just below lower threshold", {"battery_voltage_v": 11.99}, "WARNING", 1),
        ("Voltage just above upper threshold", {"battery_voltage_v": 14.81}, "WARNING", 1),
    ]

    for scenario in boundary_scenarios:
        run_valid_test(*scenario)

    print("\n--- 3. OPTIONAL VEHICLE SPEED TEST ---")

    data_without_speed = deepcopy(BASE_DATA)
    del data_without_speed["telemetry"]["vehicle_speed_kmh"]

    try:
        result = analyze_telemetry(data_without_speed)
        success = result["overall_health"] == "NORMAL"
        record_result(
            "Vehicle speed may be omitted",
            success,
            "Other required telemetry readings remain valid.",
        )
    except Exception as error:
        record_result(
            "Vehicle speed may be omitted",
            False,
            f"Unexpected error: {type(error).__name__}: {error}",
        )

    print("\n--- 4. INPUT STRUCTURE VALIDATION ---")

    invalid_structure_cases = []

    data = deepcopy(BASE_DATA)
    data["vehicle_id"] = ""
    invalid_structure_cases.append(("Blank vehicle ID", data))

    data = deepcopy(BASE_DATA)
    data["vehicle_id"] = None
    invalid_structure_cases.append(("Missing vehicle ID value", data))

    data = deepcopy(BASE_DATA)
    data["vehicle_id"] = 123
    invalid_structure_cases.append(("Non-string vehicle ID", data))

    data = deepcopy(BASE_DATA)
    del data["vehicle_id"]
    invalid_structure_cases.append(("Missing vehicle ID field", data))

    data = deepcopy(BASE_DATA)
    data["telemetry"] = None
    invalid_structure_cases.append(("Telemetry is None", data))

    data = deepcopy(BASE_DATA)
    data["telemetry"] = "invalid"
    invalid_structure_cases.append(("Telemetry is not an object", data))

    data = deepcopy(BASE_DATA)
    del data["telemetry"]
    invalid_structure_cases.append(("Missing telemetry object", data))

    for field, description in [
        ("engine_temperature_c", "Missing engine temperature field"),
        ("engine_rpm", "Missing engine RPM field"),
        ("battery_voltage_v", "Missing battery voltage field"),
    ]:
        data = deepcopy(BASE_DATA)
        del data["telemetry"][field]
        invalid_structure_cases.append((description, data))

    invalid_structure_cases.append(("Root input is not an object", []))

    for name, data in invalid_structure_cases:
        run_invalid_test(name, data)

    print("\n--- 5. INVALID SENSOR VALUE TESTS ---")

    invalid_sensor_cases = [
        ("Missing temperature value", {"engine_temperature_c": None}),
        ("Negative engine temperature outside accepted range", {"engine_temperature_c": -51}),
        ("Negative engine RPM", {"engine_rpm": -10}),
        ("Negative battery voltage", {"battery_voltage_v": -1}),
        ("Boolean temperature value", {"engine_temperature_c": True}),
        ("Boolean RPM value", {"engine_rpm": False}),
        ("Boolean voltage value", {"battery_voltage_v": True}),
        ("Text temperature value", {"engine_temperature_c": "hot"}),
        ("Text RPM value", {"engine_rpm": "fast"}),
        ("Text voltage value", {"battery_voltage_v": "low"}),
        ("Boolean vehicle speed value", {"vehicle_speed_kmh": False}),
        ("Text vehicle speed value", {"vehicle_speed_kmh": "moving"}),
        ("NaN temperature", {"engine_temperature_c": float("nan")}),
        ("Infinite RPM", {"engine_rpm": float("inf")}),
        ("Negative infinite voltage", {"battery_voltage_v": -math.inf}),
        ("Infinite vehicle speed", {"vehicle_speed_kmh": float("inf")}),
    ]

    for name, modifications in invalid_sensor_cases:
        data = deepcopy(BASE_DATA)
        data["telemetry"].update(modifications)
        run_invalid_test(name, data)

    print("\n--- 6. OUTPUT VALIDATION ---")
    run_output_test()

    total = passed + failed

    print("\n" + "=" * 65)
    print("                    TEST SUMMARY")
    print("=" * 65)
    print(f"Total Tests : {total}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")

    if total:
        print(f"Success Rate: {(passed / total) * 100:.2f}%")

    if failed == 0:
        print("\nRESULT: ALL TESTS PASSED")
    else:
        print("\nRESULT: TESTS FAILED")

    print("=" * 65)

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
