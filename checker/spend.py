"""Promise vs Spend: what issuers said they would fund, against what they report they funded.

    python -m checker.spend                 # prints the table
    python -m checker.spend --page          # also writes site/spend.html

"Promise" is the framework's ICMA alignment score from the existing run (data/results/claude-ev).
"Spend" is a transparency score for the latest allocation report (data/allocation/reports.json),
computed here from fixed rules, never by a model. Flags say what the report shows; none of them
is a finding that a bond is greenwashing.
"""
import argparse, datetime as dt, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
TODAY = dt.date(2026, 12, 7)
STALE_MONTHS = 18

# Spend transparency: what a careful investor needs to see in an allocation report.
POINTS = [
    ("amounts", 20, "Amounts given for every spending category"),
    ("unallocated", 10, "Unallocated balance stated"),
    ("refinancing", 15, "Refinancing share stated"),
    ("impact", 15, "Impact measured in numbers"),
    ("assurance", 15, "Named external check on allocation"),
    ("fresh", 10, f"Report less than {STALE_MONTHS} months old"),
    ("projects", 15, "Spend traceable to projects, not pools or budget lines"),
]

TAG_TEXT = {
    "fossil_adjacent": "Spend at fossil-fuel assets",
    "budget_lines": "Funds government budget lines, grants or subsidies",
    "portfolio_pool": "Matched to a pool of loans, not bond by bond",
    "operating_spend": "Operating costs counted as green spend",
    "not_yet_built": "Projects not yet in service",
    "no_project_detail": "No project-level detail",
}
RED = {"fossil_adjacent", "refinancing_heavy", "missing_report", "budget_lines"}


def as_of_date(s: str | None) -> dt.date | None:
    if not s:
        return None
    m = re.match(r"(\d{4})-(0[1-9]|1[0-2])(?:-(\d{2}))?$", s)
    if not m:
        m2 = re.search(r"(\d{4})", s)
        return dt.date(int(m2.group(1)), 12, 31) if m2 else None
    return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3) or 28))


def months_old(d: dt.date | None) -> int | None:
    return None if d is None else (TODAY.year - d.year) * 12 + TODAY.month - d.month


def score(r: dict) -> dict:
    """Score one report. Returns points earned per rule, total, and flags."""
    if r.get("missing"):
        return {"total": 0, "earned": {}, "flags": [("missing_report", "No allocation report found")], "age": None}
    cats = r.get("categories") or []
    age = months_old(as_of_date(r.get("as_of")))
    tags = set(r.get("tags", []))
    a = r.get("assurance") or {}
    ok = {
        "amounts": bool(cats) and all(c.get("amount") is not None for c in cats),
        "unallocated": r.get("unallocated") is not None,
        "refinancing": r.get("refinancing_pct") is not None,
        "impact": bool(r.get("impact")),
        "assurance": bool(a.get("provider")) and a.get("scope") in ("allocation", "both"),
        "fresh": age is not None and age <= STALE_MONTHS,
        "projects": not (tags & {"portfolio_pool", "budget_lines", "no_project_detail"}),
    }
    earned = {k: (w if ok[k] else 0) for k, w, _ in POINTS}
    flags = []
    if r.get("fossil_adjacent_pct"):
        flags.append(("fossil_adjacent", f"{r['fossil_adjacent_pct']:.0f}% spent at fossil-fuel assets"))
    if (r.get("refinancing_pct") or 0) >= 50:
        flags.append(("refinancing_heavy", f"{r['refinancing_pct']:.0f}% refinanced past spending"))
    for t in ("budget_lines", "operating_spend", "portfolio_pool", "not_yet_built", "no_project_detail"):
        if t in tags:
            flags.append((t, TAG_TEXT[t]))
    if not ok["impact"]:
        flags.append(("no_impact", "No impact numbers"))
    if not ok["assurance"]:
        flags.append(("no_assurance", "No named external check on allocation"))
    if not ok["fresh"]:
        flags.append(("stale", f"Latest report is {age} months old" if age is not None else "Report date unclear"))
    return {"total": sum(earned.values()), "earned": earned, "flags": flags, "age": age}


def promise(rid: str) -> int | None:
    p = ROOT / "data" / "results" / "claude-ev" / f"{rid}.json"
    if not p.exists():
        return None
    r = json.loads(p.read_text())
    return None if r.get("out_of_scope") else r["score"]["icma_alignment"]


def load() -> list[dict]:
    reports = json.loads((ROOT / "data" / "allocation" / "reports.json").read_text())
    issuers = {}
    for f in (ROOT / "data" / "sources").glob("*.json"):
        for s in json.loads(f.read_text()):
            issuers.setdefault(s["id"], s)
    rows = []
    for r in reports:
        s = issuers.get(r["id"], {})
        sc = score(r)
        p = promise(r["id"])
        rows.append({**r, "issuer": s.get("issuer", r["id"]), "lens": s.get("lens"), "type": s.get("type"),
                     "framework": s.get("framework"), "promise": p, "spend": sc["total"], "earned": sc["earned"],
                     "flags": sc["flags"], "age": sc["age"],
                     "gap": None if p is None else p - sc["total"]})
    rows.sort(key=lambda x: (-(x["gap"] if x["gap"] is not None else -999), x["issuer"]))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", action="store_true")
    a = ap.parse_args()
    rows = load()
    for r in rows:
        red = [f for f, _ in r["flags"] if f in RED]
        print(f"{r['issuer'][:34]:34} promise {str(r['promise']):>4}  spend {r['spend']:>3}  gap {str(r['gap']):>4}  {','.join(red)}")
    if a.page:
        from .spend_page import write
        print("wrote", write(rows))


if __name__ == "__main__":
    main()
