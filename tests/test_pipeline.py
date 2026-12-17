import json

from antimirror import cli, config, mock
from antimirror.pipeline import run
from antimirror.providers import Router
from antimirror.schema import Verdict
from antimirror.trace import Trace


def router(verdict=Verdict.PROVEN):
    return Router(config.load("roles.toml"), {"mock": mock.provider(verdict)}, Trace())


def test_end_to_end_with_mock_provider():
    d = run("What caused the 2010 Flash Crash?", router())
    assert d.leader == "H2"
    assert d.actor.ranked[0].actor == "automated"
    assert d.proposed_verdict == Verdict.PROVEN
    assert d.verdict == Verdict.NOT_PROVEN  # the gate overrules the judge: nothing verified
    assert {a.technique for a in d.attacks} == {"Devil's Advocacy", "Red Hat Analysis",
                                                "Premortem", "Anti-mirror"}


def test_every_call_is_traced_with_its_model():
    d = run("q", router())
    assert len(d.trace) == 9
    roles = {t.role: t.model for t in d.trace}
    assert roles["judge"] == "claude-opus-5-5" and roles["triage"] == "claude-haiku-5-5"


def test_cli_writes_dossier_files(tmp_path):
    out = cli.run_cli(["Is this actor human?", "--mock", "--out", str(tmp_path)])
    data = json.loads((out / "dossier.json").read_text())
    assert data["verdict"] == "not_proven"
    assert (out / "dossier.md").read_text().startswith("# Is this actor human?")
    assert len((out / "trace.jsonl").read_text().splitlines()) == 9
