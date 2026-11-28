
from alert_manager import process_alerts


# ============================================================
# ATHENA ALERT LIFECYCLE TEST SUITE
# Tests in memory - does not modify project JSON files.
# ============================================================

passed = 0
failed = 0


def run_test(name, test_function):

    global passed, failed

    print("\n" + "-" * 60)
    print(f"TEST: {name}")
    print("-" * 60)

    try:

        test_function()

        passed += 1
        print("[PASS]")

    except AssertionError as error:

        failed += 1
        print(f"[FAIL] {error}")

    except Exception as error:

        failed += 1
        print(f"[ERROR] {error}")


def warning_analysis():

    return {
        "vehicle_id": "TEST-001",
        "analysis_timestamp": "2026-11-28T12:00:00+00:00",
        "alerts": [
            {
                "vehicle_id": "TEST-001",
                "sensor": "engine_temperature",
                "severity": "WARNING",
                "message": "Simulated temperature warning."
            }
        ]
    }


def empty_analysis():

    return {
        "vehicle_id": "TEST-001",
        "analysis_timestamp": "2026-11-28T12:01:00+00:00",
        "alerts": []
    }


# ============================================================
# TEST 1: FIRST ALERT CREATION
# ============================================================

def test_first_alert_creation():

    history = []

    alerts, history = process_alerts(
        warning_analysis(),
        history
    )

    assert len(alerts) == 1
    assert len(history) == 1

    assert alerts[0]["status"] == "OPEN"
    assert alerts[0]["lifecycle_state"] == "NEW"
    assert alerts[0]["occurrence_count"] == 1

    print("A new alert was created correctly.")


# ============================================================
# TEST 2: DUPLICATE PREVENTION
# ============================================================

def test_duplicate_prevention():

    history = []

    first_alerts, history = process_alerts(
        warning_analysis(),
        history
    )

    original_id = first_alerts[0]["alert_id"]

    second_alerts, history = process_alerts(
        warning_analysis(),
        history
    )

    assert len(second_alerts) == 1
    assert len(history) == 1

    assert second_alerts[0]["alert_id"] == original_id
    assert second_alerts[0]["occurrence_count"] == 2

    print("Repeated alert reused the existing ID.")
    print("No duplicate history record was created.")


# ============================================================
# TEST 3: SEVERITY ESCALATION
# ============================================================

def test_severity_escalation():

    history = []

    alerts, history = process_alerts(
        warning_analysis(),
        history
    )

    original_id = alerts[0]["alert_id"]

    critical_analysis = {
        "vehicle_id": "TEST-001",
        "analysis_timestamp": "2026-11-28T12:02:00+00:00",
        "alerts": [
            {
                "vehicle_id": "TEST-001",
                "sensor": "engine_temperature",
                "severity": "CRITICAL",
                "message": "Simulated critical condition."
            }
        ]
    }

    alerts, history = process_alerts(
        critical_analysis,
        history
    )

    assert len(history) == 1
    assert alerts[0]["alert_id"] == original_id
    assert alerts[0]["severity"] == "CRITICAL"

    assert alerts[0]["lifecycle_state"] == "UPDATED"

    print("Severity escalated without creating a duplicate.")


# ============================================================
# TEST 4: ALERT RESOLUTION
# ============================================================

def test_alert_resolution():

    history = []

    alerts, history = process_alerts(
        warning_analysis(),
        history
    )

    original_id = alerts[0]["alert_id"]

    alerts, history = process_alerts(
        empty_analysis(),
        history
    )

    assert len(alerts) == 0
    assert len(history) == 1

    assert history[0]["alert_id"] == original_id
    assert history[0]["status"] == "RESOLVED"
    assert history[0]["resolved_at"] is not None

    print("Alert resolved correctly.")
    print("Historical record was preserved.")


# ============================================================
# TEST 5: ALERT REACTIVATION
# ============================================================

def test_alert_reactivation():

    history = []

    alerts, history = process_alerts(
        warning_analysis(),
        history
    )

    original_id = alerts[0]["alert_id"]

    # Resolve the original alert
    alerts, history = process_alerts(
        empty_analysis(),
        history
    )

    # Simulate the condition returning
    alerts, history = process_alerts(
        warning_analysis(),
        history
    )

    assert len(alerts) == 1
    assert len(history) == 2

    assert alerts[0]["alert_id"] != original_id

    assert alerts[0]["lifecycle_state"] == "REACTIVATED"

    assert alerts[0]["status"] == "OPEN"

    print("Resolved condition returned.")
    print("New alert was created and marked REACTIVATED.")


# ============================================================
# TEST 6: DUPLICATE INPUT ALERTS
# ============================================================

def test_duplicate_input_alerts():

    history = []

    analysis = {
        "vehicle_id": "TEST-001",
        "analysis_timestamp": "2026-11-28T12:00:00+00:00",
        "alerts": [
            {
                "vehicle_id": "TEST-001",
                "sensor": "engine_temperature",
                "severity": "WARNING",
                "message": "Warning."
            },
            {
                "vehicle_id": "TEST-001",
                "sensor": "engine_temperature",
                "severity": "CRITICAL",
                "message": "Critical."
            }
        ]
    }

    alerts, history = process_alerts(
        analysis,
        history
    )

    assert len(alerts) == 1
    assert len(history) == 1

    assert alerts[0]["severity"] == "CRITICAL"

    print("Duplicate incoming alerts were consolidated.")
    print("Highest severity was retained.")


# ============================================================
# RUN TEST SUITE
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("       ATHENA ALERT LIFECYCLE TEST SUITE")
    print("=" * 60)

    run_test(
        "First Alert Creation",
        test_first_alert_creation
    )

    run_test(
        "Duplicate Prevention",
        test_duplicate_prevention
    )

    run_test(
        "Severity Escalation",
        test_severity_escalation
    )

    run_test(
        "Alert Resolution",
        test_alert_resolution
    )

    run_test(
        "Alert Reactivation",
        test_alert_reactivation
    )

    run_test(
        "Duplicate Input Consolidation",
        test_duplicate_input_alerts
    )

    print("\n" + "=" * 60)
    print("                 TEST SUMMARY")
    print("=" * 60)

    print(f"Passed : {passed}")
    print(f"Failed : {failed}")
    print(f"Total  : {passed + failed}")

    if failed == 0:

        print("\n[MISSION SUCCESS]")
        print("All alert lifecycle tests passed.")

    else:

        print("\n[TEST FAILURE]")
        print("Some alert lifecycle tests require attention.")

    print("=" * 60)

    import sys
    sys.exit(0 if failed == 0 else 1)
