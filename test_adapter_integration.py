import sys
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

import history
import intelligence_adapter


def make_telemetry(asset_id, minute, temperature=85.0, voltage=12.5):
    return {
        "asset_id": asset_id,
        "timestamp": f"2026-11-28T10:{minute:02d}:00+00:00",
        "engine": {
            "engine_temp_c": temperature,
            "oil_pressure_psi": 35.0
        },
        "electrical": {
            "battery_voltage": voltage
        },
        "cooling": {
            "coolant_level_pct": 90.0
        }
    }


def make_health_result(asset_id):
    return {
        "asset_id": asset_id,
        "health_score": 100,
        "status": "HEALTHY",
        "active_issues": {},
        "new_alerts": {},
        "resolved_alerts": {}
    }


class TestAdapterIntegration(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

        self.db_patch = patch.object(
            history, "DB_PATH", self.temp_path / "test.db"
        )
        self.data_patch = patch.object(
            history, "DATA_DIR", self.temp_path
        )

        self.db_patch.start()
        self.data_patch.start()

        history.initialize_database()

    def tearDown(self):
        self.data_patch.stop()
        self.db_patch.stop()
        self.temp_dir.cleanup()

    def persist_reading(self, data):
        return history.save_vehicle_reading(
            data, make_health_result(data["asset_id"])
        )

    def test_successful_persistence_and_mapping(self):
        data = make_telemetry("VEH-A", 0, 85.0, 12.6)
        self.assertTrue(self.persist_reading(data))

        result = intelligence_adapter.process_persisted_reading(
            data, make_health_result("VEH-A")
        )

        self.assertTrue(result["persisted"])
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(result["vehicle_id"], "VEH-A")

        mapping = result["sensor_mapping"]["mapped_sensors"]
        self.assertEqual(mapping["engine_temperature_c"], 85.0)
        self.assertEqual(mapping["battery_voltage_v"], 12.6)

        print("PASS: Persistence verification and sensor mapping")

    def test_historical_readings_and_trend_block(self):
        readings = [
            make_telemetry("VEH-A", 0, 85.0, 12.6),
            make_telemetry("VEH-A", 1, 87.0, 12.5),
            make_telemetry("VEH-A", 2, 89.0, 12.4)
        ]

        for data in readings:
            self.assertTrue(self.persist_reading(data))

        result = intelligence_adapter.process_persisted_reading(
            readings[-1], make_health_result("VEH-A")
        )

        analysis = result["historical_analysis"]

        self.assertEqual(analysis["historical_reading_count"], 3)
        self.assertIn("engine_rpm", analysis["missing_sensors"])
        self.assertFalse(analysis["trend_ready"])
        self.assertEqual(
            result["modules"]["trend_analysis"]["status"],
            "UNAVAILABLE"
        )

        print("PASS: Historical retrieval and safe trend blocking")

    def test_unpersisted_reading_rejected(self):
        data = make_telemetry("VEH-A", 0)

        result = intelligence_adapter.process_persisted_reading(
            data, make_health_result("VEH-A")
        )

        self.assertFalse(result["persisted"])
        self.assertEqual(result["status"], "FAILED")

        print("PASS: Unpersisted reading rejected")

    def test_vehicle_id_mismatch_rejected(self):
        data = make_telemetry("VEH-A", 0)

        with self.assertRaises(ValueError):
            intelligence_adapter.process_persisted_reading(
                data, make_health_result("VEH-B")
            )

        print("PASS: Vehicle ID mismatch rejected")

    def test_duplicate_persistence_rejected(self):
        data = make_telemetry("VEH-A", 0)

        self.assertTrue(self.persist_reading(data))
        self.assertFalse(self.persist_reading(data))

        print("PASS: Duplicate telemetry persistence rejected")

    def test_vehicle_history_isolation(self):
        readings = [
            make_telemetry("VEH-A", 0, 85.0, 12.6),
            make_telemetry("VEH-A", 1, 87.0, 12.5)
        ]

        vehicle_b = make_telemetry("VEH-B", 0, 95.0, 11.9)

        for data in readings:
            self.assertTrue(self.persist_reading(data))

        self.assertTrue(self.persist_reading(vehicle_b))

        result = intelligence_adapter.process_persisted_reading(
            readings[-1], make_health_result("VEH-A")
        )

        self.assertEqual(result["vehicle_id"], "VEH-A")
        self.assertEqual(
            result["historical_analysis"]["historical_reading_count"],
            2
        )

        print("PASS: Vehicle history isolation")

    def test_malformed_persisted_telemetry_rejected(self):
        data = make_telemetry("VEH-A", 0)
        self.assertTrue(self.persist_reading(data))

        reading_id = history.generate_reading_id(data)

        with history.get_connection() as connection:
            connection.execute(
                """
                UPDATE vehicle_readings
                SET telemetry_json = ?
                WHERE idempotency_key = ?
                """,
                ("not-valid-json", reading_id)
            )

        with self.assertRaises(ValueError):
            intelligence_adapter.process_persisted_reading(
                data, make_health_result("VEH-A")
            )

        print("PASS: Malformed persisted telemetry rejected")


if __name__ == "__main__":
    print("\n========== STAGE 6.23.4.2 ==========")
    print("ATHENA SQLITE ADAPTER INTEGRATION TESTS")
    print("Adapter version:", intelligence_adapter.ADAPTER_VERSION)

    unittest.main(verbosity=2)
