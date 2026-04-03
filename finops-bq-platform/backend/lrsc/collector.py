# backend/lrsc/collector.py
import asyncio, logging, hashlib
from datetime import datetime, timezone
from typing import List, Optional
from google.cloud import bigquery
from pydantic import BaseModel

from ..shared.config import settings
from ..shared.bq_client import get_bq_client_for_project

log = logging.getLogger("lrsc.collector")


class Session(BaseModel):
    session_id:            str
    org_id:                Optional[str]
    project_id:            str
    job_id:                str
    user_email:            Optional[str]
    job_state:             str
    query_text:            Optional[str]
    start_time:            Optional[datetime]
    end_time:              Optional[datetime]
    elapsed_seconds:       int
    total_bytes_processed: int
    total_slot_ms:         int
    estimated_cost_usd:    float
    query_hash:            str
    captured_at:           datetime


LRSC_SQL = """
SELECT
  job_id,
  user_email,
  state                                          AS job_state,
  query                                          AS query_text,
  creation_time                                  AS start_time,
  end_time,
  TIMESTAMP_DIFF(
      COALESCE(end_time, CURRENT_TIMESTAMP()),
      creation_time, SECOND)                     AS elapsed_seconds,
  COALESCE(total_bytes_processed, 0)             AS total_bytes_processed,
  COALESCE(total_slot_ms, 0)                     AS total_slot_ms,
  ROUND(
    COALESCE(total_bytes_processed, 0)
    / POW(1024, 4) * @price_per_tb, 6)           AS estimated_cost_usd
FROM `region-us`.INFORMATION_SCHEMA.JOBS
WHERE
  creation_time >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 DAY)
  AND job_type = 'QUERY'
  AND statement_type != 'SCRIPT'
  AND statement_type IS NOT NULL
  AND TIMESTAMP_DIFF(
        COALESCE(end_time, CURRENT_TIMESTAMP()),
        creation_time, SECOND) >= @min_seconds
ORDER BY elapsed_seconds DESC
LIMIT 500
"""


async def get_projects_to_scan() -> List[str]:
    """
    Priority:
      1. GCP_SCAN_PROJECTS env var (comma-separated)
      2. GCP_ORG_ID org-level scan
      3. GCP_FINOPS_PROJECT single project fallback
    """
    # Option 1 — explicit list (fastest, no IAM needed)
    if settings.gcp_scan_projects:
        projects = [p.strip() for p in settings.gcp_scan_projects.split(",") if p.strip()]
        log.info(f"Using explicit project list: {projects}")
        return projects

    # Option 2 — org scan
    if settings.gcp_org_id:
        try:
            from google.cloud import resourcemanager_v3
            def _fetch():
                client = resourcemanager_v3.ProjectsClient()
                return [p.project_id for p in client.search_projects(
                    query=f"parent:organizations/{settings.gcp_org_id} state:ACTIVE"
                )]
            projects = await asyncio.get_event_loop().run_in_executor(None, _fetch)
            if projects:
                log.info(f"Org scan found {len(projects)} projects")
                return projects
        except Exception as e:
            log.warning(f"Org scan failed: {e} — falling back to single project")

    # Option 3 — single project fallback
    log.info(f"Single-project mode: {settings.gcp_finops_project}")
    return [settings.gcp_finops_project]


async def capture_project(project_id: str) -> List[Session]:
    """Scan one GCP project for BQ sessions."""
    def _query():
        client = get_bq_client_for_project(project_id)
        cfg = bigquery.QueryJobConfig(
            use_legacy_sql=False,
            query_parameters=[
                bigquery.ScalarQueryParameter(
                    "min_seconds", "INT64",
                    settings.min_duration_minutes * 60),
                bigquery.ScalarQueryParameter(
                    "price_per_tb", "FLOAT64",
                    settings.on_demand_price_per_tb),
            ]
        )
        return [dict(r) for r in client.query(LRSC_SQL, job_config=cfg).result()]

    try:
        rows = await asyncio.get_event_loop().run_in_executor(None, _query)
        sessions = []
        for r in rows:
            qt = r.get("query_text") or ""
            qhash = hashlib.md5(qt.encode()).hexdigest()[:16]
            sessions.append(Session(
                session_id            = f"{project_id}__{r['job_id']}",
                org_id                = settings.gcp_org_id,
                project_id            = project_id,
                job_id                = r["job_id"],
                user_email            = r.get("user_email"),
                job_state             = r.get("job_state", "UNKNOWN"),
                query_text            = qt,
                start_time            = r.get("start_time"),
                end_time              = r.get("end_time"),
                elapsed_seconds       = r.get("elapsed_seconds", 0),
                total_bytes_processed = r.get("total_bytes_processed", 0),
                total_slot_ms         = r.get("total_slot_ms", 0),
                estimated_cost_usd    = r.get("estimated_cost_usd", 0.0),
                query_hash            = qhash,
                captured_at           = datetime.now(timezone.utc),
            ))
        log.info(f"[{project_id}] captured {len(sessions)} sessions "
                 f"(threshold={settings.min_duration_minutes}min)")
        return sessions
    except Exception as e:
        log.warning(f"[{project_id}] scan failed: {e}")
        return []


async def capture_org() -> List[Session]:
    projects = await get_projects_to_scan()
    log.info(f"Scanning {len(projects)} project(s): {projects}")
    sem = asyncio.Semaphore(settings.max_projects_parallel)

    async def guarded(p):
        async with sem:
            return await capture_project(p)

    results = await asyncio.gather(*[guarded(p) for p in projects])
    all_sessions = [s for batch in results for s in batch]
    log.info(f"Total sessions: {len(all_sessions)}")
    return all_sessions


async def run_capture_loop(ingest_fn) -> None:
    while True:
        try:
            sessions = await capture_org()
            if sessions:
                await ingest_fn(sessions)
        except Exception as e:
            log.error(f"Capture loop error: {e}", exc_info=True)
        await asyncio.sleep(settings.scan_interval_seconds)
