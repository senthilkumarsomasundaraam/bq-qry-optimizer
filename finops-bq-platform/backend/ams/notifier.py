# backend/ams/notifier.py
import httpx, asyncio, logging
from ..shared.config import settings

log = logging.getLogger("ams.notifier")
SEVERITY_EMOJI = {"CRITICAL": "🔴", "WARNING": "🟡", "INFO": "🔵"}


async def send_slack(alert) -> None:
    if not settings.slack_webhook_url:
        return
    emoji = SEVERITY_EMOJI.get(alert.severity, "⚪")
    payload = {
        "channel": settings.slack_channel,
        "username": "FinOps BQ Bot",
        "icon_emoji": ":bar_chart:",
        "blocks": [
            {"type": "header",
             "text": {"type": "plain_text",
                      "text": f"{emoji} {alert.severity}: {alert.title}"}},
            {"type": "section", "fields": [
                {"type": "mrkdwn", "text": f"*Project:*\n{alert.project_id}"},
                {"type": "mrkdwn", "text": f"*User:*\n{alert.user_email}"},
                {"type": "mrkdwn", "text": f"*Metric:*\n{alert.metric_val:.2f}"},
                {"type": "mrkdwn", "text": f"*Threshold:*\n{alert.threshold:.2f}"},
            ]},
            {"type": "section",
             "text": {"type": "mrkdwn", "text": f"{alert.detail}"}},
        ]
    }
    async with httpx.AsyncClient(timeout=5) as c:
        r = await c.post(settings.slack_webhook_url, json=payload)
        log.info(f"Slack: {r.status_code}")


async def send_email(alert) -> None:
    if not (settings.sendgrid_api_key and settings.email_list):
        return
    payload = {
        "personalizations": [{"to": [{"email": e} for e in settings.email_list]}],
        "from": {"email": "finops-alerts@acme.com"},
        "subject": f"[{alert.severity}] FinOps: {alert.title}",
        "content": [{"type": "text/plain",
                     "value": f"{alert.title}\n\n{alert.detail}\n\nJob: {alert.job_id}"}]
    }
    async with httpx.AsyncClient(timeout=5) as c:
        await c.post("https://api.sendgrid.com/v3/mail/send",
            headers={"Authorization": f"Bearer {settings.sendgrid_api_key}"},
            json=payload)


async def send_alert(alert) -> None:
    await asyncio.gather(send_slack(alert), send_email(alert), return_exceptions=True)
