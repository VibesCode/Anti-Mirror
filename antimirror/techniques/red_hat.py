from .attack import AttackOut, make_apply
from .base import Technique

NAME = "Red Hat Analysis"
TECHNIQUE = Technique(
    name=NAME, origin="Intelligence (SAT)", stages=("attack",), role="attack",
    system=(
        "Reason from inside another actor or system involved in this question: a rival, a "
        "referee, an organism under selection. What would it do, and does that break the "
        "leading hypothesis? Then say honestly whether the hypothesis survives."
    ),
    output=AttackOut, apply=make_apply(NAME),
)
