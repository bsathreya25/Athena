
import contextlib
import io
import json
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

import alert_manager


VALID_ANALYSIS = {
    "vehicle_id": "VH-001",
    "analysis_timestamp": "2026-11-28T10:00:00+00:00",
    "overall_health": "WARNING",
    "alerts": [
        {
            "vehicle_id": "VH-001",
            "sensor": "engine_temperature",
            "severity": "WARNING",
            "message": "Temperature elevated."
        }
    ]
}


class TestAlertNormalization(unittest.TestCase):

    def test_valid_alert_is_normalized(self):
        result = alert_manager.normalize_alerts(VALID_ANALYSIS)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["severity"], "WARNING")

    def test_duplicate_alerts_keep_highest_severity(self):
        analysis = {
            **VALID_ANALYSIS,
            "alerts": [
                {
                    "sensor": "engine_temperature",
                    "severity": "WARNING"
                },
                {
                    "sensor": "engine_temperature",
                    "severity": "CRITICAL"
                }
            ]
        }

        result = alert_manager.normalize_alerts(analysis)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["severity"], "CRITICAL")

    def test_invalid_severity_is_rejected(self):
        analysis = {
            **VALID_ANALYSIS,
            "alerts": [{
                "sensor": "engine_temperature",
                "severity": "EXTREME"
            }]
        }

        with self.assertRaises(ValueError):
            alert_manager.normalize_alerts(analysis)

    def test_non_dictionary_alert_is_rejected(self):
        analysis = {
            **VALID_ANALYSIS,
            "alerts": ["invalid alert"]
        }

        with self.assertRaises(ValueError):
            alert_manager.normalize_alerts(analysis)

    def test_missing_sensor_name_is_rejected(self):
        analysis = {
            **VALID_ANALYSIS,
            "alerts": [{
                "severity": "WARNING"
            }]
        }

        with self.assertRaises(ValueError):
            alert_manager.normalize_alerts(analysis)

    def test_mismatched_vehicle_id_is_rejected(self):
        analysis = {
            **VALID_ANALYSIS,
            "alerts": [{
                "vehicle_id": "VH-999",
                "sensor": "engine_temperature",
                "severity": "WARNING"
            }]
        }

        with self.assertRaises(ValueError):
            alert_manager.normalize_alerts(analysis)


class TestAlertHistoryValidation(unittest.TestCase):

    def test_history_must_be_a_list(self):
        with tempfile.TemporaryDirectory() as folder:
            history_file = Path(folder) / "history.json"
            history_file.write_text(
                '{"invalid": "object"}',
                encoding="utf-8"
            )

            with patch.object(
                alert_manager,
                "HISTORY_FILE",
                history_file
            ):
                with self.assertRaises(ValueError):
                    alert_manager.load_history()

    def test_non_dictionary_history_record_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            history_file = Path(folder) / "history.json"
            history_file.write_text(
                json.dumps(["invalid record"]),
                encoding="utf-8"
            )

            with patch.object(
                alert_manager,
                "HISTORY_FILE",
                history_file
            ):
                with self.assertRaises(ValueError):
                    alert_manager.load_history()


class TestAlertErrorHandling(unittest.TestCase):

    def test_missing_analysis_returns_failure_exit_code(self):
        with tempfile.TemporaryDirectory() as folder:
            missing_file = Path(folder) / "missing_analysis.json"

            with patch.object(
                alert_manager,
                "ANALYSIS_FILE",
                missing_file
            ):
                captured_output = io.StringIO()

                with contextlib.redirect_stdout(captured_output):
                    result = alert_manager.main()

                self.assertEqual(result, 1)


if __name__ == "__main__":

    print("=" * 65)
    print("       ATHENA ALERT MANAGER FAILURE TEST SUITE")
    print("=" * 65)

    suite = unittest.defaultTestLoader.loadTestsFromModule(
        __import__(__name__)
    )

    result = unittest.TextTestRunner(
        verbosity=2
    ).run(suite)

    passed = (
        result.testsRun
        - len(result.failures)
        - len(result.errors)
    )

    print("\n" + "=" * 65)
    print("                 FAILURE TEST SUMMARY")
    print("=" * 65)

    print(f"Passed : {passed}")
    print(f"Failed : {len(result.failures)}")
    print(f"Errors : {len(result.errors)}")
    print(f"Total  : {result.testsRun}")

    if result.wasSuccessful():
        print("\n[MISSION SUCCESS]")
        print("All alert failure tests passed.")
    else:
        print("\n[DIAGNOSTIC RESULT]")
        print("Some reliability improvements are required.")

    print("=" * 65)

    raise SystemExit(0 if result.wasSuccessful() else 1)
