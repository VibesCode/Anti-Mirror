"""Dossier JSON -> Markdown a person can read."""
from .schema import Dossier


def markdown(d: Dossier) -> str:
    L = [f"# {d.question.asked}", "",
         f"**Verdict: {d.verdict.value.replace('_', ' ')}**"
         + (f" (judge proposed {d.proposed_verdict.value})" if d.proposed_verdict != d.verdict else ""),
         ""]
    L += [f"- {r}" for r in d.gate_reasons]
    L += ["", f"Type: {d.question.type}. Evidence grade: {d.evidence_grade}. "
          f"{'Uncited.' if d.uncited else 'Cited.'}", ""]

    def section(title, rows):
        if rows:
            L.extend([f"## {title}", "", *rows, ""])

    section("Assumptions", [f"- {a.text} ({a.rating})" for a in d.assumptions])
    if d.actor:
        section("Who is the actor? (anti-mirror)",
                [f"{i}. {a.actor}: {a.inconsistencies} against" for i, a in
                 enumerate(d.actor.ranked, 1)]
                + [f"\nDeciding signatures: {', '.join(d.actor.deciding_signatures) or 'none'}"])
    section("Hypotheses", [f"- **{h.id}**{' (leader)' if h.id == d.leader else ''}: {h.text}. "
                           f"Refuted by: {h.refuted_by or 'untestable'}" for h in d.hypotheses])
    section("Evidence", [f"- {e.text} [{e.source or 'no source'}] "
                         + " ".join(f"{k}:{v}" for k, v in e.scores.items()) for e in d.evidence])
    section("Attacks", [f"- {a.technique} on {a.target}: {'held' if a.held else 'BROKE'}. "
                        f"{a.argument}" for a in d.attacks])
    section("Negative space", [f"- {x}" for x in d.negative_space])
    section("Anomalies", [f"- {x}" for x in d.anomalies])
    section("Next steps", [f"- {x}" for x in d.next_steps])
    section("Signposts", [f"- {x}" for x in d.signposts])
    L.append(f"_{len(d.trace)} model calls logged in trace.jsonl_")
    return "\n".join(L) + "\n"
