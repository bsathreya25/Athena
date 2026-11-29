
from types import SimpleNamespace
from unittest.mock import Mock

import backend.consumer as consumer_module

from backend.consumer import commit_message


# ==================================================
# TEST HELPERS
# ==================================================

def prepare_main(monkeypatch, messages):

    consumer = Mock()
    consumer.poll.side_effect = messages

    monkeypatch.setattr(
        consumer_module,
        "build_kafka_config",
        lambda: {}
    )
    monkeypatch.setattr(
        consumer_module,
        "initialize_database",
        lambda: None
    )
    monkeypatch.setattr(
        consumer_module,
        "load_active_states",
        lambda: {}
    )
    monkeypatch.setattr(
        consumer_module,
        "Consumer",
        lambda config: consumer
    )

    return consumer


def make_message(payload):

    message = Mock()
    message.error.return_value = False
    message.value.return_value = payload

    return message


# ==================================================
# KAFKA COMMIT TESTS
# ==================================================

def test_successful_kafka_commit():

    consumer = Mock()
    message = Mock()

    consumer.commit.return_value = [
        SimpleNamespace(
            topic="athena_telemetry",
            partition=0,
            error=None
        )
    ]

    result = commit_message(consumer, message)

    assert result is True

    consumer.commit.assert_called_once_with(
        message=message,
        asynchronous=False
    )


def test_partition_commit_failure():

    consumer = Mock()
    message = Mock()

    consumer.commit.return_value = [
        SimpleNamespace(
            topic="athena_telemetry",
            partition=0,
            error="Simulated commit failure"
        )
    ]

    result = commit_message(consumer, message)

    assert result is False


def test_missing_commit_result():

    consumer = Mock()
    message = Mock()

    consumer.commit.return_value = None

    result = commit_message(consumer, message)

    assert result is False


# ==================================================
# DATABASE AND REPLAY TEST
# ==================================================

def test_commit_failure_and_replay_do_not_duplicate_database_record(
    tmp_path, monkeypatch
):

    import sqlite3

    import backend.history as history

    monkeypatch.setattr(history, "DATA_DIR", tmp_path)
    monkeypatch.setattr(history, "DB_PATH", tmp_path / "athena.db")
    monkeypatch.setattr(consumer_module, "vehicle_states", {})

    history.initialize_database()

    telemetry = {
        "asset_id": "RECOVERY_TEST_TRUCK",
        "timestamp": "2026-11-29T00:00:00Z",
        "engine": {
            "engine_temp_c": 85,
            "oil_pressure_psi": 5
        },
        "electrical": {"battery_voltage": 12.5},
        "cooling": {"coolant_level_pct": 80},
        "diagnostic_trouble_codes": []
    }

    first_result = consumer_module.analyse_record(telemetry)

    assert first_result is True

    consumer = Mock()
    message = Mock()

    consumer.commit.return_value = [
        SimpleNamespace(
            topic="athena_telemetry",
            partition=0,
            error="Simulated commit failure"
        )
    ]

    commit_result = consumer_module.commit_message(
        consumer, message
    )

    assert commit_result is False

    replay_result = consumer_module.analyse_record(telemetry)

    assert replay_result is True

    con = sqlite3.connect(history.DB_PATH)

    reading_count = con.execute(
        "SELECT COUNT(*) FROM vehicle_readings "
        "WHERE asset_id = ?",
        ("RECOVERY_TEST_TRUCK",)
    ).fetchone()[0]

    alert_count = con.execute(
        "SELECT COUNT(*) FROM alert_history "
        "WHERE asset_id = ?",
        ("RECOVERY_TEST_TRUCK",)
    ).fetchone()[0]

    con.close()

    assert reading_count == 1
    assert alert_count == 1


# ==================================================
# CONSUMER FAILURE-HANDLING TESTS
# ==================================================

def test_database_failure_stops_consumer(monkeypatch):

    message = make_message(b'{"asset_id": "TRUCK_001"}')

    consumer = prepare_main(monkeypatch, [message])

    monkeypatch.setattr(
        consumer_module,
        "analyse_record",
        lambda data: False
    )

    consumer_module.main()

    assert consumer.poll.call_count == 1
    consumer.commit.assert_not_called()
    consumer.close.assert_called_once()


def test_unexpected_processing_exception_stops_consumer(
    monkeypatch
):

    message = make_message(b'{"asset_id": "TRUCK_001"}')

    consumer = prepare_main(monkeypatch, [message])

    def raise_processing_error(data):
        raise RuntimeError("Simulated processing failure")

    monkeypatch.setattr(
        consumer_module,
        "analyse_record",
        raise_processing_error
    )

    consumer_module.main()

    assert consumer.poll.call_count == 1
    consumer.commit.assert_not_called()
    consumer.close.assert_called_once()


def test_commit_failure_stops_consumer(monkeypatch):

    message = make_message(b'{"asset_id": "TRUCK_001"}')

    consumer = prepare_main(monkeypatch, [message])

    consumer.commit.return_value = [
        SimpleNamespace(
            topic="athena_telemetry",
            partition=0,
            error="Simulated commit failure"
        )
    ]

    monkeypatch.setattr(
        consumer_module,
        "analyse_record",
        lambda data: True
    )

    consumer_module.main()

    assert consumer.poll.call_count == 1
    consumer.commit.assert_called_once()
    consumer.close.assert_called_once()


def test_malformed_message_continues_only_after_successful_commit(
    monkeypatch
):

    malformed_message = make_message(b"{invalid json")

    next_message = make_message(
        b'{"asset_id": "TRUCK_002"}'
    )

    consumer = prepare_main(
        monkeypatch,
        [malformed_message, next_message]
    )

    consumer.commit.return_value = [
        SimpleNamespace(
            topic="athena_telemetry",
            partition=0,
            error=None
        )
    ]

    monkeypatch.setattr(
        consumer_module,
        "analyse_record",
        lambda data: False
    )

    consumer_module.main()

    assert consumer.poll.call_count == 2
    consumer.commit.assert_called_once()
    consumer.close.assert_called_once()
