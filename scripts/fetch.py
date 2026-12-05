"""Download each framework (and SPO) and extract text page by page with pdftotext."""
import json, pathlib, subprocess, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from checker.sources import ISSUERS

RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (green-bond-checker research script)"}


def pages(pdf: pathlib.Path) -> list[str]:
    out = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout
    return out.split("\f")


for iss in ISSUERS:
    for kind in ("framework", "spo"):
        url = iss.get(kind)
        if not url:
            continue
        pdf = RAW / f"{iss['id']}-{kind}.pdf"
        if not pdf.exists():
            try:
                pdf.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read())
            except Exception as e:
                print(f"FAIL {pdf.name}: {e}")
                continue
        head = pdf.read_bytes()[:5]
        if head != b"%PDF-":
            print(f"NOT A PDF {pdf.name}: {head!r}")
            continue
        pg = pages(pdf)
        (RAW / f"{iss['id']}-{kind}.json").write_text(json.dumps(pg))
        print(f"ok {pdf.name}: {len(pg)} pages, {sum(len(p) for p in pg)//4} tokens approx")
