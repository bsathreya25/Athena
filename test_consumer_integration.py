import sys
import unittest
from pathlib import Path
from unittest.mock import patch

BACKEND = Path(__file__).resolve().parent / "backend"
sys.path.insert(0, str(BACKEND))

import consumer


class ConsumerIntegrationTests(unittest.TestCase):

    def setUp(self):
        consumer.vehicle_states = {}

        self.data = {
            "asset_id": "MOCK-001",
            "timestamp": "2026-11-29T00:00:00Z"
        }

        self.health_result = {
            "asset_id": "MOCK-001",
            "health_score": 95,
            "status": "HEALTHY",
            "active_issues": {},
            "new_alerts": {},
            "ongoing_alerts": {},
            "resolved_alerts": {},
            "data_quality_issues": []
        }

        self.current_state = {"mock_state": True}

    def test_01_successful_persistence_invokes_adapter(self):

        with patch.object(
            consumer,
            "evaluate_vehicle",
            return_value=(self.health_result, self.current_state)
        ), patch.object(
            consumer,
            "save_vehicle_reading",
            return_value=True
        ), patch.object(
            consumer,
            "process_persisted_reading",
            return_value={
                "status": "PARTIAL",
                "persisted": True,
                "sensor_mapping": {},
                "modules": {},
                "errors": []
            }
        ) as adapter:

            result = consumer.analyse_record(self.data)

            self.assertTrue(result)
            adapter.assert_called_once_with(
                self.data,
                self.health_result
            )
            self.assertEqual(
                consumer.vehicle_states["MOCK-001"],
                self.current_state
            )

        print("TEST 1 PASSED: Successful persistence invokes adapter")

    def test_02_duplicate_does_not_invoke_adapter(self):

        with patch.object(
            consumer,
            "evaluate_vehicle",
            return_value=(self.health_result, self.current_state)
        ), patch.object(
            consumer,
            "save_vehicle_reading",
            return_value=False
        ), patch.object(
            consumer,
            "process_persisted_reading"
        ) as adapter:

            result = consumer.analyse_record(self.data)

            self.assertTrue(result)
            adapter.assert_not_called()
            self.assertNotIn(
                "MOCK-001",
                consumer.vehicle_states
            )

        print("TEST 2 PASSED: Duplicate reading skips adapter")

    def test_03_database_failure_skips_adapter(self):

        with patch.object(
            consumer,
            "evaluate_vehicle",
            return_value=(self.health_result, self.current_state)
        ), patch.object(
            consumer,
            "save_vehicle_reading",
            side_effect=RuntimeError("Mock database failure")
        ), patch.object(
            consumer,
            "process_persisted_reading"
        ) as adapter:

            result = consumer.analyse_record(self.data)

            self.assertFalse(result)
            adapter.assert_not_called()
            self.assertNotIn(
                "MOCK-001",
                consumer.vehicle_states
            )

        print("TEST 3 PASSED: Database failure skips adapter and state update")

    def test_04_adapter_failure_does_not_interrupt_consumer(self):

        with patch.object(
            consumer,
            "evaluate_vehicle",
            return_value=(self.health_result, self.current_state)
        ), patch.object(
            consumer,
            "save_vehicle_reading",
            return_value=True
        ), patch.object(
            consumer,
            "process_persisted_reading",
            side_effect=RuntimeError("Mock adapter failure")
        ):

            result = consumer.analyse_record(self.data)

            self.assertTrue(result)
            self.assertEqual(
                consumer.vehicle_states["MOCK-001"],
                self.current_state
            )

        print("TEST 4 PASSED: Adapter failure does not interrupt consumer")


if __name__ == "__main__":
    unittest.main(verbosity=2)
