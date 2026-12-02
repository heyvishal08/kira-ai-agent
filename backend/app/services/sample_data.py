"""
Bundled sample data for the KIRA demos.

The demos run against real files that ship with the repository instead of
hard-coded tool outputs:

- ``sales_q3.csv``: a seeded, synthetic sales dataset (Apr–Sep) in which
  Region A's Q3 revenue falls sharply versus Q2. The analysis tools compute
  that drop from the rows; nothing is pre-written.
- ``Annual_Report_2025.pdf``: a short annual report for a *fictional* company
  (Northwind Devices Ltd.), used to demo document retrieval with page numbers.

Both are clearly labelled as sample data wherever they surface.
"""

from __future__ import annotations

import logging
import shutil
from pathlib import Path

from sqlalchemy import select

from backend.app.core.config import settings

logger = logging.getLogger("kira.sample_data")

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "sample_data"
SALES_CSV = "sales_q3.csv"
ANNUAL_REPORT_PDF = "Annual_Report_2025.pdf"

REPORT_PAGES: list[tuple[str, list[str]]] = [
    (
        "Northwind Devices Ltd. - Annual Report 2025",
        [
            "FICTIONAL SAMPLE DOCUMENT - created for the KIRA demo. Not a real company.",
            "",
            "Company overview",
            "Northwind Devices designs consumer smart-home sensors and sells them",
            "through retail partners in North America, Europe and India.",
            "Fiscal 2025 revenue was $412 million, up 9% year over year.",
            "Gross margin was 38.5%, compared with 40.1% in fiscal 2024.",
        ],
    ),
    (
        "Section 1A: Risk Factors - Supply Chain",
        [
            "Supply chain concentration risk.",
            "About 42% of our semiconductor components come from two suppliers",
            "located in Southeast Asia. Trade restrictions, geopolitical events or",
            "logistics bottlenecks in that region could delay assembly and reduce",
            "gross margin by up to 6 percentage points.",
            "",
            "Mitigation: we are qualifying a third supplier in Mexico, expected",
            "to carry 15% of component volume by the end of fiscal 2026.",
        ],
    ),
    (
        "Section 1A: Risk Factors - Regulation and Data Privacy",
        [
            "Data privacy and AI regulation risk.",
            "New data protection rules, including the EU AI Act and India's",
            "Digital Personal Data Protection Act, increase our compliance costs.",
            "Our devices process household sensor data in the cloud; a failure to",
            "meet these requirements could lead to fines and loss of retail listings.",
            "",
            "We expect compliance spending of roughly $3.1 million in fiscal 2026.",
        ],
    ),
    (
        "Section 1A: Risk Factors - Currency and Customers",
        [
            "Foreign exchange risk.",
            "Movements between the US dollar and the Indian rupee raised operating",
            "expenses at our Bengaluru engineering centre by $4.2 million in 2025.",
            "",
            "Customer concentration risk.",
            "Our three largest retail partners accounted for 47% of revenue.",
            "Losing any one of them could reduce annual revenue by 10-20%.",
        ],
    ),
]


def _generate_sales_csv(path: Path) -> None:
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(42)
    dates = pd.date_range(start="2025-04-01", end="2025-09-30", freq="D")
    regions = ["Region A", "Region B", "Region C", "Region D"]
    categories = ["Enterprise Software", "Cloud Infrastructure", "Professional Services"]

    rows = []
    for d in dates:
        for r in regions:
            for c in categories:
                revenue = 5000 + rng.normal(500, 100)
                # Scenario: Region A loses a major channel partner at the start of Q3.
                if d.month >= 7 and r == "Region A":
                    revenue *= 0.39
                rows.append(
                    {
                        "date": d.strftime("%Y-%m-%d"),
                        "region": r,
                        "category": c,
                        "revenue": round(float(revenue), 2),
                        "units": int(rng.integers(1, 25)),
                    }
                )
    pd.DataFrame(rows).to_csv(path, index=False)


def _generate_annual_report_pdf(path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    matplotlib.rcParams["pdf.fonttype"] = 42  # embed TrueType so text stays extractable
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages

    with PdfPages(path) as pdf:
        for page_no, (title, lines) in enumerate(REPORT_PAGES, start=1):
            fig = plt.figure(figsize=(8.27, 11.69))  # A4
            fig.text(0.08, 0.92, title, fontsize=15, weight="bold")
            y = 0.86
            for line in lines:
                fig.text(0.08, y, line, fontsize=11)
                y -= 0.03
            fig.text(0.5, 0.04, f"Page {page_no}", fontsize=9, ha="center")
            pdf.savefig(fig)
            plt.close(fig)


def ensure_sample_files() -> None:
    """Creates the bundled sample files if missing and copies them into the uploads folder."""
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = SAMPLE_DIR / SALES_CSV
    pdf_path = SAMPLE_DIR / ANNUAL_REPORT_PDF
    if not csv_path.exists():
        _generate_sales_csv(csv_path)
    if not pdf_path.exists():
        _generate_annual_report_pdf(pdf_path)

    for src in (csv_path, pdf_path):
        dest = settings.uploads_dir / src.name
        if not dest.exists():
            shutil.copyfile(src, dest)


async def seed_sample_documents() -> None:
    """Indexes the sample annual report once, so document search has something real to search."""
    from backend.app.database.session import AsyncSessionLocal
    from backend.app.models.document import Document
    from backend.app.rag.retriever import RAGForgeRetriever

    ensure_sample_files()
    async with AsyncSessionLocal() as db:
        existing = await db.execute(
            select(Document).where(Document.original_filename == ANNUAL_REPORT_PDF)
        )
        if existing.scalars().first():
            return

        path = settings.uploads_dir / ANNUAL_REPORT_PDF
        doc = Document(
            filename=ANNUAL_REPORT_PDF,
            original_filename=ANNUAL_REPORT_PDF,
            mime_type="application/pdf",
            file_size_bytes=path.stat().st_size,
            file_path=str(path),
            status="uploaded",
            chunk_count=0,
            doc_metadata={"extension": ".pdf", "sample": True, "note": "Fictional sample document"},
        )
        db.add(doc)
        await db.commit()
        await db.refresh(doc)
        try:
            count = await RAGForgeRetriever().index_document(db, doc.id)
            logger.info(f"Indexed sample document {ANNUAL_REPORT_PDF} ({count} chunks).")
        except Exception as exc:  # pragma: no cover - startup should not crash on demo data
            logger.warning(f"Could not index sample document: {exc}")


def resolve_dataset(name: str | None) -> Path | None:
    """Finds a dataset by name in the uploads folder (exact or partial match)."""
    if not name:
        return None
    p = Path(name)
    if p.is_absolute() and p.exists():
        return p
    direct = settings.uploads_dir / name
    if direct.exists():
        return direct
    matches = sorted(settings.uploads_dir.glob(f"*{Path(name).stem}*{Path(name).suffix}"))
    return matches[0] if matches else None
