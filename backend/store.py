"""In-memory datastore for analysis results.

Uses a plain Python list as the backing store — no database required.
Data is lost on server restart (by design for this project phase).
"""

from __future__ import annotations

import threading
from typing import Optional

from backend.models import AnalysisRecord


# ---------------------------------------------------------------------------
# Thread-safe in-memory store
# ---------------------------------------------------------------------------

_lock = threading.Lock()
_analyses: list[AnalysisRecord] = []


def save_analysis(record: AnalysisRecord) -> None:
    """Append an analysis record to the store."""
    with _lock:
        _analyses.append(record)


def get_all_analyses() -> list[AnalysisRecord]:
    """Return all stored analysis records (newest first)."""
    with _lock:
        return list(reversed(_analyses))


def get_analysis_by_id(analysis_id: str) -> Optional[AnalysisRecord]:
    """Look up a single analysis by its unique ID.

    Returns ``None`` if no record matches.
    """
    with _lock:
        for record in _analyses:
            if record.id == analysis_id:
                return record
    return None
