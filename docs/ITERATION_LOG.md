# Iteration log

**v0.1, 5 Dec 2026**
- Started from ChatReport's approach (questions from a disclosure standard, answered per document) and swapped TCFD for the ICMA Green Bond Principles.
- First corpus plan had Egypt, Nigeria, Singapore and Saudi PIF. Their document links were blocked or had moved, so v0.1 runs on Kenya, the UK and Alphabet. The blocked links are noted in `sources.py` to retry.
- Split checks into "expect" and "risk" after realising a single score would let a well-documented fossil framework look as good as a clean one.

**v0.2, 6 Dec 2026: first live run**
- Ran all three frameworks through Claude, twice. Same gaps and flags both times; alignment moved by at most 2 points.
- Compared against the second-party opinions by searching them for each gap. The UK opinion independently raises the missing efficiency threshold. Alphabet's opinion disagrees on environmental and social risk management, because it credits company-wide policy that isn't in the framework. Kept the check as written: the scorecard is about what the framework commits to.
- Next: page-level evidence for each answer, more African issuers (Egypt, Nigeria, Cape Town) once stable document links are found, and the Jev run.
