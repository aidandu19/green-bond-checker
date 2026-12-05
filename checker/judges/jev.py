"""TypeSafe Jev backend. One request per memo: the memo is the state, every check is a Noul.

Request shape follows https://docs.typesafe.ai/primitives/noul.md. Failed calls raise; they are
never read as a "no".
"""
import json, os, time, urllib.request

from ..checks import CHECKS
from .base import Judgement

URL = "https://api.typesafe.ai/v1/systemone"
PRICE_PER_MTOK = 0.042  # input tokens only; output is free (docs.typesafe.ai/models)


class JevJudge:
    name = "jev"

    def __init__(self, model: str = "jev-latest"):
        self.model = model
        self.key = os.environ.get("TYPESAFE_API_KEY")
        if not self.key:
            raise RuntimeError("Set TYPESAFE_API_KEY (console.typesafe.ai/keys) to use the Jev backend.")

    def payload(self, state: dict, checks=CHECKS) -> dict:
        return {
            "model": self.model,
            "state": state,
            "questions": {
                c.id: {"type": "noul", "instructions": c.question, "criteria": {"true": c.true, "false": c.false}}
                for c in checks
            },
        }

    def judge(self, state: dict, checks=CHECKS) -> Judgement:
        body = json.dumps(self.payload(state, checks)).encode()
        req = urllib.request.Request(URL, data=body, method="POST", headers={
            "Authorization": f"Bearer {self.key}", "Content-Type": "application/json"})
        t0 = time.perf_counter()
        with urllib.request.urlopen(req, timeout=120) as r:
            resp = json.loads(r.read())
        dt = time.perf_counter() - t0
        usage = resp.get("usage", {})
        tin = usage.get("input_tokens", 0)
        return Judgement(
            backend="jev", model=resp.get("model", self.model),
            answers={k: float(v["noul"]) for k, v in resp["answers"].items()},
            seconds=dt, input_tokens=tin, output_tokens=usage.get("output_tokens", 0),
            cost_usd=tin * PRICE_PER_MTOK / 1e6, raw=resp,
        )
