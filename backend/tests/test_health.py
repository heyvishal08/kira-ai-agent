"""
Test suite for KIRA health and system telemetry endpoints.
"""

import pytest
import httpx
from backend.app.main import app


@pytest.mark.asyncio
async def test_root_endpoint():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["app"] == "KIRA"
        assert data["tagline"] == "Plan. Execute. Verify. Deliver."


@pytest.mark.asyncio
async def test_health_endpoint():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ("healthy", "degraded")
        assert data["app"] == "KIRA"
        assert "database" in data
        assert "llm" in data
        assert "storage" in data
