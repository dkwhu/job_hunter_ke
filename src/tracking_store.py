from __future__ import annotations

"""CSV-based persistence layer for saving job applications.

For a starter project we keep storage deliberately simple: a single CSV file
inside a `data/` directory next to the code. This makes the app easy to run
locally and inspect with a spreadsheet, at the cost of concurrency and
multi-user support (which can be added later with a real database).
"""

import csv
from pathlib import Path
from typing import Dict, List


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_FILE = DATA_DIR / "applications.csv"

FIELDNAMES = [
    "role",
    "company",
    "location",
    "status",
    "source",
    "url",
    "notes",
]


def _ensure_storage() -> None:
    """Create the data directory and CSV file with headers if needed."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        with DATA_FILE.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()
def load_applications() -> List[Dict[str, str]]:
    """Read all saved applications from disk as a list of dicts."""
    _ensure_storage()
    rows: List[Dict[str, str]] = []
    with DATA_FILE.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({field: (row.get(field) or "") for field in FIELDNAMES})
    return rows
def save_application(application: Dict[str, str]) -> None:
    """Append a single application record to the CSV file."""
    _ensure_storage()
    cleaned = {field: (application.get(field) or "") for field in FIELDNAMES}
    with DATA_FILE.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writerow(cleaned)

