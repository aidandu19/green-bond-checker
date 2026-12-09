# Design decisions

## 1. The ICMA principles as the spine
Almost every green bond claims alignment with ICMA's Green Bond Principles, so they are the one yardstick every issuer has signed up to. The checks follow its four core components and two key recommendations, in our own words.

## 2. Presence checks and risk checks are different things
"Does it commit to impact reporting?" and "Does it fund gas?" are scored differently. Missing elements lower the alignment score. Risk findings set a separate greenwashing level. A framework can be perfectly ICMA-aligned and still finance fossil assets, and the scorecard shows both.

## 3. The greenwashing level is a rule, not a model opinion
Any fossil category, or two or more risk flags, means high. One flag, or an unclear risk, means medium. Anyone can disagree with the rule, and they can see it to disagree with it.

## 4. Every answer cites a page, and code checks the quote
The framework goes to the model with `[page N]` markers. Each answer comes back with a page and a quote of up to thirty words, and `checker/evidence.py` confirms the quote is on that page (exact match, or 80% of its four-word runs for pages where layout splits lines). A reviewer can click from any flag to the exact page of the PDF. ChatReport's analysts found source evidence the most useful part of their tool; this makes it checkable rather than trusted.

## 5. Second-party opinions as the yardstick
SPOs are written by professional reviewers about the same documents. Agreement with them is the first test; disagreement is either a checker bug or a finding.

## 6. Mixed issuers on purpose
An African sovereign, a G7 sovereign and a US tech company. If the same twenty questions give sensible answers across all three, the checks are general enough.

## 7. Lenses, not one ranking
A single leaderboard of 100 frameworks invites the wrong comparison: a Japanese transition bond and a Visa sustainability bond are not peers. The explorer groups issuers into four lenses a reader actually asks about (New York and US, in the news, South Africa and Africa, global benchmarks) and ranks within each.

## 8. "Flag", never "greenwashing"
The page says a framework allows something investors usually question, with the quote. It never says an issuer is greenwashing. Frameworks set rules; what was financed is in the allocation reports.

## 9. Refuse what can't be scored fairly
Sustainability-linked frameworks, graphics-only PDFs and documents with image-only sections are listed with the reason instead of scored. A low score for a document the tool could not read would be a false finding.

## 10. One static file
The explorer is a single HTML page with the data inlined. No server, nothing to keep running, and it can go on GitHub Pages as it is.
