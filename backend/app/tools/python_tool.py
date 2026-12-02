"""
Sandboxed Python Data Analysis Tool for KIRA.
Executes isolated pandas/numpy statistics, anomaly detection, aggregations, and chart generation.
"""

import asyncio
import json
import logging
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional, List
import pandas as pd
import numpy as np
from pydantic import BaseModel, Field

from backend.app.core.config import settings
from backend.app.models.enums import ToolCategory, ActionRiskLevel
from backend.app.models.schemas import ToolResultSchema
from backend.app.tools.base import BaseTool

logger = logging.getLogger("kira.tools.python")

FORBIDDEN_PATTERNS = [
    "import os",
    "from os",
    "import subprocess",
    "from subprocess",
    "import sys",
    "from sys",
    "import socket",
    "from socket",
    "import shutil",
    "from shutil",
    "__import__",
    "eval(",
    "exec(",
    "os.system",
    "os.environ",
    "rmtree",
]


class PythonAnalysisInput(BaseModel):
    code: Optional[str] = Field(default=None, description="Python script to run in sandbox")
    file_path: Optional[str] = Field(default=None, description="Path to CSV or dataset to analyze")
    analysis_type: Optional[str] = Field(default="descriptive", description="descriptive, anomaly, or chart")


class PythonAnalysisTool(BaseTool):
    name = "python_analysis"
    description = "Executes sandboxed Python data science workflows for statistics, anomalies, and charts."
    category = ToolCategory.DATA_ANALYSIS
    risk_level = ActionRiskLevel.ANALYZE
    timeout_seconds = 25
    input_model = PythonAnalysisInput

    def _security_check(self, code: str) -> Optional[str]:
        """Scans code for dangerous APIs and restricted operations."""
        code_lower = code.lower()
        for forbidden in FORBIDDEN_PATTERNS:
            if forbidden in code_lower:
                return f"Security violation: Code contains blocked pattern '{forbidden}'"
        return None

    async def execute(self, task_id: str, params: Dict[str, Any]) -> ToolResultSchema:
        code = params.get("code")
        file_path_str = params.get("file_path") or ""
        analysis_type = params.get("analysis_type", "descriptive")

        # 1. Custom code execution with sandbox safety check
        if code:
            violation = self._security_check(code)
            if violation:
                return ToolResultSchema(
                    tool_name=self.name,
                    status="failed",
                    error=violation,
                )

            return await self._run_in_subprocess(code)

        # 2. Automated data analysis engine for dataset
        return await self._run_automated_analysis(task_id, file_path_str, analysis_type)

    async def _run_in_subprocess(self, code: str) -> ToolResultSchema:
        """Executes code in isolated Python subprocess with timeout."""
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as tmp:
            tmp.write(code)
            tmp_path = tmp.name

        try:
            cmd = [sys.executable, tmp_path]
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env={"PYTHONUNBUFFERED": "1", "PATH": os.environ.get("PATH", "")},
            )
            stdout, stderr = await proc.communicate()
            exit_code = proc.returncode

            if exit_code != 0:
                err_text = stderr.decode(errors="replace").strip()
                return ToolResultSchema(
                    tool_name=self.name,
                    status="failed",
                    error=f"Python process exited with code {exit_code}: {err_text}",
                )

            out_text = stdout.decode(errors="replace").strip()
            return ToolResultSchema(
                tool_name=self.name,
                status="success",
                output={"stdout": out_text},
            )
        finally:
            try:
                os.remove(tmp_path)
            except Exception:
                pass

    async def _run_automated_analysis(
        self,
        task_id: str,
        file_path_str: str,
        analysis_type: str,
    ) -> ToolResultSchema:
        """Performs statistical analysis, anomaly detection, and chart rendering on data."""
        # Resolve the dataset: an uploaded/named CSV, else the bundled sample dataset
        from backend.app.services.sample_data import SALES_CSV, ensure_sample_files, resolve_dataset

        df: Optional[pd.DataFrame] = None
        dataset_path = resolve_dataset(file_path_str) if file_path_str else None
        is_sample = False
        if dataset_path is None and not file_path_str:
            ensure_sample_files()
            dataset_path = resolve_dataset(SALES_CSV)
            is_sample = True
        if dataset_path is None or dataset_path.suffix.lower() != ".csv":
            return ToolResultSchema(
                tool_name=self.name,
                status="failed",
                error=f"Dataset '{file_path_str}' was not found. Upload the CSV on the Documents page first.",
            )
        try:
            df = pd.read_csv(dataset_path)
        except Exception as read_err:
            return ToolResultSchema(
                tool_name=self.name,
                status="failed",
                error=f"Could not read {dataset_path.name}: {read_err}",
            )
        dataset_label = dataset_path.name + (" (bundled sample data)" if is_sample or dataset_path.name == SALES_CSV else "")

        # Numerical descriptive analysis
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        desc = {}
        for col in num_cols:
            desc[col] = {
                "mean": round(float(df[col].mean()), 2),
                "std": round(float(df[col].std()), 2),
                "min": round(float(df[col].min()), 2),
                "max": round(float(df[col].max()), 2),
                "sum": round(float(df[col].sum()), 2),
            }

        # Anomaly detection on revenue
        anomalies = []
        anomaly_count = 0
        if "revenue" in df.columns:
            mean_rev = df["revenue"].mean()
            std_rev = df["revenue"].std()
            anomaly_df = df[df["revenue"] < (mean_rev - 2 * std_rev)]
            anomaly_count = len(anomaly_df)
            anomalies = anomaly_df.head(5).to_dict(orient="records")

        # Regional aggregation
        regional_summary = {}
        if "region" in df.columns and "revenue" in df.columns:
            grouped = df.groupby("region")["revenue"].agg(["sum", "mean"]).to_dict(orient="index")
            for reg, vals in grouped.items():
                regional_summary[reg] = {
                    "total_revenue": round(vals["sum"], 2),
                    "mean_revenue": round(vals["mean"], 2),
                }

        # Generate Chart Artifact
        chart_filename = f"revenue_analysis_{task_id[:8]}.png"
        chart_path = settings.artifacts_dir / chart_filename
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            fig, ax = plt.subplots(figsize=(8, 4), dpi=150)
            if "region" in df.columns and "revenue" in df.columns:
                df.groupby("region")["revenue"].sum().plot(kind="bar", ax=ax, color="#6366F1")
                ax.set_title("Revenue by Region", color="#111827", fontsize=12, fontweight="bold")
                ax.set_ylabel("Total Revenue (USD)")
                plt.tight_layout()
                fig.savefig(str(chart_path))
                plt.close(fig)
        except Exception as chart_err:
            logger.warning(f"Could not render matplotlib chart: {chart_err}")
            chart_filename = None

        # Period-over-period change by region (last quarter vs the one before), computed from the rows
        period_change: Dict[str, float] = {}
        biggest_drop: Optional[tuple] = None
        if {"date", "region", "revenue"}.issubset(df.columns):
            dated = df.assign(_q=pd.to_datetime(df["date"], errors="coerce").dt.to_period("Q")).dropna(subset=["_q"])
            quarters = sorted(dated["_q"].unique())
            if len(quarters) >= 2:
                prev_q, last_q = quarters[-2], quarters[-1]
                pivot = dated.groupby(["region", "_q"])["revenue"].sum().unstack()
                for reg in pivot.index:
                    before, after = pivot.loc[reg, prev_q], pivot.loc[reg, last_q]
                    if before and not pd.isna(before) and not pd.isna(after):
                        period_change[reg] = round(float((after - before) / before * 100), 1)
                if period_change:
                    reg, pct = min(period_change.items(), key=lambda kv: kv[1])
                    biggest_drop = (reg, pct, str(prev_q), str(last_q))

        evidence = [
            {
                "source_type": "python",
                "title": f"Descriptive statistics - {dataset_label}",
                "snippet": f"Analyzed {len(df)} records across columns {', '.join(map(str, df.columns))}. Total revenue computed at ${desc.get('revenue', {}).get('sum', 0):,.2f}.",
                "confidence_score": 1.0,
            },
        ]
        if biggest_drop and biggest_drop[1] < 0:
            reg, pct, prev_q, last_q = biggest_drop
            others = ", ".join(f"{r}: {v:+.1f}%" for r, v in period_change.items() if r != reg)
            evidence.append({
                "source_type": "python",
                "title": f"Regional change {prev_q} -> {last_q} - {dataset_label}",
                "snippet": f"Largest revenue drop in {reg}: {pct:+.1f}% from {prev_q} to {last_q}. Other regions: {others}.",
                "confidence_score": 1.0,
            })
        if anomalies:
            evidence.append({
                "source_type": "python",
                "title": f"Anomaly scan - {dataset_label}",
                "snippet": f"{anomaly_count} transactions fell more than 2 standard deviations below mean revenue.",
                "confidence_score": 1.0,
            })

        output = {
            "dataset": dataset_label,
            "total_records": len(df),
            "descriptive_stats": desc,
            "regional_breakdown": regional_summary,
            "regional_change_pct": period_change,
            "largest_drop": (
                {"region": biggest_drop[0], "change_pct": biggest_drop[1], "from": biggest_drop[2], "to": biggest_drop[3]}
                if biggest_drop else None
            ),
            "anomalies_detected": anomaly_count,
            "anomaly_sample": anomalies,
            "chart_artifact": chart_filename,
        }

        return ToolResultSchema(
            tool_name=self.name,
            status="success",
            output=output,
            evidence_extracted=evidence,
        )
