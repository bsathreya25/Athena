
import json
import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime, timezone


# ============================================================
# ATHENA AUTOMATED BACKEND PIPELINE
# Version: 2.1
# Purpose: Execution, integrity, freshness and consistency
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

PIPELINE_STEPS = [
    {"name": "Telemetry Anomaly Engine", "script": "anomaly_engine.py"},
    {"name": "Alert Manager", "script": "alert_manager.py"},
    {"name": "Health Score Engine", "script": "health_score.py"},
    {"name": "Trend Analyzer", "script": "trend_analyzer.py"},
    {"name": "Master Report Generator", "script": "athena_master_report.py"},
    {"name": "Predictive Risk Engine", "script": "predictive_risk_engine.py"},
    {"name": "Backend Interface", "script": "athena_interface.py"},
    {"name": "Quality & Reliability Checker", "script": "athena_quality_check.py"},
    {"name": "Alert Lifecycle Test Suite", "script": "test_alert_lifecycle.py"},
]

# Each report has a minimum schema appropriate to its actual structure.
# IMPORTANT: The master report uses "key_findings", not "findings".

EXPECTED_REPORTS = {
    "athena_analysis.json": [
        "vehicle_id",
        "analysis_timestamp",
        "overall_health",
        "sensor_analysis",
        "alerts",
        "source",
    ],
    "alert_management_report.json": [
        "vehicle_id",
        "summary",
        "managed_alerts",
        "alert_history",
    ],
    "health_score_report.json": [
        "vehicle_id",
        "report_timestamp",
        "health_score",
        "maximum_score",
        "health_classification",
        "scored_sensors",
        "unscored_sensors",
    ],
    "trend_analysis_report.json": [
        "vehicle_id",
        "report_timestamp",
        "observation_count",
        "trends_detected",
        "trend_results",
        "overall_trend_status",
    ],
    "athena_master_report.json": [
        "report_id",
        "vehicle_id",
        "report_timestamp",
        "system_status",
        "summary",
        "key_findings",
        "recommendations",
        "component_reports",
        "source",
    ],
    "athena_risk_report.json": [
        "vehicle_id",
        "risk_assessment",
        "data_quality",
    ],
    "athena_dashboard_data.json": [
        "vehicle_id",
        "summary",
        "sensors",
        "trends",
        "recommendations",
        "reports",
    ],
    "athena_quality_report.json": [
        "vehicle_id",
        "report_timestamp",
        "quality_summary",
        "checks",
    ],
}


def print_header():
    print("=" * 70)
    print("              ATHENA AUTOMATED BACKEND PIPELINE")
    print("                         VERSION 2.1")
    print("=" * 70)
    print(f"Python Version : {sys.version.split()[0]}")
    print(f"Project Folder : {BASE_DIR}")
    print(f"Started At     : {datetime.now().astimezone().isoformat()}")
    print("=" * 70)


def run_step(step_number, total_steps, step):
    script_path = BASE_DIR / step["script"]

    print("\n" + "-" * 70)
    print(f"STEP {step_number}/{total_steps}: {step['name']}")
    print(f"Script: {step['script']}")
    print("-" * 70)

    if not script_path.is_file():
        print(f"[FAIL] Script not found: {step['script']}")
        return False, 0.0

    started = time.perf_counter()

    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(BASE_DIR),
            capture_output=False,
            text=True,
            check=False,
        )

        duration = time.perf_counter() - started

        if result.returncode == 0:
            print(f"\n[PASS] {step['name']} completed successfully.")
            print(f"Duration: {duration:.2f} seconds")
            return True, duration

        print(
            f"\n[FAIL] {step['name']} returned "
            f"exit code {result.returncode}."
        )
        print(f"Duration: {duration:.2f} seconds")
        return False, duration

    except Exception as error:
        duration = time.perf_counter() - started
        print(f"\n[ERROR] Could not execute {step['script']}: {error}")
        return False, duration


def verify_outputs(run_started):
    print("\n" + "=" * 70)
    print("                 OUTPUT INTEGRITY VERIFICATION")
    print("=" * 70)

    valid_reports = {}
    missing_reports = []
    invalid_reports = []
    stale_reports = []

    for filename, required_fields in EXPECTED_REPORTS.items():
        file_path = BASE_DIR / filename

        print(f"\nChecking: {filename}")

        if not file_path.is_file():
            print("[MISSING] Report file does not exist.")
            missing_reports.append(filename)
            continue

        try:
            file_stat = file_path.stat()

            # Small tolerance accounts for filesystem timestamp precision.
            if file_stat.st_mtime < run_started - 2:
                print("[STALE] Report was not updated during this run.")
                stale_reports.append(filename)
                continue

            print("[OK] File exists and was updated during this run.")

            if file_stat.st_size == 0:
                print("[INVALID] Report file is empty.")
                invalid_reports.append(filename)
                continue

            with file_path.open("r", encoding="utf-8") as file:
                report = json.load(file)

            if not isinstance(report, dict):
                print("[INVALID] JSON root must be an object.")
                invalid_reports.append(filename)
                continue

            print("[OK] Valid JSON object.")

            missing_fields = [
                field for field in required_fields
                if field not in report
            ]

            if missing_fields:
                print(
                    "[INVALID] Missing required fields: "
                    + ", ".join(missing_fields)
                )
                invalid_reports.append(filename)
                continue

            print("[OK] Required report fields are present.")

            vehicle_id = report.get("vehicle_id")

            if (
                not isinstance(vehicle_id, str)
                or not vehicle_id.strip()
            ):
                print("[INVALID] Missing or invalid vehicle ID.")
                invalid_reports.append(filename)
                continue

            print(f"[OK] Vehicle ID: {vehicle_id}")

            # Basic type checks for important report sections.
            type_checks = {
                "sensor_analysis": dict,
                "alerts": list,
                "summary": dict,
                "managed_alerts": list,
                "alert_history": list,
                "trend_results": dict,
                "key_findings": list,
                "recommendations": list,
                "component_reports": dict,
                "risk_assessment": dict,
                "data_quality": dict,
                "sensors": dict,
                "trends": dict,
                "reports": dict,
                "quality_summary": dict,
                "checks": list,
            }

            type_error = None

            for field, expected_type in type_checks.items():
                if field in report and not isinstance(
                    report[field], expected_type
                ):
                    type_error = (
                        f"Field '{field}' must be "
                        f"{expected_type.__name__}."
                    )
                    break

            if type_error:
                print(f"[INVALID] {type_error}")
                invalid_reports.append(filename)
                continue

            valid_reports[filename] = report
            print("[PASS] Report integrity verification completed.")

        except json.JSONDecodeError as error:
            print(f"[INVALID] JSON parsing failed: {error}")
            invalid_reports.append(filename)

        except (OSError, UnicodeError) as error:
            print(f"[INVALID] Could not read report: {error}")
            invalid_reports.append(filename)

        except Exception as error:
            print(f"[INVALID] Unexpected verification error: {error}")
            invalid_reports.append(filename)

    # --------------------------------------------------------
    # CROSS-REPORT VEHICLE ID CONSISTENCY
    # --------------------------------------------------------

    print("\n" + "-" * 70)
    print("                 CROSS-REPORT CONSISTENCY CHECK")
    print("-" * 70)

    vehicle_ids = {
        report["vehicle_id"]
        for report in valid_reports.values()
    }

    if len(vehicle_ids) == 1:
        print(
            "[PASS] All valid reports belong to "
            f"{next(iter(vehicle_ids))}."
        )
    elif len(vehicle_ids) == 0:
        print("[FAIL] No valid reports available for consistency check.")
        invalid_reports.append("CROSS_REPORT_VEHICLE_ID_CHECK")
    else:
        print(f"[FAIL] Inconsistent vehicle IDs found: {vehicle_ids}")
        invalid_reports.append("CROSS_REPORT_VEHICLE_ID_CHECK")

    # --------------------------------------------------------
    # VERIFICATION SUMMARY
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("                  VERIFICATION SUMMARY")
    print("=" * 70)

    print(f"Expected Reports : {len(EXPECTED_REPORTS)}")
    print(f"Valid Reports    : {len(valid_reports)}")
    print(f"Missing Reports  : {len(missing_reports)}")
    print(f"Invalid Reports  : {len(invalid_reports)}")
    print(f"Stale Reports    : {len(stale_reports)}")

    if missing_reports:
        print("\nMissing Reports:")
        for filename in missing_reports:
            print(f" - {filename}")

    if invalid_reports:
        print("\nInvalid Reports:")
        for filename in invalid_reports:
            print(f" - {filename}")

    if stale_reports:
        print("\nStale Reports:")
        for filename in stale_reports:
            print(f" - {filename}")

    verification_passed = (
        len(valid_reports) == len(EXPECTED_REPORTS)
        and not missing_reports
        and not invalid_reports
        and not stale_reports
    )

    print("=" * 70)

    return {
        "valid": len(valid_reports),
        "missing": missing_reports,
        "invalid": invalid_reports,
        "stale": stale_reports,
        "passed": verification_passed,
    }


def main():
    run_started = time.time()
    pipeline_started = time.perf_counter()

    print_header()

    total_steps = len(PIPELINE_STEPS)
    successful_steps = 0
    failed_steps = []
    total_step_duration = 0.0

    for index, step in enumerate(PIPELINE_STEPS, start=1):
        success, duration = run_step(index, total_steps, step)
        total_step_duration += duration

        if success:
            successful_steps += 1
        else:
            failed_steps.append(step["name"])
            print("\n[STOP] Pipeline halted because a step failed.")
            break

    verification = verify_outputs(run_started)

    execution_time = time.perf_counter() - pipeline_started

    print("\n" + "=" * 70)
    print("                     PIPELINE SUMMARY")
    print("=" * 70)

    print(f"Total Steps       : {total_steps}")
    print(f"Successful Steps  : {successful_steps}")
    print(f"Failed Steps      : {len(failed_steps)}")
    print(f"Valid Reports     : {verification['valid']}")
    print(f"Missing Reports   : {len(verification['missing'])}")
    print(f"Invalid Reports   : {len(verification['invalid'])}")
    print(f"Stale Reports     : {len(verification['stale'])}")
    print(f"Execution Time    : {execution_time:.2f} seconds")

    if failed_steps:
        print("\nFailed Steps:")
        for name in failed_steps:
            print(f" - {name}")

    all_steps_passed = successful_steps == total_steps
    mission_success = all_steps_passed and verification["passed"]

    print("\n--- FINAL STATUS ---")

    if mission_success:
        print("\n[MISSION SUCCESS]")
        print("ATHENA backend pipeline completed successfully.")
        print("All 9 backend steps executed.")
        print("All 8 reports passed integrity verification.")
        print("All reports are valid and fresh.")
        print("Cross-report vehicle consistency passed.")
        print("Quality verification and alert lifecycle tests passed.")
    else:
        print("\n[MISSION INCOMPLETE]")

        if not all_steps_passed:
            print("- One or more backend steps failed.")

        if verification["missing"]:
            print("- One or more reports are missing.")

        if verification["invalid"]:
            print("- One or more reports failed integrity verification.")

        if verification["stale"]:
            print("- One or more reports are stale.")

        print("Review the errors above before running the pipeline again.")

    print("=" * 70)

    return mission_success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
