from antimirror.techniques import ALL, anti_mirror
from antimirror.techniques.base import inconsistencies, rank, support


def test_ach_leader_has_fewest_inconsistencies():
    rows = [{"H1": "I", "H2": "C"}, {"H1": "C", "H2": "C"}, {"H1": "I", "H2": "N"}]
    counts = inconsistencies(["H1", "H2"], rows)
    assert counts == {"H1": 2, "H2": 0}
    assert rank(counts, support(["H1", "H2"], rows))[0] == "H2"


def test_anti_mirror_ranks_machine_above_human():
    O = anti_mirror.Observation
    out = anti_mirror.Out(
        observations=[
            O(signature="timing", text="active 24/7, no sleep gaps",
              scores={"human": "I", "automated": "C", "ai_agent": "C"}),
            O(signature="errors", text="same failure repeated 500 times",
              scores={"human": "I", "automated": "C", "ai_agent": "I"}),
        ],
        human_dependent_claims=["motive is revenge"], human_dependent_hypotheses=["H1"])
    a = anti_mirror.assess(out)
    order = [x.actor for x in a.ranked]
    assert order[0] == "automated" and order[-1] == "human"
    assert set(a.deciding_signatures) == {"timing", "errors"}


def test_unknown_is_never_ruled_out_by_scores():
    out = anti_mirror.Out(observations=[anti_mirror.Observation(
        signature="goals", text="x", scores={"unknown": "I"})], human_dependent_claims=[])
    unknown = next(x for x in anti_mirror.assess(out).ranked if x.actor == "unknown")
    assert unknown.inconsistencies == 0


def test_every_technique_is_a_complete_plugin():
    names = {t.name for t in ALL}
    assert {"Key Assumptions Check", "Analysis of Competing Hypotheses", "Devil's Advocacy",
            "Red Hat Analysis", "Premortem", "Anti-mirror"} <= names
    for t in ALL:
        assert t.system and t.stages and t.output
