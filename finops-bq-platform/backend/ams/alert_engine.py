# backend/ams/alert_engine.py
import asyncio, logging, uuid
from datetime import datetime, timezone
from enum import Enum
from typing import List
from pydantic import BaseModel

from ..shared.config import settings
from ..shared.bq_client import run_query, stream_insert
from ..lrsc.collector import Session

log = logging.getLogger("ams.alert_engine")
ALERT_TABLE = f"{settings.finops_table}.alert_log"


class Severity(str, Enum):
    INFO     = "INFO"
    WARNING  = "WARNING"
    CRITICAL = "CRITICAL"


class Alert(BaseModel):
    alert_id:   str
    severity:   Severity
    rule:       str
    project_id: str
    job_id:     str
    user_email: str
    title:      str
    detail:     str
    metric_val: float
    threshold:  float
    fired_at:   datetime


async def get_user_avg_costs() -> dict:
    from google.cloud import bigquery
    sql = f"""
        SELECT user_email, AVG(estimated_cost_usd) AS avg_cost_usd
        FROM `{settings.finops_table}`.sessions
        WHERE captured_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(),
              INTERVAL @days DAY)
          AND job_state = 'DONE'
        GROUP BY user_email
    """
    try:
        rows = run_query(sql, params=[
            bigquery.ScalarQueryParameter("days", "INT64", settings.spike_lookback_days)
        ])
        return {r["user_email"]: r["avg_cost_usd"] for r in rows}
    except Exception:
        return {}


def _make_alert(s, rule, sev, title, detail, metric, threshold) -> Alert:
    return Alert(
        alert_id=str(uuid.uuid4()), severity=sev, rule=rule,
        project_id=s.project_id, job_id=s.job_id,
        user_email=s.user_email, title=title, detail=detail,
        metric_val=metric, threshold=threshold,
        fired_at=datetime.now(timezone.utc),
    )


async def evaluate_sessions(sessions: List[Session]) -> None:
    """Evaluate all alert rules against newly captured sessions."""
    user_avgs = await get_user_avg_costs()
    alerts: List[Alert] = []

    for s in sessions:
        bytes_tb = s.total_bytes_processed / 1e12

        if s.estimated_cost_usd >= settings.alert_cost_usd:
            alerts.append(_make_alert(s, "COST_THRESHOLD", Severity.CRITICAL,
                f"Query cost ${s.estimated_cost_usd:.2f} exceeds threshold",
                f"Job {s.job_id} in {s.project_id} — user: {s.user_email}",
                s.estimated_cost_usd, settings.alert_cost_usd))

        if bytes_tb >= settings.alert_bytes_tb:
            alerts.append(_make_alert(s, "BYTES_THRESHOLD", Severity.WARNING,
                f"High byte scan: {bytes_tb:.2f} TB",
                f"Verify partition filter in {s.project_id}",
                bytes_tb, settings.alert_bytes_tb))

        dur_min = s.elapsed_seconds / 60
        if dur_min >= settings.alert_duration_minutes and s.job_state == "RUNNING":
            alerts.append(_make_alert(s, "DURATION_THRESHOLD", Severity.CRITICAL,
                f"Query running for {dur_min:.0f} minutes",
                f"Job {s.job_id} still RUNNING in {s.project_id}",
                dur_min, settings.alert_duration_minutes))

        avg = user_avgs.get(s.user_email, 0)
        if avg > 0 and s.estimated_cost_usd > avg * settings.spike_multiplier:
            ratio = s.estimated_cost_usd / avg
            alerts.append(_make_alert(s, "COST_SPIKE", Severity.WARNING,
                f"Cost spike: {ratio:.1f}× above {settings.spike_lookback_days}-day avg",
                f"{s.user_email}: ${s.estimated_cost_usd:.2f} vs avg ${avg:.2f}",
                ratio, settings.spike_multiplier))

    if not alerts:
        return

    rows = [a.model_dump() for a in alerts]
    for r in rows:
        r["fired_at"] = r["fired_at"].isoformat()
    stream_insert(ALERT_TABLE, rows)

    from .notifier import send_alert
    for a in alerts:
        await send_alert(a)
    log.info(f"Fired {len(alerts)} alerts")
