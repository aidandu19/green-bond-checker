"""Single-file scorecard page for a run: one card per issuer, component coverage, risks, gaps.

    python -m checker.report --run claude      # writes site/index.html
"""
import argparse, html, json, pathlib

from .checks import BY_ID, COMPONENTS

ROOT = pathlib.Path(__file__).resolve().parents[1]
CSS = """
:root{--bg:#f3f5f1;--ink:#17201a;--muted:#617066;--line:#dde3dc;--g:#2f7a4a;--a:#d39a21;--r:#b9402e;--card:#fff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 Inter,-apple-system,Segoe UI,sans-serif}
header{padding:30px 34px 6px}h1{margin:0;font-size:25px}.sub{color:var(--muted);max-width:860px;margin-top:4px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:18px;padding:18px 34px 34px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px}
.top{display:flex;justify-content:space-between;align-items:flex-start;gap:10px}
h2{font-size:17px;margin:0}.tag{color:var(--muted);font-size:12px}
.big{font-size:34px;font-weight:700;line-height:1}.big small{font-size:12px;color:var(--muted);font-weight:500;display:block;text-align:right}
.badge{display:inline-block;padding:3px 10px;border-radius:999px;color:#fff;font-size:12px;font-weight:600;margin-top:10px}
.row{display:grid;grid-template-columns:170px 1fr 38px;align-items:center;gap:8px;margin:7px 0;font-size:12.5px}
.bar{height:8px;background:var(--line);border-radius:4px;overflow:hidden}.bar i{display:block;height:100%}
h3{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:16px 0 6px}
ul{margin:0;padding-left:18px}li{margin:3px 0}.p{color:var(--muted);font-variant-numeric:tabular-nums}
footer{color:var(--muted);font-size:12px;padding:0 34px 30px}
"""


def colour(v: int) -> str:
    return "var(--g)" if v >= 80 else "var(--a)" if v >= 50 else "var(--r)"


def card(r: dict) -> str:
    s = r["score"]
    risk_c = {"low": "var(--g)", "medium": "var(--a)", "high": "var(--r)"}[s["greenwashing_risk"]]
    rows = "".join(
        f'<div class="row"><span>{c}</span><div class="bar"><i style="width:{s["coverage"][c]}%;background:{colour(s["coverage"][c])}"></i></div><span class="p">{s["coverage"][c]}%</span></div>'
        for c in COMPONENTS if c in s["coverage"])
    p = {x["id"]: x["p_yes"] for x in s["rows"]}

    def items(ids, empty):
        return "".join(f"<li>{html.escape(BY_ID[i].why)} <span class='p'>({i}, p={p[i]:.2f})</span></li>" for i in ids) or f"<li>{empty}</li>"

    return f"""<div class="card"><div class="top"><div><h2>{html.escape(r['issuer'])}</h2>
<div class="tag">{html.escape(r['type'])} · {html.escape(r['region'])}{' · has second-party opinion' if r.get('spo') else ''}</div>
<span class="badge" style="background:{risk_c}">greenwashing risk: {s['greenwashing_risk']}</span></div>
<div class="big" style="color:{colour(s['icma_alignment'])}">{s['icma_alignment']}<small>ICMA alignment</small></div></div>
{rows}<h3>Risk flags</h3><ul>{items(s['flags'], 'None found')}</ul>
<h3>Missing</h3><ul>{items(s['gaps'], 'Nothing missing')}</ul>
<h3>Unclear, read it yourself</h3><ul>{items(s['unclear'], 'None')}</ul></div>"""


def build(run: str) -> pathlib.Path:
    recs = [json.loads(p.read_text()) for p in sorted((ROOT / "data" / "results" / run).glob("*.json"))]
    if not recs:
        raise SystemExit("No results yet.")
    j = recs[0]["judgement"]
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Green Bond Claim Checker</title><style>{CSS}</style></head><body><header><h1>Green Bond Claim Checker</h1>
<div class="sub">Each framework is read against the four core components of the ICMA Green Bond Principles, the two key recommendations, and three common greenwashing risks. The model answers twenty yes/no questions; the scores and the risk level come from fixed rules in code.</div>
<div class="sub" style="font-size:12px;margin-top:8px">Backend: {html.escape(j['backend'])} ({html.escape(j['model'])})</div></header>
<div class="grid">{''.join(card(r) for r in recs)}</div>
<footer>Sources: issuer frameworks and second-party opinions as published. Research demo, not investment advice.</footer></body></html>"""
    out = ROOT / "site" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--run", default="claude")
    print(build(ap.parse_args().run))
