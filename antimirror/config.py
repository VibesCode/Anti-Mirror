"""Role -> provider/model mapping, read from roles.toml."""
from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class RoleConfig:
    provider: str
    model: str
    max_tokens: int = 16000
    effort: str | None = None


@dataclass
class Config:
    default: RoleConfig
    roles: dict[str, RoleConfig] = field(default_factory=dict)

    def for_role(self, role: str) -> RoleConfig:
        return self.roles.get(role, self.default)


DEFAULT = {"default": {"provider": "claude", "model": "claude-opus-5-5", "max_tokens": 16000}}


def load(path: str | Path = "roles.toml") -> Config:
    path = Path(path)
    data = tomllib.loads(path.read_text()) if path.exists() else DEFAULT
    base = data["default"]
    default = RoleConfig(**base)
    roles = {name: RoleConfig(**{**base, **over}) for name, over in data.get("roles", {}).items()}
    return Config(default, roles)
