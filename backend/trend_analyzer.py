
import json
from pathlib import Path
from datetime import datetime, timezone


# ==========================================
# ATHENA TREND ANALYSIS ENGINE
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "telemetry_history.json"
OUTPUT_FILE = BASE_DIR / "trend_analysis_report.json"


# Demonstration trend sensitivity rules.
# These are illustrative and are not vehicle diagnostic specifications.

TREND_RULES = {

    "engine_temperature_c": {
        "sensor": "engine_temperature",
        "unit": "°C",
        "minimum_change": 2.5,
        "direction": "RISING",
        "recommendation": (
            "Review the temperature trend and operating conditions."
        )
    },

    "battery_voltage_v": {
        "sensor": "battery_voltage",
        "unit": "V",
        "minimum_change": 0.25,
        "direction": "FALLING",
        "recommendation": (
            "Review the voltage trend and consider further inspection."
        )
    },

    "engine_rpm": {
        "sensor": "engine_rpm",
        "unit": "RPM",
        "minimum_change": 300,
        "direction": "ANY",
        "recommendation": (
            "Review RPM changes in the context of operating conditions."
        )
    }
}


def load_history():

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            "telemetry_history.json not found."
        )

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    if not isinstance(data, dict):

        raise ValueError(
            "Telemetry history must be a JSON object."
        )

    readings = data.get("readings")

    if not isinstance(readings, list):

        raise ValueError(
            "The readings field must contain a list."
        )

    if len(readings) < 3:

        raise ValueError(
            "Trend analysis requires at least 3 readings."
        )

    return data


def validate_readings(readings):

    required_sensors = list(TREND_RULES.keys())

    validated = []

    previous_timestamp = None

    for index, reading in enumerate(readings):

        if not isinstance(reading, dict):

            raise ValueError(
                f"Reading {index + 1} must be an object."
            )

        timestamp = reading.get("timestamp")

        if not timestamp:

            raise ValueError(
                f"Reading {index + 1} is missing timestamp."
            )

        try:

            parsed_timestamp = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            )

        except (ValueError, AttributeError):

            raise ValueError(
                f"Invalid timestamp in reading {index + 1}."
            )

        if parsed_timestamp.tzinfo is None:

            raise ValueError(
                "Timestamps must include timezone information."
            )

        if (
            previous_timestamp is not None
            and parsed_timestamp <= previous_timestamp
        ):

            raise ValueError(
                "Readings must be in chronological order "
                "with unique timestamps."
            )

        previous_timestamp = parsed_timestamp

        clean_reading = {
            "timestamp": timestamp
        }

        for sensor in required_sensors:

            value = reading.get(sensor)

            if isinstance(value, bool) or not isinstance(
                value, (int, float)
            ):

                raise ValueError(
                    f"Invalid value for {sensor} "
                    f"in reading {index + 1}."
                )

            if value != value or abs(value) == float("inf"):

                raise ValueError(
                    f"Non-finite value for {sensor} "
                    f"in reading {index + 1}."
                )

            clean_reading[sensor] = float(value)

        validated.append(clean_reading)

    return validated


def detect_direction(values):

    increases = all(
        values[i] >= values[i - 1]
        for i in range(1, len(values))
    )

    decreases = all(
        values[i] <= values[i - 1]
        for i in range(1, len(values))
    )

    if increases and not decreases:

        return "RISING"

    elif decreases and not increases:

        return "FALLING"

    elif increases and decreases:

        return "STABLE"

    else:

        return "FLUCTUATING"


def analyze_sensor(sensor_key, readings):

    rules = TREND_RULES[sensor_key]

    values = [
        reading[sensor_key]
        for reading in readings
    ]

    first_value = values[0]
    last_value = values[-1]

    change = last_value - first_value

    direction = detect_direction(values)

    average_change = change / (len(values) - 1)

    trend_detected = False

    expected_direction = rules["direction"]

    if expected_direction == "RISING":

        trend_detected = (
            direction == "RISING"
            and change >= rules["minimum_change"]
        )

    elif expected_direction == "FALLING":

        trend_detected = (
            direction == "FALLING"
            and abs(change) >= rules["minimum_change"]
        )

    elif expected_direction == "ANY":

        trend_detected = (
            direction in ["RISING", "FALLING"]
            and abs(change) >= rules["minimum_change"]
        )

    if trend_detected:

        status = "TREND_DETECTED"

        message = (
            f"A consistent {direction.lower()} trend "
            f"was detected."
        )

        recommendation = rules["recommendation"]

    elif direction == "FLUCTUATING":

        status = "FLUCTUATING"

        message = (
            "Readings changed in different directions "
            "during the observation period."
        )

        recommendation = (
            "Continue monitoring the readings."
        )

    else:

        status = "STABLE"

        message = (
            "No significant consistent trend "
            "was detected."
        )

        recommendation = (
            "Continue routine monitoring."
        )

    return {

        "sensor": rules["sensor"],

        "unit": rules["unit"],

        "first_reading": first_value,

        "last_reading": last_value,

        "net_change": round(change, 3),

        "average_change_per_reading": round(
            average_change,
            3
        ),

        "direction": direction,

        "status": status,

        "trend_detected": trend_detected,

        "message": message,

        "recommendation": recommendation
    }


def generate_report(data, readings):

    results = {}

    for sensor_key in TREND_RULES:

        results[sensor_key] = analyze_sensor(
            sensor_key,
            readings
        )

    detected_count = sum(
        1 for result in results.values()
        if result["trend_detected"]
    )

    report = {

        "vehicle_id": data.get(
            "vehicle_id",
            "UNKNOWN"
        ),

        "report_timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "observation_count": len(readings),

        "observation_start": readings[0]["timestamp"],

        "observation_end": readings[-1]["timestamp"],

        "trends_detected": detected_count,

        "trend_results": results,

        "overall_trend_status": (
            "TREND_DETECTED"
            if detected_count > 0
            else "NO_SIGNIFICANT_TRENDS"
        ),

        "source": "ATHENA_TREND_ANALYSIS_ENGINE",

        "data_type": data.get(
            "source",
            "UNKNOWN"
        )
    }

    return report


def display_report(report):

    print("\n--- TREND ANALYSIS SUMMARY ---")

    print(
        f"\nVehicle ID          : "
        f"{report['vehicle_id']}"
    )

    print(
        f"Readings Analysed  : "
        f"{report['observation_count']}"
    )

    print(
        f"Trends Detected    : "
        f"{report['trends_detected']}"
    )

    print(
        f"Overall Status     : "
        f"{report['overall_trend_status']}"
    )

    print("\n--- SENSOR TREND RESULTS ---")

    for sensor_key, result in report[
        "trend_results"
    ].items():

        print("\n--------------------------------------")

        print(
            f"Sensor: {result['sensor']}"
        )

        print(
            f"Direction: {result['direction']}"
        )

        print(
            f"Change: {result['net_change']} "
            f"{result['unit']}"
        )

        print(
            f"Average Change: "
            f"{result['average_change_per_reading']} "
            f"{result['unit']}/reading"
        )

        print(
            f"Status: {result['status']}"
        )

        print(
            f"Message: {result['message']}"
        )

        print(
            f"Recommendation: "
            f"{result['recommendation']}"
        )


def main():

    print("=" * 50)

    print(
        "       ATHENA TREND ANALYSIS ENGINE"
    )

    print("=" * 50)

    try:

        # Step 1: Load historical telemetry
        data = load_history()

        # Step 2: Validate readings
        readings = validate_readings(
            data["readings"]
        )

        # Step 3: Analyse trends
        report = generate_report(
            data,
            readings
        )

        # Step 4: Display results
        display_report(report)

        # Step 5: Save report
        with open(
            OUTPUT_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4
            )

        print("\n" + "=" * 50)

        print(
            "TREND ANALYSIS COMPLETED SUCCESSFULLY"
        )

        print("=" * 50)

        print(
            f"\nReport saved to: "
            f"{OUTPUT_FILE.name}"
        )

    except FileNotFoundError as error:

        print(f"\nERROR: {error}")

    except json.JSONDecodeError:

        print(
            "\nERROR: Telemetry history contains "
            "invalid JSON."
        )

    except ValueError as error:

        print(f"\nERROR: {error}")

    except OSError as error:

        print(f"\nFILE ERROR: {error}")


if __name__ == "__main__":

    main()
