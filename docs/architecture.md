# KIRA System Architecture

> **Product**: KIRA — Evidence-First Autonomous AI Task Agent  
> **Tagline**: Plan. Execute. Verify. Deliver.  
> **Philosophy**: Evidence-first, verifiable execution traces, zero hallucinated claims, structured autonomy.

---

## 1. High-Level System Architecture

KIRA operates as an orchestrated, state-machine driven autonomous agent platform. It replaces opaque single-prompt LLM wrappers with a verifiable, multi-step execution loop where every claim is backed by traceable evidence (files, SQL rows, web extracts, code output, or chunk citations).

```mermaid
flowchart TD
    User([User Goal]) --> API[FastAPI Gateway / SSE Stream]
    API --> Orchestrator[Agent Orchestrator]
    
    subgraph Execution Loop
        Orchestrator --> Intent[Intent Analyzer]
        Intent --> Planner[Structured Planner]
        Planner --> ToolSelector[Tool Selector]
        ToolSelector --> PermissionGate{Permission Gateway}
        
        PermissionGate -- Approved / Auto --> Executor[Tool Executor]
        PermissionGate -- Needs Approval --> ApprovalQueue[Human Approval Gateway]
        ApprovalQueue --> Executor
        
        Executor --> ToolRegistry[(Tool Registry)]
        ToolRegistry --> Tools[Python / SQL / RAGForge / WebSearch / File / GitHub / Report]
        Tools --> Observation[Structured Observation & State]
        
        Observation --> Verifier[Critic / Verification Engine]
        Verifier -- PASS --> Synthesizer[Response Synthesizer]
        Verifier -- RETRY --> Recovery[Recovery Manager]
        Recovery --> Planner
        Verifier -- FAIL --> FailureHandler[Graceful Failure Handler]
    end

    Observation --> Memory[Memory Manager]
    Memory --> TaskState[(Task State & DB Logs)]
    Synthesizer --> FinalDelivery([Verifiable Result & Evidence Trace])
```

---

## 2. Core Execution State Machine

Every task has explicit, persisted lifecycle states. The state machine guarantees deterministic progression and supports asynchronous polling or real-time Server-Sent Events (SSE).

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> PLANNING: Task dispatched
    PLANNING --> EXECUTING: Direct execution
    PLANNING --> WAITING_FOR_APPROVAL: Protected tool / external action
    WAITING_FOR_APPROVAL --> EXECUTING: User approved
    WAITING_FOR_APPROVAL --> CANCELLED: User rejected
    EXECUTING --> VERIFYING: Step completed
    VERIFYING --> EXECUTING: Next step pending
    VERIFYING --> RETRYING: Failure or verification check failed
    RETRYING --> EXECUTING: Retry attempt under threshold
    RETRYING --> FAILED: Retry threshold exceeded
    VERIFYING --> COMPLETED: All steps verified & synthesized
    EXECUTING --> FAILED: Unrecoverable error
    COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

---

## 3. Core Component Responsibilities

| Component | Responsibility |
| :--- | :--- |
| **Agent Orchestrator** | Top-level lifecycle coordinator. Manages task state, event dispatching, and agent coordination. |
| **Intent Analyzer** | Evaluates user objectives, detects input modalities (documents, databases, code), and determines single vs. multi-agent pathways. |
| **Planner** | Decomposes complex goals into typed, ordered execution steps with expected inputs/tools. Simple queries bypass multi-step overhead. |
| **Tool Registry** | Central catalog of vetted tools exposing typed Pydantic schemas, timeouts, permission levels, and validation logic. |
| **Tool Executor** | Sandboxed execution harness with timeout enforcement, resource boundaries, and structured error capture. |
| **Human-in-the-Loop Gateway** | Intercepts operations requiring elevated privileges (external notifications, persistent mutations) and halts for explicit user approval. |
| **RAGForge Subsystem** | Document ingestion, parser, chunker, vector indexing with pgvector (and deterministic semantic hashing fallback), and metadata-grounded retriever. |
| **Verification Engine** | Critic agent that checks evidence consistency, source grounding, numerical validity, and goal fulfillment. |
| **Recovery Manager** | Classifies execution faults, adapts parameter payloads, and initiates bounded retries without infinite loops. |
| **Response Synthesizer** | Aggregates verified tool observations into executive reports, key findings, and verifiable citations. |
| **Memory Manager** | Three-tier memory: Short-term conversation buffer, Task execution working memory, and Policy-gated Long-term memory. |

---

## 4. LLM & Embeddings Abstraction Layer

KIRA isolates all external AI model communication behind modular provider interfaces:

```
LLMProvider (Protocol)
├── GroqProvider (Llama 3.3 70B Versatile, Llama 3.1 8B Instant)
├── OpenAIProvider (Future plug-in)
└── LocalMockProvider (Unit testing & offline verification)

EmbeddingProvider (Protocol)
├── LocalSemanticEmbedding (Zero-key deterministic semantic representations)
├── GroqEmbedding (When supported)
└── OpenAIEmbedding (Plug-in ready)
```

No hardcoded API endpoints, model identifiers, or vendor-specific parameter names exist within agent orchestration code.

---

## 5. Security & Isolation Boundaries

1. **Python Sandbox**: Isolated local subprocess execution with strict timeouts (15s default), memory thresholds, restricted environment variables, and blocked dangerous sys calls.
2. **SQL Safety**: Strict read-only mode (`SELECT` queries only). AST parsing blocks `DROP`, `DELETE`, `TRUNCATE`, `ALTER`, `UPDATE`, `INSERT`.
3. **No Shell Execution**: General arbitrary shell execution is blocked entirely.
4. **Secret Hygiene**: Zero client-side API exposure. Sensitive environment variables are masked in all audit logs.
5. **No Fake Evidence**: KIRA rejects hallucinated citations. If evidence is absent, the system explicitly reports `"Insufficient evidence"`.
