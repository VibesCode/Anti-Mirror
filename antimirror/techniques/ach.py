from typing import Literal

from pydantic import BaseModel

from ..schema import Evidence
from .base import Technique, inconsistencies, rank, support


class Out(BaseModel):
    evidence: list[Evidence]
    negative_space: list[str]  # what should exist if the leader were true, but wasn't found
    anomalies: list[str]  # findings that fit no hypothesis
    evidence_grade: Literal["high", "moderate", "low", "very_low"]


def apply(d, out: Out):
    for e in out.evidence:
        e.verified = False  # a model can't verify its own sources
    d.evidence, d.negative_space, d.anomalies = out.evidence, out.negative_space, out.anomalies
    d.evidence_grade = out.evidence_grade
    ids, rows = [h.id for h in d.hypotheses], [e.scores for e in d.evidence]
    counts = inconsistencies(ids, rows)
    d.leader = rank(counts, support(ids, rows))[0] if counts else None  # decided in code, not by the model


TECHNIQUE = Technique(
    name="Analysis of Competing Hypotheses", origin="Intelligence (Heuer)", stages=("weigh",),
    role="weigh",
    system=(
        "For each piece of evidence, score it against every hypothesis: C consistent, "
        "I inconsistent, N neutral. Focus on evidence that is inconsistent; consistent "
        "evidence proves little. Give the source for each item. Also list negative space "
        "(evidence that should exist if a hypothesis were true but doesn't) and anomalies."
    ),
    output=Out, apply=apply,
)
