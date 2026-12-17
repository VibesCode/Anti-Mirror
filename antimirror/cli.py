"""anti-mirror "your question" [--mock] [--config roles.toml] [--out runs]"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from . import config, render
from .pipeline import run
from .providers import Router
from .trace import Trace


def run_cli(argv: list[str] | None = None) -> Path:
    ap = argparse.ArgumentParser(prog="anti-mirror", description=__doc__)
    ap.add_argument("question")
    ap.add_argument("--mock", action="store_true", help="run offline with canned outputs")
    ap.add_argument("--config", default="roles.toml")
    ap.add_argument("--out", default="runs")
    a = ap.parse_args(argv)

    slug = re.sub(r"[^a-z0-9]+", "-", a.question.lower()).strip("-")[:60] or "question"
    out = Path(a.out) / slug
    out.mkdir(parents=True, exist_ok=True)
    (out / "trace.jsonl").unlink(missing_ok=True)

    if a.mock:
        from .mock import provider
        providers = {"mock": provider()}
    else:
        from .providers import ClaudeProvider
        providers = {"claude": ClaudeProvider()}

    d = run(a.question, Router(config.load(a.config), providers, Trace(out / "trace.jsonl")))
    (out / "dossier.json").write_text(d.model_dump_json(indent=2))
    (out / "dossier.md").write_text(render.markdown(d))
    print(f"{d.verdict.value}  ->  {out}/dossier.md")
    return out


def main() -> None:
    run_cli()


if __name__ == "__main__":
    main()
