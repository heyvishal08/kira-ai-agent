"""
Unit and security tests for KIRA SQLTool.
"""

import pytest
from backend.app.tools.sql_tool import SQLTool


@pytest.mark.asyncio
async def test_sql_natural_language_execution():
    tool = SQLTool()
    res = await tool.execute("task_sql_1", {"query": "Which customers generated the most revenue?"})
    assert res.status == "success"
    assert "rows" in res.output
    assert len(res.output["rows"]) >= 1
    # Verify Apex Global Solutions is ranked highest
    top_customer = res.output["rows"][0]
    assert "Apex Global Solutions" in top_customer["customer_name"]
    assert top_customer["total_revenue"] == 420000.0
    assert len(res.evidence_extracted) >= 1


@pytest.mark.asyncio
async def test_sql_destructive_operations_blocked():
    tool = SQLTool()

    # Block DROP
    res_drop = await tool.execute("task_sql_sec1", {"sql": "DROP TABLE customers;"})
    assert res_drop.status == "failed"
    assert "Security violation" in res_drop.error

    # Block DELETE
    res_del = await tool.execute("task_sql_sec2", {"sql": "DELETE FROM orders WHERE revenue < 1000;"})
    assert res_del.status == "failed"
    assert "Security violation" in res_del.error

    # Block UPDATE
    res_up = await tool.execute("task_sql_sec3", {"sql": "UPDATE customers SET tier='VIP';"})
    assert res_up.status == "failed"
    assert "Security violation" in res_up.error

    # Block multi-statement injection
    res_multi = await tool.execute("task_sql_sec4", {"sql": "SELECT 1; DROP TABLE orders;"})
    assert res_multi.status == "failed"
    assert "Security violation" in res_multi.error
