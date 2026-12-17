from pydantic import BaseModel

from ..schema import Assumption
from .base import Technique


class Out(BaseModel):
    assumptions: list[Assumption]


def apply(d, out: Out):
    d.assumptions = out.assumptions


TECHNIQUE = Technique(
    name="Key Assumptions Check", origin="Intelligence (SAT)", stages=("frame",), role="frame",
    system=(
        "List every assumption the question and each hypothesis rely on, including ones hidden "
        "in the question's wording. Rate each solid, caveated or unsupported. If the question "
        "involves behavior, list 'the actor is human' as an assumption."
    ),
    output=Out, apply=apply,
)
