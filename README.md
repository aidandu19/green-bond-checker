# Green Bond Claim Checker

**Reads a green bond framework the way a second-party-opinion reviewer does: twenty yes/no checks against the ICMA Green Bond Principles and the usual greenwashing risks, turned into a scorecard in plain code.**

Why it matters: green bond issuance runs to hundreds of billions a year, and every deal comes with a framework that investors are meant to read and few have time to. Second-party opinions are paid for by the issuer. A fast, transparent first read lets an investor see in a minute which frameworks are thin on reporting, vague on use of proceeds, or quietly fund gas.

> Status: corpus, checks, scoring and both model backends are built and tested. The first live run waits on API keys, so no results are published yet.

## What it checks

| ICMA component | Examples of checks |
|---|---|
| Use of proceeds | Named categories, measurable eligibility thresholds, refinancing share, exclusion list |
| Project selection | Selection process, accountable committee, environmental and social risk screening |
| Management of proceeds | Tracking account, unallocated proceeds, external verification |
| Reporting | Allocation reports, impact metrics, impact methodology |
| External review | Second-party opinion, taxonomy alignment |
| Greenwashing risk | Fossil assets in eligible categories, catch-all categories, tax expenditures |

Every question is in [`checker/checks.py`](checker/checks.py), next to its weight and a one-line reason an investor would care.

## Corpus

Kenya's sovereign green bond framework, the UK's 2025 Green Financing Framework (green gilts) with its second-party opinion, and Alphabet's 2020 Sustainability Bond Framework with Sustainalytics' opinion. The opinions are the first yardstick: where the checker and a paid reviewer disagree is where the interesting findings are.

## Built on

The pipeline follows [ChatReport](https://github.com/EdisonNi-hku/chatreport) (Ni, Bingler, Leippold et al., 2023, Apache-2.0), which checks corporate climate reports against TCFD. This project points the same idea at bond frameworks and the ICMA principles, and swaps free-text answers for typed yes/no judgments with probabilities. [Integration with the ChatReport code is the next step.]

## Run it

```bash
brew install poppler
python3 scripts/fetch.py
export TYPESAFE_API_KEY=...        # or ANTHROPIC_API_KEY
python3 -m checker.run --backend jev
```

Read next: [docs/DESIGN.md](docs/DESIGN.md), [docs/ITERATION_LOG.md](docs/ITERATION_LOG.md), [docs/TALK_TRACK.md](docs/TALK_TRACK.md).

Frameworks and opinions are public documents from their issuers and reviewers and are not redistributed here; `scripts/fetch.py` downloads them from source. Not investment advice.
