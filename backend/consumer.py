
import json
import os
from pathlib import Path

from confluent_kafka import Consumer, KafkaException

try:
    from .health_engine import evaluate_vehicle
    from .history import (
        initialize_database,
        save_vehicle_reading,
        load_active_states
    )
except ImportError:
    from health_engine import evaluate_vehicle
    from history import (
        initialize_database,
        save_vehicle_reading,
        load_active_states
    )


# ==================================================
# 1. CONFIGURATION
# ==================================================

TOPIC = "athena_telemetry"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

vehicle_states = {}


# ==================================================
# 2. LOAD ENVIRONMENT VARIABLES
# ==================================================

def load_environment():

    # Local development may use .env.
    # Hosted deployments receive variables from the platform.
    if not ENV_FILE.exists():
        return

    for raw_line in ENV_FILE.read_text().splitlines():

        line = raw_line.strip()

        if not line or line.startswith("#"):
            continue

        if line.startswith("export "):
            line = line[7:].strip()

        if "=" not in line:
            continue

        key, value = line.split("=", 1)

        key = key.strip()
        value = value.strip()

        if not key:
            continue

        if (
            len(value) >= 2
            and value[0] == value[-1]
            and value[0] in ("'", '"')
        ):
            value = value[1:-1]

        os.environ.setdefault(key, value)


# ==================================================
# 3. KAFKA CONFIGURATION
# ==================================================

def build_kafka_config():

    load_environment()

    required_variables = [
        "KAFKA_BOOTSTRAP_SERVERS",
        "KAFKA_USERNAME",
        "KAFKA_PASSWORD"
    ]

    missing = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing:
        raise RuntimeError(
            "Missing Kafka environment variables: "
            + ", ".join(missing)
            + ". Check your local .env file."
        )

    return {
        "bootstrap.servers": os.environ[
            "KAFKA_BOOTSTRAP_SERVERS"
        ],
        "security.protocol": "SASL_PLAINTEXT",
        "sasl.mechanisms": "SCRAM-SHA-512",
        "sasl.username": os.environ["KAFKA_USERNAME"],
        "sasl.password": os.environ["KAFKA_PASSWORD"],
        "group.id": "athena_backend_consumer",
        "auto.offset.reset": "latest",
        "enable.auto.commit": False,
        "enable.auto.offset.store": False
    }


# ==================================================
# 4. PROCESS TELEMETRY
# ==================================================

def analyse_record(data):

    vehicle_id = data.get("asset_id", "UNKNOWN")
    previous_state = vehicle_states.get(vehicle_id)

    result, current_state = evaluate_vehicle(
        data,
        previous_state
    )

    try:
        saved = save_vehicle_reading(
            data,
            result,
            current_state
        )

    except Exception as error:
        print(f"DATABASE SAVE FAILED: {error}")
        print("Vehicle state NOT advanced.")
        return False

    if not saved:
        print(
            "REPLAY IGNORED: Already persisted telemetry "
            f"for {vehicle_id}."
        )
        return True

    vehicle_states[vehicle_id] = current_state

    print("\n" + "=" * 60)
    print(f"VEHICLE ID     : {result['asset_id']}")
    print(f"HEALTH SCORE   : {result['health_score']}")
    print(f"HEALTH STATUS  : {result['status']}")
    print(f"ACTIVE ISSUES  : {len(result['active_issues'])}")

    for issue in result.get("data_quality_issues", []):
        print(f"[DATA QUALITY] {issue}")

    for issue in result["new_alerts"].values():
        print(
            f"[NEW {issue['severity']}] "
            f"{issue['message']}"
        )

    for issue in result["ongoing_alerts"].values():
        print(
            f"[ONGOING {issue['severity']}] "
            f"{issue['message']}"
        )

    for issue in result["resolved_alerts"].values():
        print(f"[RESOLVED] {issue['message']}")

    if result["status"] == "HEALTHY":
        print("No active anomalies detected.")

    print("=" * 60)

    return True


# ==================================================
# 5. KAFKA OFFSET COMMIT
# ==================================================

def commit_message(consumer, message):

    try:
        committed_partitions = consumer.commit(
            message=message,
            asynchronous=False
        )

    except Exception as error:
        print(f"KAFKA OFFSET COMMIT ERROR: {error}")
        return False

    if committed_partitions is None:
        print(
            "KAFKA OFFSET COMMIT FAILED: "
            "No result returned."
        )
        return False

    for partition in committed_partitions:

        if partition.error is not None:
            print(
                f"KAFKA OFFSET COMMIT FAILED: "
                f"{partition.topic}[{partition.partition}]: "
                f"{partition.error}"
            )
            return False

    return True


# ==================================================
# 6. KAFKA CONSUMER
# ==================================================

def main():

    global vehicle_states

    config = build_kafka_config()

    initialize_database()
    vehicle_states = load_active_states()

    consumer = Consumer(config)
    consumer.subscribe([TOPIC])

    print("\nATHENA VEHICLE HEALTH ENGINE STARTED")
    print(f"Listening to Kafka topic: {TOPIC}")
    print(f"Restored vehicle states: {len(vehicle_states)}")
    print("Waiting for vehicle telemetry...\n")

    try:

        while True:

            message = consumer.poll(1.0)

            if message is None:
                continue

            if message.error():
                print(f"Kafka error: {message.error()}")
                continue

            # --------------------------------------
            # DECODE AND VALIDATE MESSAGE
            # --------------------------------------

            try:
                raw_data = message.value().decode("utf-8")
                vehicle_data = json.loads(raw_data)

            except (UnicodeDecodeError, json.JSONDecodeError) as error:

                print(f"Message decoding error: {error}")
                print("Discarding malformed message.")

                if not commit_message(consumer, message):
                    print(
                        "CONSUMER STOPPED: "
                        "Could not commit discarded message."
                    )
                    break

                continue

            if not isinstance(vehicle_data, dict):

                print(
                    "Skipping invalid telemetry: "
                    "expected JSON object."
                )

                if not commit_message(consumer, message):
                    print(
                        "CONSUMER STOPPED: "
                        "Could not commit discarded message."
                    )
                    break

                continue

            # --------------------------------------
            # PROCESS TELEMETRY
            # --------------------------------------

            try:
                success = analyse_record(vehicle_data)

            except Exception as error:

                print(
                    f"VEHICLE PROCESSING FAILED: {error}"
                )
                print(
                    "CONSUMER STOPPED: "
                    "Message was not committed."
                )
                break

            if not success:

                print(
                    "CONSUMER STOPPED: "
                    "Telemetry was not persisted."
                )
                break

            # --------------------------------------
            # COMMIT KAFKA OFFSET
            # --------------------------------------

            if not commit_message(consumer, message):

                print(
                    "CONSUMER STOPPED: "
                    "Database save succeeded, but Kafka "
                    "offset commit was not confirmed."
                )
                print(
                    "A replay may occur after restart. "
                    "Database idempotency protects persisted data."
                )
                break

    except KeyboardInterrupt:

        print("\nStopping Athena consumer...")

    except KafkaException as error:

        print(f"Kafka connection/consumer error: {error}")

    except Exception as error:

        print(f"UNEXPECTED CONSUMER FAILURE: {error}")

    finally:

        consumer.close()
        print("Kafka consumer closed.")


# ==================================================
# 7. ENTRY POINT
# ==================================================

if __name__ == "__main__":
    main()
