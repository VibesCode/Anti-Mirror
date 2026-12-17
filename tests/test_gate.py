from antimirror.gate import gate
from antimirror.schema import Attack, Check, Dossier, Evidence, Question, Verdict


def dossier(**kw):
    d = Dossier(question=Question(asked="q", type=kw.pop("type", "empirical")), **kw)
    return d


def test_default_is_not_proven():
    assert gate(dossier())[0] == Verdict.NOT_PROVEN


def test_confident_judge_cannot_prove_uncited_claim():
    d = dossier(proposed_verdict=Verdict.PROVEN, confidence=0.99, evidence_grade="high",
                attacks=[Attack(technique="x", target="H1", argument="", held=True)])
    v, why = gate(d)
    assert v == Verdict.NOT_PROVEN and any("uncited" in r for r in why)


def test_empirical_proven_needs_cited_high_grade_and_survived_attacks():
    d = dossier(proposed_verdict=Verdict.PROVEN, evidence_grade="high",
                evidence=[Evidence(text="e", verified=True)],
                attacks=[Attack(technique="x", target="H1", argument="", held=True)])
    assert gate(d)[0] == Verdict.PROVEN
    d.attacks[0].held = False
    assert gate(d)[0] == Verdict.NOT_PROVEN


def test_math_proven_needs_machine_check():
    held = [Attack(technique="counterexample search", target="H1", argument="", held=True)]
    d = dossier(type="math", proposed_verdict=Verdict.PROVEN, attacks=held)
    assert gate(d)[0] == Verdict.NOT_PROVEN
    d.checks = [Check(kind="proof", passed=True)]
    assert gate(d)[0] == Verdict.PROVEN


def test_disproven_by_checked_counterexample():
    d = dossier(type="math", proposed_verdict=Verdict.DISPROVEN,
                checks=[Check(kind="counterexample", passed=True, refutes=True)])
    assert gate(d)[0] == Verdict.DISPROVEN


def test_independent_needs_proof():
    d = dossier(type="math", proposed_verdict=Verdict.INDEPENDENT)
    assert gate(d)[0] == Verdict.NOT_PROVEN
    d.checks = [Check(kind="independence", passed=True)]
    assert gate(d)[0] == Verdict.INDEPENDENT


def test_values_questions_max_out_at_not_proven():
    for v in (Verdict.PROVEN, Verdict.OPEN):
        assert gate(dossier(type="values", proposed_verdict=v))[0] == Verdict.NOT_PROVEN
