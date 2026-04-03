# backend/scoa/cost_estimator.py
import re
from typing import List, Dict
from ..mee.crawler import TableMetadata
from ..shared.config import settings


def detect_issues(sql: str, metadata: List[TableMetadata]) -> List[Dict]:
    issues = []
    sql_up = sql.upper()

    if re.search(r'SELECT\s+\*', sql_up):
        large = [m for m in metadata if (m.size_gb or 0) > 10]
        if large:
            issues.append({"severity": "HIGH", "title": "SELECT * on large table",
                "description": f"Scans all columns of {large[0].full_name} ({large[0].size_gb:.1f} GB)",
                "impact": "Up to 80% byte reduction by specifying columns"})

    if "CROSS JOIN" in sql_up:
        issues.append({"severity": "HIGH", "title": "CROSS JOIN detected",
            "description": "Cartesian product — likely unintentional",
            "impact": "Critical cost explosion risk"})

    for m in metadata:
        if m.partitioned_by:
            if any(p.upper() in sql_up for p in
                   [f"CAST({m.partitioned_by}", f"DATE({m.partitioned_by}",
                    "EXTRACT(", f"TIMESTAMP({m.partitioned_by}"]):
                issues.append({"severity": "HIGH",
                    "title": f"Function on partition column {m.partitioned_by}",
                    "description": f"Prevents partition pruning on {m.full_name}",
                    "impact": f"Full {m.size_gb:.1f}GB scan instead of filtered slice"})

        if not m.partitioned_by and (m.size_gb or 0) > 50:
            issues.append({"severity": "MEDIUM",
                "title": f"Large unpartitioned table: {m.table_id}",
                "description": f"{m.full_name} is {m.size_gb:.1f}GB with no partitioning",
                "impact": "Consider DATE partitioning"})

    return issues


def estimate_cost(bytes_processed: int, slot_ms: int) -> Dict:
    tb = bytes_processed / 1e12
    return {
        "bytes_tb": round(tb, 6),
        "slot_ms": slot_ms,
        "on_demand_usd": round(tb * settings.on_demand_price_per_tb, 6),
        "pricing_model": "flat_rate" if settings.flat_rate_slots else "on_demand",
    }
