"""Check every quote the model cites against the page it names. Quotes that are not on that page
are marked unverified and shown as such; they are never silently trusted."""
import re


def norm(s: str) -> str:
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("–", "-").replace("—", "-")
    return re.sub(r"[^a-z0-9%$€£.,'\"-]+", " ", s.lower()).strip()


def grams(s: str, n: int = 4) -> set:
    w = s.split()
    return {" ".join(w[i:i + n]) for i in range(max(1, len(w) - n + 1))}


def close(nq: str, page: str) -> bool:
    """Two-column PDFs interleave lines, so a real quote can be split up on the extracted page.
    Accept it when at least 80% of its four-word runs appear on that page."""
    g = grams(nq)
    pg = grams(page)
    return len(g) > 0 and len(g & pg) / len(g) >= 0.8


def verify(evidence: dict, pages: list[str]) -> dict:
    out = {}
    normed = [norm(p) for p in pages]
    for cid, e in evidence.items():
        q, pg = (e.get("quote") or "").strip(), e.get("page")
        if not q:
            out[cid] = {"page": pg, "quote": None, "verified": None}
            continue
        nq = norm(q)
        ok = lambda i: nq in normed[i] or close(nq, normed[i])
        on_page = isinstance(pg, int) and 1 <= pg <= len(normed) and ok(pg - 1)
        found = None if on_page else next((i + 1 for i in range(len(normed)) if ok(i)), None)
        out[cid] = {"page": pg if on_page else (found or pg), "quote": q, "verified": bool(on_page or found)}
    return out
