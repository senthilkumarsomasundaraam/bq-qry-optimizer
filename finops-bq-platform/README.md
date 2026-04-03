# FinOps BQ Intelligence Platform

Real-time BigQuery cost monitoring, alerting, and AI-powered SQL optimization
across a GCP Organization — powered by Python, FastAPI, and Gemini 1.5 Pro.

## Quick Start

```bash
# 1. Configure
cp .env.example .env
# Edit .env with your GCP_ORG_ID, GCP_FINOPS_PROJECT, GEMINI_API_KEY

# 2. Provision GCP resources (once)
export GCP_ORG_ID=your-org-id
export GCP_FINOPS_PROJECT=your-project
bash setup_gcp.sh

# 3. Install & run
pip install -r requirements.txt
uvicorn backend.api.main:app --reload --port 8000

# 4. Open frontend
open frontend/index.html
```

## Architecture

| Component | Description |
|-----------|-------------|
| LRSC | Long-Running Session Capture — scans all org projects every 60s |
| MEE  | Metadata Enrichment Engine — table/column/partition info |
| DIP  | Data Ingestion Pipeline — dedup + BQ streaming insert |
| AMS  | Alert & Monitoring — threshold + spike detection → Slack/Email |
| SCOA | SQL Cost Optimization Advisor — Gemini 1.5 Pro analysis |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET  | /api/sessions | List long-running sessions |
| GET  | /api/sessions/{job_id} | Get session detail |
| POST | /api/optimize | Trigger Gemini SCOA analysis |
| GET  | /api/optimize/{job_id} | Get cached optimization result |
| GET  | /api/alerts | List fired alerts |
| WS   | /api/alerts/ws | Real-time alert WebSocket stream |
