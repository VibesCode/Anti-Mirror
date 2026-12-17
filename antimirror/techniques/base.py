"""A technique is a fixed prompt, a fixed output schema, and the stages it runs in."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel

from ..schema import Dossier, Score


@dataclass(frozen=True)
class Technique:
    name: str
    origin: str
    stages: tuple[str, ...]
    role: str
    system: str
    output: type[BaseModel]
    apply: Callable[[Dossier, BaseModel], None]  # merge the output into the dossier
    when: Callable[[Dossier], bool] = lambda d: True


def inconsistencies(ids: list[str], rows: list[dict[str, Score]]) -> dict[str, int]:
    """ACH core: count the evidence against each hypothesis. Fewest wins."""
    return {h: sum(1 for r in rows if r.get(h) == "I") for h in ids}


def support(ids: list[str], rows: list[dict[str, Score]]) -> dict[str, int]:
    return {h: sum(1 for r in rows if r.get(h) == "C") for h in ids}


def rank(counts: dict[str, int], tiebreak: dict[str, int] | None = None) -> list[str]:
    """Fewest inconsistencies first; ties go to the one with more consistent evidence."""
    tb = tiebreak or {}
    return sorted(counts, key=lambda h: (counts[h], -tb.get(h, 0), list(counts).index(h)))
