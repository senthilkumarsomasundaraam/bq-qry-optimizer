from fastapi import APIRouter, Query
from typing import Optional, List
from google.cloud import bigquery

router = APIRouter()

PROJECT = "fy23-asc-addg-dataverse"
TABLE   = f"{PROJECT}.finops.sessions"


def bq_query(sql: str) -> List[dict]:
    client = bigquery.Client(project=PROJECT)
    rows = client.query(sql).result()
    result = []
    for row in rows:
        d = dict(row)
        for k, v in d.items():
            if hasattr(v, 'isoformat'):
                d[k] = str(v)
        result.append(d)
    return result


@router.get("/")
async def list_sessions(
    hours:        int            = Query(default=0),
    min_duration: int            = Query(default=0),
    job_state:    Optional[str]  = None,
    project_id:   Optional[str]  = None,
    user_email:   Optional[str]  = None,
    page_size:    int            = Query(default=200, le=500),
):
    where = ["1=1"]
    if hours and hours > 0:
        where.append(
            f"captured_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {hours} HOUR)"
        )
    if min_duration > 0:
        where.append(f"elapsed_seconds >= {min_duration * 60}")
    if job_state:
        where.append(f"job_state = '{job_state}'")
    if project_id:
        where.append(f"project_id = '{project_id}'")
    if user_email:
        where.append(f"user_email = '{user_email}'")

    sql = f"""
        SELECT
            session_id, project_id, job_id, user_email,
            job_state, query_text, elapsed_seconds,
            total_bytes_processed, total_slot_ms,
            estimated_cost_usd, query_hash,
            CAST(start_time  AS STRING) AS start_time,
            CAST(end_time    AS STRING) AS end_time,
            CAST(captured_at AS STRING) AS captured_at
        FROM `{TABLE}`
        WHERE {' AND '.join(where)}
        ORDER BY captured_at DESC
        LIMIT {page_size}
    """
    try:
        return bq_query(sql)
    except Exception as e:
        return {"error": str(e)}


@router.get("/stats")
async def get_stats(hours: int = Query(default=24)):
    tf = (
        f"captured_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {hours} HOUR)"
        if hours > 0 else "1=1"
    )
    sql = f"""
        SELECT
            COUNTIF(job_state = 'RUNNING')                    AS running_now,
            COUNTIF(elapsed_seconds >= 300)                   AS long_running,
            COUNT(*)                                          AS total_sessions,
            ROUND(SUM(estimated_cost_usd), 4)                 AS total_cost_usd,
            ROUND(SUM(total_bytes_processed) / POW(1024,4),6) AS total_tb
        FROM `{TABLE}`
        WHERE {tf}
    """
    try:
        rows = bq_query(sql)
        return rows[0] if rows else {}
    except Exception as e:
        return {"error": str(e)}


@router.get("/trigger")
async def trigger_capture():
    from ...lrsc.collector import capture_org
    from ...dip.pipeline import ingest_sessions
    sessions = await capture_org()
    if sessions:
        await ingest_sessions(sessions)
    return {"captured": len(sessions)}


@router.get("/{job_id}")
async def get_session(job_id: str):
    sql = f"""
        SELECT *,
            CAST(start_time  AS STRING) AS start_time_str,
            CAST(captured_at AS STRING) AS captured_at_str
        FROM `{TABLE}`
        WHERE job_id = '{job_id}'
        LIMIT 1
    """
    try:
        rows = bq_query(sql)
        return rows[0] if rows else {"error": "not found"}
    except Exception as e:
        return {"error": str(e)}