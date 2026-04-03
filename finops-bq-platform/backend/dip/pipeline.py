import asyncio, logging
from datetime import datetime
from typing import List

from ..shared.bq_client import stream_insert
from ..lrsc.collector import Session

log = logging.getLogger("dip.pipeline")

# HARDCODED — correct table
SESSIONS_TABLE = "fy23-asc-addg-dataverse.finops.sessions"
_seen_jobs: set = set()
_in_memory_sessions: List[dict] = []


def _to_row(s: Session) -> dict:
    d = s.model_dump()
    for k, v in d.items():
        if isinstance(v, datetime):
            d[k] = v.isoformat()
    return d


async def ingest_sessions(sessions: List[Session]) -> None:
    new = [s for s in sessions if s.job_id not in _seen_jobs]
    if not new:
        log.info("No new sessions")
        return

    rows = [_to_row(s) for s in new]

    # Always store in memory first
    _in_memory_sessions.extend(rows)
    if len(_in_memory_sessions) > 1000:
        del _in_memory_sessions[:-1000]
    _seen_jobs.update(s.job_id for s in new)
    log.info(f"Stored {len(new)} sessions in-memory (total: {len(_in_memory_sessions)})")

    # Try BQ insert
    try:
        def _insert():
            stream_insert(SESSIONS_TABLE, rows)
        await asyncio.get_event_loop().run_in_executor(None, _insert)
        log.info(f"✅ Ingested {len(new)} sessions → BQ")
    except Exception as e:
        log.warning(f"BQ insert failed (serving from memory): {e}")

    from ..ams.alert_engine import evaluate_sessions
    asyncio.create_task(evaluate_sessions(new))


def get_in_memory_sessions() -> List[dict]:
    log.info(f"Serving {len(_in_memory_sessions)} in-memory sessions")
    return list(reversed(_in_memory_sessions))
