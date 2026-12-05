"""Turn check answers into a framework scorecard. All the judgment-to-verdict logic is here.

- Each answer is yes / no / unclear (thresholds in checks.py).
- An `expect` check scores its weight when present, half when unclear, nothing when missing.
- A `risk` check is a flag when present; unclear risks are listed for a human to read.
- Coverage per ICMA component is the weighted share of its expected elements found.
- The greenwashing level is set by rules on the risk flags, not by a model.
"""
from .checks import CHECKS, COMPONENTS, NO, YES


def verdict(p: float) -> str:
    return "yes" if p >= YES else "no" if p <= NO else "unclear"


def score(answers: dict) -> dict:
    rows, comp = [], {c: [0.0, 0] for c in COMPONENTS}
    for c in CHECKS:
        v = verdict(answers[c.id])
        if c.kind == "expect":
            got = {"yes": 1.0, "unclear": 0.5, "no": 0.0}[v] * c.weight
            comp[c.component][0] += got
            comp[c.component][1] += c.weight
            status = {"yes": "present", "unclear": "unclear", "no": "missing"}[v]
        else:
            status = {"yes": "flag", "unclear": "unclear", "no": "clear"}[v]
        rows.append({"id": c.id, "component": c.component, "kind": c.kind, "question": c.question,
                     "p_yes": round(answers[c.id], 3), "answer": v, "status": status, "weight": c.weight, "why": c.why})
    coverage = {k: round(100 * a / b) for k, (a, b) in comp.items() if b}
    exp_got = sum(a for a, _ in comp.values())
    exp_tot = sum(b for _, b in comp.values())
    flags = [r["id"] for r in rows if r["status"] == "flag"]
    level = "high" if "risk_fossil" in flags or len(flags) >= 2 else "medium" if flags or any(
        r["status"] == "unclear" and r["kind"] == "risk" for r in rows) else "low"
    return {"icma_alignment": round(100 * exp_got / exp_tot), "coverage": coverage,
            "greenwashing_risk": level, "flags": flags,
            "gaps": [r["id"] for r in rows if r["status"] == "missing"],
            "unclear": [r["id"] for r in rows if r["status"] == "unclear"], "rows": rows}
