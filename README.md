# Green Bond Claim Checker

**Reads green bond frameworks the way a second-party-opinion reviewer does, at scale: 100 frameworks, 2,247 pages, twenty yes/no checks each against the ICMA Green Bond Principles. Every answer cites the page and sentence behind it, and code confirms the sentence is really in the PDF.**

**Live explorer: [aidandu19.github.io/green-bond-checker](https://aidandu19.github.io/green-bond-checker/)**

## Launch film

[![55-second launch film, click for the version with sound](docs/media/launch.gif)](docs/media/launch.mp4)

**Why I built it.** Every green bond promises to fund something green, but most investors never read the framework and rely on a review the issuer paid for. I wanted to see which green investments really go to good causes, and which are greenwashing.

![Tour of the explorer](docs/img/tour.gif)

Green bond frameworks say what the money can fund. Investors are meant to read them; most rely on a second-party opinion the issuer paid for. This tool gives a fast, transparent first read and shows which frameworks deserve a second look, and why, with the quote to prove it.

## Findings (Dec 2026, Claude backend)

- **Same call as the paid reviewer on UK green gilts.** Working on its own, the checker found the UK framework sets no measurable eligibility thresholds. S&P's second-party opinion on the same document makes the same point.
- **Three frameworks allow fossil assets, and they are not the usual suspects.** South Africa's IDC allows renewable projects built to power fossil fuel activities. The EIB allows co-firing plants that run on natural gas alongside renewables, if an emissions threshold is met. ČEZ allows gas-fired generation, in line with the EU taxonomy's transitional rules. Six more are unclear on fossil eligibility and worth reading: Repsol, Snam, Barclays, Engie, Saudi Arabia and Japan's transition bonds.
- **The most-criticised issuers mostly have clean frameworks.** Median ICMA alignment in the news lens is 91. Six of them (Eni, Enel, Enbridge, JBS, H&M, Air France-KLM) use sustainability-linked frameworks instead, where the money can go anywhere. The controversy sits outside the document, which is why the next step is reading allocation reports.
- **Sovereigns flag on design, not misuse.** 17 of 20 sovereign frameworks let proceeds fund budget lines, subsidies or tax reliefs. No corporate framework does. That money is harder to trace, which is all the flag says.
- **New York and US frameworks are the thinnest.** Median alignment 82, against 91 in every other lens. Most leave impact methodology and the mapping of categories to environmental objectives missing or unclear, and over half have no exclusion list.

| | |
|---|---|
| ![Read these first](docs/img/watchlist.png) | ![IDC scorecard with cited quote](docs/img/scorecard.png) |
| ![In the news lens](docs/img/in-the-news.png) | ![South Africa and Africa lens](docs/img/south-africa.png) |

Every flag says what the framework text allows, with the page. None of it is a finding that a bond is greenwashing: frameworks set rules, and what was financed is in the allocation reports.

## Promise vs Spend (new)

**[Live page: aidandu19.github.io/green-bond-checker/spend.html](https://aidandu19.github.io/green-bond-checker/spend.html)**

A framework says what the money *can* fund. The allocation report says what it *did* fund. For 18 issuers already scored here, the latest allocation report was read and scored on seven fixed rules (amounts by category, unallocated balance, refinancing share, impact numbers, an external check on allocation, report age, and whether spend can be traced to projects). Promise is the framework's ICMA alignment; the gap between the two is the headline.

- **Pools, not projects.** 65% of Barclays' reported green allocation is a pool of existing mortgages on efficient homes. JPMorgan and Citi also match bonds to loan pools, so money can't be traced to a new project.
- **Green money at refineries.** Repsol's 2017 green bond went 65% to efficiency upgrades at refining and chemical plants. The latest report is from 2020.
- **One broad line, no outside check.** Saudi Arabia's euro green bond put 75% into one land-use category through budget programmes, 62% of it operating spend, with no impact numbers and no independent verification.
- **Mostly paying for the past.** Adani Green (100%), Germany (97%, by design), Saudi Arabia (69%) and PG&E (60%) refinanced more than half.
- **No report at all.** Egypt, whose framework scores highest on promise in this set (96), and Amazon publish no allocation report for their bonds.
- **Who shows their work.** Ørsted, Verizon, Brazil and Orlen score 85 on spend. Orlen, an oil refiner, publishes a clean renewables-only report with KPMG assurance of allocation and impact.

Rules: [`checker/spend.py`](checker/spend.py). Data: [`data/allocation/reports.json`](data/allocation/reports.json). Quotes are re-checked against the PDF text by [`scripts/verify_allocation.py`](scripts/verify_allocation.py).

## The explorer

`site/index.html` is one static file. Four lenses (New York and US, in the news, South Africa and Africa, global benchmarks), a risk map, filters, a "read these first" list, and a scorecard for each issuer with ICMA component bars, every flag and gap with its quote and a link to the exact PDF page, the second-party opinion where one exists, and for news-lens issuers the article that put them there. The method page lists every check and every framework that was found but not scored, with the reason.

## What it checks

| ICMA component | Examples of checks |
|---|---|
| Use of proceeds | Named categories, measurable eligibility thresholds, refinancing share, exclusion list |
| Project selection | Selection process, accountable committee, environmental and social risk screening |
| Management of proceeds | Tracking account, unallocated proceeds, external verification |
| Reporting | Allocation reports, impact metrics, impact methodology |
| External review | Second-party opinion, taxonomy alignment |
| Risk flags | Fossil assets eligible, catch-all categories, budget lines, subsidies or tax reliefs |

Every question is in [`checker/checks.py`](checker/checks.py) with its weight and a one-line reason. Scores and risk levels come from fixed rules in [`checker/score.py`](checker/score.py), never from the model.

## How it holds up

- **Quotes check out.** 98% of 1,711 cited quotes were found in the source PDF by code. The rest are shown with a warning.
- **It refuses what it can't read fairly.** Sustainability-linked frameworks, graphics-only PDFs and documents whose key sections are images are listed, not scored.
- **Known weakness.** One risk question bundles budget lines, subsidies and tax reliefs; Sweden is flagged with a quote that excludes tax reliefs but allows budget spending. Splitting it is next. Scores within a few points should be read as equal: borderline answers move between runs.

## Built on

The pipeline follows [ChatReport](https://github.com/EdisonNi-hku/chatreport) (Ni, Bingler, Leippold et al., 2023, Apache-2.0), which checks corporate climate reports against TCFD. This project points the same idea at bond frameworks and the ICMA principles, swaps free-text answers for typed yes/no judgments with probabilities, and adds code-verified evidence.

## Run it

```bash
brew install poppler
pip install certifi
python3 -m checker.batch --workers 4     # fetch, read and score every framework in data/sources
python3 -m checker.explorer              # writes site/index.html
```

Read next: [docs/DESIGN.md](docs/DESIGN.md), [docs/ITERATION_LOG.md](docs/ITERATION_LOG.md), [docs/TALK_TRACK.md](docs/TALK_TRACK.md).

Frameworks, opinions and articles are public documents from their publishers and are linked, not redistributed. Research demo by Aidan Du Preez, not investment advice.
