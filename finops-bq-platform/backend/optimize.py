
from fastapi import APIRouter

from pydantic import BaseModel

router = APIRouter()

class OptReq(BaseModel):

    job_id: str

    sql: str

    project_id: str

    elapsed_s: int = 0

    bytes_processed: int = 0

    slot_ms: int = 0

@router.post("/")

async def optimize_sql(req: OptReq):

    try:

        from ...scoa.gemini_advisor import analyze_sql

        result = await analyze_sql(

            job_id=req.job_id,

            sql=req.sql,

            project_id=req.project_id,

            elapsed_s=req.elapsed_s,

            bytes_processed=req.bytes_processed,

            slot_ms=req.slot_ms,

        )

        return {"job_id": req.job_id, "result": result}

    except Exception as e:

        # Rule-based fallback when Gemini not configured

        from ...scoa.cost_estimator import detect_issues, estimate_cost

        issues = detect_issues(req.sql, [])

        cost = estimate_cost(req.bytes_processed, req.slot_ms)

        savings = min(sum(30 if i['severity']=='HIGH' else 10 for i in issues), 70)

        return {

            "job_id": req.job_id,

            "result": {

                "business_summary": "Rule-based analysis. Add GEMINI_API_KEY for full AI analysis. Query processes data from " + req.project_id + " project.",

                "query_pattern": "Analysis",

                "cost": {

                    "bytes_tb": cost["bytes_tb"],

                    "slot_ms": req.slot_ms,

                    "on_demand_usd": cost["on_demand_usd"],

                    "projected_savings_pct": savings,

                    "projected_savings_usd": round(cost["on_demand_usd"] * savings / 100, 6),

                    "breakdown": []

                },

                "issues": issues,

                "optimized_sql": req.sql,

                "changes": ["Add GEMINI_API_KEY for AI-powered rewrites"],

                "test_script": "# Add GEMINI_API_KEY for test generation"

            }

        }

@router.get("/{job_id}")

async def get_optimization(job_id: str):

    return {"error": "not found"}

