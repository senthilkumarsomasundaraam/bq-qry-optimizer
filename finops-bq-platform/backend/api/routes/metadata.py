# backend/api/routes/metadata.py
from fastapi import APIRouter
from ...mee.crawler import enrich_session

router = APIRouter()


@router.get("/{project}/{dataset}/{table}")
async def get_table_metadata(project: str, dataset: str, table: str):
    sql = f"SELECT * FROM `{project}.{dataset}.{table}` LIMIT 0"
    metadata = await enrich_session(sql)
    return metadata[0].model_dump() if metadata else {"error": "not found"}
