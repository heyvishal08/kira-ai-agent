"""
Integration tests for Tasks API endpoints.
"""

import pytest
import httpx
from backend.app.main import app


@pytest.mark.asyncio
async def test_create_and_get_task():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        # 1. Create Task
        payload = {
            "goal": "Analyze Q3 market revenue and detect anomalies",
            "preferred_tools": ["python_analysis"],
            "require_approval": False,
        }
        res = await client.post("/api/tasks", json=payload)
        assert res.status_code == 201
        data = res.json()
        assert "id" in data
        assert data["goal"] == payload["goal"]
        assert data["status"] == "PENDING"
        task_id = data["id"]

        # 2. List Tasks
        res_list = await client.get("/api/tasks")
        assert res_list.status_code == 200
        tasks = res_list.json()
        assert any(t["id"] == task_id for t in tasks)

        # 3. Get Task Detail
        res_detail = await client.get(f"/api/tasks/{task_id}")
        assert res_detail.status_code == 200
        detail = res_detail.json()
        assert detail["id"] == task_id
        assert len(detail["events"]) >= 1
        assert detail["events"][0]["event_type"] == "TASK_CREATED"

        # 4. Get Task Events
        res_events = await client.get(f"/api/tasks/{task_id}/events")
        assert res_events.status_code == 200
        events = res_events.json()
        assert len(events) >= 1

        # 5. Cancel Task
        res_cancel = await client.post(f"/api/tasks/{task_id}/cancel")
        assert res_cancel.status_code == 200
        cancelled = res_cancel.json()
        assert cancelled["status"] == "CANCELLED"
