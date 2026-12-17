"""One question, end to end: frame -> weigh -> attack -> verdict."""
from __future__ import annotations

from pydantic import BaseModel

from .gate import gate
from .providers import Router
from .schema import Dossier, Hypothesis, Question, QuestionType, Verdict
from .techniques import for_stage

FRAME_SYSTEM = (
    "Classify the question (math, empirical, behavior, values), restate it plainly, say "
    "whether it is about someone's behavior, list any priors the wording carries, and give "
    "3 to 7 rival hypotheses. Each hypothesis must say what would refute it."
)
JUDGE_SYSTEM = (
    "Read the dossier and propose a verdict: proven, disproven, not_proven, open or "
    "independent. Not proven is the default. Give a calibrated confidence, the most "
    "decisive next steps, and signposts that would change the verdict. A code gate will "
    "check your verdict against the rules, so don't overreach."
)


class FrameOut(BaseModel):
    reframed: str
    type: QuestionType
    involves_actor: bool
    priors: list[str]
    hypotheses: list[Hypothesis]


class JudgeOut(BaseModel):
    verdict: Verdict
    confidence: float
    next_steps: list[str]
    signposts: list[str]


def context(d: Dossier) -> str:
    return d.model_dump_json(exclude={"trace"}, indent=1)


def run(asked: str, router: Router) -> Dossier:
    d = Dossier(question=Question(asked=asked))

    f = router.call("frame", "triage", FRAME_SYSTEM, context(d), FrameOut)
    d.question = Question(asked=asked, reframed=f.reframed, type=f.type,
                          involves_actor=f.involves_actor)
    d.priors, d.hypotheses = f.priors, f.hypotheses
    d.anomalies += [f"untestable: {h.id}" for h in f.hypotheses if not h.refuted_by.strip()]

    for stage in ("frame", "weigh", "attack"):
        for t in for_stage(stage):
            if t.when(d):
                t.apply(d, router.call(stage, t.role, t.system, context(d), t.output))

    j = router.call("verdict", "judge", JUDGE_SYSTEM, context(d), JudgeOut)
    d.proposed_verdict, d.confidence = j.verdict, j.confidence
    d.next_steps, d.signposts = j.next_steps, j.signposts
    d.verdict, d.gate_reasons = gate(d)
    d.trace = list(router.trace.entries)
    return d
