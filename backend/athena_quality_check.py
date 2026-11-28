
import json
import math
import os
import tempfile
from datetime import datetime, timezone


# ============================================================
# ATHENA QUALITY VERIFICATION SYSTEM
# Version: 2.0
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FILES = {
    "telemetry": "sample_telemetry.json",
    "history": "telemetry_history.json",
    "analysis": "athena_analysis.json",
    "alerts": "alert_management_report.json",
    "health": "health_score_report.json",
    "trends": "trend_analysis_report.json",
    "master": "athena_master_report.json",
    "risk": "athena_risk_report.json",
    "dashboard": "athena_dashboard_data.json",
}

OUTPUT_FILE = "athena_quality_report.json"

EXPECTED_SENSORS = {
    "engine_temperature": "engine_temperature_c",
    "engine_rpm": "engine_rpm",
    "battery_voltage": "battery_voltage_v",
}

EXPECTED_TREND_KEYS = {
    "engine_temperature_c",
    "battery_voltage_v",
    "engine_rpm",
}


# ============================================================
# GENERAL HELPERS
# ============================================================

class QualityChecker:

    def __init__(self):
        self.reports = {}
        self.checks = []
        self.vehicle_id = None

    def add_check(self, name, passed, message, warning=False):
        if passed:
            status = "PASS"
        elif warning:
            status = "WARN"
        else:
            status = "FAIL"

        self.checks.append({
            "name": name,
            "status": status,
            "message": str(message)
        })

        symbol = {
            "PASS": "[PASS]",
            "WARN": "[WARN]",
            "FAIL": "[FAIL]"
        }[status]

        print(f"{symbol} {name}: {message}")

    @staticmethod
    def is_number(value):
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )

    @staticmethod
    def parse_timestamp(value):
        if not isinstance(value, str) or not value.strip():
            return None

        try:
            normalized = value.replace("Z", "+00:00")
            parsed = datetime.fromisoformat(normalized)

            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)

            return parsed
        except (ValueError, TypeError):
            return None

    @staticmethod
    def classification_for_health(score):
        if score >= 85:
            return "HEALTHY"
        if score >= 65:
            return "CAUTION"
        return "POOR"

    @staticmethod
    def classification_for_risk(score):
        if score >= 75:
            return "CRITICAL"
        if score >= 50:
            return "HIGH"
        if score >= 30:
            return "MODERATE"
        return "LOW"

    def safe_load_json(self, key, filename):
        path = os.path.join(BASE_DIR, filename)

        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, dict):
                self.add_check(
                    f"{key} JSON root",
                    False,
                    "JSON root must be an object."
                )
                return None

            self.reports[key] = data

            self.add_check(
                f"{key} JSON loading",
                True,
                f"{filename} loaded successfully."
            )

            return data

        except FileNotFoundError:
            self.add_check(
                f"{key} JSON loading",
                False,
                f"File not found: {filename}"
            )

        except json.JSONDecodeError as error:
            self.add_check(
                f"{key} JSON loading",
                False,
                f"Invalid JSON: {error}"
            )

        except OSError as error:
            self.add_check(
                f"{key} JSON loading",
                False,
                f"File access error: {error}"
            )

        return None

    def require_object(self, parent, key, check_name):
        value = parent.get(key) if isinstance(parent, dict) else None

        valid = isinstance(value, dict)

        self.add_check(
            check_name,
            valid,
            "Required object is available."
            if valid else f"Expected an object at '{key}'."
        )

        return value if valid else None

    def require_vehicle_id(self, report, name):
        vehicle_id = report.get("vehicle_id")

        valid = (
            isinstance(vehicle_id, str)
            and bool(vehicle_id.strip())
        )

        self.add_check(
            f"{name} vehicle ID",
            valid,
            f"Vehicle ID: {vehicle_id}"
            if valid else "Missing or invalid vehicle ID."
        )

        return vehicle_id if valid else None

    def check_timestamp(self, value, name):
        parsed = self.parse_timestamp(value)

        self.add_check(
            name,
            parsed is not None,
            "Timestamp is valid."
            if parsed else f"Invalid timestamp: {value}"
        )

        return parsed

    def check_numeric_range(
        self,
        value,
        name,
        minimum=None,
        maximum=None
    ):
        valid = self.is_number(value)

        if valid and minimum is not None:
            valid = value >= minimum

        if valid and maximum is not None:
            valid = value <= maximum

        if not self.is_number(value):
            message = "Value must be a finite number."
        elif minimum is not None and value < minimum:
            message = f"Value must be at least {minimum}."
        elif maximum is not None and value > maximum:
            message = f"Value must not exceed {maximum}."
        else:
            message = f"Value {value} is within the accepted range."

        self.add_check(name, valid, message)

        return valid

    # ========================================================
    # LOAD ALL REPORTS
    # ========================================================

    def load_all_reports(self):
        print("\n" + "=" * 65)
        print("          ATHENA QUALITY VERIFICATION SYSTEM")
        print("=" * 65)

        for key, filename in FILES.items():
            self.safe_load_json(key, filename)

    # ========================================================
    # TELEMETRY VALIDATION
    # ========================================================

    def validate_telemetry(self):
        print("\n--- TELEMETRY VALIDATION ---")

        data = self.reports.get("telemetry")

        if not data:
            self.add_check(
                "Telemetry structure",
                False,
                "Telemetry report is unavailable."
            )
            return

        vehicle_id = self.require_vehicle_id(data, "Telemetry")

        if vehicle_id:
            self.vehicle_id = vehicle_id

        telemetry = self.require_object(
            data,
            "telemetry",
            "Telemetry sensor object"
        )

        if telemetry is None:
            return

        required = [
            "engine_temperature_c",
            "engine_rpm",
            "battery_voltage_v",
            "vehicle_speed_kmh",
        ]

        for sensor in required:
            if sensor not in telemetry:
                self.add_check(
                    f"Telemetry {sensor}",
                    False,
                    "Required sensor value is missing."
                )
                continue

            value = telemetry[sensor]

            minimum = -50 if sensor == "engine_temperature_c" else 0

            self.check_numeric_range(
                value,
                f"Telemetry {sensor}",
                minimum=minimum
            )

        self.check_timestamp(
            data.get("timestamp"),
            "Telemetry timestamp"
        )

    # ========================================================
    # HISTORICAL TELEMETRY VALIDATION
    # ========================================================

    def validate_history(self):
        print("\n--- TELEMETRY HISTORY VALIDATION ---")

        data = self.reports.get("history")

        if not data:
            self.add_check(
                "History structure",
                False,
                "History report is unavailable."
            )
            return

        readings = data.get("readings")

        if not isinstance(readings, list):
            self.add_check(
                "History readings",
                False,
                "Expected a readings list."
            )
            return

        self.add_check(
            "History minimum readings",
            len(readings) >= 2,
            f"Found {len(readings)} historical readings."
        )

        parsed_times = []

        for index, reading in enumerate(readings):
            label = f"History reading {index + 1}"

            if not isinstance(reading, dict):
                self.add_check(
                    f"{label} structure",
                    False,
                    "Reading must be a JSON object."
                )
                continue

            timestamp = self.parse_timestamp(
                reading.get("timestamp")
            )

            self.add_check(
                f"{label} timestamp",
                timestamp is not None,
                "Timestamp is valid."
                if timestamp else "Invalid or missing timestamp."
            )

            if timestamp:
                parsed_times.append(timestamp)

            for field in (
                "engine_temperature_c",
                "engine_rpm",
                "battery_voltage_v",
            ):
                value = reading.get(field)

                minimum = -50 if field == "engine_temperature_c" else 0

                self.check_numeric_range(
                    value,
                    f"{label} {field}",
                    minimum=minimum
                )

        chronological = (
            len(parsed_times) == len(readings)
            and len(parsed_times) >= 2
            and all(
                parsed_times[index] < parsed_times[index + 1]
                for index in range(len(parsed_times) - 1)
            )
        )

        self.add_check(
            "History chronological order",
            chronological,
            "All readings are in strictly increasing timestamp order."
            if chronological
            else "Readings are incomplete or not in chronological order."
        )

    # ========================================================
    # VEHICLE ID CONSISTENCY
    # ========================================================

    def validate_vehicle_ids(self):
        print("\n--- VEHICLE ID CONSISTENCY ---")

        if not self.vehicle_id:
            self.add_check(
                "Vehicle ID consistency",
                False,
                "Cannot compare IDs because telemetry ID is unavailable."
            )
            return

        for name, report in self.reports.items():
            if name == "telemetry":
                continue

            report_id = report.get("vehicle_id")

            self.add_check(
                f"{name} vehicle ID consistency",
                report_id == self.vehicle_id,
                f"Expected {self.vehicle_id}; received {report_id}."
            )

    # ========================================================
    # INTELLIGENCE ANALYSIS VALIDATION
    # ========================================================

    def validate_analysis(self):
        print("\n--- INTELLIGENCE ANALYSIS VALIDATION ---")

        data = self.reports.get("analysis")

        if not data:
            self.add_check(
                "Analysis structure",
                False,
                "Analysis report is unavailable."
            )
            return

        sensor_analysis = data.get("sensor_analysis")

        if not isinstance(sensor_analysis, dict):
            self.add_check(
                "Analysis sensor structure",
                False,
                "sensor_analysis must be an object."
            )
            return

        for sensor in EXPECTED_SENSORS:
            result = sensor_analysis.get(sensor)

            valid = (
                isinstance(result, dict)
                and isinstance(result.get("status"), str)
                and bool(result.get("status"))
            )

            self.add_check(
                f"Analysis {sensor}",
                valid,
                "Sensor status is available."
                if valid else "Missing or invalid sensor analysis."
            )

        alerts = data.get("alerts")

        self.add_check(
            "Analysis alerts structure",
            isinstance(alerts, list),
            f"Analysis contains {len(alerts)} alert(s)."
            if isinstance(alerts, list)
            else "Analysis alerts must be a list."
        )

    # ========================================================
    # ALERT REPORT VALIDATION
    # ========================================================

    def validate_alerts(self):
        print("\n--- ALERT REPORT VALIDATION ---")

        data = self.reports.get("alerts")

        if not data:
            self.add_check(
                "Alert report structure",
                False,
                "Alert report is unavailable."
            )
            return

        summary = data.get("summary")
        managed = data.get("managed_alerts")
        history = data.get("alert_history")

        if not isinstance(summary, dict):
            self.add_check(
                "Alert summary structure",
                False,
                "Alert summary must be an object."
            )
            return

        if not isinstance(managed, list):
            self.add_check(
                "Managed alerts structure",
                False,
                "managed_alerts must be a list."
            )
            return

        if not isinstance(history, list):
            self.add_check(
                "Alert history structure",
                False,
                "alert_history must be a list."
            )
            return

        count_fields = [
            "current_alert_count",
            "critical_alerts",
            "warning_alerts",
            "info_alerts",
            "open_alerts",
            "resolved_alerts",
            "total_alerts_in_history",
        ]

        counts_valid = True

        for field in count_fields:
            value = summary.get(field)

            valid = (
                isinstance(value, int)
                and not isinstance(value, bool)
                and value >= 0
            )

            self.add_check(
                f"Alert count {field}",
                valid,
                f"Value: {value}"
                if valid else "Missing or invalid non-negative integer."
            )

            counts_valid = counts_valid and valid

        if counts_valid:
            current_count = summary["current_alert_count"]

            self.add_check(
                "Managed alert count consistency",
                len(managed) == current_count,
                f"Summary reports {current_count}; list contains {len(managed)}."
            )

            severity_total = (
                summary["critical_alerts"]
                + summary["warning_alerts"]
                + summary["info_alerts"]
            )

            self.add_check(
                "Alert severity total consistency",
                severity_total == current_count,
                f"Severity total {severity_total}; current alerts {current_count}."
            )

            self.add_check(
                "Alert history count consistency",
                len(history) == summary["total_alerts_in_history"],
                f"Summary reports {summary['total_alerts_in_history']}; "
                f"history contains {len(history)}."
            )

    # ========================================================
    # HEALTH REPORT VALIDATION
    # ========================================================

    def validate_health(self):
        print("\n--- HEALTH REPORT VALIDATION ---")

        data = self.reports.get("health")

        if not data:
            self.add_check(
                "Health report structure",
                False,
                "Health report is unavailable."
            )
            return

        score = data.get("health_score")

        score_valid = self.check_numeric_range(
            score,
            "Health score range",
            minimum=0,
            maximum=100
        )

        classification = data.get("health_classification")

        if score_valid:
            expected = self.classification_for_health(score)

            self.add_check(
                "Health classification consistency",
                classification == expected,
                f"Expected {expected}; received {classification}."
            )

        scored = data.get("scored_sensors")
        unscored = data.get("unscored_sensors")

        if isinstance(scored, list):
            self.add_check(
                "Scored sensor count consistency",
                data.get("scored_sensor_count") == len(scored),
                f"Count: {data.get('scored_sensor_count')}; "
                f"list length: {len(scored)}."
            )
        else:
            self.add_check(
                "Scored sensor list",
                False,
                "scored_sensors must be a list."
            )

        if isinstance(unscored, list):
            self.add_check(
                "Unscored sensor count consistency",
                data.get("unscored_sensor_count") == len(unscored),
                f"Count: {data.get('unscored_sensor_count')}; "
                f"list length: {len(unscored)}."
            )
        else:
            self.add_check(
                "Unscored sensor list",
                False,
                "unscored_sensors must be a list."
            )

        statuses = data.get("sensor_statuses")

        self.add_check(
            "Health sensor statuses",
            isinstance(statuses, dict)
            and all(sensor in statuses for sensor in EXPECTED_SENSORS),
            "All expected sensor statuses are available."
            if isinstance(statuses, dict)
            and all(sensor in statuses for sensor in EXPECTED_SENSORS)
            else "One or more sensor statuses are missing."
        )

    # ========================================================
    # TREND REPORT VALIDATION
    # ========================================================

    def validate_trends(self):
        print("\n--- TREND REPORT VALIDATION ---")

        data = self.reports.get("trends")

        if not data:
            self.add_check(
                "Trend report structure",
                False,
                "Trend report is unavailable."
            )
            return

        results = data.get("trend_results")

        if not isinstance(results, dict):
            self.add_check(
                "Trend results structure",
                False,
                "trend_results must be an object."
            )
            return

        self.add_check(
            "Expected trend sensors",
            EXPECTED_TREND_KEYS.issubset(set(results.keys())),
            "All expected trend sensors are available."
        )

        detected_count = 0
        valid_trend_records = True

        for key in EXPECTED_TREND_KEYS:
            details = results.get(key)

            if not isinstance(details, dict):
                self.add_check(
                    f"Trend {key} structure",
                    False,
                    "Trend details are missing or invalid."
                )
                valid_trend_records = False
                continue

            trend_detected = details.get("trend_detected")

            if not isinstance(trend_detected, bool):
                self.add_check(
                    f"Trend {key} detection flag",
                    False,
                    "trend_detected must be true or false."
                )
                valid_trend_records = False
            elif trend_detected:
                detected_count += 1
                self.add_check(
                    f"Trend {key} detection flag",
                    True,
                    "Trend detection flag is valid."
                )
            else:
                self.add_check(
                    f"Trend {key} detection flag",
                    True,
                    "No trend detected for this sensor."
                )

            for field in (
                "first_reading",
                "last_reading",
                "net_change",
                "average_change_per_reading",
            ):
                if not self.is_number(details.get(field)):
                    self.add_check(
                        f"Trend {key} {field}",
                        False,
                        "Expected a finite numeric value."
                    )
                    valid_trend_records = False

            if not isinstance(details.get("direction"), str):
                self.add_check(
                    f"Trend {key} direction",
                    False,
                    "Direction must be a string."
                )
                valid_trend_records = False

        reported_count = data.get("trends_detected")

        self.add_check(
            "Trend count consistency",
            valid_trend_records and reported_count == detected_count,
            f"Report count: {reported_count}; calculated count: {detected_count}."
        )

        start = self.parse_timestamp(data.get("observation_start"))
        end = self.parse_timestamp(data.get("observation_end"))

        self.add_check(
            "Trend observation time range",
            start is not None and end is not None and start <= end,
            "Observation start and end timestamps are valid."
            if start is not None and end is not None and start <= end
            else "Invalid observation time range."
        )

        observation_count = data.get("observation_count")

        self.add_check(
            "Trend observation count",
            isinstance(observation_count, int)
            and not isinstance(observation_count, bool)
            and observation_count >= 2,
            f"Observation count: {observation_count}."
        )

    # ========================================================
    # MASTER REPORT VALIDATION
    # ========================================================

    def validate_master(self):
        print("\n--- MASTER REPORT VALIDATION ---")

        data = self.reports.get("master")

        if not data:
            self.add_check(
                "Master report structure",
                False,
                "Master report is unavailable."
            )
            return

        summary = data.get("summary")

        if not isinstance(summary, dict):
            self.add_check(
                "Master summary structure",
                False,
                "Master summary must be an object."
            )
            return

        required = [
            "overall_sensor_health",
            "health_score",
            "health_classification",
            "current_alert_count",
            "critical_alert_count",
            "warning_alert_count",
            "trends_detected",
        ]

        for field in required:
            self.add_check(
                f"Master summary {field}",
                field in summary,
                f"Value: {summary.get(field)}"
                if field in summary else "Required field is missing."
            )

        findings = data.get("key_findings")
        recommendations = data.get("recommendations")

        self.add_check(
            "Master key findings",
            isinstance(findings, list),
            "Key findings list is available."
            if isinstance(findings, list)
            else "key_findings must be a list."
        )

        self.add_check(
            "Master recommendations",
            isinstance(recommendations, list),
            "Recommendations list is available."
            if isinstance(recommendations, list)
            else "recommendations must be a list."
        )

    # ========================================================
    # RISK REPORT VALIDATION
    # ========================================================

    def validate_risk(self):
        print("\n--- PREDICTIVE RISK VALIDATION ---")

        data = self.reports.get("risk")

        if not data:
            self.add_check(
                "Risk report structure",
                False,
                "Risk report is unavailable."
            )
            return

        assessment = data.get("risk_assessment")

        if not isinstance(assessment, dict):
            self.add_check(
                "Risk assessment structure",
                False,
                "risk_assessment must be an object."
            )
            return

        score = assessment.get("risk_score")

        score_valid = self.check_numeric_range(
            score,
            "Risk score range",
            minimum=0,
            maximum=100
        )

        if score_valid:
            expected = self.classification_for_risk(score)

            self.add_check(
                "Risk level consistency",
                assessment.get("risk_level") == expected,
                f"Expected {expected}; received {assessment.get('risk_level')}."
            )

        self.add_check(
            "Risk prediction disclaimer",
            assessment.get("is_validated_prediction") is False,
            "Risk output correctly identifies itself as an illustrative estimate."
            if assessment.get("is_validated_prediction") is False
            else "Risk output must not claim to be a validated prediction."
        )

        breakdown = assessment.get("risk_breakdown")

        self.add_check(
            "Risk breakdown structure",
            isinstance(breakdown, dict),
            "Risk breakdown is available."
            if isinstance(breakdown, dict)
            else "risk_breakdown must be an object."
        )

        vehicle_summary = data.get("vehicle_summary")

        self.add_check(
            "Risk vehicle summary",
            isinstance(vehicle_summary, dict),
            "Risk vehicle summary is available."
            if isinstance(vehicle_summary, dict)
            else "vehicle_summary must be an object."
        )

        detected_trends = data.get("detected_trends")

        self.add_check(
            "Risk detected trends",
            isinstance(detected_trends, list),
            f"Found {len(detected_trends)} detected trend(s)."
            if isinstance(detected_trends, list)
            else "detected_trends must be a list."
        )

        data_quality = data.get("data_quality")

        self.add_check(
            "Risk data quality status",
            isinstance(data_quality, dict)
            and data_quality.get("status") == "VALIDATED",
            "Risk input data quality is marked VALIDATED."
            if isinstance(data_quality, dict)
            and data_quality.get("status") == "VALIDATED"
            else "Risk input data quality is not marked VALIDATED."
        )

    # ========================================================
    # DASHBOARD VALIDATION
    # ========================================================

    def validate_dashboard(self):
        print("\n--- DASHBOARD EXPORT VALIDATION ---")

        data = self.reports.get("dashboard")

        if not data:
            self.add_check(
                "Dashboard structure",
                False,
                "Dashboard export is unavailable."
            )
            return

        summary = data.get("summary")
        sensors = data.get("sensors")
        trends = data.get("trends")
        recommendations = data.get("recommendations")
        embedded = data.get("reports")

        if not isinstance(summary, dict):
            self.add_check(
                "Dashboard summary structure",
                False,
                "Dashboard summary must be an object."
            )
            return

        if not isinstance(sensors, dict):
            self.add_check(
                "Dashboard sensors structure",
                False,
                "Dashboard sensors must be an object."
            )
            return

        if not isinstance(trends, dict):
            self.add_check(
                "Dashboard trends structure",
                False,
                "Dashboard trends must be an object."
            )
            return

        self.add_check(
            "Dashboard recommendations",
            isinstance(recommendations, list),
            "Recommendations list is available."
            if isinstance(recommendations, list)
            else "Dashboard recommendations must be a list."
        )

        for field in (
            "system_status",
            "system_status_message",
            "health_classification",
            "risk_level",
        ):
            self.add_check(
                f"Dashboard summary {field}",
                isinstance(summary.get(field), str)
                and bool(summary.get(field)),
                f"Value: {summary.get(field)}."
                if isinstance(summary.get(field), str)
                and bool(summary.get(field))
                else "Missing or invalid summary value."
            )

        for field in (
            "health_score",
            "risk_score",
            "current_alerts",
            "critical_alerts",
            "warning_alerts",
            "trends_detected",
        ):
            value = summary.get(field)

            valid = (
                self.is_number(value)
                and value >= 0
            )

            if field in ("health_score", "risk_score"):
                valid = valid and value <= 100

            self.add_check(
                f"Dashboard summary {field}",
                valid,
                f"Value: {value}."
                if valid else "Missing or invalid numeric value."
            )

        for sensor in EXPECTED_SENSORS:
            details = sensors.get(sensor)

            valid = (
                isinstance(details, dict)
                and isinstance(details.get("status"), str)
                and isinstance(details.get("message"), str)
            )

            self.add_check(
                f"Dashboard sensor {sensor}",
                valid,
                "Sensor status and message are available."
                if valid else "Sensor information is incomplete."
            )

        self.add_check(
            "Dashboard trend keys",
            EXPECTED_TREND_KEYS.issubset(set(trends.keys())),
            "All expected dashboard trend records are available."
        )

        dashboard_detected = 0

        for key in EXPECTED_TREND_KEYS:
            details = trends.get(key)

            if not isinstance(details, dict):
                self.add_check(
                    f"Dashboard trend {key}",
                    False,
                    "Trend record is missing or invalid."
                )
                continue

            flag = details.get("trend_detected")

            valid = isinstance(flag, bool)

            self.add_check(
                f"Dashboard trend {key} detection",
                valid,
                f"Detection flag: {flag}."
                if valid else "trend_detected must be a boolean."
            )

            if valid and flag:
                dashboard_detected += 1

        self.add_check(
            "Dashboard trend count consistency",
            summary.get("trends_detected") == dashboard_detected,
            f"Summary reports {summary.get('trends_detected')}; "
            f"trend records contain {dashboard_detected} detected trends."
        )

        # Compare dashboard's embedded reports with standalone reports.
        if not isinstance(embedded, dict):
            self.add_check(
                "Dashboard embedded reports",
                False,
                "Dashboard reports must be an object."
            )
            return

        embedded_names = {
            "telemetry": "telemetry",
            "alerts": "alerts",
            "health": "health",
            "trends": "trends",
            "master": "master",
            "risk": "risk",
        }

        for embedded_name, standalone_name in embedded_names.items():
            embedded_report = embedded.get(embedded_name)
            standalone_report = self.reports.get(standalone_name)

            if not isinstance(embedded_report, dict):
                self.add_check(
                    f"Dashboard embedded {embedded_name}",
                    False,
                    "Embedded report is missing or invalid."
                )
                continue

            if not isinstance(standalone_report, dict):
                self.add_check(
                    f"Dashboard embedded {embedded_name} comparison",
                    False,
                    "Standalone report is unavailable for comparison."
                )
                continue

            self.add_check(
                f"Dashboard embedded {embedded_name} vehicle ID",
                embedded_report.get("vehicle_id")
                == standalone_report.get("vehicle_id"),
                "Embedded and standalone vehicle IDs match."
            )

        # Important cross-report comparisons.
        health = self.reports.get("health", {})
        risk = self.reports.get("risk", {})
        alerts = self.reports.get("alerts", {})
        trend_report = self.reports.get("trends", {})

        risk_assessment = risk.get("risk_assessment", {})
        alert_summary = alerts.get("summary", {})

        self.add_check(
            "Dashboard health score consistency",
            summary.get("health_score") == health.get("health_score"),
            "Dashboard and health report scores match."
        )

        self.add_check(
            "Dashboard risk score consistency",
            summary.get("risk_score") == risk_assessment.get("risk_score"),
            "Dashboard and risk report scores match."
        )

        self.add_check(
            "Dashboard alert count consistency",
            summary.get("current_alerts")
            == alert_summary.get("current_alert_count"),
            "Dashboard and alert report counts match."
        )

        self.add_check(
            "Dashboard trend count consistency",
            summary.get("trends_detected")
            == trend_report.get("trends_detected"),
            "Dashboard and trend report counts match."
        )

        for sensor in EXPECTED_SENSORS:
            dashboard_sensor = sensors.get(sensor)
            analysis = self.reports.get("analysis", {})
            analysis_sensors = analysis.get("sensor_analysis", {})
            analysis_sensor = analysis_sensors.get(sensor)

            if isinstance(dashboard_sensor, dict) and isinstance(analysis_sensor, dict):
                self.add_check(
                    f"Dashboard {sensor} status consistency",
                    dashboard_sensor.get("status")
                    == analysis_sensor.get("status"),
                    "Dashboard and analysis sensor statuses match."
                )

        for key in EXPECTED_TREND_KEYS:
            dashboard_trend = trends.get(key)
            source_trends = trend_report.get("trend_results", {})
            source_trend = source_trends.get(key)

            if isinstance(dashboard_trend, dict) and isinstance(source_trend, dict):
                self.add_check(
                    f"Dashboard {key} trend consistency",
                    dashboard_trend.get("trend_detected")
                    == source_trend.get("trend_detected"),
                    "Dashboard and trend report detection flags match."
                )

    # ========================================================
    # GLOBAL REPORT TIMESTAMPS
    # ========================================================

    def validate_report_timestamps(self):
        print("\n--- REPORT TIMESTAMP VALIDATION ---")

        timestamp_fields = {
            "analysis": "analysis_timestamp",
            "alerts": None,
            "health": "report_timestamp",
            "trends": "report_timestamp",
            "master": "report_timestamp",
            "risk": "generated_at",
        }

        for name, field in timestamp_fields.items():
            report = self.reports.get(name)

            if not isinstance(report, dict):
                continue

            if name == "alerts":
                summary = report.get("summary", {})
                value = summary.get("report_timestamp")
            else:
                value = report.get(field)

            parsed = self.parse_timestamp(value)

            self.add_check(
                f"{name} report timestamp",
                parsed is not None,
                "Report timestamp is valid."
                if parsed else "Missing or invalid report timestamp."
            )

    # ========================================================
    # SAVE QUALITY REPORT
    # ========================================================

    def save_quality_report(self):
        passed = sum(
            check["status"] == "PASS"
            for check in self.checks
        )

        warnings = sum(
            check["status"] == "WARN"
            for check in self.checks
        )

        failed = sum(
            check["status"] == "FAIL"
            for check in self.checks
        )

        total = len(self.checks)

        if failed:
            overall_status = "FAIL"
        elif warnings:
            overall_status = "WARNING"
        else:
            overall_status = "PASS"

        report = {
            "vehicle_id": self.vehicle_id,
            "report_timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "quality_summary": {
                "total_checks": total,
                "passed": passed,
                "warnings": warnings,
                "failed": failed,
                "status": overall_status,
            },
            "checks": self.checks,
        }

        destination = os.path.join(BASE_DIR, OUTPUT_FILE)
        temporary_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=BASE_DIR,
                suffix=".tmp",
                delete=False
            ) as temporary_file:

                temporary_path = temporary_file.name

                json.dump(
                    report,
                    temporary_file,
                    indent=4,
                    allow_nan=False
                )

                temporary_file.write("\n")
                temporary_file.flush()
                os.fsync(temporary_file.fileno())

            os.replace(temporary_path, destination)

            print("\nQuality report saved successfully:")
            print(destination)

        except (OSError, TypeError, ValueError) as error:
            print(f"\n[ERROR] Could not save quality report: {error}")

            if temporary_path and os.path.exists(temporary_path):
                try:
                    os.remove(temporary_path)
                except OSError:
                    pass

            return False

        print("\n" + "=" * 65)
        print("             QUALITY VERIFICATION SUMMARY")
        print("=" * 65)
        print(f"Total Checks : {total}")
        print(f"Passed       : {passed}")
        print(f"Warnings     : {warnings}")
        print(f"Failed       : {failed}")
        print(f"Status       : {overall_status}")
        print("=" * 65)

        if failed:
            print("[QUALITY CHECK FAILED]")
        elif warnings:
            print("[QUALITY CHECK COMPLETED WITH WARNINGS]")
        else:
            print("[QUALITY CHECK PASSED]")

        return failed == 0


# ============================================================
# MAIN EXECUTION
# ============================================================

def main():
    checker = QualityChecker()

    checker.load_all_reports()

    checker.validate_telemetry()
    checker.validate_history()
    checker.validate_vehicle_ids()
    checker.validate_analysis()
    checker.validate_alerts()
    checker.validate_health()
    checker.validate_trends()
    checker.validate_master()
    checker.validate_risk()
    checker.validate_dashboard()
    checker.validate_report_timestamps()

    success = checker.save_quality_report()

    if not success:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
