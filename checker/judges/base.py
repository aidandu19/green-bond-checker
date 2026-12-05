from dataclasses import dataclass, field


@dataclass
class Judgement:
    backend: str
    model: str
    answers: dict            # check_id -> probability the answer is yes
    seconds: float
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    raw: dict = field(default_factory=dict)
