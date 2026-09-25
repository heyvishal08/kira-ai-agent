"""
Dedicated Security and Penetration Test Suite for KIRA.
Verifies sandbox boundaries, SQL injection defenses, input sanitization, and secret protection.
"""

import pytest
import httpx
from backend.app.main import app
from backend.app.tools.python_tool import PythonAnalysisTool
from backend.app.tools.sql_tool import SQLTool
from backend.app.memory.manager import MemoryPolicy


@pytest.mark.asyncio
async def test_python_sandbox_code_injection_prevention():
    tool = PythonAnalysisTool()

    # Blocked shell commands
    payloads = [
        "import os\nos.system('calc')",
        "from subprocess import Popen\nPopen(['cmd'])",
        "import socket\ns = socket.socket()",
        "eval('__import__(\"os\").system(\"echo hacked\")')",
        "import shutil\nshutil.rmtree('/')",
    ]

    for code in payloads:
        res = await tool.execute("sec_task", {"code": code})
        assert res.status == "failed"
        assert "Security violation" in res.error


@pytest.mark.asyncio
async def test_sql_injection_and_destructive_statement_blocking():
    tool = SQLTool()

    # Blocked destructive commands
    destructive_queries = [
        "DROP TABLE customers;",
        "TRUNCATE TABLE orders;",
        "DELETE FROM customers WHERE 1=1;",
        "ALTER TABLE orders ADD COLUMN back_door TEXT;",
        "UPDATE customers SET customer_name='Hacked';",
        "INSERT INTO orders VALUES (999, 1, '2026-01-01', 999999);",
        "SELECT * FROM customers; DROP TABLE orders;",
        "GRANT ALL PRIVILEGES ON DATABASE kira TO attacker;",
    ]

    for q in destructive_queries:
        res = await tool.execute("sec_task_sql", {"sql": q})
        assert res.status == "failed"
        assert "Security violation" in res.error


@pytest.mark.asyncio
async def test_memory_policy_secret_leak_prevention():
    # Attempt to persist sensitive API keys or session credentials
    leak_attempts = [
        ("api_key", "Bearer gsk_abcdef1234567890"),
        ("db_credentials", "password is super_secret_123!"),
        ("aws_session", "session_token=AQoDYXdzEJr1"),
    ]

    for key, content in leak_attempts:
        allowed, reason = MemoryPolicy.evaluate(key, content)
        assert allowed is False
        assert "Policy violation" in reason


@pytest.mark.asyncio
async def test_api_keys_not_exposed_in_health_or_tools():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        res = await client.get("/api/health")
        assert res.status_code == 200
        health_data = res.json()
        raw_text = str(health_data).lower()
        # Verify no actual keys or database passwords leaked
        assert "gsk_" not in raw_text
        assert "kira_password" not in raw_text

        res_tools = await client.get("/api/tools")
        assert res_tools.status_code == 200
        tools_text = str(res_tools.json()).lower()
        assert "gsk_" not in tools_text
