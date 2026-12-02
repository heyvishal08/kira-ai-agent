"""
Web Research Tool for KIRA.
Executes live search queries, scrapes relevant snippets, and preserves authentic citations and source URLs.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import httpx
from pydantic import BaseModel, Field

from backend.app.core.config import settings
from backend.app.models.enums import ToolCategory, ActionRiskLevel
from backend.app.models.schemas import ToolResultSchema
from backend.app.tools.base import BaseTool


class WebSearchInput(BaseModel):
    query: str = Field(..., description="Target search query or research topic")
    max_results: Optional[int] = Field(default=5, description="Maximum number of web sources to return")
    context_query: Optional[str] = Field(default=None, description="Optional broader query (e.g. the user's goal) searched as well")


class WebSearchTool(BaseTool):
    name = "web_search"
    description = "Searches the web for recent data, industry trends, and extracts cited snippets with source URLs."
    category = ToolCategory.RESEARCH
    risk_level = ActionRiskLevel.READ
    timeout_seconds = 20
    input_model = WebSearchInput

    async def execute(self, task_id: str, params: Dict[str, Any]) -> ToolResultSchema:
        query = params.get("query", "")
        max_results = params.get("max_results", 5) or 5
        queries = [query] + [q for q in [params.get("context_query")] if q and q != query]

        results: List[Dict[str, Any]] = []
        providers_tried: List[str] = []
        for name, provider in (
            ("tavily", self._search_tavily),
            ("duckduckgo", self._search_duckduckgo),
            ("wikipedia", self._search_wikipedia),
        ):
            if name == "tavily" and not settings.TAVILY_API_KEY:
                continue
            providers_tried.append(name)
            merged: Dict[str, Dict[str, Any]] = {}
            for q in queries:
                try:
                    found = await provider(q, max_results)
                except Exception:
                    found = []
                for r in found:
                    merged.setdefault(r["url"], r)
            # Results found by several queries are the most relevant; keep the best few.
            results = sorted(merged.values(), key=lambda r: -r["relevance_score"])[:max_results]
            if results:
                break

        if not results:
            return ToolResultSchema(
                tool_name=self.name,
                status="failed",
                error=f"No web results found (tried: {', '.join(providers_tried)}). Check network access or set TAVILY_API_KEY.",
                output={"query": query, "sources_found": 0, "results": []},
            )

        evidence = [
            {
                "source_type": "web",
                "title": r["title"],
                "url": r["url"],
                "snippet": r["snippet"],
                "confidence_score": r["relevance_score"],
            }
            for r in results
        ]
        return ToolResultSchema(
            tool_name=self.name,
            status="success",
            output={
                "query": query,
                "provider": results[0]["source"],
                "sources_found": len(results),
                "results": results,
            },
            evidence_extracted=evidence,
        )

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    async def _search_tavily(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        async with httpx.AsyncClient(timeout=10.0) as client:
            res = await client.post(
                "https://api.tavily.com/search",
                json={"api_key": settings.TAVILY_API_KEY, "query": query, "max_results": max_results},
            )
            res.raise_for_status()
            return [
                {
                    "title": r.get("title", "")[:120],
                    "url": r.get("url", ""),
                    "source": "Tavily",
                    "snippet": (r.get("content") or "")[:500],
                    "timestamp": self._now(),
                    "relevance_score": round(float(r.get("score", 0.8)), 2),
                }
                for r in res.json().get("results", [])
                if r.get("url")
            ]

    async def _search_duckduckgo(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """DuckDuckGo Instant Answer API: returns topic summaries, often empty for long queries."""
        async with httpx.AsyncClient(timeout=5.0) as client:
            res = await client.get(
                "https://api.duckduckgo.com/",
                params={"q": query, "format": "json", "no_html": 1, "skip_disambig": 1},
            )
            if res.status_code != 200:
                return []
            data = res.json()
        results: List[Dict[str, Any]] = []
        if data.get("AbstractText") and data.get("AbstractURL"):
            results.append({
                "title": data.get("Heading") or query[:80],
                "url": data["AbstractURL"],
                "source": "DuckDuckGo",
                "snippet": data["AbstractText"][:500],
                "timestamp": self._now(),
                "relevance_score": 0.9,
            })
        for t in data.get("RelatedTopics", []):
            if len(results) >= max_results:
                break
            if isinstance(t, dict) and t.get("Text") and t.get("FirstURL"):
                results.append({
                    "title": t["Text"].split(" - ")[0][:80],
                    "url": t["FirstURL"],
                    "source": "DuckDuckGo",
                    "snippet": t["Text"][:500],
                    "timestamp": self._now(),
                    "relevance_score": 0.8,
                })
        return results

    async def _search_wikipedia(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Wikipedia full-text search: keyless and reliable, good for background research."""
        import re

        # Long instructions make poor search queries; keep the content words.
        stop = {
            "the", "a", "an", "and", "or", "of", "in", "on", "for", "to", "with", "by", "from", "about", "into",
            "it", "its", "is", "are", "be", "how", "what", "which", "why", "that", "this", "these", "their",
            "cite", "source", "sources", "research", "identify", "current", "most", "find", "compile", "report",
            "search", "web", "online", "look", "up", "gather", "collect", "retrieve", "fetch", "obtain", "get",
            "authoritative", "credible", "reliable", "relevant", "recent", "latest", "information", "info",
            "articles", "article", "explain", "explaining", "describe", "describing", "define", "definition",
            "overview", "summary", "summarize", "details", "detailed", "provide", "using", "use", "including",
            "step", "query", "results", "data", "regarding", "related", "topic", "then", "also", "both",
            "reputable", "explaining", "explains", "mechanisms", "mechanism", "role", "concept", "concise",
            "generate", "generating", "summarizing", "write", "writing", "help", "helps", "does", "do", "can",
        }
        words = [w for w in re.findall(r"[A-Za-z0-9+#]+", query) if w.lower() not in stop]
        hits: List[Dict[str, Any]] = []
        headers = {"User-Agent": "KIRA-agent/1.0 (+https://www.mediawiki.org/wiki/API:Etiquette)"}
        async with httpx.AsyncClient(timeout=6.0, headers=headers) as client:
            # Wikipedia matches all terms, so widen the query if a long one finds nothing.
            for n in (8, 5, 3):
                search = " ".join(words[:n]) or query
                res = await client.get(
                    "https://en.wikipedia.org/w/api.php",
                    params={"action": "query", "list": "search", "srsearch": search,
                            "format": "json", "srlimit": max_results},
                )
                if res.status_code != 200:
                    return []
                hits = res.json().get("query", {}).get("search", [])
                if hits or len(words) <= n:
                    break
        results = []
        for i, h in enumerate(hits):
            snippet = re.sub(r"<[^>]+>", "", h.get("snippet", ""))
            title = h.get("title", "")
            results.append({
                "title": f"{title} - Wikipedia",
                "url": "https://en.wikipedia.org/wiki/" + title.replace(" ", "_"),
                "source": "Wikipedia",
                "snippet": snippet,
                "timestamp": self._now(),
                "relevance_score": round(max(0.5, 0.9 - i * 0.08), 2),
            })
        return results
