"""Embed the current CSV seed into the standalone dashboard.

Usage from the project root
    python scripts/build_dashboard.py
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "dashboard" / "security-research-dashboard.html"
PAPERS = ROOT / "data" / "papers.csv"


def read_papers() -> list[dict]:
    with PAPERS.open(encoding="utf-8-sig", newline="") as handle:
        return [
            {
                "conference": row["conference"],
                "year": int(row["year"]),
                "cycle": row["cycle"],
                "title": row["title"],
                "dir": row["primary_direction"],
                "secondary": row["secondary_directions"],
                "url": row["source_url"],
                "status": row["official_status"],
                "confidence": row["confidence"],
                "note": row["notes"],
            }
            for row in csv.DictReader(handle)
        ]


def main() -> None:
    papers = read_papers()
    embedded = "const papers=[\n" + ",\n".join(
        " " + json.dumps(row, ensure_ascii=False, separators=(",", ":"))
        for row in papers
    ) + "\n];"
    source = HTML.read_text(encoding="utf-8")
    updated, replacements = re.subn(
        r"const papers=\[[\s\S]*?\n\];\nconst dirMap=",
        embedded + "\nconst dirMap=",
        source,
        count=1,
    )
    if replacements != 1:
        raise RuntimeError("Could not locate the embedded papers block")
    HTML.write_text(updated, encoding="utf-8")
    print(f"Embedded {len(papers)} paper records into {HTML}")


if __name__ == "__main__":
    main()
