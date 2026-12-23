# Green Bond Claim Checker

**Reads green bond frameworks the way a second-party reviewer does: 100 frameworks, 2,247 pages, twenty yes or no checks each against the ICMA Green Bond Principles.** Every flag cites the page and sentence behind it, and code confirms the sentence is really in the PDF.

<a href="https://aidandu19.github.io/green-bond-checker/"><img alt="Three of 100 green bond frameworks still allow fossil fuel assets, shown as one square per framework" src="docs/img/hero.png"></a>

**[Open the live explorer](https://aidandu19.github.io/green-bond-checker/)** · [Findings](#findings-dec-2026-claude-backend) · [How it is prompted](#how-it-is-prompted) · [Run it](#run-it) · [55-second film](docs/media/launch.mp4)

**Why I built it.** Every green bond comes with a framework that says what the money can fund. Investors are meant to read it, but most rely on a second-party opinion the issuer paid for. I wanted a fast, transparent first read that shows which frameworks deserve a second look, and why, with the quote to prove it.

## Findings (Dec 2026, Claude backend)

- **Same call as the paid reviewer on UK green gilts.** Working on its own, the checker found the UK framework sets no measurable eligibility thresholds. S&P's second-party opinion on the same document makes the same point.
- **Three frameworks allow fossil assets, and they are not the usual suspects.** South Africa's IDC allows renewable projects built to power fossil fuel activities. The EIB allows co-firing plants that run on natural gas alongside renewables, if an emissions threshold is met. ČEZ allows gas-fired generation, in line with the EU taxonomy's transitional rules. Six more are unclear on fossil eligibility and worth reading: Repsol, Snam, Barclays, Engie, Saudi Arabia and Japan's transition bonds.
- **The most-criticised issuers mostly have clean frameworks.** Median ICMA alignment in the news lens is 91. Six of them (Eni, Enel, Enbridge, JBS, H&M, Air France-KLM) use sustainability-linked frameworks instead, where the money can go anywhere. The controversy sits outside the document, which is why the next step is reading allocation reports.
- **Sovereigns flag on design, not misuse.** 17 of 20 sovereign frameworks let proceeds fund budget lines, subsidies or tax reliefs. No corporate framework does. That money is harder to trace, which is all the flag says.
- **New York and US frameworks are the thinnest.** Median alignment 82, against 91 in every other lens. Most leave impact methodology and the mapping of categories to environmental objectives missing or unclear, and over half have no exclusion list.

| The six to read first | One framework's scorecard |
|---|---|
| <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/watchlist-dark.png"><img alt="Six frameworks with the most risk flags, each with the quoted sentence" src="docs/img/watchlist-light.png"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/scorecard-dark.png"><img alt="IDC scorecard with its ICMA bars, flag and quoted page" src="docs/img/scorecard-light.png"></picture> |

Every flag says what the framework text allows, with the page. None of it is a finding that a bond is greenwashing: frameworks set rules, and what was financed is in the allocation reports.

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

## How it is prompted

| Technique | Where | Why |
|---|---|---|
| **Decomposition into atomic questions** | [`checker/checks.py`](checker/checks.py) | Twenty narrow yes or no questions, each saying what a yes and a no mean. "Is this greenwashing?" is never asked. |
| **Quote-grounded output** | `EVIDENCE_PROMPT` in [`checker/judges/claude.py`](checker/judges/claude.py) | Each answer returns a probability, a page and an exact quote of at most 30 words. |
| **Code verification** | [`checker/evidence.py`](checker/evidence.py) | The quote is searched for in the PDF. If it isn't there, the page says so. |
| **Scoring outside the model** | [`checker/score.py`](checker/score.py) | The model answers questions. Fixed rules turn the answers into scores and risk levels. |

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

Read next: [docs/DESIGN.md](docs/DESIGN.md), [docs/ITERATION_LOG.md](docs/ITERATION_LOG.md), [docs/SUMMARY.md](docs/SUMMARY.md).

Frameworks, opinions and articles are public documents from their publishers and are linked, not redistributed. Research demo by Aidan Du Preez, not investment advice.
