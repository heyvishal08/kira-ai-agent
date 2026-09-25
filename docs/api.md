# KIRA REST & SSE Streaming API Reference

Interactive OpenAPI documentation is available locally at: `http://localhost:8000/api/docs`.

---

## 1. System Endpoints

### `GET /api/health`
Returns telemetry status, active database dialect, and LLM provider readiness.

---

## 2. Tasks Endpoints

### `POST /api/tasks`
Creates a new task and dispatches background execution.
```json
{
  "goal": "Analyze sales_q3.csv and identify revenue drop causes.",
  "preferred_tools": ["python_analysis", "report_generator"],
  "require_approval": false
}
```

### `GET /api/tasks`
Lists all recent tasks ordered chronologically.

### `GET /api/tasks/{task_id}`
Retrieves full task details including steps, observations, verification results, sources, and artifacts.

### `POST /api/tasks/{task_id}/cancel`
Cancels an active execution in the background manager.

### `GET /api/tasks/{task_id}/stream`
Subscribes to live Server-Sent Events (SSE) streaming real-time event updates:
- Event: `task_event`
- Event: `task_finished`

### `POST /api/tasks/{task_id}/approve`
Approves a task waiting in `WAITING_FOR_APPROVAL`.

### `POST /api/tasks/{task_id}/reject`
Rejects a task waiting in `WAITING_FOR_APPROVAL`.

---

## 3. Documents & RAG Endpoints

### `POST /api/documents/upload`
Uploads a document (multipart/form-data) for analysis or RAGForge indexing.

### `GET /api/documents`
Lists uploaded and indexed documents.

### `DELETE /api/documents/{id}`
Deletes a document and clears associated vector chunks.

---

## 4. Tools & Evaluations

### `GET /api/tools`
Returns definitions, categories, and permission levels for all 7 registered tools.

### `GET /api/evaluations`
Returns evaluation test suite scenarios and benchmark results.
