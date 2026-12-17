"""The dossier: every run ends in one of these. Typed, so bad output fails loudly."""
from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Verdict(str, Enum):
    PROVEN = "proven"
    DISPROVEN = "disproven"
    NOT_PROVEN = "not_proven"  # the default; evidence has to move it
    OPEN = "open"
    INDEPENDENT = "independent"  # math statements the axioms can't decide


QuestionType = Literal["math", "empirical", "behavior", "values"]
Score = Literal["C", "I", "N"]  # consistent, inconsistent, neutral (ACH)


class Question(BaseModel):
    asked: str
    reframed: str = ""
    type: QuestionType = "empirical"
    involves_actor: bool = False  # true when the question is about someone's behavior


class Assumption(BaseModel):
    text: str
    rating: Literal["solid", "caveated", "unsupported"]


class Hypothesis(BaseModel):
    id: str
    text: str
    refuted_by: str  # what would kill it; empty means untestable


class Evidence(BaseModel):
    text: str
    source: str = ""
    verified: bool = False  # set only by a retrieval tool, never by a model
    scores: dict[str, Score] = Field(default_factory=dict)  # hypothesis id -> score


class Check(BaseModel):
    """A result from a tool that isn't a model: proof assistant, executed code, CAS."""
    kind: Literal["proof", "code", "cas", "counterexample", "independence"]
    passed: bool
    refutes: bool = False  # true when the check breaks the claim
    log: str = ""


class Attack(BaseModel):
    technique: str
    target: str  # hypothesis id
    argument: str
    held: bool  # did the target survive?


class ActorHypothesis(BaseModel):
    actor: Literal["human", "ai_agent", "automated", "natural", "unknown"]
    inconsistencies: int = 0
    why: str = ""


class ActorAssessment(BaseModel):
    ranked: list[ActorHypothesis] = Field(default_factory=list)
    deciding_signatures: list[str] = Field(default_factory=list)
    human_dependent_claims: list[str] = Field(default_factory=list)


class TraceEntry(BaseModel):
    stage: str
    role: str
    provider: str
    model: str
    settings: dict = Field(default_factory=dict)
    prompt: str
    output: dict | str
    seconds: float


class Dossier(BaseModel):
    question: Question
    priors: list[str] = Field(default_factory=list)
    assumptions: list[Assumption] = Field(default_factory=list)
    actor: ActorAssessment | None = None
    hypotheses: list[Hypothesis] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)
    leader: str | None = None
    checks: list[Check] = Field(default_factory=list)
    attacks: list[Attack] = Field(default_factory=list)
    negative_space: list[str] = Field(default_factory=list)
    anomalies: list[str] = Field(default_factory=list)
    proposed_verdict: Verdict | None = None
    verdict: Verdict = Verdict.NOT_PROVEN
    gate_reasons: list[str] = Field(default_factory=list)
    evidence_grade: Literal["high", "moderate", "low", "very_low"] = "very_low"
    confidence: float | None = None  # reported, never used to set the verdict
    uncited: bool = True
    next_steps: list[str] = Field(default_factory=list)
    signposts: list[str] = Field(default_factory=list)
    trace: list[TraceEntry] = Field(default_factory=list)
