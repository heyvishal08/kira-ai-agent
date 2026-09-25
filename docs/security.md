# KIRA Security Architecture & Hardening

---

## 1. Controlled Python Sandbox

- Code executed via isolated subprocesses with timeout caps (`settings.PYTHON_EXECUTION_TIMEOUT_SECONDS`).
- Environment variables are scrubbed to prevent leaking system keys.
- AST and token scanning proactively blocks:
  - `import os`, `import subprocess`, `import sys`, `import socket`, `import shutil`
  - `eval()`, `exec()`, `__import__()`, `os.system`

---

## 2. SQL Safety & Read-Only Invariants

- By default, all SQL operations are locked to read-only `SELECT` queries.
- Destructive statements are parsed and blocked:
  `DROP`, `DELETE`, `TRUNCATE`, `ALTER`, `UPDATE`, `INSERT`, `GRANT`, `REVOKE`.
- Multi-statement injections (semicolon delimited attacks) are detected and rejected.

---

## 3. Human Approval Gates

- Sensitive actions requiring external system side effects or persistent mutations halt execution in `WAITING_FOR_APPROVAL`.
- Execution does not proceed until explicitly approved by the human operator via REST API / UI action.

---

## 4. Secret Hygiene

- Zero API keys or database credentials are exposed to frontend clients.
- Telemetry endpoints (`/api/health`, `/api/tools`) mask and sanitize connection details.
