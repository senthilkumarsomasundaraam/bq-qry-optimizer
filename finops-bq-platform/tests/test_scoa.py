# tests/test_scoa.py
from backend.scoa.cost_estimator import detect_issues, estimate_cost
from backend.mee.crawler import TableMetadata


def make_table(name, size_gb, partitioned_by=None):
    proj, ds, tbl = name.split(".")
    return TableMetadata(
        project_id=proj, dataset_id=ds, table_id=tbl,
        full_name=name, row_count=1000000,
        size_bytes=int(size_gb * 1e9), size_gb=size_gb,
        partitioned_by=partitioned_by, cluster_fields=None,
        columns=[], last_modified=None, table_type="BASE TABLE"
    )


def test_detect_select_star():
    sql = "SELECT * FROM `proj.ds.big_table` WHERE id = 1"
    meta = [make_table("proj.ds.big_table", 50.0)]
    issues = detect_issues(sql, meta)
    titles = [i["title"] for i in issues]
    assert any("SELECT *" in t for t in titles)


def test_detect_cross_join():
    sql = "SELECT * FROM `a.b.t1` CROSS JOIN `a.b.t2`"
    issues = detect_issues(sql, [])
    assert any("CROSS JOIN" in i["title"] for i in issues)


def test_detect_partition_function():
    sql = "SELECT * FROM `p.d.t` WHERE CAST(event_date AS DATE) = '2024-01-01'"
    meta = [make_table("p.d.t", 100.0, partitioned_by="event_date")]
    issues = detect_issues(sql, meta)
    assert any("partition" in i["title"].lower() for i in issues)


def test_cost_estimate():
    result = estimate_cost(bytes_processed=int(1e12), slot_ms=500000)
    assert result["bytes_tb"] == pytest.approx(1.0, rel=1e-3)
    assert result["on_demand_usd"] == pytest.approx(6.25, rel=1e-3)


import pytest
