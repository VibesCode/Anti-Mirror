"""Technique plugins. Add one file with a TECHNIQUE and list it here."""
from . import ach, anti_mirror, devils_advocacy, key_assumptions, premortem, red_hat

ALL = [m.TECHNIQUE for m in (key_assumptions, anti_mirror, ach, devils_advocacy, red_hat,
                             premortem)]


def for_stage(stage: str):
    return [t for t in ALL if stage in t.stages]
