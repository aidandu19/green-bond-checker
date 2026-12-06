# Green Bond Claim Checker

**Reads a green bond framework the way a second-party-opinion reviewer does: twenty yes/no checks against the ICMA Green Bond Principles and the usual greenwashing risks, turned into a scorecard in plain code.**

Why it matters: green bond issuance runs to hundreds of billions a year, and every deal comes with a framework that investors are meant to read and few have time to. Second-party opinions are paid for by the issuer. A fast, transparent first read lets an investor see in a minute which frameworks are thin on reporting, vague on use of proceeds, or quietly fund gas.

![Scorecards for Alphabet, Kenya and the UK](docs/img/scorecards.png)

## First results (Claude backend, Dec 2026)

- **All three frameworks score 84 to 89 on ICMA alignment**, which matches the market's view that they are mainstream, well-structured frameworks. The useful output is the gaps.
- **Agrees with the paid reviewer on the UK.** The checker flags that the UK framework sets no measurable eligibility thresholds. The UK's second-party opinion makes the same point about energy efficiency ("there is not a specific savings threshold"). It also flags that proceeds can fund tax reliefs and subsidies, which sets the UK's greenwashing risk to medium.
- **Disagrees with the paid reviewer on Alphabet.** The checker finds no description of how environmental and social risks of funded projects are managed in the framework. Sustainalytics calls Alphabet "well positioned" on those risks, but that judgment rests on company-wide policies rather than the framework text. Both can be right, and that's exactly the distinction an investor should see.
- **Kenya's** gaps are the absence of measurable thresholds and of an exclusion list.
- **Stable.** A repeat run gave the same gaps and flags, with alignment scores moving by at most 2 points.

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
