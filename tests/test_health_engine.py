import tempfile
import json
import unittest
from pathlib import Path

import backend.history as history
from backend.health_engine import evaluate_vehicle


def make_telemetry(codes=None, oil_pressure=20, timestamp=None):
    data = {
        "asset_id": "TEST_TRUCK",
        "engine": {
            "engine_temp_c": 85,
            "oil_pressure_psi": oil_pressure
        },
        "electrical": {"battery_voltage": 12.5},
        "cooling": {"coolant_level_pct": 80},
        "diagnostic_trouble_codes": codes or []
    }

    if timestamp:
        data["timestamp"] = timestamp

    return data


class TestHealthEngine(unittest.TestCase):

    def test_sensor_only_activation(self):
        result, state = evaluate_vehicle(
            make_telemetry([], 5), None
        )

        self.assertIn(
            "low_oil_pressure",
            result["active_issues"]
        )
        self.assertEqual(result["status"], "CRITICAL")

    def test_dtc_three_reading_recovery(self):
        result, state = evaluate_vehicle(
            make_telemetry(["P0524"]), None
        )
        self.assertIn("low_oil_pressure", result["active_issues"])

        for expected_count in (1, 2):
            result, state = evaluate_vehicle(
                make_telemetry([]), state
            )
            self.assertIn(
                "low_oil_pressure",
                result["active_issues"]
            )
            self.assertEqual(
                state["dtc_missing_counts"]["low_oil_pressure"],
                expected_count
            )

        result, state = evaluate_vehicle(
            make_telemetry([]), state
        )

        self.assertNotIn(
            "low_oil_pressure",
            result["active_issues"]
        )
        self.assertIn(
            "low_oil_pressure",
            result["resolved_alerts"]
        )

    def test_sensor_sustains_dtc_alert(self):
        result, state = evaluate_vehicle(
            make_telemetry(["P0524"]), None
        )

        result, state = evaluate_vehicle(
            make_telemetry([], 5), state
        )

        self.assertIn(
            "low_oil_pressure",
            result["active_issues"]
        )
        self.assertEqual(
            state["dtc_missing_counts"]["low_oil_pressure"],
            0
        )
        self.assertIn(
            "low_oil_pressure",
            state["dtc_active_issues"]
        )

        result, state = evaluate_vehicle(
            make_telemetry([], 20), state
        )

        self.assertEqual(
            state["dtc_missing_counts"]["low_oil_pressure"],
            1
        )

    def test_dtc_reappearance_resets_counter(self):
        result, state = evaluate_vehicle(
            make_telemetry(["P0524"]), None
        )

        result, state = evaluate_vehicle(
            make_telemetry([]), state
        )

        self.assertEqual(
            state["dtc_missing_counts"]["low_oil_pressure"],
            1
        )

        result, state = evaluate_vehicle(
            make_telemetry(["P0524"]), state
        )

        self.assertIn(
            "low_oil_pressure",
            result["active_issues"]
        )
        self.assertNotIn(
            "low_oil_pressure",
            state["dtc_missing_counts"]
        )
        self.assertIn(
            "low_oil_pressure",
            state["dtc_active_issues"]
        )

    def test_invalid_telemetry_preserves_state(self):
        result, state = evaluate_vehicle(
            make_telemetry(["P0524"]), None
        )

        result, state = evaluate_vehicle(
            make_telemetry([]), state
        )

        previous_state = {
            "issues": dict(state["issues"]),
            "dtc_active_issues": list(state["dtc_active_issues"]),
            "dtc_missing_counts": dict(state["dtc_missing_counts"])
        }

        invalid_data = make_telemetry([])
        invalid_data["electrical"]["battery_voltage"] = None

        result, new_state = evaluate_vehicle(
            invalid_data, state
        )

        self.assertEqual(result["status"], "DATA_INVALID")
        self.assertEqual(new_state, previous_state)
        self.assertEqual(
            state["dtc_missing_counts"]["low_oil_pressure"],
            1
        )

    def test_malformed_diagnostics_do_not_crash(self):
        data = make_telemetry([
            None, 123, "", "P0524"
        ])

        result, state = evaluate_vehicle(data, None)

        self.assertIn(
            "low_oil_pressure",
            result["active_issues"]
        )

    def test_corrupt_state_json_uses_legacy_fallback(self):
        original_data_dir = history.DATA_DIR
        original_db_path = history.DB_PATH

        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                test_dir = Path(temp_dir)

                history.DATA_DIR = test_dir
                history.DB_PATH = test_dir / "test.db"

                history.initialize_database()

                legacy_issues = {
                    "low_oil_pressure": {
                        "severity": "CRITICAL",
                        "message": "Low engine oil pressure"
                    }
                }

                with history.get_connection() as connection:
                    connection.execute("""
                        INSERT INTO vehicle_readings (
                            asset_id,
                            timestamp,
                            active_issues_json,
                            telemetry_json,
                            idempotency_key,
                            vehicle_state_json
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        "FALLBACK_TRUCK",
                        "2026-11-28T10:00:00Z",
                        json.dumps(legacy_issues),
                        "{}",
                        "fallback-test",
                        "{malformed-json"
                    ))

                restored = history.load_active_states()

                self.assertIn("FALLBACK_TRUCK", restored)

                state = restored["FALLBACK_TRUCK"]

                self.assertEqual(state["issues"], legacy_issues)
                self.assertEqual(
                    state["dtc_active_issues"],
                    ["low_oil_pressure"]
                )
                self.assertEqual(state["dtc_missing_counts"], {})

        finally:
            history.DATA_DIR = original_data_dir
            history.DB_PATH = original_db_path

    def test_alert_failure_rolls_back_vehicle_reading(self):
        original_data_dir = history.DATA_DIR
        original_db_path = history.DB_PATH

        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                test_dir = Path(temp_dir)

                history.DATA_DIR = test_dir
                history.DB_PATH = test_dir / "test.db"

                history.initialize_database()

                with history.get_connection() as connection:
                    connection.execute("""
                        CREATE TRIGGER reject_alert_insert
                        BEFORE INSERT ON alert_history
                        BEGIN
                            SELECT RAISE(ABORT, 'Forced alert insertion failure');
                        END;
                    """)

                data = make_telemetry(
                    ["P0524"],
                    timestamp="2026-11-29T00:00:00Z"
                )
                result, state = evaluate_vehicle(data, None)

                self.assertIn(
                    "low_oil_pressure",
                    result["new_alerts"]
                )

                with self.assertRaises(Exception):
                    history.save_vehicle_reading(
                        data, result, state
                    )

                with history.get_connection() as connection:
                    reading_count = connection.execute("""
                        SELECT COUNT(*)
                        FROM vehicle_readings
                        WHERE asset_id = 'TEST_TRUCK'
                    """).fetchone()[0]

                    alert_count = connection.execute("""
                        SELECT COUNT(*)
                        FROM alert_history
                        WHERE asset_id = 'TEST_TRUCK'
                    """).fetchone()[0]

                self.assertEqual(reading_count, 0)
                self.assertEqual(alert_count, 0)

        finally:
            history.DATA_DIR = original_data_dir
            history.DB_PATH = original_db_path

    def test_duplicate_telemetry_is_rejected(self):
        original_data_dir = history.DATA_DIR
        original_db_path = history.DB_PATH

        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                test_dir = Path(temp_dir)

                history.DATA_DIR = test_dir
                history.DB_PATH = test_dir / "test.db"

                history.initialize_database()

                data = make_telemetry(
                    ["P0524"],
                    timestamp="2026-11-29T00:00:00Z"
                )

                result, state = evaluate_vehicle(data, None)

                first_save = history.save_vehicle_reading(
                    data, result, state
                )

                second_save = history.save_vehicle_reading(
                    data, result, state
                )

                self.assertTrue(first_save)
                self.assertFalse(second_save)

                with history.get_connection() as connection:
                    reading_count = connection.execute("""
                        SELECT COUNT(*)
                        FROM vehicle_readings
                        WHERE asset_id = 'TEST_TRUCK'
                    """).fetchone()[0]

                    alert_count = connection.execute("""
                        SELECT COUNT(*)
                        FROM alert_history
                        WHERE asset_id = 'TEST_TRUCK'
                    """).fetchone()[0]

                self.assertEqual(reading_count, 1)
                self.assertEqual(alert_count, 1)

        finally:
            history.DATA_DIR = original_data_dir
            history.DB_PATH = original_db_path

    def test_restart_persistence(self):
        original_data_dir = history.DATA_DIR
        original_db_path = history.DB_PATH

        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                test_dir = Path(temp_dir)

                history.DATA_DIR = test_dir
                history.DB_PATH = test_dir / "test.db"

                history.initialize_database()

                data1 = make_telemetry(
                    ["P0524"],
                    timestamp="2026-11-28T10:00:00Z"
                )
                result, state = evaluate_vehicle(data1, None)
                self.assertTrue(
                    history.save_vehicle_reading(
                        data1, result, state
                    )
                )

                data2 = make_telemetry(
                    [],
                    timestamp="2026-11-28T10:00:05Z"
                )
                result, state = evaluate_vehicle(data2, state)
                self.assertEqual(
                    state["dtc_missing_counts"]["low_oil_pressure"],
                    1
                )
                self.assertTrue(
                    history.save_vehicle_reading(
                        data2, result, state
                    )
                )

                # Simulate restart by restoring from SQLite.
                restored = history.load_active_states()
                state = restored["TEST_TRUCK"]

                self.assertEqual(
                    state["dtc_missing_counts"]["low_oil_pressure"],
                    1
                )

                data3 = make_telemetry(
                    [],
                    timestamp="2026-11-28T10:00:10Z"
                )
                result, state = evaluate_vehicle(data3, state)

                self.assertEqual(
                    state["dtc_missing_counts"]["low_oil_pressure"],
                    2
                )
                self.assertTrue(
                    history.save_vehicle_reading(
                        data3, result, state
                    )
                )

                data4 = make_telemetry(
                    [],
                    timestamp="2026-11-28T10:00:15Z"
                )
                result, state = evaluate_vehicle(data4, state)

                self.assertIn(
                    "low_oil_pressure",
                    result["resolved_alerts"]
                )
                self.assertTrue(
                    history.save_vehicle_reading(
                        data4, result, state
                    )
                )

        finally:
            history.DATA_DIR = original_data_dir
            history.DB_PATH = original_db_path


if __name__ == "__main__":
    unittest.main()
