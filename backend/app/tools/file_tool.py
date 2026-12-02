"""
File Analysis Tool for KIRA.
Inspects uploaded datasets and documents, determines schemas, and extracts structural metadata.
"""

import json
from pathlib import Path
from typing import Any, Dict, Optional
import pandas as pd
from pydantic import BaseModel, Field

from backend.app.core.config import settings
from backend.app.models.enums import ToolCategory, ActionRiskLevel
from backend.app.models.schemas import ToolResultSchema
from backend.app.tools.base import BaseTool


class FileAnalysisInput(BaseModel):
    file_path: Optional[str] = Field(default=None, description="Absolute or relative path to file")
    file_id: Optional[str] = Field(default=None, description="Database document ID or filename")


class FileAnalysisTool(BaseTool):
    name = "file_analyzer"
    description = "Inspects uploaded datasets and files, determines formats, schema, and sample data."
    category = ToolCategory.FILE_SYSTEM
    risk_level = ActionRiskLevel.READ
    timeout_seconds = 20
    input_model = FileAnalysisInput

    async def execute(self, task_id: str, params: Dict[str, Any]) -> ToolResultSchema:
        raw_path = params.get("file_path") or params.get("file_id") or ""
        
        # Resolve file path
        path = Path(raw_path)
        if not path.is_absolute():
            # Check uploads directory
            potential = settings.uploads_dir / raw_path
            if potential.exists():
                path = potential
            else:
                # Search for match in uploads
                matches = list(settings.uploads_dir.glob(f"*{raw_path}*"))
                if matches:
                    path = matches[0]

        if not path.exists() or not raw_path:
            from backend.app.services.sample_data import SALES_CSV, ensure_sample_files, resolve_dataset
            if raw_path:
                found = resolve_dataset(raw_path)
            else:
                # No file named in the request: inspect the bundled sample dataset.
                ensure_sample_files()
                found = resolve_dataset(SALES_CSV)
            if found is None:
                return ToolResultSchema(
                    tool_name=self.name,
                    status="failed",
                    error=f"File '{raw_path or '(none given)'}' was not found. Upload it on the Documents page first.",
                )
            path = found

        suffix = path.suffix.lower()
        evidence = []

        try:
            if suffix == ".csv":
                df = pd.read_csv(path, nrows=5000)
                stats = {
                    "file_name": path.name,
                    "file_format": "CSV",
                    "rows": len(df),
                    "columns": list(df.columns),
                    "column_types": {col: str(dtype) for col, dtype in df.dtypes.items()},
                    "missing_values": int(df.isnull().sum().sum()),
                    "sample_records": df.head(3).to_dict(orient="records"),
                }
                evidence.append({
                    "source_type": "document",
                    "title": path.name + (" (bundled sample data)" if path.name == "sales_q3.csv" else ""),
                    "snippet": f"Dataset {path.name} contains {len(df)} rows across {len(df.columns)} columns: {', '.join(df.columns[:6])}.",
                    "confidence_score": 1.0,
                })
                return ToolResultSchema(tool_name=self.name, status="success", output=stats, evidence_extracted=evidence)

            elif suffix == ".json":
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                stats = {
                    "file_name": path.name,
                    "file_format": "JSON",
                    "item_count": len(data) if isinstance(data, list) else len(data.keys()),
                    "sample": data[:2] if isinstance(data, list) else list(data.keys())[:10],
                }
                evidence.append({
                    "source_type": "document",
                    "title": path.name + (" (bundled sample data)" if path.name == "sales_q3.csv" else ""),
                    "snippet": f"JSON data structure loaded with {stats['item_count']} entries.",
                    "confidence_score": 1.0,
                })
                return ToolResultSchema(tool_name=self.name, status="success", output=stats, evidence_extracted=evidence)

            else:
                stats = {
                    "file_name": path.name,
                    "file_format": suffix.replace(".", "").upper(),
                    "size_bytes": path.stat().st_size,
                }
                return ToolResultSchema(tool_name=self.name, status="success", output=stats)

        except Exception as exc:
            return ToolResultSchema(tool_name=self.name, status="failed", error=f"File inspection error: {exc}")
