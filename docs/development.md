# KIRA Local Development Guide

---

## 1. Prerequisites

- Python 3.11+
- Node.js 18+ (Node 20+ recommended)
- Optional: Docker & Docker Compose (for PostgreSQL + pgvector)

---

## 2. Fast Local Setup (Zero External Dependencies)

1. Clone repository:
   ```bash
   git clone https://github.com/your-org/kira.git
   cd kira
   ```

2. Environment configuration:
   ```bash
   cp .env.example .env
   # Add your GROQ_API_KEY
   ```

3. Backend Setup:
   ```bash
   python -m venv backend/.venv
   # Windows:
   backend\.venv\Scripts\pip install -r backend/requirements.txt
   # Linux/macOS:
   source backend/.venv/bin/activate && pip install -r backend/requirements.txt
   ```

4. Frontend Setup:
   ```bash
   cd frontend
   npm install
   cd ..
   ```

---

## 3. Running Dev Servers

- **Option A: PowerShell Dev Script (Windows)**:
  ```powershell
  .\scripts\dev.ps1
  ```

- **Option B: Manual Terminal Execution**:
  - Terminal 1 (Backend):
    ```bash
    backend\.venv\Scripts\python -m uvicorn backend.app.main:app --reload --port 8000
    ```
  - Terminal 2 (Frontend):
    ```bash
    cd frontend && npm run dev
    ```

Access the UI at `http://localhost:3000` and API docs at `http://localhost:8000/api/docs`.

---

## 4. Running Tests & Benchmarks

```bash
# Run pytest test suite
backend\.venv\Scripts\pytest -v backend/tests

# Run benchmark evaluations
backend\.venv\Scripts\python evaluation/evaluators/benchmark_runner.py

# Test frontend production build
cd frontend && npm run build
```
