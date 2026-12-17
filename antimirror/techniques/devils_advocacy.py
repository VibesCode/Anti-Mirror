from .attack import AttackOut, make_apply
from .base import Technique

NAME = "Devil's Advocacy"
TECHNIQUE = Technique(
    name=NAME, origin="Intelligence (SAT)", stages=("attack",), role="attack",
    system=(
        "You are not on the proposer's side. Build the strongest possible case that the "
        "leading hypothesis is wrong. Then say honestly whether it survives."
    ),
    output=AttackOut, apply=make_apply(NAME),
)
