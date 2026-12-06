"""The explorer: one static page over every checked framework, grouped by lens.

    python -m checker.explorer --run claude-ev      # writes site/index.html

Everything the page shows comes from the result files. Wording on the page says "flag", never
"greenwashing": a flag means the framework text allows something investors usually question,
and every flag links to the page and sentence it came from.
"""
import argparse, json, pathlib, re

from .checks import CHECKS, COMPONENTS

ROOT = pathlib.Path(__file__).resolve().parents[1]

LABEL = {
    "uop_categories": "Named project categories", "uop_eligibility_criteria": "Measurable eligibility thresholds",
    "uop_objectives": "Categories mapped to objectives", "uop_refinancing": "Refinancing share or look-back",
    "uop_exclusions": "Exclusion list", "pes_process": "Selection process", "pes_committee": "Named selection committee",
    "pes_es_risk": "E&S risk management", "pes_strategy_link": "Link to climate strategy",
    "mop_tracking": "Proceeds tracked", "mop_unallocated": "Unallocated proceeds policy",
    "mop_verification": "External check on allocation", "rep_allocation": "Allocation reporting",
    "rep_impact": "Named impact metrics", "rep_methodology": "Impact methodology disclosed",
    "ext_spo": "Pre-issuance external review", "ext_taxonomy": "Taxonomy or standard referenced",
    "risk_fossil": "Fossil fuel assets eligible", "risk_vague_categories": "Catch-all category",
    "risk_general_budget": "Budget lines, subsidies or tax reliefs eligible",
}
SHORT = {"Industrial Development Corporation of South Africa": "IDC (SA)", "European Investment Bank": "EIB",
         "Development Bank of Southern Africa": "DBSA", "New York Power Authority": "NYPA"}


def short(name: str) -> str:
    if name in SHORT:
        return SHORT[name]
    n = re.sub(r"\s*\(.*?\)", "", name)
    n = re.sub(r"^(Government of|Republic of|Kingdom of|Federal Republic of|State of the|State of)\s+", "", n)
    return re.sub(r" (Corporation|Group|Inc\.|S\.A\.|plc)$", "", n)[:24]


LENSES = ["New York and US", "In the news", "South Africa and Africa", "Global benchmarks"]


def load(run: str) -> tuple[list[dict], list[dict]]:
    out, oos = [], []
    for p in sorted((ROOT / "data" / "results" / run).glob("*.json")):
        if p.name.startswith("_"):
            continue
        r = json.loads(p.read_text())
        if r.get("out_of_scope"):
            oos.append({k: r.get(k) for k in ("id", "issuer", "type", "sector", "country", "lens", "framework", "news")})
            continue
        s = r["score"]
        out.append({
            "id": r["id"], "issuer": r["issuer"], "short": short(r["issuer"]), "type": r.get("type", ""), "sector": r.get("sector", ""),
            "country": r.get("country", ""), "lens": r.get("lens", "Global benchmarks"),
            "year": r.get("framework_year"), "framework": r["framework"], "spo": r.get("spo"),
            "news": r.get("news"), "pages": r.get("pages"), "truncated": r.get("truncated", False),
            "icma": s["icma_alignment"], "coverage": s["coverage"], "risk": s["greenwashing_risk"],
            "flags": s["flags"], "gaps": s["gaps"], "unclear": s["unclear"],
            "rows": [{"id": x["id"], "status": x["status"], "p": x["p_yes"], **(r.get("evidence", {}).get(x["id"]) or {})}
                     for x in s["rows"]],
        })
    return out, oos


def build(run: str) -> pathlib.Path:
    data, oos = load(run)
    from .catalog import NOT_SCORED, catalog
    names = {i["id"]: i["issuer"] for i in catalog()}
    errs = json.loads((ROOT / "data" / "results" / run / "_errors.json").read_text()) if (ROOT / "data" / "results" / run / "_errors.json").exists() else {}
    reason = lambda e: ("Graphics-only PDF, too little text to read" if "too little" in e else "Source blocked automated download" if "403" in e else "Could not download")
    skipped = [{"issuer": names.get(k, k), "why": reason(v)} for k, v in errs.items()] + \
              [{"issuer": k, "why": v} for k, v in NOT_SCORED.items()] + \
              [{"issuer": o["issuer"], "why": "Sustainability-linked framework, no use of proceeds"} for o in oos]
    if not data:
        raise SystemExit("No results yet.")
    checks = [{"id": c.id, "component": c.component, "kind": c.kind, "label": LABEL[c.id], "why": c.why,
               "question": c.question.replace("`framework`", "the framework")} for c in CHECKS]
    page = (pathlib.Path(__file__).with_name("explorer.html").read_text()
            .replace("__DATA__", json.dumps(data)).replace("__OOS__", json.dumps(oos)).replace("__SKIPPED__", json.dumps(skipped)).replace("__CHECKS__", json.dumps(checks))
            .replace("__COMPONENTS__", json.dumps(COMPONENTS[:-1])).replace("__LENSES__", json.dumps(LENSES)))
    out = ROOT / "site" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--run", default="claude-ev")
    print(build(ap.parse_args().run))
