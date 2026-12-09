# Two-minute summary

**The problem.** Every green bond comes with a framework that says what the money will fund. Investors are meant to read them. Most rely on the second-party opinion instead, which the issuer pays for.

**What I built.** A checker that reads a framework against the ICMA Green Bond Principles and three patterns investors question, such as gas in the eligible categories. Twenty yes/no questions. Every answer cites a page and a sentence, and code checks that sentence is really in the PDF. I ran it over 100 frameworks: New York and US issuers, South African and African issuers, sovereign and development-bank benchmarks, and issuers that have been in the news.

**Proof it works.** On the UK green gilts it reached the same main point as the paid reviewer, on its own: no measurable threshold for what counts as eligible spending.

**The design choice I'd defend.** It never says "greenwashing". It says "this framework allows X, here is the page", and the reader decides. Same with what it refuses: sustainability-linked frameworks and image-only PDFs are listed, not scored, because a low score for a document it couldn't read would be a false finding.

**What surprised me.** Two things. First, the issuers with the worst press mostly have clean frameworks. Six of them don't use green bonds at all; they use sustainability-linked bonds, where the money can go anywhere. The controversy sits outside the document. Second, the three frameworks that do allow fossil assets aren't the usual suspects: South Africa's IDC allows renewables built to power fossil fuel activities, the EIB allows co-firing plants that run on gas alongside renewables, and ČEZ allows gas-fired generation under the EU taxonomy's transitional rules.

**What I'd do next.** Read allocation reports against the framework, to test what was actually financed. And split one question that turned out to be three, which I found by checking a Swedish quote that read like the opposite of its flag.
