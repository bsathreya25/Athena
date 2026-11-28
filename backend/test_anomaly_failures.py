
import copy
import json
import math
import tempfile
import unittest

from pathlib import Path

from anomaly_engine import (
    analyze_telemetry,
    save_json_safely,
    validate_telemetry,
)


# ============================================================
# ATHENA FAILURE & EDGE-CASE TEST SUITE
# Version: 1.0
# Tests anomaly engine without modifying project reports.
# ============================================================

VALID_DATA = {
    "vehicle_id": "VH-TEST",
    "telemetry": {
        "engine_temperature_c": 88.5,
        "engine_rpm": 1450,
        "battery_voltage_v": 12.6,
        "vehicle_speed_kmh": 62,
    },
}


class TestTelemetryStructure(unittest.TestCase):

    def test_valid_telemetry(self):
        self.assertTrue(validate_telemetry(copy.deepcopy(VALID_DATA)))

    def test_missing_vehicle_id(self):
        data = copy.deepcopy(VALID_DATA)
        del data["vehicle_id"]

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_empty_vehicle_id(self):
        data = copy.deepcopy(VALID_DATA)
        data["vehicle_id"] = " "

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_non_string_vehicle_id(self):
        data = copy.deepcopy(VALID_DATA)
        data["vehicle_id"] = 123

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_missing_telemetry_object(self):
        data = {"vehicle_id": "VH-TEST"}

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_telemetry_must_be_object(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"] = []

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_root_must_be_object(self):
        with self.assertRaises(ValueError):
            validate_telemetry([])


class TestMissingSensorFields(unittest.TestCase):

    def test_missing_temperature(self):
        data = copy.deepcopy(VALID_DATA)
        del data["telemetry"]["engine_temperature_c"]

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_missing_rpm(self):
        data = copy.deepcopy(VALID_DATA)
        del data["telemetry"]["engine_rpm"]

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_missing_voltage(self):
        data = copy.deepcopy(VALID_DATA)
        del data["telemetry"]["battery_voltage_v"]

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_optional_speed_can_be_missing(self):
        data = copy.deepcopy(VALID_DATA)
        del data["telemetry"]["vehicle_speed_kmh"]

        self.assertTrue(validate_telemetry(data))


class TestInvalidSensorValues(unittest.TestCase):

    def test_temperature_as_text(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["engine_temperature_c"] = "hot"

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_rpm_as_text(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["engine_rpm"] = "fast"

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_voltage_as_text(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["battery_voltage_v"] = "low"

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_boolean_temperature_rejected(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["engine_temperature_c"] = True

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_boolean_rpm_rejected(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["engine_rpm"] = False

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_negative_temperature_rejected(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["engine_temperature_c"] = -51

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_negative_rpm_rejected(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["engine_rpm"] = -1

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_negative_voltage_rejected(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["battery_voltage_v"] = -0.1

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_negative_speed_rejected(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["vehicle_speed_kmh"] = -1

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_invalid_optional_speed_rejected(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["vehicle_speed_kmh"] = "unknown"

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_nan_rejected(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["engine_temperature_c"] = math.nan

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_positive_infinity_rejected(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["engine_rpm"] = math.inf

        with self.assertRaises(ValueError):
            validate_telemetry(data)

    def test_negative_infinity_rejected(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["battery_voltage_v"] = -math.inf

        with self.assertRaises(ValueError):
            validate_telemetry(data)


class TestBoundaryAndAnalysis(unittest.TestCase):

    def test_minimum_temperature_boundary(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["engine_temperature_c"] = -50

        self.assertTrue(validate_telemetry(data))

    def test_zero_rpm_boundary(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["engine_rpm"] = 0

        self.assertTrue(validate_telemetry(data))

    def test_zero_voltage_boundary(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["battery_voltage_v"] = 0

        self.assertTrue(validate_telemetry(data))

    def test_zero_speed_boundary(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["vehicle_speed_kmh"] = 0

        self.assertTrue(validate_telemetry(data))

    def test_valid_analysis_output(self):
        result = analyze_telemetry(copy.deepcopy(VALID_DATA))

        self.assertEqual(result["vehicle_id"], "VH-TEST")
        self.assertEqual(result["overall_health"], "NORMAL")
        self.assertIsInstance(result["sensor_analysis"], dict)
        self.assertIsInstance(result["alerts"], list)

    def test_invalid_input_does_not_generate_analysis(self):
        data = copy.deepcopy(VALID_DATA)
        data["telemetry"]["engine_rpm"] = -100

        with self.assertRaises(ValueError):
            analyze_telemetry(data)


class TestCorruptedJson(unittest.TestCase):

    def test_truncated_json_rejected(self):
        with self.assertRaises(json.JSONDecodeError):
            json.loads('{"vehicle_id": "VH-TEST"')

    def test_invalid_json_rejected(self):
        with self.assertRaises(json.JSONDecodeError):
            json.loads("{this is not valid JSON}")

    def test_json_array_is_not_valid_telemetry(self):
        data = json.loads('[1, 2, 3]')

        with self.assertRaises(ValueError):
            validate_telemetry(data)


class TestSafeReportSaving(unittest.TestCase):

    def test_valid_report_is_saved(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "test_report.json"

            save_json_safely({"status": "NORMAL"}, output)

            self.assertTrue(output.exists())

            with output.open("r", encoding="utf-8") as file:
                saved = json.load(file)

            self.assertEqual(saved["status"], "NORMAL")

    def test_failed_save_preserves_existing_report(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "test_report.json"

            original = {"status": "PREVIOUS_VALID_REPORT"}
            save_json_safely(original, output)

            invalid_data = {
                "status": "INVALID",
                "value": math.nan,
            }

            with self.assertRaises(ValueError):
                save_json_safely(invalid_data, output)

            with output.open("r", encoding="utf-8") as file:
                saved = json.load(file)

            self.assertEqual(saved, original)

            temporary_file = output.with_suffix(
                output.suffix + ".tmp"
            )
            self.assertFalse(temporary_file.exists())


if __name__ == "__main__":
    print("=" * 65)
    print("       ATHENA FAILURE & EDGE-CASE TEST SUITE")
    print("=" * 65)

    suite = unittest.defaultTestLoader.loadTestsFromModule(
        __import__(__name__)
    )

    result = unittest.TextTestRunner(
        verbosity=2
    ).run(suite)

    print("\n" + "=" * 65)
    print("                 FAILURE TEST SUMMARY")
    print("=" * 65)
    print(f"Passed : {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed : {len(result.failures)}")
    print(f"Errors : {len(result.errors)}")
    print(f"Total  : {result.testsRun}")

    if result.wasSuccessful():
        print("\n[MISSION SUCCESS]")
        print("All failure and edge-case tests passed.")
    else:
        print("\n[MISSION INCOMPLETE]")
        print("Review the failed tests before continuing.")

    print("=" * 65)

    raise SystemExit(0 if result.wasSuccessful() else 1)
