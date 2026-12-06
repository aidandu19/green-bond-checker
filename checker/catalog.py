"""The full issuer catalog: the three originals plus every list in data/sources/*.json."""
import json, pathlib

from .sources import ISSUERS

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXTRA = {
    "kenya-2019": {"lens": "South Africa and Africa", "country": "Kenya", "sector": "Sovereign", "framework_year": 2019},
    "uk-2025": {"lens": "Global benchmarks", "country": "United Kingdom", "sector": "Sovereign", "framework_year": 2025},
    "alphabet-2020": {"lens": "New York and US", "country": "United States", "sector": "Technology", "framework_year": 2020},
}
# Found but not scored, with the reason. Shown on the method page so nothing is dropped silently.
NOT_SCORED = {
    "avalonbay-2021": "The eligibility and process sections are images in the PDF, so the text is incomplete.",
}
SOURCE_DIRS = [ROOT / "data" / "sources"]


def catalog() -> list[dict]:
    out, seen = [], set()
    for i in ISSUERS:
        out.append({**i, **EXTRA.get(i["id"], {})})
        seen.add(i["id"])
    for f in sorted(x for d in SOURCE_DIRS for x in d.glob("*.json")):
        for i in json.loads(f.read_text()):
            # The same issuer can come from two research lists; keep the first copy.
            if i["id"] in NOT_SCORED:
                continue
            if i.get("framework") and i["id"] not in seen and i["framework"] not in seen:
                out.append(i); seen.update({i["id"], i["framework"]})
    return out
