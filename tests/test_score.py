from checker.checks import CHECKS
from checker.score import score


def perfect():
    return {c.id: (1.0 if c.kind == "expect" else 0.0) for c in CHECKS}


def test_perfect_framework():
    s = score(perfect())
    assert s["icma_alignment"] == 100 and s["greenwashing_risk"] == "low" and not s["gaps"]
    assert all(v == 100 for v in s["coverage"].values())


def test_fossil_flag_is_high_risk_even_if_aligned():
    a = perfect(); a["risk_fossil"] = 0.9
    s = score(a)
    assert s["icma_alignment"] == 100 and s["greenwashing_risk"] == "high"


def test_missing_reporting_shows_as_gap():
    a = perfect(); a["rep_impact"] = 0.1
    s = score(a)
    assert "rep_impact" in s["gaps"] and s["coverage"]["Reporting"] < 100


def test_unclear_risk_is_medium():
    a = perfect(); a["risk_general_budget"] = 0.5
    assert score(a)["greenwashing_risk"] == "medium"
