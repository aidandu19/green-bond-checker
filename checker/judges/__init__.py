"""Backends that answer the checks. All return {check_id: probability_of_yes} plus run metadata.

- JevJudge: TypeSafe's Jev, a System One model that returns calibrated probabilities natively.
- ClaudeJudge: Claude asked for the same probabilities as JSON. Its numbers are self-reported,
  not calibrated, which is exactly what the benchmark compares.
"""
from .base import Judgement
from .jev import JevJudge
from .claude import ClaudeJudge


def get(name: str):
    return {"jev": JevJudge, "claude": ClaudeJudge}[name]()
