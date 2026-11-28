import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

import intelligence_adapter


class TestAdapterFailureHandling(unittest.TestCase):

    def test_invalid_telemetry_type(self):
        with self.assertRaises(ValueError):
            intelligence_adapter.process_persisted_reading(
                None, {"asset_id": "VEH-A"}
            )

    def test_invalid_health_result_type(self):
        with self.assertRaises(ValueError):
            intelligence_adapter.process_persisted_reading(
                {"asset_id": "VEH-A"}, None
            )

    def test_empty_vehicle_id(self):
        with self.assertRaises(ValueError):
            intelligence_adapter.process_persisted_reading(
                {"asset_id": " "}, {"asset_id": " "}
            )

    def test_history_database_failure_propagates(self):
        data = {"asset_id": "VEH-A"}
        health = {"asset_id": "VEH-A", "status": "HEALTHY"}

        with patch.object(
            intelligence_adapter,
            "load_persisted_reading",
            return_value={
                "asset_id": "VEH-A",
                "timestamp": "2026-11-28T10:00:00+00:00",
                "telemetry": {},
                "idempotency_key": "test-key"
            }
        ):
            with patch.object(
                intelligence_adapter,
                "load_vehicle_history",
                side_effect=RuntimeError("Simulated database failure")
            ):
                with self.assertRaisesRegex(
                    RuntimeError, "Simulated database failure"
                ):
                    intelligence_adapter.process_persisted_reading(
                        data, health
                    )

    def test_missing_persisted_reading_returns_failure(self):
        data = {"asset_id": "VEH-A"}
        health = {"asset_id": "VEH-A", "status": "HEALTHY"}

        with patch.object(
            intelligence_adapter,
            "load_persisted_reading",
            return_value=None
        ):
            result = intelligence_adapter.process_persisted_reading(
                data, health
            )

        self.assertEqual(result["status"], "FAILED")
        self.assertFalse(result["persisted"])

    def test_invalid_sensor_values_are_not_mapped(self):
        telemetry = {
            "engine": {"engine_temp_c": float("nan")},
            "electrical": {"battery_voltage": True}
        }

        result = intelligence_adapter.map_verified_sensors(telemetry)

        self.assertEqual(result["mapped_sensors"], {})
        self.assertIn(
            "engine_temperature_c",
            result["unavailable_sensors"]
        )
        self.assertIn(
            "battery_voltage_v",
            result["unavailable_sensors"]
        )


if __name__ == "__main__":
    print("\n========== STAGE 6.23.4.3 ==========")
    print("ATHENA ADAPTER FAILURE-HANDLING TESTS")
    unittest.main(verbosity=2)
