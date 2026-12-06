"""Fetch and check every issuer in the catalog, in parallel, with page-cited evidence.

    python -m checker.batch --workers 4

Skips issuers already done. A failed fetch or model call is logged and left out; it is never
scored as a pass.
"""
import argparse, concurrent.futures as cf, dataclasses, json, pathlib, ssl, subprocess, urllib.request

import certifi

from .catalog import catalog
from .checks import state_for
from .evidence import verify
from .judges.claude import ClaudeJudge
from .score import score

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CTX = ssl.create_default_context(cafile=certifi.where())  # Mozilla CA bundle; this Python has no system roots
UA = {"User-Agent": "Mozilla/5.0 (green-bond-checker research script)"}
MAX_CHARS = 240_000  # roughly 60k tokens; longer frameworks are cut and the record says so


def pages_for(iss: dict) -> list[str]:
    # Reading-order text (no -layout): two-column layouts otherwise interleave lines, which garbles
    # what the model reads and breaks quote checking. See ITERATION_LOG v0.3.
    js = RAW / f"{iss['id']}-read.json"
    if js.exists():
        return json.loads(js.read_text())
    pdf = RAW / f"{iss['id']}-framework.pdf"
    if not pdf.exists():
        try:
            data = urllib.request.urlopen(urllib.request.Request(iss["framework"], headers=UA), timeout=120, context=CTX).read()
        except urllib.error.URLError as e:
            if "CERTIFICATE_VERIFY_FAILED" not in str(e):
                raise
            # Some servers omit an intermediate certificate. The system curl fetches it and still
            # verifies the chain; Python's ssl module does not.
            data = subprocess.run(["curl", "-sfL", "-A", UA["User-Agent"], "--max-time", "120", iss["framework"]], capture_output=True, check=True).stdout
        if data[:5] != b"%PDF-":
            raise RuntimeError("not a PDF")
        pdf.write_bytes(data)
    txt = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True).stdout
    pg = [p for p in txt.split("\f")]
    if sum(len(p) for p in pg) < 6000:
        raise RuntimeError("too little extractable text (scanned or graphics-only PDF)")
    js.write_text(json.dumps(pg))
    return pg


def one(iss: dict, out: pathlib.Path, judge: ClaudeJudge) -> str:
    dest = out / f"{iss['id']}.json"
    if dest.exists():
        return f"skip {iss['id']}"
    pages = pages_for(iss)
    title = pages[0].lower().replace(" - ", "-").replace("\n", " ")
    if ("sustainability-linked" in title or "slb framework" in title) and "green" not in title:
        # A sustainability-linked framework ties the coupon to KPIs and has no use of proceeds, so
        # the ICMA Green Bond Principles do not apply. Record it as out of scope instead of scoring it.
        dest.write_text(json.dumps({**iss, "pages": len(pages), "out_of_scope": "sustainability-linked"}, indent=2))
        return f"out  {iss['id']}: sustainability-linked, not scored"
    st = state_for(iss, pages)
    truncated = len(st["framework"]) > MAX_CHARS
    st["framework"] = st["framework"][:MAX_CHARS]
    j = judge.judge(st, evidence=True)
    rec = {**iss, "pages": len(pages), "truncated": truncated,
           "judgement": {k: v for k, v in dataclasses.asdict(j).items() if k != "raw"},
           "evidence": verify(j.raw.get("evidence", {}), pages), "score": score(j.answers)}
    dest.write_text(json.dumps(rec, indent=2))
    return f"ok   {iss['id']}: ICMA {rec['score']['icma_alignment']} risk {rec['score']['greenwashing_risk']}"


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=4); ap.add_argument("--run", default="claude-ev")
    a = ap.parse_args()
    out = ROOT / "data" / "results" / a.run; out.mkdir(parents=True, exist_ok=True)
    judge = ClaudeJudge()
    errors = {}
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(one, i, out, judge): i for i in catalog()}
        for f in cf.as_completed(futs):
            try:
                print(f.result(), flush=True)
            except Exception as e:
                errors[futs[f]["id"]] = str(e)[:200]; print(f"FAIL {futs[f]['id']}: {e}", flush=True)
    (out / "_errors.json").write_text(json.dumps(errors, indent=2))


if __name__ == "__main__":
    main()
