"""The verdict gate. Plain code: it refuses any verdict the rules don't allow,
whatever the judge model says. Confidence is never an input."""
from __future__ import annotations

from .schema import Dossier, Verdict

MACHINE_PROOF = {"proof", "code", "cas"}


def unmet(v: Verdict, d: Dossier) -> list[str]:
    """Return the rules a verdict breaks. Empty list means it's allowed."""
    if v == Verdict.NOT_PROVEN:
        return []
    if d.question.type == "values":
        return ["values questions max out at Not Proven"]
    if v == Verdict.OPEN:
        return []

    checks = [c for c in d.checks if c.passed]
    attacks_held = bool(d.attacks) and all(a.held for a in d.attacks)
    why: list[str] = []

    if v == Verdict.PROVEN:
        if d.question.type == "math":
            if not any(c.kind in MACHINE_PROOF and not c.refutes for c in checks):
                why.append("no passing machine check (proof assistant, code or CAS)")
        else:
            if d.uncited:
                why.append("uncited: no source was verified by a tool")
            if d.evidence_grade != "high":
                why.append(f"evidence grade is {d.evidence_grade}, needs high")
        if not attacks_held:
            why.append("no log of attacks the claim survived")
    elif v == Verdict.DISPROVEN:
        if not any(c.refutes for c in checks) and (d.uncited or d.evidence_grade != "high"):
            why.append("needs a checked counterexample or decisive cited evidence")
    elif v == Verdict.INDEPENDENT:
        cited_math = d.question.type == "math" and not d.uncited
        if not any(c.kind == "independence" for c in checks) and not cited_math:
            why.append("needs a checked or cited independence proof")
    return why


def gate(d: Dossier) -> tuple[Verdict, list[str]]:
    d.uncited = not any(e.verified for e in d.evidence)
    proposed = d.proposed_verdict or Verdict.NOT_PROVEN
    why = unmet(proposed, d)
    if not why:
        return proposed, [f"{proposed.value} allowed"]
    return Verdict.NOT_PROVEN, [f"{proposed.value} refused: {r}" for r in why]
