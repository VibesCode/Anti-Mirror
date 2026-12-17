"""Shared shape for techniques that try to break the leading hypothesis."""
from pydantic import BaseModel

from ..schema import Attack


class AttackOut(BaseModel):
    argument: str
    held: bool  # true if the leading hypothesis survives this attack


def make_apply(name: str):
    def apply(d, out: AttackOut):
        d.attacks.append(Attack(technique=name, target=d.leader or "", argument=out.argument,
                                held=out.held))
    return apply
