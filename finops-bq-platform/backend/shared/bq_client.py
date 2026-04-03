# backend/shared/bq_client.py
from google.cloud import bigquery, resourcemanager_v3
from functools import lru_cache
from typing import List
import asyncio, logging
from .config import settings

log = logging.getLogger("bq_client")


@lru_cache(maxsize=1)
def get_bq_client() -> bigquery.Client:
    """Singleton BigQuery client for FinOps project."""
    return bigquery.Client(project=settings.gcp_finops_project)


def get_bq_client_for_project(project_id: str) -> bigquery.Client:
    """Per-project BQ client (uses ADC / Workload Identity)."""
    return bigquery.Client(project=project_id)


async def get_org_projects(org_id: str) -> List[str]:
    """Enumerate all active GCP projects under the organization."""
    def _fetch():
        client = resourcemanager_v3.ProjectsClient()
        projects = []
        for p in client.search_projects(
            query=f"parent:organizations/{org_id} state:ACTIVE"
        ):
            projects.append(p.project_id)
            log.info(f"Found project: {p.project_id}")
        return projects

    return await asyncio.get_event_loop().run_in_executor(None, _fetch)


def run_query(
    sql: str,
    project: str = None,
    params: List[bigquery.ScalarQueryParameter] = None
) -> List[dict]:
    """Execute a BQ query and return rows as dicts."""
    client = get_bq_client_for_project(project) if project else get_bq_client()
    cfg = bigquery.QueryJobConfig(
        query_parameters=params or [],
        use_legacy_sql=False
    )
    job = client.query(sql, job_config=cfg)
    return [dict(row) for row in job.result()]


def stream_insert(table_ref: str, rows: List[dict]) -> None:
    """Stream rows into a BQ table (insertAll)."""
    client = get_bq_client()
    errors = client.insert_rows_json(table_ref, rows)
    if errors:
        raise RuntimeError(f"BQ insert errors: {errors}")
