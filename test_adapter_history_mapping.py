import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

import intelligence_adapter


def make_reading(timestamp, temperature=85.0, voltage=12.5):
    return {
        "reading_id": "TEST-" + timestamp,
        "asset_id": "TEST-VEHICLE-001",
        "timestamp": timestamp,
        "health_score": 100,
        "status": "HEALTHY",
        "telemetry": {
            "engine": {
                "engine_temp_c": temperature
            },
            "electrical": {
                "battery_voltage": voltage
            }
        }
    }


class TestHistoricalMapper(unittest.TestCase):

    def setUp(self):
        self.readings = [
            make_reading("2026-11-28T10:00:00+00:00", 85.0, 12.6),
            make_reading("2026-11-28T10:01:00+00:00", 87.0, 12.5),
            make_reading("2026-11-28T10:02:00+00:00", 89.0, 12.4)
        ]

    def test_temperature_mapping(self):
        result = intelligence_adapter.map_historical_readings(
            self.readings
        )
        self.assertEqual(
            result["mapped_readings"][0]["engine_temperature_c"],
            85.0
        )

    def test_battery_mapping(self):
        result = intelligence_adapter.map_historical_readings(
            self.readings
        )
        self.assertEqual(
            result["mapped_readings"][0]["battery_voltage_v"],
            12.6
        )

    def test_rpm_is_not_fabricated(self):
        result = intelligence_adapter.map_historical_readings(
            self.readings
        )

        for reading in result["mapped_readings"]:
            self.assertNotIn("engine_rpm", reading)

        self.assertIn("engine_rpm", result["missing_sensors"])

    def test_missing_rpm_blocks_trend_readiness(self):
        result = intelligence_adapter.map_historical_readings(
            self.readings
        )

        self.assertEqual(result["historical_reading_count"], 3)
        self.assertEqual(result["complete_reading_count"], 0)
        self.assertFalse(result["trend_ready"])

    def test_duplicate_timestamps_detected(self):
        duplicate_readings = [
            self.readings[0],
            self.readings[1],
            make_reading("2026-11-28T10:01:00+00:00", 90.0, 12.3)
        ]

        result = intelligence_adapter.map_historical_readings(
            duplicate_readings
        )

        self.assertEqual(result["duplicate_timestamp_count"], 1)
        self.assertFalse(result["trend_ready"])

    def test_invalid_timestamp_is_skipped(self):
        readings = [
            self.readings[0],
            make_reading("not-a-valid-timestamp"),
            self.readings[2]
        ]

        result = intelligence_adapter.map_historical_readings(readings)

        self.assertEqual(result["historical_reading_count"], 2)

    def test_timezone_naive_timestamp_is_skipped(self):
        readings = [
            self.readings[0],
            make_reading("2026-11-28T10:01:00"),
            self.readings[2]
        ]

        result = intelligence_adapter.map_historical_readings(readings)

        self.assertEqual(result["historical_reading_count"], 2)

    def test_out_of_order_readings_are_rejected(self):
        readings = [
            self.readings[1],
            self.readings[0],
            self.readings[2]
        ]

        with self.assertRaises(ValueError):
            intelligence_adapter.map_historical_readings(readings)


if __name__ == "__main__":
    print("ATHENA ADAPTER VERSION:", intelligence_adapter.ADAPTER_VERSION)
    print("STAGE 6.23.4.1: HISTORICAL MAPPER TESTS")

    unittest.main(verbosity=2)
