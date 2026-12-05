"""Check every framework in checker/sources.py with one backend and save the scorecards.

    python -m checker.run --backend jev
"""
import argparse, dataclasses, json, pathlib

from .checks import state_for
from .judges import get
from .score import score
from .sources import ISSUERS

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["jev", "claude"], required=True)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    judge = get(a.backend)
    out = ROOT / "data" / "results" / (a.backend + (f"-{a.tag}" if a.tag else ""))
    out.mkdir(parents=True, exist_ok=True)
    for iss in ISSUERS:
        pages = json.loads((ROOT / "data" / "raw" / f"{iss['id']}-framework.json").read_text())
        j = judge.judge(state_for(iss, pages))
        rec = {**iss, "judgement": {k: v for k, v in dataclasses.asdict(j).items() if k != "raw"}, "score": score(j.answers)}
        (out / f"{iss['id']}.json").write_text(json.dumps(rec, indent=2))
        s = rec["score"]
        print(f"{iss['issuer']:<35} ICMA {s['icma_alignment']:>3}  risk {s['greenwashing_risk']:<6} flags={s['flags']} gaps={s['gaps']}")


if __name__ == "__main__":
    main()
