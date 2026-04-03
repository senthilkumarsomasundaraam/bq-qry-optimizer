# backend/api/main.py
import asyncio, logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from ..shared.logger import setup_logging
from ..lrsc.collector import run_capture_loop
from ..dip.pipeline import ingest_sessions
from .routes import sessions, optimize, alerts, metadata

setup_logging()
log = logging.getLogger("api.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(run_capture_loop(ingest_sessions))
    log.info("LRSC capture loop started")
    yield
    task.cancel()


app = FastAPI(title="FinOps BQ Intelligence API", version="1.0.0", lifespan=lifespan)

app.add_middleware(CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(sessions.router, prefix="/api/sessions", tags=["sessions"])
app.include_router(optimize.router, prefix="/api/optimize", tags=["optimize"])
app.include_router(alerts.router,   prefix="/api/alerts",   tags=["alerts"])
app.include_router(metadata.router, prefix="/api/metadata", tags=["metadata"])

# Serve frontend
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "finops-bq-api"}
