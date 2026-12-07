"""Re-check every allocation quote against the report's own text.

    python3 scripts/verify_allocation.py        # needs pdftotext (brew install poppler)

Downloads each report in data/allocation/reports.json, extracts the text, and checks that every
quote appears in it (whitespace and quote marks normalised). Writes the result back as
"verified": true/false on each quote, so the page can show which quotes were confirmed in code.
Run it where the issuers' sites are reachable (a laptop or a GitHub Actions runner).
"""
import json, pathlib, re, subprocess, tempfile, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def norm(s: str) -> str:
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip().lower()


def text_of(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r, tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(r.read()); f.flush()
        return subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, text=True).stdout


def main():
    path = ROOT / "data" / "allocation" / "reports.json"
    reports = json.loads(path.read_text())
    for r in reports:
        if r.get("missing") or not r.get("quotes"):
            continue
        try:
            body = norm(text_of(r["url"]))
        except Exception as e:  # keep going; one dead link shouldn't stop the run
            print(f"{r['id']}: could not fetch ({e})")
            continue
        for q in r["quotes"]:
            q["verified"] = norm(q["text"]) in body
            print(f"{r['id']}: {'ok ' if q['verified'] else 'MISS'} {q['text'][:60]}")
    path.write_text(json.dumps(reports, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
