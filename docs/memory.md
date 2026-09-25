# KIRA Memory Architecture & Policy Gate

---

## 1. Three Memory Layers

1. **Short-Term Memory**:
   - In-memory conversation buffer tracking dialog history and immediate instructions.
   - Cleared or archived upon task session termination.

2. **Task Working Memory**:
   - Intermediate execution scratchpad storing observations, intermediate dataframe metrics, retrieved row counts, and plan states.

3. **Policy-Gated Long-Term Memory**:
   - Persistent store (PostgreSQL / SQLite `memories` table) for verified facts and explicit user preferences.

---

## 2. Memory Policy Gate

The LLM is strictly prohibited from writing unvalidated tokens into permanent memory. Every candidate memory proposal must pass the `MemoryPolicy` validator:

```
Agent Candidate Proposal
           ↓
   MemoryPolicy.evaluate(key, content)
           ├── [FAIL: Prohibited patterns (keys, tokens, passwords)] ──→ REJECT
           └── [PASS: Verified preference / domain knowledge] ─────────→ PERSIST IN DB
```
