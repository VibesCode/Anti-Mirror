from .attack import AttackOut, make_apply
from .base import Technique

NAME = "Premortem"
TECHNIQUE = Technique(
    name=NAME, origin="Intelligence / Klein", stages=("attack",), role="attack",
    system=(
        "It is one year later and the leading hypothesis turned out to be wrong. Explain the "
        "most likely reason why. Then say honestly whether that failure is likely enough to "
        "break the hypothesis now."
    ),
    output=AttackOut, apply=make_apply(NAME),
)
