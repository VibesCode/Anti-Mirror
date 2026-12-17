"""Anti-mirror (original). Red Hat assumes a mind like ours. This asks the step before:
is the actor human at all? Five actor hypotheses, scored with ACH on five signatures."""
from typing import Literal

from pydantic import BaseModel

from ..schema import ActorAssessment, ActorHypothesis, Attack, Score
from .base import Technique, inconsistencies, rank, support

ACTORS = ["human", "ai_agent", "automated", "natural", "unknown"]
SIGNATURES = ["timing", "scale", "errors", "goals", "adaptation"]


class Observation(BaseModel):
    signature: Literal["timing", "scale", "errors", "goals", "adaptation"]
    text: str
    scores: dict[str, Score]  # actor -> C/I/N


class Out(BaseModel):
    observations: list[Observation]
    human_dependent_claims: list[str]  # claims that break if the actor isn't human
    human_dependent_hypotheses: list[str] = []  # hypothesis ids that need a human actor


def assess(out: Out) -> ActorAssessment:
    rows = [{a: o.scores.get(a, "N") for a in ACTORS} for o in out.observations]
    rows = [{**r, "unknown": "N"} for r in rows]  # unknown stays on the board until ruled out
    counts = inconsistencies(ACTORS, rows)
    order = rank(counts, support(ACTORS, rows))
    top = order[0]
    deciding = sorted({o.signature for o in out.observations
                       if o.scores.get(top) != "I" and any(o.scores.get(a) == "I"
                                                           for a in ACTORS if a != top)})
    return ActorAssessment(
        ranked=[ActorHypothesis(actor=a, inconsistencies=counts[a]) for a in order],
        deciding_signatures=deciding, human_dependent_claims=out.human_dependent_claims,
    )


def apply(d, out: Out):
    d.actor = assess(out)
    if d.leader is None:  # frame pass: nothing to attack yet
        return
    top = d.actor.ranked[0].actor
    held = top == "human" or d.leader not in out.human_dependent_hypotheses
    d.attacks.append(Attack(
        technique="Anti-mirror", target=d.leader, held=held,
        argument=f"Best-supported actor: {top}. Claims that need a human actor: "
                 + ("; ".join(d.actor.human_dependent_claims) or "none"),
    ))


TECHNIQUE = Technique(
    name="Anti-mirror", origin="Original", stages=("frame", "attack"), role="attack",
    system=(
        "Do not assume the actor behind this behavior is human. Consider five actors: human, "
        "AI agent acting toward a goal, automated system or script with no goal of its own, "
        "natural process, unknown. For each observation, name its signature (timing, scale, "
        "errors, goals, adaptation) and score it against every actor: C consistent, "
        "I inconsistent, N neutral. Then list the claims in the analysis that only hold if "
        "the actor is human, and the ids of hypotheses that need a human actor."
    ),
    output=Out, apply=apply, when=lambda d: d.question.involves_actor,
)
