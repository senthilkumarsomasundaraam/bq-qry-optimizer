# backend/api/routes/alerts.py
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List
from google.cloud import bigquery
from ...shared.bq_client import run_query
from ...shared.config import settings

router = APIRouter()
_ws_clients: List[WebSocket] = []


@router.get("/")
async def list_alerts(limit: int = 50):
    return run_query(
        f"SELECT * FROM `{settings.finops_table}`.alert_log "
        f"ORDER BY fired_at DESC LIMIT @lim",
        params=[bigquery.ScalarQueryParameter("lim", "INT64", limit)]
    )


@router.websocket("/ws")
async def alert_websocket(ws: WebSocket):
    """Real-time alert stream via WebSocket."""
    await ws.accept()
    _ws_clients.append(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        _ws_clients.remove(ws)


async def broadcast_alert(alert_dict: dict) -> None:
    payload = json.dumps(alert_dict, default=str)
    dead = []
    for ws in _ws_clients:
        try:
            await ws.send_text(payload)
        except Exception:
            dead.append(ws)
    for ws in dead:
        _ws_clients.remove(ws)
