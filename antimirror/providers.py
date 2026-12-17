"""Models are called only through here. Swap providers in roles.toml, not in code."""
from __future__ import annotations

import json
import time
from typing import Callable, Protocol, TypeVar

from pydantic import BaseModel

from .config import Config, RoleConfig
from .schema import TraceEntry
from .trace import Trace

T = TypeVar("T", bound=BaseModel)


class Provider(Protocol):
    name: str

    def complete(self, cfg: RoleConfig, system: str, prompt: str, schema: type[T]) -> T: ...


class ClaudeProvider:
    name = "claude"

    def __init__(self):
        import anthropic  # optional dependency: pip install anti-mirror[claude]

        self.client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY or `ant auth login`

    def complete(self, cfg, system, prompt, schema):
        kwargs = dict(
            model=cfg.model,
            max_tokens=cfg.max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
            output_format=schema,
        )
        if cfg.effort:
            kwargs["output_config"] = {"effort": cfg.effort}
        resp = self.client.messages.parse(**kwargs)
        if resp.stop_reason == "refusal":
            raise RuntimeError(f"{cfg.model} declined this request")
        return resp.parsed_output


class MockProvider:
    """Returns canned outputs by schema. Lets the whole loop run with no API key."""
    name = "mock"

    def __init__(self, fixtures: dict[type, Callable[[str], BaseModel]]):
        self.fixtures = fixtures

    def complete(self, cfg, system, prompt, schema):
        return self.fixtures[schema](prompt)


class Router:
    """Picks the model for a role and logs the call."""

    def __init__(self, config: Config, providers: dict[str, Provider], trace: Trace):
        self.config, self.providers, self.trace = config, providers, trace

    def call(self, stage: str, role: str, system: str, prompt: str, schema: type[T]) -> T:
        cfg = self.config.for_role(role)
        provider = self.providers.get(cfg.provider) or next(iter(self.providers.values()))
        start = time.monotonic()
        out = provider.complete(cfg, system, prompt, schema)
        self.trace.log(TraceEntry(
            stage=stage, role=role, provider=provider.name, model=cfg.model,
            settings={"max_tokens": cfg.max_tokens, "effort": cfg.effort},
            prompt=system + "\n\n" + prompt, output=json.loads(out.model_dump_json()),
            seconds=round(time.monotonic() - start, 3),
        ))
        return out
