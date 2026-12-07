"""Writes site/spend.html: the Promise vs Spend page. One static file, no libraries."""
import html, json, pathlib

from .spend import POINTS, RED, ROOT, TODAY

E = html.escape


def money(v, cur):
    if v is None:
        return "n/d"
    sym = {"USD": "$", "EUR": "€", "GBP": "£"}.get(cur, "")
    unit = f" {cur}" if not sym else ""
    return f"{sym}{v/1000:,.1f}bn{unit}" if v >= 1000 else f"{sym}{v:,.0f}m{unit}"


def short(name):
    for a, b in [("Federal Republic of Germany (Finanzagentur)", "Germany"), ("Kingdom of Saudi Arabia", "Saudi Arabia"),
                 ("Federative Republic of Brazil", "Brazil"), ("Arab Republic of Egypt", "Egypt"),
                 ("PG&E Corporation / Pacific Gas and Electric", "PG&E"), ("New York Power Authority", "NYPA"),
                 ("ORLEN S.A. (formerly PKN Orlen)", "Orlen"), ("JPMorgan Chase & Co.", "JPMorgan"),
                 ("Verizon Communications", "Verizon"), ("City of Cape Town", "Cape Town"), ("Repsol S.A.", "Repsol"),
                 ("Adani Green Energy", "Adani Green"), ("Amazon.com", "Amazon")]:
        if name == a:
            return b
    return name


def pct(c):
    return "" if c.get("pct") is None else f"{c['pct']:.0f}%"


def cat_colour(c, r):
    if c.get("social"):
        return "var(--gap)"
    if not c.get("green", True):
        return "var(--r)"
    return GREENS[i % len(GREENS)] if (i := c.get("_i", 0)) is not None else "var(--g)"


GREENS = ["#3ecf8e", "#2aa874", "#8fe3bd", "#1f7a55", "#c5f0dc"]


def findings(rows):
    by = {r["id"]: r for r in rows}
    f = []
    def g(i):
        return by.get(i, {})
    b = g("barclays-2021")
    if b:
        f.append(("Pools, not projects", f"65% of Barclays' reported green allocation ({money(400.44,'GBP')} of {money(b.get('allocated'),'GBP')}) is a pool of existing mortgages on energy-efficient homes. JPMorgan and Citi also match bonds to loan pools rather than bond by bond, so a pound or dollar can't be traced to a new project."))
    rp = g("repsol-2017")
    if rp:
        f.append(("Green money at refineries", f"Repsol put {rp.get('fossil_adjacent_pct',0):.0f}% of its 2017 green bond into efficiency upgrades at its refining and chemical plants. The framework allowed it; the latest report is from May 2020 and nothing newer has been published."))
    sa = g("kingdom-of-saudi-arabia-2024")
    if sa:
        f.append(("One broad line, no outside check", "Saudi Arabia's euro green bond put 75% into a single \"living natural resources and land use\" category through general budget programmes. 62% is operating spend, 69% refinances 2022 spending, there are no impact numbers, and the report says its data was not independently verified."))
    refi = sorted([r for r in rows if (r.get("refinancing_pct") or 0) >= 50], key=lambda r: -r["refinancing_pct"])
    if refi:
        names = ", ".join(f"{short(r['issuer'])} {r['refinancing_pct']:.0f}%" for r in refi)
        f.append(("Mostly paying for the past", f"{len(refi)} of {sum(1 for r in rows if not r.get('missing'))} issuers refinanced more than half: {names}. Germany's is by design (each year's bonds fund the previous year's budget); Adani's bond repaid existing debt and shareholder loans."))
    miss = [r for r in rows if r.get("missing")]
    if miss:
        f.append(("No report at all", " ".join(f"{short(r['issuer'])}: {r['note']}" for r in miss) + f" Egypt's framework scored {g('egypt-sovereign-2022').get('promise')} on promise, the highest in this set."))
    best = sorted([r for r in rows if not r.get("missing")], key=lambda r: -r["spend"])[:3]
    f.append(("Who shows their work", "Most transparent reports: " + ", ".join(f"{short(r['issuer'])} ({r['spend']})" for r in best) + ". Orlen, an oil refiner flagged in the news lens, publishes a clean renewables-only report with KPMG assurance of both allocation and impact."))
    return f


# Hand-placed labels where dots sit close together: (anchor, dx, dy).
LABEL = {"orlen-2021": ("end", -8, 0), "verizon-2020": ("start", 8, 0), "pepsico-2022": ("end", -8, 0),
         "repsol-2017": ("start", 8, -10), "germany-green-bund-2026": ("end", -8, 0), "jpmorgan-chase-2022": ("start", 8, -2),
         "orsted-green-finance-2025": ("end", -8, 0)}


def scatter(rows):
    pts = [r for r in rows if r["promise"] is not None]
    W, H, L, B, T, R = 560, 380, 52, 44, 18, 18
    x = lambda v: L + (v - 60) / 40 * (W - L - R)
    y = lambda v: T + (100 - v) / 100 * (H - T - B)
    s = [f'<svg viewBox="0 0 {W} {H}" class="sc" role="img" aria-label="Promise against spend for each issuer">']
    s.append(f'<polygon points="{x(60)},{y(60)} {x(100)},{y(100)} {x(100)},{y(0)} {x(60)},{y(0)}" fill="rgba(255,107,87,.06)"/>')
    for v in range(60, 101, 10):
        s.append(f'<line x1="{x(v)}" x2="{x(v)}" y1="{T}" y2="{H-B}" class="gl"/><text x="{x(v)}" y="{H-B+16}" class="ax" text-anchor="middle">{v}</text>')
    for v in range(0, 101, 25):
        s.append(f'<line x1="{L}" x2="{W-R}" y1="{y(v)}" y2="{y(v)}" class="gl"/><text x="{L-8}" y="{y(v)+4}" class="ax" text-anchor="end">{v}</text>')
    s.append(f'<line x1="{x(60)}" y1="{y(60)}" x2="{x(100)}" y2="{y(100)}" class="diag"/>')
    s.append(f'<text x="{x(99)}" y="{y(6)}" class="zone" text-anchor="end">Promises more than it shows</text>')
    s.append(f'<text x="{x(61)}" y="{y(95)}" class="zone ok">Shows more than it promised</text>')
    s.append(f'<text x="{(L+W-R)/2}" y="{H-6}" class="axt" text-anchor="middle">Promise: framework ICMA alignment</text>')
    s.append(f'<text transform="translate(14 {(T+H-B)/2}) rotate(-90)" class="axt" text-anchor="middle">Spend: allocation report transparency</text>')
    for r in pts:
        red = any(k in RED for k, _ in r["flags"])
        cx, cy = x(r["promise"]), y(r["spend"])
        anchor, dx, dy = LABEL.get(r["id"], ("end" if r["promise"] > 93 else "start", 0, 0))
        dx = dx or (-8 if anchor == "end" else 8)
        s.append(f'<g class="pt" data-id="{E(r["id"])}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" class="{"red" if red else "ok"}"/>'
                 f'<text x="{cx+dx:.1f}" y="{cy+4+dy:.1f}" text-anchor="{anchor}" class="lbl">{E(short(r["issuer"]))}</text>'
                 f'<title>{E(r["issuer"])}: promise {r["promise"]}, spend {r["spend"]}</title></g>')
    s.append("</svg>")
    return "".join(s)


def card(r):
    if r.get("missing"):
        return (f'<article class="card" id="{E(r["id"])}"><header><div><h3>{E(r["issuer"])}</h3><div class="sub">{E(r.get("lens") or "")}</div></div>'
                f'<div class="scores"><span>Promise <b>{r["promise"]}</b></span><span>Spend <b class="bad">0</b></span></div></header>'
                f'<p class="miss">{E(r["note"])}</p><div class="chips"><span class="chip red">No allocation report found</span></div></article>')
    cats = [{**c, "_i": i} for i, c in enumerate(r.get("categories") or [])]
    tot = sum(c.get("pct") or 0 for c in cats) or 1
    bar = "".join(f'<i style="width:{(c.get("pct") or 0)/tot*100:.2f}%;background:{cat_colour(c, r)}" title="{E(c["name"])}: {c.get("pct")}%"></i>' for c in cats)
    rows = "".join(f'<tr><td><span class="dot" style="background:{cat_colour(c, r)}"></span>{E(c["name"])}</td><td class="num">{money(c.get("amount"), r.get("currency"))}</td><td class="num">{pct(c)}</td></tr>' for c in cats)
    chips = "".join(f'<span class="chip {"red" if k in RED else "amb"}">{E(t)}</span>' for k, t in r["flags"])
    imp = "".join(f'<li>{E(i["metric"])}: <b class="num">{i["value"]:,.0f}</b> {E(i["unit"])}</li>' for i in (r.get("impact") or [])[:3]) or "<li>None reported</li>"
    rules = "".join(f'<li class="{"y" if r["earned"].get(k) else "n"}"><b>{r["earned"].get(k, 0)}/{w}</b> {E(t)}</li>' for k, w, t in POINTS)
    q = "".join(f'<blockquote>“{E(x["text"])}” <span>p. {x.get("page")}</span></blockquote>' for x in (r.get("quotes") or [])[:2])
    refi = "not stated" if r.get("refinancing_pct") is None else f'{r["refinancing_pct"]:.0f}%'
    a = r.get("assurance") or {}
    gap = r["gap"]
    gtxt = "framework not scored" if gap is None else (f"gap {gap:+d}" if gap else "no gap")
    return f'''<article class="card" id="{E(r["id"])}">
<header><div><h3>{E(r["issuer"])}</h3><div class="sub">{E(r.get("lens") or "")} · report as of {E(str(r.get("as_of")))} · <a href="{E(r["url"])}" target="_blank" rel="noopener">source PDF</a></div></div>
<div class="scores"><span>Promise <b>{r["promise"] if r["promise"] is not None else "n/a"}</b></span><span>Spend <b>{r["spend"]}</b></span><span class="gap {"bad" if (gap or 0) >= 20 else ""}">{gtxt}</span></div></header>
<div class="facts"><div><span>Allocated</span><b class="num">{money(r.get("allocated"), r.get("currency"))}</b></div><div><span>Unallocated</span><b class="num">{money(r.get("unallocated"), r.get("currency"))}</b></div><div><span>Refinancing</span><b class="num">{refi}</b></div><div><span>External check</span><b>{E(a.get("provider") or "none named")}</b></div></div>
<div class="bar">{bar}</div>
<div class="chips">{chips}</div>
<details><summary>Where the money went, impact and score</summary>
<div class="det"><table>{rows}</table><div><h4>Impact</h4><ul class="imp">{imp}</ul><h4>Spend score</h4><ul class="rules">{rules}</ul></div></div>
{q}</details></article>'''


def write(rows):
    live = [r for r in rows if not r.get("missing")]
    refi = sum(1 for r in live if (r.get("refinancing_pct") or 0) >= 50)
    budget = sum(1 for r in live if "budget_lines" in r.get("tags", []))
    miss = sum(1 for r in rows if r.get("missing"))
    fs = "".join(f'<div class="f"><h3>{E(h)}</h3><p>{E(t)}</p></div>' for h, t in findings(rows))
    cards = "\n".join(card(r) for r in rows)
    css = (ROOT / "checker" / "spend.css").read_text()
    page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Promise vs Spend: green bonds</title><style>{css}</style></head><body>
<section class="hero"><div class="wrap">
<div class="eyebrow"><i></i>Promise vs Spend · Green Bond Claim Checker</div>
<h1>Frameworks say what green bonds can fund. Allocation reports say what they did fund.</h1>
<p class="lede">For {len(rows)} issuers already scored on their frameworks, this page reads the latest allocation report and scores how much of the spending you can actually see. Promise is the framework's ICMA alignment; Spend is seven fixed rules in code. A big gap means the paperwork promised more than the report shows.</p>
<div class="kpis"><div class="kpi"><b>{len(rows)}</b><span>issuers checked</span></div><div class="kpi"><b>{refi}</b><span>refinanced more than half</span></div><div class="kpi"><b>{budget}</b><span>fund government budget lines</span></div><div class="kpi"><b>{miss}</b><span>with no allocation report</span></div></div>
<p class="back"><a href="index.html">← Framework explorer</a></p>
</div></section>
<main class="wrap">
<section><h2>What the reports show</h2><div class="fs">{fs}</div></section>
<section class="split"><div><h2>Promise against spend</h2><p class="note">Dots below the line promise more than they show. Red dots carry a red flag (fossil-adjacent spend, refinancing over half, budget lines or no report).</p>{scatter(rows)}</div>
<div class="how"><h2>How Spend is scored</h2><ul>{"".join(f"<li><b>{w}</b> {E(t)}</li>" for _, w, t in POINTS)}</ul><p class="note">Flags describe what a report shows. None of them is a finding that a bond is greenwashing: a sovereign funding last year's rail budget can be perfectly legitimate, it is just harder to trace.</p></div></section>
<section><h2>Issuer by issuer <span class="note">sorted by gap</span></h2>{cards}</section>
<section class="method"><h2>Method</h2><p>Reports were found by search on the issuer's investor pages and read on {TODAY:%d %B %Y}. Amounts are as reported, in the report's currency; where a report gave only a total, the category split is left blank rather than guessed. Banks that match bonds against loan pools report the pool, which can exceed the bonds outstanding. Quotes are re-checked against the PDF text by <code>scripts/verify_allocation.py</code>. Data: <code>data/allocation/reports.json</code>. Rules: <code>checker/spend.py</code>.</p></section>
</main></body></html>'''
    out = ROOT / "site" / "spend.html"
    out.write_text(page)
    return out
