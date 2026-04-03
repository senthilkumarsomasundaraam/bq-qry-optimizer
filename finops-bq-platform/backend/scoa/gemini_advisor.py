# backend/scoa/gemini_advisor.py
import json, logging, asyncio, uuid
from datetime import datetime
from typing import List, Dict, Any
import google.generativeai as genai

from ..shared.config import settings
from ..shared.bq_client import stream_insert
from ..mee.crawler import TableMetadata, enrich_session

log = logging.getLogger("scoa.gemini")
genai.configure(api_key=settings.gemini_api_key)
_model = genai.GenerativeModel(settings.gemini_model)

OPT_TABLE = f"{settings.finops_table}.optimization_runs"

SYSTEM_PROMPT = """You are a senior BigQuery FinOps engineer.
Analyze the SQL query using the provided table metadata.
Return ONLY valid JSON — no markdown, no text outside JSON.

Output structure:
{
  "business_summary": "2-3 sentences describing what this query does",
  "query_pattern": "Reporting | ELT Pipeline | Ad-hoc Exploration | Aggregation | Join Analysis",
  "cost": {
    "bytes_tb": 0.0,
    "slot_ms": 0,
    "on_demand_usd": 0.0,
    "projected_savings_pct": 0,
    "projected_savings_usd": 0.0,
    "breakdown": [{"table": "name", "bytes_tb": 0.0, "cost_usd": 0.0}]
  },
  "issues": [
    {
      "severity": "HIGH|MEDIUM|LOW",
      "title": "concise issue name",
      "description": "what is wrong and why",
      "impact": "estimated cost or performance impact"
    }
  ],
  "optimized_sql": "full rewritten SQL with -- OPTIMIZATION: inline comments",
  "changes": ["list of human-readable change descriptions"],
  "test_script": "complete Python script using google-cloud-bigquery SDK"
}"""


def _build_prompt(sql, metadata, elapsed_s, bytes_processed, slot_ms) -> str:
    meta_str = json.dumps([m.model_dump() for m in metadata], indent=2, default=str)
    return f"""SQL Query:
```sql
{sql}
```

Table Metadata (from INFORMATION_SCHEMA):
{meta_str}

Actual Job Stats:
- elapsed_seconds: {elapsed_s}
- bytes_processed: {bytes_processed} ({bytes_processed/1e12:.4f} TB)
- slot_ms: {slot_ms}
- on_demand_cost_usd: {bytes_processed/1e12*settings.on_demand_price_per_tb:.6f}
"""


async def analyze_sql(
    job_id: str, sql: str, project_id: str,
    elapsed_s: int = 0, bytes_processed: int = 0, slot_ms: int = 0,
    metadata: List[TableMetadata] = None,
) -> Dict[str, Any]:
    if metadata is None:
        metadata = await enrich_session(sql)
        log.info(f"[{job_id}] enriched {len(metadata)} tables")

    prompt = _build_prompt(sql, metadata, elapsed_s, bytes_processed, slot_ms)

    def _call():
        resp = _model.generate_content(
            [SYSTEM_PROMPT, prompt],
            generation_config=genai.GenerationConfig(
                temperature=0.1,
                max_output_tokens=settings.gemini_max_tokens,
                response_mime_type="application/json",
            )
        )
        return json.loads(resp.text)

    result = await asyncio.get_event_loop().run_in_executor(None, _call)
    log.info(f"[{job_id}] Gemini done: {len(result.get('issues',[]))} issues")

    row = {
        "run_id": str(uuid.uuid4()), "job_id": job_id,
        "project_id": project_id, "result_json": json.dumps(result),
        "created_at": datetime.utcnow().isoformat(),
    }
    stream_insert(OPT_TABLE, [row])
    return result
