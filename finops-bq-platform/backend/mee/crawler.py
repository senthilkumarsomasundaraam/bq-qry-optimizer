# backend/mee/crawler.py
import asyncio, logging, re
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from google.cloud import bigquery

from ..shared.bq_client import get_bq_client_for_project
from ..shared.config import settings

log = logging.getLogger("mee.crawler")


class TableMetadata(BaseModel):
    project_id:     str
    dataset_id:     str
    table_id:       str
    full_name:      str
    row_count:      Optional[int]
    size_bytes:     Optional[int]
    size_gb:        Optional[float]
    partitioned_by: Optional[str]
    cluster_fields: Optional[List[str]]
    columns:        List[Dict[str, Any]]
    last_modified:  Optional[str]
    table_type:     str


def extract_table_refs(sql: str) -> List[Dict]:
    pattern = r'`?([a-z0-9_-]+)\.([a-z0-9_-]+)\.([a-z0-9_*-]+)`?'
    matches = re.findall(pattern, sql, re.IGNORECASE)
    refs = []
    for proj, ds, tbl in set(matches):
        if 'INFORMATION_SCHEMA' not in ds.upper():
            refs.append({"project": proj, "dataset": ds, "table": tbl})
    return refs


async def enrich_session(sql: str) -> List[TableMetadata]:
    """Fetch metadata for all tables referenced in a SQL query."""
    refs = extract_table_refs(sql)
    if not refs:
        return []

    groups: Dict[str, List[str]] = {}
    for r in refs:
        key = f"{r['project']}.{r['dataset']}"
        groups.setdefault(key, []).append(r["table"])

    results = []
    for proj_ds, tables in groups.items():
        proj, ds = proj_ds.split(".", 1)
        try:
            client = get_bq_client_for_project(proj)
            sql_q = f"""
                SELECT
                  table_catalog AS project_id,
                  table_schema  AS dataset_id,
                  table_name    AS table_id,
                  row_count,
                  size_bytes,
                  CAST(last_modified_time AS STRING) AS last_modified,
                  table_type
                FROM `{proj}`.`{ds}`.INFORMATION_SCHEMA.TABLES
                WHERE table_name IN UNNEST(@table_names)
            """
            cfg = bigquery.QueryJobConfig(query_parameters=[
                bigquery.ArrayQueryParameter("table_names", "STRING", tables)
            ])
            def _run():
                return [dict(r) for r in client.query(sql_q, job_config=cfg).result()]
            rows = await asyncio.get_event_loop().run_in_executor(None, _run)
            for row in rows:
                results.append(TableMetadata(
                    project_id=row["project_id"],
                    dataset_id=row["dataset_id"],
                    table_id=row["table_id"],
                    full_name=f"{proj}.{ds}.{row['table_id']}",
                    row_count=row.get("row_count"),
                    size_bytes=row.get("size_bytes"),
                    size_gb=round(row["size_bytes"]/1e9, 2) if row.get("size_bytes") else None,
                    partitioned_by=None,
                    cluster_fields=None,
                    columns=[],
                    last_modified=row.get("last_modified"),
                    table_type=row.get("table_type", "BASE TABLE"),
                ))
        except Exception as e:
            log.warning(f"Metadata fetch failed for {proj_ds}: {e}")
    return results
