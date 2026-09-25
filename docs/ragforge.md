# RAGForge Retrieval Subsystem

> **Pipeline**: Documents ➔ Parser ➔ Cleaner ➔ Chunker ➔ Embeddings ➔ Vector Store ➔ Retriever ➔ Citations

---

## 1. Document Ingestion Pipeline

RAGForge ingests structured and unstructured documents:
- **PDF**: Page-by-page text extraction via `pypdf`, preserving exact page number provenance.
- **DOCX**: Hierarchical section and paragraph extraction via `python-docx`.
- **Markdown / TXT**: Paragraph and heading segmentation.
- **CSV**: Tabular row records with column name-value pairs.
- **JSON**: Structured object and list serialization.

---

## 2. Sliding Window Chunker

```python
chunker = DocumentChunker(chunk_size=500, chunk_overlap=80)
```
- Preserves context across chunk boundaries while preventing runaway token consumption.
- Retains `page_number`, `section`, and `char_count` metadata in every chunk.

---

## 3. Embedding Provider Abstraction

Vector representations are decoupled behind the `EmbeddingProvider` protocol:
- **Production**: Groq / OpenAI dense embeddings with PostgreSQL + pgvector indexing.
- **Local / Zero-Dependency**: Deterministic `LocalSemanticEmbedding` (384 dimensions) using normalized semantic n-grams, enabling instant testing without external network dependencies.

---

## 4. Grounded Citations

Every retrieved piece of evidence emitted into the task state retains strict provenance:
```
[Annual_Report_2025.pdf — Page 47, Chunk #chunk_183]
```
KIRA's Critic Agent strictly prohibits citations that cannot be mapped back to retrieved chunks in the database.
