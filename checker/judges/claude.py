"""Claude backend: the same checks, answered as JSON probabilities.

Uses the Anthropic Messages API when ANTHROPIC_API_KEY is set, otherwise the local `claude`
CLI in print mode. Claude's probabilities are self-reported; the benchmark measures how
consistent they are next to Jev's calibrated ones.
"""
import json, os, re, subprocess, time, urllib.request

from ..checks import CHECKS
from .base import Judgement

MODEL = os.environ.get("SCREENER_CLAUDE_MODEL", "claude-sonnet-5-5")
# USD per million tokens (input, output). Check current pricing before quoting the benchmark.
PRICES = {"claude-sonnet-5-5": (3.0, 15.0), "claude-haiku-5-5": (1.0, 5.0)}

PROMPT = """You are reviewing a green bond framework. Answer each yes/no question about the framework
below with the probability (0 to 1) that the answer is yes, using only what the document says.

<state>
{state}
</state>

Questions (id: question | what yes means | what no means):
{questions}

Reply with one JSON object mapping each id to a probability, and nothing else."""

EVIDENCE_PROMPT = """You are reviewing a green bond framework. Answer each yes/no question about the framework
below using only what the document says.

<state>
{state}
</state>

Questions (id: question | what yes means | what no means):
{questions}

For each id give:
- "p": the probability (0 to 1) that the answer is yes;
- "page": the page number (from the [page N] markers) of the passage that best decides the answer, or null if
  the answer is no because the document never addresses it;
- "quote": an exact quote of at most 30 words copied character for character from that page, or null.

Reply with one JSON object {{id: {{"p": ..., "page": ..., "quote": ...}}}} and nothing else."""


class ClaudeJudge:
    name = "claude"

    def __init__(self, model: str = MODEL):
        self.model = model
        self.key = os.environ.get("ANTHROPIC_API_KEY")

    def prompt(self, state: dict, checks=CHECKS) -> str:
        qs = "\n".join(f"- {c.id}: {c.question} | yes: {c.true} | no: {c.false}" for c in checks)
        return PROMPT.format(state=json.dumps(state, indent=1), questions=qs)

    def _api(self, prompt: str):
        body = json.dumps({"model": self.model, "max_tokens": 1500,
                           "messages": [{"role": "user", "content": prompt}]}).encode()
        req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, method="POST", headers={
            "x-api-key": self.key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as r:
            resp = json.loads(r.read())
        text = "".join(b.get("text", "") for b in resp["content"])
        u = resp.get("usage", {})
        return text, u.get("input_tokens", 0), u.get("output_tokens", 0)

    def _cli(self, prompt: str):
        out = subprocess.run(["claude", "-p", "--model", self.model, "--output-format", "json", "--tools", ""],
                             input=prompt, capture_output=True, text=True, timeout=600)
        resp = json.loads(out.stdout)
        if resp.get("is_error"):
            raise RuntimeError(f"claude CLI failed: {resp.get('result')}")
        u = resp.get("usage", {})
        tin = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
        return resp["result"], tin, u.get("output_tokens", 0)

    def judge(self, state: dict, checks=CHECKS, evidence: bool = False) -> Judgement:
        p = self.prompt(state, checks)
        if evidence:
            qs = "\n".join(f"- {c.id}: {c.question} | yes: {c.true} | no: {c.false}" for c in checks)
            p = EVIDENCE_PROMPT.format(state=json.dumps(state, indent=1), questions=qs)
        t0 = time.perf_counter()
        text, tin, tout = self._api(p) if self.key else self._cli(p)
        dt = time.perf_counter() - t0
        m = re.search(r"\{.*\}", text, re.S)
        if not m:
            raise RuntimeError(f"Claude returned no JSON: {text[:200]}")
        parsed = json.loads(m.group(0))
        ev = {k: v for k, v in parsed.items() if isinstance(v, dict)}
        answers = {k: max(0.0, min(1.0, float(v["p"] if isinstance(v, dict) else v))) for k, v in parsed.items()}
        missing = {c.id for c in checks} - answers.keys()
        if missing:
            raise RuntimeError(f"Claude skipped checks: {sorted(missing)}")
        pin, pout = PRICES.get(self.model, (0, 0))
        # Through the CLI the run is billed to a subscription, so cost is an estimate at API list prices.
        return Judgement(backend="claude", model=self.model, answers=answers, seconds=dt,
                         input_tokens=tin, output_tokens=tout, cost_usd=(tin * pin + tout * pout) / 1e6,
                         raw={"text": text, "evidence": ev})
