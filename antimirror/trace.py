"""Every model call goes here, so a dossier can be audited or rerun."""
from __future__ import annotations

import json
from pathlib import Path

from .schema import TraceEntry


class Trace:
    def __init__(self, path: Path | None = None):
        self.entries: list[TraceEntry] = []
        self.path = path

    def log(self, entry: TraceEntry) -> None:
        self.entries.append(entry)
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a") as f:
                f.write(entry.model_dump_json() + "\n")
