from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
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
        issues = []
        u = req.sql.upper()
        if 'SELECT *' in u:
            issues.append({"severity":"HIGH","title":"SELECT * detected","description":"Specify only required columns.","impact":"Up to 80% bytes reduction"})
        if 'CROSS JOIN' in u:
            issues.append({"severity":"HIGH","title":"CROSS JOIN detected","description":"Cartesian product risk.","impact":"Critical"})
        if not issues:
            issues.append({"severity":"LOW","title":"No obvious issues","description":"Add Gemini API key for deep analysis.","impact":"Unknown"})

        tb = req.bytes_processed / 1e12
        cost = round(tb * 6.25, 6)
        savings = min(sum(30 if i['severity']=='HIGH' else 10 for i in issues), 70)

        return {
            "job_id": req.job_id,
            "result": {
                "business_summary": "Query from " + req.project_id + ". Add GEMINI_API_KEY for full AI analysis.",
                "query_pattern": "Analysis",
                "cost": {
                    "bytes_tb": round(tb, 6),
                    "slot_ms": req.slot_ms,
                    "on_demand_usd": cost,
                    "projected_savings_pct": savings,
                    "projected_savings_usd": round(cost * savings / 100, 6),
                    "breakdown": []
                },
                "issues": issues,
                "optimized_sql": req.sql,
                "changes": ["Add GEMINI_API_KEY for AI rewrites"],
                "test_script": "# Add GEMINI_API_KEY for test generation"
            }
        }
    except Exception as e:
        import traceback
        return JSONResponse(status_code=500, content={"error": str(e), "trace": traceback.format_exc()})

@router.get("/{job_id}")
async def get_optimization(job_id: str):
    return {"error": "not found"}
