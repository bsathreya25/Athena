import json
import sqlite3
import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware


ROOT = Path(__file__).resolve().parent.parent
DB = Path(os.getenv("ATHENA_DB_PATH", str(ROOT / "data" / "athena.db")))

app = FastAPI(
    title="ATHENA API",
    description="Read-only vehicle fleet telemetry and alert API",
    version="1.0.0",
)

# Local frontend development origins.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "https://athenav10.netlify.app",
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


def get_db():
    if not DB.exists():
        raise HTTPException(
            status_code=503,
            detail="Athena database is unavailable.",
        )

    try:
        con = sqlite3.connect(
            f"file:{DB}?mode=ro",
            uri=True,
            timeout=30,
        )
        con.execute("PRAGMA busy_timeout = 30000")
        con.row_factory = sqlite3.Row
        return con
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {exc}",
        )


def parse_json(value, default=None):
    if default is None:
        default = {}

    try:
        return json.loads(value) if value else default
    except (TypeError, ValueError):
        return default


def serialize_vehicle(row):
    telemetry = parse_json(row["telemetry_json"])
    issues = parse_json(row["active_issues_json"])

    return {
        "asset_id": row["asset_id"],
        "timestamp": row["timestamp"],
        "health_score": row["health_score"],
        "status": row["status"],
        "active_issues": issues,
        "telemetry": telemetry,
    }


@app.get("/")
def root():
    return {
        "name": "ATHENA API",
        "version": "1.0.0",
        "message": "Vehicle fleet intelligence API",
        "docs": "/docs",
    }


@app.get("/api/health")
def api_health():
    con = get_db()

    try:
        integrity = con.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        vehicle_count = con.execute(
            "SELECT COUNT(DISTINCT asset_id) "
            "FROM vehicle_readings"
        ).fetchone()[0]

        return {
            "api_status": "online",
            "database_status": integrity,
            "vehicle_count": vehicle_count,
        }
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Health check failed: {exc}",
        )
    finally:
        con.close()


@app.get("/api/fleet")
def fleet():
    con = get_db()

    try:
        rows = con.execute("""
            SELECT v.*
            FROM vehicle_readings v
            INNER JOIN (
                SELECT asset_id, MAX(id) AS latest_id
                FROM vehicle_readings
                GROUP BY asset_id
            ) latest
            ON v.id = latest.latest_id
            ORDER BY v.asset_id
        """).fetchall()

        vehicles = [serialize_vehicle(row) for row in rows]

        return {
            "count": len(vehicles),
            "vehicles": vehicles,
        }
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Fleet query failed: {exc}",
        )
    finally:
        con.close()


@app.get("/api/vehicles/{asset_id}")
def vehicle_details(asset_id: str):
    con = get_db()

    try:
        row = con.execute("""
            SELECT *
            FROM vehicle_readings
            WHERE asset_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, (asset_id,)).fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail=f"Vehicle {asset_id} not found.",
            )

        return serialize_vehicle(row)

    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Vehicle query failed: {exc}",
        )
    finally:
        con.close()


@app.get("/api/vehicles/{asset_id}/history")
def vehicle_history(
    asset_id: str,
    limit: int = Query(default=500, ge=1, le=5000),
):
    con = get_db()

    try:
        rows = con.execute("""
            SELECT timestamp, health_score, status,
                   telemetry_json, active_issues_json
            FROM vehicle_readings
            WHERE asset_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (asset_id, limit)).fetchall()

        if not rows:
            exists = con.execute("""
                SELECT 1
                FROM vehicle_readings
                WHERE asset_id = ?
                LIMIT 1
            """, (asset_id,)).fetchone()

            if exists is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Vehicle {asset_id} not found.",
                )

        records = []

        for row in reversed(rows):
            records.append({
                "timestamp": row["timestamp"],
                "health_score": row["health_score"],
                "status": row["status"],
                "telemetry": parse_json(row["telemetry_json"]),
                "active_issues": parse_json(
                    row["active_issues_json"]
                ),
            })

        return {
            "asset_id": asset_id,
            "count": len(records),
            "records": records,
        }

    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=503,
            detail=f"History query failed: {exc}",
        )
    finally:
        con.close()


@app.get("/api/alerts")
def alerts(
    asset_id: Optional[str] = None,
    event_type: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = Query(default=500, ge=1, le=5000),
):
    con = get_db()

    try:
        conditions = []
        params = []

        if asset_id:
            conditions.append("asset_id = ?")
            params.append(asset_id)

        if event_type:
            conditions.append("event_type = ?")
            params.append(event_type.upper())

        if severity:
            conditions.append("severity = ?")
            params.append(severity.upper())

        where_clause = (
            "WHERE " + " AND ".join(conditions)
            if conditions else ""
        )

        params.append(limit)

        rows = con.execute(f"""
            SELECT id, asset_id, timestamp,
                   issue_id, event_type, severity, message
            FROM alert_history
            {where_clause}
            ORDER BY timestamp DESC, id DESC
            LIMIT ?
        """, params).fetchall()

        records = [dict(row) for row in rows]

        return {
            "count": len(records),
            "alerts": records,
        }

    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Alert query failed: {exc}",
        )
    finally:
        con.close()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.api:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
    )
