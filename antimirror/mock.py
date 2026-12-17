"""Canned outputs so the full loop runs offline. Demo data, not findings."""
from .pipeline import FrameOut, JudgeOut
from .providers import MockProvider
from .schema import Assumption, Evidence, Hypothesis, Verdict
from .techniques import ach, anti_mirror, key_assumptions
from .techniques.attack import AttackOut

H = [
    Hypothesis(id="H1", text="One human trader caused it on purpose",
               refuted_by="Trading records show no single account big enough"),
    Hypothesis(id="H2", text="Automated trading amplified one large sell order",
               refuted_by="Algorithms kept trading normally through the drop"),
    Hypothesis(id="H3", text="A data feed glitch caused it",
               refuted_by="Prices on every venue moved together"),
]


def fixtures(judge_verdict: Verdict = Verdict.PROVEN):
    return {
        FrameOut: lambda p: FrameOut(
            reframed="What drove the sudden market drop?", type="behavior",
            involves_actor=True, priors=["someone must have done this"], hypotheses=H),
        key_assumptions.Out: lambda p: key_assumptions.Out(assumptions=[
            Assumption(text="The actor is human", rating="unsupported"),
            Assumption(text="The drop had a single cause", rating="caveated"),
        ]),
        anti_mirror.Out: lambda p: anti_mirror.Out(
            observations=[
                anti_mirror.Observation(signature="timing", text="Thousands of orders per second",
                                        scores={"human": "I", "ai_agent": "C", "automated": "C",
                                                "natural": "N"}),
                anti_mirror.Observation(signature="adaptation",
                                        text="Same selling pattern repeated with no change",
                                        scores={"human": "I", "ai_agent": "I", "automated": "C",
                                                "natural": "N"}),
            ],
            human_dependent_claims=["H1 assumes intent"],
            human_dependent_hypotheses=["H1"]),
        ach.Out: lambda p: ach.Out(
            evidence=[
                Evidence(text="Orders came in far faster than a person can act",
                         source="demo", scores={"H1": "I", "H2": "C", "H3": "N"}),
                Evidence(text="Prices fell together across venues",
                         source="demo", scores={"H1": "N", "H2": "C", "H3": "I"}),
            ],
            negative_space=["No single account large enough to move the market by itself"],
            anomalies=[], evidence_grade="moderate"),
        AttackOut: lambda p: AttackOut(argument="Demo attack: no break found", held=True),
        JudgeOut: lambda p: JudgeOut(verdict=judge_verdict, confidence=0.8,
                                     next_steps=["Pull the official trading records"],
                                     signposts=["Evidence of one coordinating account"]),
    }


def provider(judge_verdict: Verdict = Verdict.PROVEN) -> MockProvider:
    return MockProvider(fixtures(judge_verdict))
