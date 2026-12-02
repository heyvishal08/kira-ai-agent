"""
GitHub Codebase Inspection Tool for KIRA.

Reads a public repository through the GitHub REST API: metadata, language mix,
top-level layout and dependency manifests. Technical-debt items are derived from
what is actually present or missing (tests, CI, licence, lockfiles...).
Set GITHUB_TOKEN to raise the unauthenticated rate limit (60 requests/hour).
"""

import re
from typing import Any, Dict, List, Optional, Tuple

import httpx
from pydantic import BaseModel, Field

from backend.app.core.config import settings
from backend.app.models.enums import ActionRiskLevel, ToolCategory
from backend.app.models.schemas import ToolResultSchema
from backend.app.tools.base import BaseTool

API = "https://api.github.com"
_REPO_RE = re.compile(r"(?:github\.com/)?([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?:[/#?].*)?$")

MANIFESTS = {
    "requirements.txt": "Python (pip)",
    "pyproject.toml": "Python (pyproject)",
    "Pipfile": "Python (pipenv)",
    "package.json": "JavaScript/TypeScript (npm)",
    "go.mod": "Go modules",
    "Cargo.toml": "Rust (cargo)",
    "pom.xml": "Java (Maven)",
    "build.gradle": "Java/Kotlin (Gradle)",
    "Gemfile": "Ruby (bundler)",
}
LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Pipfile.lock", "Cargo.lock", "go.sum"}


def parse_repo(text: str) -> Optional[Tuple[str, str]]:
    """Extracts (owner, repo) from a URL or 'owner/repo' string, or from free text containing a GitHub URL."""
    url = re.search(r"github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", text or "")
    candidate = url.group(0) if url else (text or "").strip()
    m = _REPO_RE.match(candidate)
    if not m or m.group(1).lower() in {"http:", "https:"}:
        return None
    return m.group(1), m.group(2)


def derive_debt_items(names: set, dirs: set, repo: Dict[str, Any]) -> List[Dict[str, str]]:
    """Turns observed repository facts into technical-debt findings."""
    items = []
    lower = {n.lower() for n in names}
    lower_dirs = {d.lower() for d in dirs}
    if not ({"tests", "test", "__tests__", "spec"} & lower_dirs):
        items.append({"severity": "Medium", "issue": "No top-level test directory found.",
                      "recommendation": "Add an automated test suite (e.g. tests/) and run it in CI."})
    if ".github" not in lower_dirs:
        items.append({"severity": "Medium", "issue": "No .github directory, so no GitHub Actions CI workflows.",
                      "recommendation": "Add a CI workflow that installs dependencies and runs tests on each push."})
    if not repo.get("license"):
        items.append({"severity": "Low", "issue": "No licence detected.",
                      "recommendation": "Add a LICENSE file so others know how they may use the code."})
    if not any(n.startswith("readme") for n in lower):
        items.append({"severity": "Low", "issue": "No README at the repository root.",
                      "recommendation": "Add a README describing setup and usage."})
    if "package.json" in lower and not (LOCKFILES & lower):
        items.append({"severity": "Low", "issue": "package.json present without a lockfile.",
                      "recommendation": "Commit a lockfile for reproducible installs."})
    if repo.get("open_issues_count", 0) > 50:
        items.append({"severity": "Low", "issue": f"{repo['open_issues_count']} open issues/PRs.",
                      "recommendation": "Triage and close stale issues."})
    return items


class GitHubInput(BaseModel):
    repo_url: str = Field(..., description="GitHub repository URL or 'owner/repo' identifier")
    inspect_type: Optional[str] = Field(default="overview", description="overview, dependencies, or tech_debt")


class GitHubTool(BaseTool):
    name = "github_analyzer"
    description = "Inspects a public GitHub repository: languages, layout, dependency manifests and technical-debt signals."
    category = ToolCategory.CODE
    risk_level = ActionRiskLevel.READ
    timeout_seconds = 25
    input_model = GitHubInput

    async def _get(self, client: httpx.AsyncClient, path: str) -> Any:
        res = await client.get(f"{API}{path}")
        if res.status_code == 404:
            raise LookupError("Repository not found or private")
        if res.status_code == 403:
            raise PermissionError("GitHub API rate limit reached; set GITHUB_TOKEN")
        res.raise_for_status()
        return res.json()

    async def execute(self, task_id: str, params: Dict[str, Any]) -> ToolResultSchema:
        parsed = parse_repo(params.get("repo_url", ""))
        if not parsed:
            return ToolResultSchema(
                tool_name=self.name,
                status="failed",
                error="No GitHub repository given. Include a URL like https://github.com/owner/repo in the request.",
            )
        owner, name = parsed
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "KIRA-agent"}
        if settings.GITHUB_TOKEN:
            headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"

        try:
            async with httpx.AsyncClient(timeout=10.0, headers=headers, follow_redirects=True) as client:
                repo = await self._get(client, f"/repos/{owner}/{name}")
                languages = await self._get(client, f"/repos/{owner}/{name}/languages")
                contents = await self._get(client, f"/repos/{owner}/{name}/contents")
        except (LookupError, PermissionError) as exc:
            return ToolResultSchema(tool_name=self.name, status="failed", error=f"{owner}/{name}: {exc}")
        except Exception as exc:
            return ToolResultSchema(tool_name=self.name, status="failed", error=f"GitHub API error: {exc}")

        total = sum(languages.values()) or 1
        lang_pct = {k: f"{v / total * 100:.0f}%" for k, v in sorted(languages.items(), key=lambda kv: -kv[1])[:6] if v / total >= 0.01}
        names = {c["name"] for c in contents if c.get("type") == "file"}
        dirs = {c["name"] for c in contents if c.get("type") == "dir"}
        manifests = {n: MANIFESTS[n] for n in names if n in MANIFESTS}
        debt = derive_debt_items(names, dirs, repo)
        url = repo.get("html_url", f"https://github.com/{owner}/{name}")

        output = {
            "repository": f"{owner}/{name}",
            "url": url,
            "description": repo.get("description"),
            "stars": repo.get("stargazers_count"),
            "default_branch": repo.get("default_branch"),
            "last_push": repo.get("pushed_at"),
            "license": (repo.get("license") or {}).get("spdx_id"),
            "primary_languages": lang_pct,
            "top_level_dirs": sorted(dirs),
            "top_level_files": sorted(names),
            "dependency_manifests": manifests,
            "technical_debt_items": debt,
        }
        evidence = [
            {
                "source_type": "web",
                "title": f"GitHub: {owner}/{name}",
                "url": url,
                "snippet": (
                    f"Languages: {', '.join(f'{k} {v}' for k, v in lang_pct.items()) or 'n/a'}. "
                    f"Top-level folders: {', '.join(sorted(dirs)[:8]) or 'none'}. "
                    f"Manifests: {', '.join(manifests) or 'none'}. {len(debt)} technical-debt signals found."
                ),
                "confidence_score": 1.0,
            }
        ]
        return ToolResultSchema(tool_name=self.name, status="success", output=output, evidence_extracted=evidence)
