"""The checks, in one place: what a green bond framework should contain, and what should worry you.

Structure follows the four core components of ICMA's Green Bond Principles (use of proceeds,
project evaluation and selection, management of proceeds, reporting) and its two key
recommendations (a published framework and an external review). The wording here is our own
paraphrase of what a reviewer looks for, not ICMA text.

Two kinds of check:
- `expect` checks ask whether a recommended element is present. Missing is a gap.
- `risk` checks ask whether something is present that should worry an investor. Present is a flag.
Each is a single yes/no judgment about the framework text. score.py turns them into a scorecard.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Check:
    id: str
    component: str
    kind: str          # "expect" or "risk"
    question: str
    true: str
    false: str
    weight: int
    why: str           # one line an investor would care about


COMPONENTS = ["Use of proceeds", "Project selection", "Management of proceeds", "Reporting", "External review", "Greenwashing risk"]

CHECKS: list[Check] = [
    # Use of proceeds
    Check("uop_categories", "Use of proceeds", "expect",
          "Does `framework` list the specific categories of projects the proceeds can fund?",
          "It names eligible categories such as renewable energy, clean transport or water.",
          "It only describes green spending in general terms.", 3,
          "Without named categories, investors can't tell what they are financing."),
    Check("uop_eligibility_criteria", "Use of proceeds", "expect",
          "Does `framework` give technical eligibility criteria or thresholds for its project categories?",
          "It sets measurable criteria, such as an emissions threshold, an efficiency rating or a certification level.",
          "Categories are described without measurable criteria.", 3,
          "Thresholds are what separate a deep green project from a light one."),
    Check("uop_objectives", "Use of proceeds", "expect",
          "Does `framework` link each project category to an environmental objective such as climate mitigation or adaptation?",
          "Categories are mapped to objectives like mitigation, adaptation, pollution or biodiversity.",
          "No environmental objective is stated for the categories.", 2,
          "Objectives make impact reporting comparable."),
    Check("uop_refinancing", "Use of proceeds", "expect",
          "Does `framework` say how much of the proceeds may refinance existing projects, or set a look-back period?",
          "It states a refinancing share or a look-back period, for example 'expenditures from the previous two years'.",
          "Refinancing is not addressed.", 2,
          "Heavy refinancing means little new green activity."),
    Check("uop_exclusions", "Use of proceeds", "expect",
          "Does `framework` list activities that are excluded from financing?",
          "It has an exclusion list, for example fossil fuel extraction, coal or weapons.",
          "No exclusions are listed.", 2,
          "An exclusion list closes the obvious loopholes."),
    # Project evaluation and selection
    Check("pes_process", "Project selection", "expect",
          "Does `framework` describe the process used to decide which projects are eligible?",
          "It sets out steps or criteria for screening and approving projects.",
          "It does not explain how projects are chosen.", 3,
          "The selection process is what investors are trusting."),
    Check("pes_committee", "Project selection", "expect",
          "Does `framework` name a committee, team or body responsible for selecting projects?",
          "A named committee or team, with its members or departments, approves eligible projects.",
          "No responsible body is named.", 2,
          "Someone has to be accountable for the green label."),
    Check("pes_es_risk", "Project selection", "expect",
          "Does `framework` explain how environmental and social risks of the funded projects are identified and managed?",
          "It describes risk screening, safeguards or impact assessments for funded projects.",
          "Environmental and social risks of projects are not addressed.", 2,
          "A green project can still do local harm."),
    Check("pes_strategy_link", "Project selection", "expect",
          "Does `framework` place the bond within the issuer's wider climate or environmental strategy or targets?",
          "It references the issuer's net-zero target, NDC, climate plan or sustainability strategy.",
          "The bond is presented without reference to a wider strategy.", 2,
          "A bond that sits outside any strategy is a warning sign."),
    # Management of proceeds
    Check("mop_tracking", "Management of proceeds", "expect",
          "Does `framework` say how the net proceeds are tracked, for example in a sub-account, sub-portfolio or register?",
          "It describes a dedicated account, portfolio or register used to track proceeds.",
          "Tracking of proceeds is not described.", 3,
          "Tracking is what stops green money funding general spending."),
    Check("mop_unallocated", "Management of proceeds", "expect",
          "Does `framework` say how proceeds not yet allocated will be held or invested?",
          "It states how unallocated proceeds are held, for example cash or money market instruments.",
          "Unallocated proceeds are not addressed.", 1,
          "Idle proceeds should not sit in brown assets."),
    Check("mop_verification", "Management of proceeds", "expect",
          "Does `framework` commit to an auditor or third party checking the allocation of proceeds?",
          "It commits to external verification or audit of the allocation.",
          "No external check on allocation is promised.", 2,
          "Self-reported allocation is hard to rely on."),
    # Reporting
    Check("rep_allocation", "Reporting", "expect",
          "Does `framework` commit to regular reporting on how proceeds were allocated until fully allocated?",
          "It commits to annual (or more frequent) allocation reports.",
          "No allocation reporting commitment is made.", 3,
          "Allocation reports are the minimum investors should expect."),
    Check("rep_impact", "Reporting", "expect",
          "Does `framework` commit to reporting environmental impact using named indicators?",
          "It names impact metrics, such as tonnes of CO2e avoided or MW of capacity installed.",
          "Impact reporting is absent or only promised in general terms.", 3,
          "Impact metrics are how the green claim gets tested."),
    Check("rep_methodology", "Reporting", "expect",
          "Does `framework` say it will disclose the methodology and assumptions behind its impact figures?",
          "It commits to publishing how impact numbers are calculated.",
          "Methodology disclosure is not mentioned.", 1,
          "Impact numbers without method can't be compared."),
    # External review
    Check("ext_spo", "External review", "expect",
          "Does `framework` say it has been, or will be, reviewed by an external reviewer before issuance?",
          "It names a second-party opinion provider or another pre-issuance external review.",
          "No pre-issuance external review is mentioned.", 2,
          "A second-party opinion is the market norm."),
    Check("ext_taxonomy", "External review", "expect",
          "Does `framework` reference a green taxonomy or standard, such as the EU Taxonomy or the Climate Bonds Standard?",
          "It aligns categories with a named taxonomy or standard.",
          "No taxonomy or standard is referenced.", 1,
          "Taxonomy alignment makes the green claim checkable."),
    # Greenwashing risk
    Check("risk_fossil", "Greenwashing risk", "risk",
          "Do any eligible categories in `framework` include fossil fuel assets, such as gas power, gas infrastructure or more efficient fossil plants?",
          "At least one eligible category finances fossil fuel production, transport or power.",
          "No eligible category involves fossil fuels.", 4,
          "Fossil assets in a green bond are the most common greenwashing complaint."),
    Check("risk_vague_categories", "Greenwashing risk", "risk",
          "Does `framework` include a broad catch-all category, such as 'other projects with environmental benefits'?",
          "There is an open-ended category that could cover almost anything.",
          "Every category is specific.", 2,
          "Catch-all categories let proceeds drift."),
    Check("risk_general_budget", "Greenwashing risk", "risk",
          "Does `framework` allow proceeds to fund general budget items, tax expenditures or subsidies rather than identifiable projects?",
          "Proceeds can go to tax reliefs, subsidies or general budget lines.",
          "Proceeds go only to identifiable projects or assets.", 2,
          "Tax expenditures are hard to trace and hard to measure."),
]

BY_ID = {c.id: c for c in CHECKS}
YES, NO = 0.7, 0.3  # TypeSafe's suggested starting thresholds; the band between is "unclear"


def state_for(issuer: dict, pages: list[str]) -> dict:
    """The framework text with page markers, so evidence can be pointed at by page."""
    body = "\n".join(f"[page {i + 1}]\n{p.strip()}" for i, p in enumerate(pages) if p.strip())
    return {"issuer": issuer["issuer"], "issuer_type": issuer["type"], "framework": body}
