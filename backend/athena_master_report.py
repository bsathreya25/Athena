
import json
from pathlib import Path
from datetime import datetime, timezone


# ==========================================
# ATHENA UNIFIED INTELLIGENCE REPORT
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

FILES = {
    "intelligence": BASE_DIR / "athena_analysis.json",
    "alerts": BASE_DIR / "alert_management_report.json",
    "health": BASE_DIR / "health_score_report.json",
    "trends": BASE_DIR / "trend_analysis_report.json"
}

OUTPUT_FILE = BASE_DIR / "athena_master_report.json"


def load_json_file(path):

    if not path.exists():

        raise FileNotFoundError(
            f"Required report missing: {path.name}"
        )

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def load_all_reports():

    reports = {}

    for name, path in FILES.items():

        reports[name] = load_json_file(path)

    return reports


def determine_system_status(reports):

    intelligence = reports["intelligence"]

    health = reports["health"]

    trends = reports["trends"]

    overall_health = intelligence.get(
        "overall_health",
        "UNKNOWN"
    ).upper()

    health_classification = health.get(
        "health_classification",
        "UNKNOWN"
    ).upper()

    trend_status = trends.get(
        "overall_trend_status",
        "UNKNOWN"
    ).upper()

    # Highest severity
    if (
        overall_health == "CRITICAL"
        or health_classification == "POOR"
    ):

        return "CRITICAL"

    # Warning-level conditions
    if (
        overall_health == "WARNING"
        or health_classification == "CAUTION"
        or trend_status == "TREND_DETECTED"
    ):

        return "ATTENTION"

    return "NORMAL"


def generate_findings(reports):

    findings = []

    # Intelligence findings
    intelligence = reports["intelligence"]

    overall_health = intelligence.get(
        "overall_health",
        "UNKNOWN"
    )

    findings.append(
        f"Vehicle health from sensor analysis: "
        f"{overall_health}"
    )

    # Health score finding
    health = reports["health"]

    score = health.get(
        "health_score",
        "N/A"
    )

    classification = health.get(
        "health_classification",
        "UNKNOWN"
    )

    findings.append(
        f"Vehicle health score: {score}/100 "
        f"({classification})"
    )

    # Alert findings
    alerts_report = reports["alerts"]

    managed_alerts = alerts_report.get(
        "managed_alerts",
        []
    )

    findings.append(
        f"Current managed alerts: "
        f"{len(managed_alerts)}"
    )

    for alert in managed_alerts:

        findings.append(
            f"{alert.get('severity', 'UNKNOWN')} alert "
            f"on {alert.get('sensor', 'unknown sensor')}: "
            f"{alert.get('message', '')}"
        )

    # Trend findings
    trends = reports["trends"]

    trend_results = trends.get(
        "trend_results",
        {}
    )

    detected_trends = []

    for sensor_key, result in trend_results.items():

        if result.get("trend_detected"):

            detected_trends.append(result)

    findings.append(
        f"Trends detected: {len(detected_trends)}"
    )

    for trend in detected_trends:

        findings.append(
            f"{trend.get('sensor', 'unknown sensor')} "
            f"{trend.get('direction', 'UNKNOWN').lower()} trend: "
            f"{trend.get('net_change')} "
            f"{trend.get('unit', '')}"
        )

    return findings


def generate_recommendations(reports):

    recommendations = []

    # Alert recommendations
    alerts_report = reports["alerts"]

    managed_alerts = alerts_report.get(
        "managed_alerts",
        []
    )

    for alert in managed_alerts:

        recommendation = alert.get(
            "recommendation"
        )

        if recommendation:

            recommendations.append(
                recommendation
            )

    # Trend recommendations
    trends = reports["trends"]

    trend_results = trends.get(
        "trend_results",
        {}
    )

    for result in trend_results.values():

        if result.get("trend_detected"):

            recommendation = result.get(
                "recommendation"
            )

            if recommendation:

                recommendations.append(
                    recommendation
                )

    # Health score recommendations
    health = reports["health"]

    deductions = health.get(
        "score_deductions",
        []
    )

    for deduction in deductions:

        recommendations.append(
            f"Review {deduction.get('sensor', 'sensor')} "
            f"because its status is "
            f"{deduction.get('status', 'abnormal')}."
        )

    if not recommendations:

        recommendations.append(
            "Continue routine telemetry monitoring."
        )

    # Remove duplicate recommendations
    recommendations = list(
        dict.fromkeys(recommendations)
    )

    return recommendations


def generate_master_report(reports):

    vehicle_id = reports["intelligence"].get(
        "vehicle_id",
        "UNKNOWN"
    )

    system_status = determine_system_status(
        reports
    )

    findings = generate_findings(
        reports
    )

    recommendations = generate_recommendations(
        reports
    )

    trend_results = reports["trends"].get(
        "trend_results",
        {}
    )

    trend_count = sum(
        1 for result in trend_results.values()
        if result.get("trend_detected")
    )

    managed_alerts = reports["alerts"].get(
        "managed_alerts",
        []
    )

    critical_alert_count = sum(
        1 for alert in managed_alerts
        if alert.get("severity") == "CRITICAL"
    )

    warning_alert_count = sum(
        1 for alert in managed_alerts
        if alert.get("severity") == "WARNING"
    )

    master_report = {

        "report_id": (
            "ATHENA-"
            + datetime.now(
                timezone.utc
            ).strftime("%Y%m%d%H%M%S")
        ),

        "vehicle_id": vehicle_id,

        "report_timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "system_status": system_status,

        "summary": {

            "overall_sensor_health": (
                reports["intelligence"].get(
                    "overall_health",
                    "UNKNOWN"
                )
            ),

            "health_score": (
                reports["health"].get(
                    "health_score",
                    None
                )
            ),

            "health_classification": (
                reports["health"].get(
                    "health_classification",
                    "UNKNOWN"
                )
            ),

            "current_alert_count": len(
                managed_alerts
            ),

            "critical_alert_count": (
                critical_alert_count
            ),

            "warning_alert_count": (
                warning_alert_count
            ),

            "trends_detected": trend_count
        },

        "key_findings": findings,

        "recommendations": recommendations,

        "component_reports": reports,

        "source": "ATHENA_UNIFIED_INTELLIGENCE"
    }

    return master_report


def display_report(report):

    summary = report["summary"]

    print("\n" + "=" * 55)

    print("          ATHENA UNIFIED INTELLIGENCE REPORT")

    print("=" * 55)

    print(f"\nVehicle ID      : {report['vehicle_id']}")

    print(f"Report ID       : {report['report_id']}")

    print(f"System Status   : {report['system_status']}")

    print("\n--- VEHICLE SUMMARY ---")

    print(
        f"Sensor Health   : "
        f"{summary['overall_sensor_health']}"
    )

    print(
        f"Health Score    : "
        f"{summary['health_score']}/100"
    )

    print(
        f"Classification  : "
        f"{summary['health_classification']}"
    )

    print(
        f"Current Alerts  : "
        f"{summary['current_alert_count']}"
    )

    print(
        f"Critical Alerts : "
        f"{summary['critical_alert_count']}"
    )

    print(
        f"Warning Alerts  : "
        f"{summary['warning_alert_count']}"
    )

    print(
        f"Trends Detected : "
        f"{summary['trends_detected']}"
    )

    print("\n--- KEY FINDINGS ---")

    for index, finding in enumerate(
        report["key_findings"],
        start=1
    ):

        print(f"{index}. {finding}")

    print("\n--- RECOMMENDATIONS ---")

    for index, recommendation in enumerate(
        report["recommendations"],
        start=1
    ):

        print(
            f"{index}. {recommendation}"
        )


def main():

    print("=" * 55)

    print(
        "       ATHENA REPORT GENERATION SYSTEM"
    )

    print("=" * 55)

    try:

        # Step 1: Load all module reports
        reports = load_all_reports()

        # Step 2: Combine intelligence
        master_report = generate_master_report(
            reports
        )

        # Step 3: Display report
        display_report(
            master_report
        )

        # Step 4: Save unified report
        with open(
            OUTPUT_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                master_report,
                file,
                indent=4
            )

        print("\n" + "=" * 55)

        print(
            "ATHENA MASTER REPORT GENERATED SUCCESSFULLY"
        )

        print("=" * 55)

        print(
            f"\nSaved to: {OUTPUT_FILE.name}"
        )

    except FileNotFoundError as error:

        print(f"\nERROR: {error}")

        print(
            "\nRun the required ATHENA modules "
            "before generating the master report."
        )

    except json.JSONDecodeError:

        print(
            "\nERROR: One of the report files "
            "contains invalid JSON."
        )

    except OSError as error:

        print(
            f"\nFILE ERROR: {error}"
        )


if __name__ == "__main__":

    main()
