"""
Integration tests for Documents API endpoints and upload validation.
"""

import pytest
import httpx
from backend.app.main import app


@pytest.mark.asyncio
async def test_document_lifecycle():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        # 1. Upload a valid test text document
        file_content = b"KIRA Autonomous Task Engine Test File.\nRevenue reached $10M in Q2."
        files = {"file": ("test_doc.txt", file_content, "text/plain")}
        res = await client.post("/api/documents/upload", files=files)
        assert res.status_code == 201
        doc_data = res.json()
        assert doc_data["original_filename"] == "test_doc.txt"
        doc_id = doc_data["id"]

        # 2. Get Document Detail
        res_get = await client.get(f"/api/documents/{doc_id}")
        assert res_get.status_code == 200
        assert res_get.json()["id"] == doc_id

        # 3. List Documents
        res_list = await client.get("/api/documents")
        assert res_list.status_code == 200
        assert any(d["id"] == doc_id for d in res_list.json())

        # 4. Reject unsupported file extension
        invalid_files = {"file": ("script.exe", b"binary", "application/x-msdownload")}
        res_invalid = await client.post("/api/documents/upload", files=invalid_files)
        assert res_invalid.status_code == 400

        # 5. Delete Document
        res_del = await client.delete(f"/api/documents/{doc_id}")
        assert res_del.status_code == 204

        # 6. Verify deleted
        res_check = await client.get(f"/api/documents/{doc_id}")
        assert res_check.status_code == 404
