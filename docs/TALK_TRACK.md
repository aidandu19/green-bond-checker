# Talk track (about two minutes)

**The problem.** Every green bond comes with a framework that says what the money will fund and how it will be reported. Investors are supposed to read them; most rely on the second-party opinion, which the issuer pays for.

**What I built.** A checker that reads the framework against the ICMA Green Bond Principles, the standard nearly every issuer claims, plus the classic greenwashing risks like gas in the eligible categories. Twenty yes/no questions, each with a probability, turned into a scorecard by plain rules.

**The design choice I'd defend.** I separate "is it complete" from "is it risky". A framework can tick every ICMA box and still finance gas, and a single score would hide that.

**What surprised me.** [Fill in after the first run, especially where the checker disagrees with the paid second-party opinion.]

**Next.** More African issuers, page-level evidence for every answer, and an alert when an issuer's annual report drifts from its framework.
